"""Print reading packets for every link whose claim has not been read (§T.30, D-claimread-a).

    python3 analysis/link_audit/read.py [START [COUNT]]

Lists, in page and line order, the links whose verdict in verdicts.csv is "not read", with the
sentence each supports, the source's title, and the two passages of the fetched text that share the
most words with the sentence (or contain its quotation). A link in a Sources list is marked LISTING:
its claim is only that it leads to the named work. The reader enters each verdict in hand.csv with a
note beginning "Full read:". Standard library only.
"""
from __future__ import annotations

import csv
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
from scope import OUT, SCOPE, linked_essays  # noqa: E402  (LINK_AUDIT_SCOPE)
CACHE = ROOT / "analysis" / "link_audit" / "cache"
WINDOW = 500
STOP = set("the a an and of to in that is was for on as by with it its his her their this from at be or are were not but which who he she they".split())


def words(s: str) -> list[str]:
    return [w for w in re.findall(r"[a-z]{4,}", s.lower()) if w not in STOP]


def section(lines: list[str], line: int) -> str:
    for i in range(line - 1, -1, -1):
        if lines[i].startswith("## "):
            return lines[i]
    return ""


def windows(text: str, claim: str, n: int = 2) -> list[tuple[int, str]]:
    want = set(words(claim))
    scored = []
    for i in range(0, max(1, len(text) - WINDOW), WINDOW // 2):
        scored.append((len(want & set(words(text[i:i + WINDOW]))), i))
    scored.sort(reverse=True)
    picked: list[tuple[int, int]] = []
    for score, i in scored:
        if all(abs(i - j) >= WINDOW for _, j in picked):
            picked.append((score, i))
        if len(picked) == n:
            break
    return [(s, " ".join(text[i:i + WINDOW].split())) for s, i in sorted(picked, key=lambda p: p[1])]


def pending() -> list[dict]:
    verdict = {(r["page"], r["line"], r["url"]): r for r in csv.DictReader(open(OUT / "verdicts.csv", encoding="utf-8"))}
    return [r for r in csv.DictReader(open(OUT / "links.csv", encoding="utf-8"))
            if verdict[(r["page"], r["line"], r["url"])]["claim"] == "not read"]


def main(argv: list[str]) -> int:
    start = int(argv[0]) if argv else 0
    count = int(argv[1]) if len(argv) > 1 else 25
    fetched = {r["url"]: r for r in csv.DictReader(open(OUT / "fetch.csv", encoding="utf-8"))}
    rows = pending()
    pages: dict[str, list[str]] = {}
    for n, r in enumerate(rows[start:start + count], start):
        lines = pages.setdefault(r["page"], (ROOT / r["page"]).read_text(encoding="utf-8").split("\n"))
        listing = section(lines, int(r["line"])).startswith(("## Sources", "## References"))
        key = hashlib.sha256(r["url"].encode()).hexdigest()[:20]
        text_file = CACHE / f"{key}.txt"
        text = text_file.read_text(encoding="utf-8") if text_file.exists() else ""
        f = fetched.get(r["url"], {})
        print(f"[{n}] {r['page'].split('/')[-1]}:{r['line']} {'LISTING ' if listing else ''}[{r['text'][:80]}] {r['url']}")
        print(f"  status {f.get('status')} | {f.get('title', '')[:100]} | {len(text)} chars")
        print(f"  CLAIM: {r['claim'][:600]}")
        for score, w in windows(text, r["claim"] + " " + r["quotes"]) if text else []:
            print(f"  SRC({score}): {w}")
        print()
    print(f"-- {len(rows)} pending; shown {start}..{min(start + count, len(rows)) - 1}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
