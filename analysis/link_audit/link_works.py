"""Add the links in works_links.csv to the works the challenge answers list without one (§T.30).

    python3 analysis/link_audit/link_works.py

Only the "Scholarship" lines of the answers are changed. In each, the first unlinked mention of a
listed title becomes a link: an italic title *T* becomes [*T*](url), and a quoted title "T" becomes
"[T](url)". ALIASES links works cited without their title. Prints each change. Standard library only.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LINKS = ROOT / "static" / "documents" / "link_audit" / "works_links.csv"
PREFIX = "* **Scholarship:**"
ALIASES = {  # text in the answers -> title in works_links.csv
    "Pomeroy Tucker": "Origin, Rise, and Progress of Mormonism",
    "Captain Kidd lore and books in Palmyra": "Joseph Smith, Captain Kidd Lore, and Treasure-Seeking",
    "Hess on the allegory's botany": "Botanical Comparisons in the Allegory of the Olive Tree",
}


def link_line(line: str, urls: dict[str, str]) -> str:
    for title, url in sorted(urls.items(), key=lambda kv: -len(kv[0])):
        for pat, rep in ((rf"(?<!\[)\*{re.escape(title)}\*", rf"[*{title}*]({url})"),
                         (rf"(?<=[\"“]){re.escape(title)}(?=[,.?]?[\"”,])", rf"[{title}]({url})")):
            if re.search(pat, line):
                line = re.sub(pat, lambda m: rep, line, count=1)
                break
    for text, title in ALIASES.items():
        if text in line and f"[{text}]" not in line:
            line = line.replace(text, f"[{text}]({urls[title]})", 1)
    return line


def main() -> int:
    urls = {r["title"]: r["url"] for r in csv.DictReader(open(LINKS, encoding="utf-8"))}
    changed = 0
    for p in sorted((ROOT / "content" / "bom_challenge_questions").glob("*.md")):
        lines = p.read_text(encoding="utf-8").split("\n")
        for i, line in enumerate(lines):
            if line.startswith(PREFIX):
                new = link_line(line, urls)
                if new != line:
                    lines[i] = new
                    changed += 1
                    print(f"{p.stem}: {new[len(PREFIX):].strip()[:400]}")
        p.write_text("\n".join(lines), encoding="utf-8")
    print(f"{changed} lines changed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
