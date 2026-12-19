"""Tests for the AI Website Studio packaging scripts."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDATE = ROOT / "scripts" / "validate_pack.py"
NEW_PROJECT = ROOT / "scripts" / "new_project.py"
MASTER = "ai-website-studio"
REFERENCES = [
    "frontend-engineer.md",
    "backend-engineer.md",
    "fullstack-engineer.md",
    "api-engineer.md",
    "database-engineer.md",
    "authentication-engineer.md",
    "ui-ux-engineer.md",
    "human-centered-product-design.md",
    "design-quality-critic.md",
    "product-experience-engineer.md",
]
SKILL_MD = "---\nname: ai-website-studio\ndescription: test fixture\n---\n\n# Test\n"


def run(script, *args, cwd=None):
    """Run a script with UTF-8 decoding so Windows cp1252 never breaks output."""
    return subprocess.run(
        [sys.executable, str(script), *map(str, args)],
        cwd=str(cwd or ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def build_repo(root: Path) -> Path:
    """Create a minimal valid copy of the repository layout under root."""
    (root / "scripts").mkdir(parents=True)
    shutil.copy2(VALIDATE, root / "scripts" / "validate_pack.py")

    claude = root / ".claude" / "skills" / MASTER
    (claude / "references").mkdir(parents=True)
    for directory in ("scripts", "templates", "assets"):
        (claude / directory).mkdir()
    (claude / "SKILL.md").write_text(SKILL_MD, encoding="utf-8")
    (claude / "references" / "INDEX.md").write_text("# Index\n", encoding="utf-8")
    for name in REFERENCES:
        (claude / "references" / name).write_text(f"# {name}\n", encoding="utf-8")

    agents = root / ".agents" / "skills" / MASTER
    shutil.copytree(claude, agents)
    return root


class ValidatePackTests(unittest.TestCase):
    def test_real_repository_passes(self):
        result = run(VALIDATE, cwd=ROOT)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("VALIDATION PASSED", result.stdout)

    def test_temp_repository_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_repo(Path(tmp))
            result = run(root / "scripts" / "validate_pack.py", cwd=root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("VALIDATION PASSED", result.stdout)

    def test_missing_reference_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_repo(Path(tmp))
            for base in (".claude", ".agents"):
                target = root / base / "skills" / MASTER / "references" / "ui-ux-engineer.md"
                target.unlink()
            result = run(root / "scripts" / "validate_pack.py", cwd=root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("Missing reference: ui-ux-engineer.md", result.stdout)

    def test_secret_pattern_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_repo(Path(tmp))
            leak = root / "docs" / "leak.md"
            leak.parent.mkdir()
            # Build the token at runtime so this test file itself is not flagged.
            leak.write_text("token = " + "sk-" + "A" * 24 + "\n", encoding="utf-8")
            result = run(root / "scripts" / "validate_pack.py", cwd=root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("Possible credential pattern", result.stdout)

    def test_agents_claude_mismatch_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_repo(Path(tmp))
            drifted = root / ".agents" / "skills" / MASTER / "SKILL.md"
            drifted.write_text(SKILL_MD + "\nDrifted copy.\n", encoding="utf-8")
            result = run(root / "scripts" / "validate_pack.py", cwd=root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("Mirror drift between .agents and .claude: SKILL.md", result.stdout)


class NewProjectTests(unittest.TestCase):
    def test_creates_expected_structure(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run(NEW_PROJECT, "demo", "--output", tmp)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            project = Path(tmp) / "demo"
            for directory in ("docs", "src", "tests", "artifacts"):
                self.assertTrue((project / directory).is_dir(), directory)
            readme = (project / "README.md").read_text(encoding="utf-8")
            self.assertTrue(readme.startswith("# demo"))

    def test_rejects_parent_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run(NEW_PROJECT, "../escape", "--output", tmp)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((Path(tmp).parent / "escape").exists())

    def test_rejects_absolute_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            absolute = (Path(tmp) / "absolute").resolve()
            result = run(NEW_PROJECT, str(absolute), "--output", tmp)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(absolute.exists())


if __name__ == "__main__":
    unittest.main()
