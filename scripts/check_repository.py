"""Check the documentation scaffold without third-party dependencies."""
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = ["README.md","AGENTS.md","CONTRIBUTING.md","CHANGELOG.md","SECURITY.md",".gitignore","docs/PROJECT.md","docs/REQUIREMENTS.md","docs/ARCHITECTURE.md","docs/FUNCTIONALITY.md","docs/TECH_STACK.md","docs/ROADMAP.md","docs/PROJECT_STATE.md","docs/DEVELOPMENT.md","docs/TESTING.md","docs/DEPLOYMENT.md","docs/DATABASE.md","docs/SECURITY.md","docs/ROLLBACK.md","docs/GLOSSARY.md","docs/decisions/README.md","docs/decisions/ADR-0001-development-workflow.md","src/README.md","tests/README.md","assets/README.md",".github/pull_request_template.md",".github/ISSUE_TEMPLATE/bug_report.md",".github/ISSUE_TEMPLATE/feature_request.md",".github/ISSUE_TEMPLATE/task.md","scripts/check_repository.py",".github/workflows/repository-checks.yml"]
errors = []
for name in REQUIRED:
    if not (ROOT / name).is_file():
        errors.append(f"Missing file: {name}")
for name in ("src", "tests", "scripts", "assets", "docs/decisions",
             ".github/workflows", ".github/ISSUE_TEMPLATE"):
    if not (ROOT / name).is_dir():
        errors.append(f"Missing directory: {name}")
documents = sorted(p for p in ROOT.rglob("*.md") if ".git" not in p.parts)
for path in documents:
    content = path.read_text(encoding="utf-8")
    if not content.strip():
        errors.append(f"Empty document: {path.relative_to(ROOT)}")
    # Inline links/images used by this repository; fenced examples are ignored.
    content = re.sub(r"```.*?```", "", content, flags=re.S)
    for target in re.findall(r"!?\[[^\]]*\]\(([^\s)]+)\)", content):
        parsed = urlsplit(target.strip("<>"))
        if parsed.scheme or parsed.netloc or not parsed.path:
            continue
        dest = (path.parent / unquote(parsed.path)).resolve()
        if not dest.is_relative_to(ROOT):
            errors.append(f"Link outside repository: {path.relative_to(ROOT)} -> {target}")
        elif not dest.exists():
            errors.append(f"Broken link: {path.relative_to(ROOT)} -> {target}")
if errors:
    print("\n".join(errors), file=sys.stderr)
    sys.exit(1)
print(f"OK: {len(REQUIRED)} required files, {len(documents)} Markdown documents; local links valid.")
