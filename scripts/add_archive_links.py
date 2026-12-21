#!/usr/bin/env python3
"""Show an archived copy beside each external link on the challenge pages (§I.12).

Run after `zola build` and fix_links.py. For every external link inside the article of a
page under docs/new-bom-challenge/, it looks the URL up in
static/documents/new_bom_challenge/links.csv and, when the row has an archive_url, appends
" (archived)" linking to that Wayback snapshot. Links without a snapshot are left as they
are; `scripts/archive_links.py --check` reports them. Running it twice changes nothing.
Standard library only.

Usage: python3 scripts/add_archive_links.py
"""

import csv
import html
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PAGES = REPO_ROOT / "docs" / "new-bom-challenge"
LINKS = REPO_ROOT / "static" / "documents" / "new_bom_challenge" / "links.csv"

ARTICLE = re.compile(r'(<article class="post">)(.*?)(</article>)', re.S)
ANCHOR = re.compile(
    r'(<a rel="external" href="(https?://[^"]+)">(?:(?!</a>).)*</a>)(?!\s*<span class="archived">)', re.S
)


def archive_map() -> dict[str, str]:
    """Map each cited URL to its Wayback snapshot, for rows that have one."""
    if not LINKS.is_file():
        return {}
    with LINKS.open(encoding="utf-8", newline="") as fh:
        return {row["url"]: row["archive_url"] for row in csv.DictReader(fh) if row.get("archive_url")}


def annotate(text: str, archives: dict[str, str]) -> tuple[str, int]:
    """Return the article HTML with archived links added, and how many were added."""
    added = 0

    def link(match: re.Match) -> str:
        nonlocal added
        url = html.unescape(match.group(2))
        snapshot = archives.get(url)
        if not snapshot or url.startswith("https://web.archive.org/"):
            return match.group(0)
        added += 1
        href = html.escape(snapshot, quote=True)
        return f'{match.group(1)} <span class="archived">(<a rel="external" href="{href}">archived</a>)</span>'

    return ANCHOR.sub(link, text), added


def main() -> int:
    archives = archive_map()
    total = 0
    for page in sorted(PAGES.rglob("index.html")):
        content = page.read_text(encoding="utf-8")
        parts = ARTICLE.search(content)
        if not parts:
            continue
        body, added = annotate(parts.group(2), archives)
        if added:
            page.write_text(content[: parts.start(2)] + body + content[parts.end(2) :], encoding="utf-8")
            total += added
    print(f"Added {total} archived links")
    return 0


if __name__ == "__main__":
    sys.exit(main())
