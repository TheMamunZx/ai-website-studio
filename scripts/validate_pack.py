#!/usr/bin/env python3
"""Validate the single-master-skill package structure."""
from pathlib import Path
import re
import sys

# Make output UTF-8 safe on Windows consoles that default to cp1252.
for stream in (sys.stdout, sys.stderr):
    if hasattr(stream, "reconfigure"):
        stream.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parents[1]
MASTER = "ai-website-studio"
EXPECTED = [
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
CLAUDE_BASE = ROOT / ".claude" / "skills" / MASTER
AGENTS_BASE = ROOT / ".agents" / "skills" / MASTER
MIRRORS = ((".claude", CLAUDE_BASE), (".agents", AGENTS_BASE))


def read_text(path: Path) -> str:
    """Read a text file explicitly as UTF-8."""
    with path.open("r", encoding="utf-8") as handle:
        return handle.read()


def relative_files(base: Path) -> set:
    """Return the POSIX-style relative paths of every file under base."""
    if not base.is_dir():
        return set()
    return {p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file()}


errors = []

# Both mirror locations must exist.
for label, base in MIRRORS:
    if not base.is_dir():
        errors.append(f"Missing skill directory: {label}/skills/{MASTER}")

BASE = CLAUDE_BASE
skill_md = BASE / "SKILL.md"
if not skill_md.is_file():
    errors.append("Missing master SKILL.md")
text = read_text(skill_md) if skill_md.is_file() else ""
if not text.startswith("---\n") or "name: " + MASTER not in text[:500]:
    errors.append("Invalid or mismatched SKILL.md frontmatter")

for rel in EXPECTED:
    if not (BASE / "references" / rel).is_file():
        errors.append(f"Missing reference: {rel}")

for directory in ["scripts", "templates", "assets"]:
    if not (BASE / directory).is_dir():
        errors.append(f"Missing directory: {directory}")

# Ensure exactly one direct skill entry exists in this package.
skills_root = ROOT / ".claude" / "skills"
direct = [p.name for p in skills_root.iterdir() if p.is_dir()] if skills_root.exists() else []
if direct != [MASTER]:
    errors.append(f"Expected exactly one discoverable skill {MASTER}, found {direct}")

# .agents and .claude copies must match byte-for-byte.
agents_files = relative_files(AGENTS_BASE)
claude_files = relative_files(CLAUDE_BASE)
for rel in sorted(agents_files - claude_files):
    errors.append(f"Missing from .claude mirror: {rel}")
for rel in sorted(claude_files - agents_files):
    errors.append(f"Missing from .agents mirror: {rel}")
for rel in sorted(agents_files & claude_files):
    # Byte comparison, not text comparison, so line endings matter too.
    if (AGENTS_BASE / rel).read_bytes() != (CLAUDE_BASE / rel).read_bytes():
        errors.append(f"Mirror drift between .agents and .claude: {rel}")

# Basic secret heuristic; allow known placeholders only.
secret_patterns = [
    r"(?i)sk-[A-Za-z0-9]{20,}",
    r"(?i)gh[pousr]_[A-Za-z0-9]{20,}",
    r"(?i)AKIA[0-9A-Z]{16}",
]
for path in ROOT.rglob("*"):
    if (
        path.is_file()
        and ".git" not in path.parts
        and path.suffix.lower() in {".md", ".json", ".yaml", ".yml", ".py", ".sh", ".ps1", ".toml"}
    ):
        try:
            data = read_text(path)
        except (UnicodeDecodeError, OSError):
            continue
        for pattern in secret_patterns:
            if re.search(pattern, data):
                errors.append(f"Possible credential pattern in {path.relative_to(ROOT)}")

if errors:
    print("VALIDATION FAILED")
    for error in errors:
        print("-", error)
    sys.exit(1)

print("VALIDATION PASSED")
print("Master skill:", MASTER)
print("Internal references:", len(EXPECTED))
print("Discoverable skill entries:", len(direct))
print("Mirrored files (.agents == .claude):", len(agents_files))
