#!/usr/bin/env python3
"""Keep the challenge response's contribution estimates in step with its pages (§I.13, §D.11).

static/documents/new_bom_challenge/contributions.toml records, for each answer, the points it
makes and where each point came from, and for each resource page, its review state. Each entry
stores the hash of its page's body when the estimate was made, so an edited page shows up as
needing its estimate rechecked (§V.35). Standard library only.

Usage:
  python3 scripts/contributions.py hash q13|model|...   print the page's body hash
  python3 scripts/contributions.py confirm q13|model|... record the page's hash and today's date
  python3 scripts/contributions.py check                list entries whose page has changed
"""

import datetime as dt
import hashlib
import re
import sys
import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CONTENT = REPO_ROOT / "content"
DATA = REPO_ROOT / "static" / "documents" / "new_bom_challenge" / "contributions.toml"


def load() -> dict:
    return tomllib.loads(DATA.read_text(encoding="utf-8"))


def answer_file(q: int) -> Path:
    return CONTENT / "bom_challenge_questions" / f"q{q:02d}.md"


def body_sha256(path: Path) -> str:
    """Hash a page's body: the text after its +++ front matter, with line endings normalized."""
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    parts = text.split("+++\n", 2)
    body = parts[2] if text.startswith("+++\n") and len(parts) == 3 else text
    return hashlib.sha256(body.strip().encode("utf-8")).hexdigest()


def entries(data: dict) -> list[tuple[str, Path, dict]]:
    """Every entry as (name, page file, record): answers as qNN, pages by their slug."""
    out = [(f"q{a['q']:02d}", answer_file(a["q"]), a) for a in data.get("answer", [])]
    out += [(p["slug"], CONTENT / p["file"], p) for p in data.get("page", [])]
    return out


def stale(data: dict) -> list[str]:
    return [name for name, path, rec in entries(data) if rec.get("body_sha256") != body_sha256(path)]


def find(data: dict, name: str) -> tuple[Path, dict]:
    for n, path, rec in entries(data):
        if n == name:
            return path, rec
    raise SystemExit(f"no entry named {name} in {DATA.name}")


def confirm(name: str) -> int:
    """Rewrite the entry's body_sha256 and its date line in place, leaving the rest untouched."""
    data = load()
    path, rec = find(data, name)
    new_sha = body_sha256(path)
    text = DATA.read_text(encoding="utf-8")
    old = rec.get("body_sha256", "")
    if not old or text.count(f'body_sha256 = "{old}"') != 1:
        raise SystemExit(f"{name}: its body_sha256 line is missing or not unique; edit it by hand")
    start = text.index(f'body_sha256 = "{old}"')
    end = text.find("\n[[", start)
    end = len(text) if end < 0 else end
    block = text[start:end].replace(f'body_sha256 = "{old}"', f'body_sha256 = "{new_sha}"', 1)
    block = re.sub(r'(?m)^estimated = "[^"]*"', f'estimated = "{dt.date.today().isoformat()}"', block, count=1)
    DATA.write_text(text[:start] + block + text[end:], encoding="utf-8")
    print(f"{name}: confirmed {new_sha[:12]}")
    return 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["hash"] and len(argv) == 2:
        print(body_sha256(find(load(), argv[1])[0]))
        return 0
    if argv[:1] == ["confirm"] and len(argv) >= 2:
        for name in argv[1:]:
            confirm(name)
        return 0
    if argv == ["check"]:
        names = stale(load())
        for name in names:
            print(f"changed since its estimate: {name}")
        return 1 if names else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
