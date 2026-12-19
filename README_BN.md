# AI Website Studio — বাংলা গাইড

Deliver coherent, responsive, accessible websites and web applications from a brief, while preserving the existing project conventions and using real integrations only when configured.

## ব্যবহারের নিয়ম

এই Repository-তে একটি মাত্র Selectable Master Skill আছে: `ai-website-studio`। বাকি 10টি Specialist Module তার `references/` ফোল্ডারে Internal Playbook হিসেবে থাকবে। প্রতিবার আলাদা আলাদা Skill নির্বাচন করতে হবে না।

## ইনস্টল (Quick Start)

Target Project-এর Root থেকে কমান্ডগুলো চালান।

macOS / Linux (bash):
```bash
SRC=/path/to/ai-website-studio
mkdir -p .claude/skills .agents/skills
cp -r "$SRC/.claude/skills/ai-website-studio" .claude/skills/
cp -r "$SRC/.agents/skills/ai-website-studio" .agents/skills/
```

Windows (PowerShell):
```powershell
$src = "C:\path\to\ai-website-studio"
New-Item -ItemType Directory -Force .claude\skills, .agents\skills | Out-Null
Copy-Item -Recurse -Force "$src\.claude\skills\ai-website-studio" ".claude\skills\"
Copy-Item -Recurse -Force "$src\.agents\skills\ai-website-studio" ".agents\skills\"
```

`.claude/` Claude Code ব্যবহার করে; `.agents/` হলো অন্য Agent Runner-দের জন্য Mirror। দুই Copy সবসময় একই রাখুন।

## ব্যবহার

Claude Code:
```text
/ai-website-studio
```

OpenCode:
```text
@ai-website-studio
```

প্রথমে Project-এর বর্তমান ফাইল, নির্দেশনা, Dependencies ও Tools পরীক্ষা করতে হবে। প্রয়োজনীয় Reference Module নিজে নির্বাচন করে Master Skill সম্পূর্ণ Workflow চালাবে।

## Example Walkthrough (উদাহরণ)

Prompt:
> Build a responsive admin dashboard for a small SaaS: email/password login with an admin role, a customers table with search and pagination, and a REST API backed by PostgreSQL. Use the stack already in this repository.

কোন Module Load হবে:
- `ui-ux-engineer` — Dashboard-এর Information Architecture ও Table Interaction
- `frontend-engineer` — Layout, Responsive Table, Form এবং Loading/Empty/Error State
- `authentication-engineer` — Login, Session, Admin Role Check
- `api-engineer` — REST Route, Request Validation, Response Shape
- `backend-engineer` — Server Logic ও Authorization Rule
- `database-engineer` — Customer Schema, Index, Migration
- `human-centered-product-design` — Visual System ও Design Token
- `design-quality-critic` — Hierarchy, Spacing ও Consistency Review
- `product-experience-engineer` — Accessibility, Edge Case ও Final Polish

প্রত্যাশিত Deliverable:
- Protected Admin Route ও Role-based Access সহ কাজ করা Login Flow
- Search, Pagination ও সম্পূর্ণ UI State সহ Customers Page
- Documented REST Endpoint, Schema Migration এবং `.env.example`
- Authentication ও Customers Endpoint-এর Test

যাচাই (Verification):
- Project-এর Test ও Build Command চালান; দুটোই Pass হতে হবে
- হাতে পরীক্ষা করুন: সঠিক Login, ভুল Credential, খালি Customer List, ব্যর্থ Request
- কোনো Secret Commit হয়নি এবং Clean Checkout থেকে Setup Step কাজ করে তা নিশ্চিত করুন

## Validation (যাচাই)

Repository Root থেকে:

macOS / Linux:
```bash
python scripts/validate_pack.py
python -m unittest discover -s tests -v
```

Windows:
```powershell
py scripts/validate_pack.py
py -m unittest discover -s tests -v
```

`validate_pack.py` Master Skill, 10টি Reference File, SKILL.md Frontmatter, প্রয়োজনীয় Folder, একটিমাত্র Discoverable Skill, `.agents` ও `.claude`-এর Byte-for-byte Parity এবং Known Credential Pattern যাচাই করে। `unittest` Suite Validator-এর Failure Case ও `new_project.py` Scaffolder পরীক্ষা করে।

## গুরুত্বপূর্ণ

এই Repository AI Model বা API দেয় না। বাইরের Provider, API Key, Tool, Permission, Dependency ও Hardware প্রয়োজন হলে সেগুলো আলাদাভাবে Configure করতে হবে। কাজ সত্যিই Build/Test/Generate না হলে Agent সেটি সম্পন্ন হয়েছে বলে দাবি করতে পারবে না।

## License

[MIT](LICENSE) © 2026 TheMamunZx

**Version:** 1.0.0  
**Last Updated:** 2026-12-19

বিস্তারিত ইংরেজি নির্দেশনা: [README.md](README.md)।
