"""Bump the app version everywhere before a push.

Usage: python3 scripts/bump_version.py patch|minor|major "what changed" ["another change" ...]
"""
import datetime
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("major", "minor", "patch"):
        sys.exit(__doc__)
    part, notes = sys.argv[1], sys.argv[2:]
    old = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["version"]
    major, minor, patch = map(int, old.split("."))
    new = {
        "major": f"{major + 1}.0.0",
        "minor": f"{major}.{minor + 1}.0",
        "patch": f"{major}.{minor}.{patch + 1}",
    }[part]

    meta = r'(<meta name="app-version" content=")[^"]*'
    date = datetime.date.today().strftime("%d %b %Y")
    cache = r"(const CACHE_NAME = ')[^']*"
    targets = [
        ("package.json", r'("version": ")[^"]*', new),
        ("app/version.py", r'(APP_VERSION = ")[^"]*', new),
        ("frontend/index.html", meta, f"v{new}"),
        ("static/index.html", meta, f"v{new}"),
        # A new cache name makes phones drop the old cached app.
        ("frontend/public/sw.js", cache, f"90days-pro-v{new}"),
        ("static/sw.js", cache, f"90days-pro-v{new}"),
    ]
    # Check every file before writing any, so versions never go out of step.
    pending = []
    for name, pattern, value in targets:
        path = ROOT / name
        text, count = re.subn(pattern, lambda m: m[1] + value, path.read_text(encoding="utf-8"))
        if count != 1:
            sys.exit(f"{name}: expected one version marker, found {count}. Nothing was changed.")
        pending.append((path, text))

    changelog = ROOT / "CHANGELOG.md"
    title, _, history = changelog.read_text(encoding="utf-8").partition("\n")
    entry = f"## v{new} - {date}\n\n" + "\n".join(f"- {n}" for n in notes)
    text = f"{title}\n\n{entry}\n\n{history.strip()}".rstrip() + "\n"
    # The app shows the copies as its version history.
    for path in (changelog, ROOT / "frontend/public/changelog.md", ROOT / "static/changelog.md"):
        pending.append((path, text))

    for path, text in pending:
        path.write_text(text, encoding="utf-8", newline="\n")
    print(f"v{old} -> v{new}")


if __name__ == "__main__":
    main()
