"""List every external link in the challenge response and the analysis pages it relies on (§T.30),
or, with LINK_AUDIT_SCOPE=essays, in the site essays the challenge pages link to (§T.32; scope.py).

    python3 analysis/link_audit/extract.py

Writes static/documents/link_audit/links.csv: one row per occurrence, with the page, the line, the
link text, the URL, the sentence the link supports (markdown removed), and the quotations of four
or more words that the link is the source for. A quotation belongs to the first link after it in
its sentence, or, if none follows, to the last link before it; a quotation that encloses a link,
or lies inside its text, belongs to that link. Italic book titles in quotation marks, and
quotations followed by an unlinked scripture reference such as (1 Nephi 17:5), are skipped. Quotations in a sentence with no link are not listed. Standard library only.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
from scope import OUT, SCOPE, linked_essays  # noqa: E402  (LINK_AUDIT_SCOPE)
SUPPORT = [
    "content/documents/book_of_mormon/how_could_joseph_smith_have_created_the_plates.md",
    "content/documents/book_of_mormon/internal_repeats_and_forward_references.md",
    "content/documents/book_of_mormon/mesoamerican_eruptions_3_nephi_8.md",
    "content/documents/book_of_mormon/narrative_threads_and_modularity.md",
    "content/documents/book_of_mormon/proposed_geographies.md",
    "content/documents/book_of_mormon/threading_compared_with_books_of_its_era.md",
    "content/documents/book_of_mormon/translation/documentary_record_of_book_of_mormon_origins.md",
]
LINK = re.compile(r"\[((?:[^\[\]]|\[[^\]]*\])*)\]\((https?://[^\s()]+(?:\([^\s()]*\)[^\s()]*)*)\)")


def challenge_pages() -> list[Path]:
    base = sorted((ROOT / "content" / "bom_challenge_questions").glob("*.md"))
    extra = [ROOT / p for p in SUPPORT]
    extra += [p for p in (ROOT / "content").rglob("*.md")
              if "base-rates-for-book-of-mormon-name-coincidences" in p.read_text(encoding="utf-8")[:400]]
    return base + [p for p in extra if p.exists() and p not in base]


def pages() -> list[Path]:
    """The pages of the scope (scope.py): the challenge pages, or the essays they link to."""
    return challenge_pages() if SCOPE == "challenge" else linked_essays(challenge_pages())


def plain(s: str) -> str:
    s = LINK.sub(lambda m: m.group(1), s)
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    return re.sub(r"[*_`]|\{\{.*?\}\}", "", s).strip()


QUOTE = re.compile(r'"([^"]+)"|“([^”]+)”')
MIN_QUOTE_WORDS = 4


def sentence_bounds(line: str) -> list[int]:
    return [0] + [m.end() for m in re.finditer(r"(?<=[.?!])[\"”’)]*\s+(?=[A-Z0-9*\"“(\[])", line)] + [len(line)]


def sentence(line: str, start: int, end: int) -> str:
    """The sentence of line that contains the span [start, end)."""
    bounds = sentence_bounds(line)
    a = max(b for b in bounds if b <= start)
    z = min((b for b in bounds if b >= end), default=len(line))
    return plain(line[a:z])


def assign_quotes(line: str, spans: list[tuple[int, int]]) -> list[list[str]]:
    """For each link span in line, the quotations it is the source for (see the module doc)."""
    bounds = sentence_bounds(line)
    out: list[list[str]] = [[] for _ in spans]
    for m in QUOTE.finditer(line):
        text = plain(m.group(1) or m.group(2))
        if len(text.split()) < MIN_QUOTE_WORDS:
            continue
        a = max(b for b in bounds if b <= m.start())
        z = min((b for b in bounds if b >= m.end()), default=len(line))
        if line[max(0, m.start() - 1)] == "*" or re.match(r"[,.]?\s?\((?!\[)[^)]*\d+:\d+", line[m.end():]):
            continue  # an italic book title, or a quotation cited by an unlinked scripture reference
        inside = [i for i, (s, e) in enumerate(spans)
                  if (m.start() <= s and e <= m.end()) or (s <= m.start() and m.end() <= e)]
        after = [i for i, (s, e) in enumerate(spans) if s >= m.end() and s < z]
        before = [i for i, (s, e) in enumerate(spans) if e <= m.start() and s >= a]
        pick = inside[0] if inside else after[0] if after else before[-1] if before else None
        if pick is not None:
            out[pick].append(text)
    return out


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for p in pages():
        in_front = False
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if line.strip() == "+++":
                in_front = not in_front
                continue
            if in_front:
                continue
            found = list(LINK.finditer(line))
            quoted = assign_quotes(line, [(m.start(), m.end()) for m in found])
            for m, qs in zip(found, quoted):
                rows.append({"page": str(p.relative_to(ROOT)), "line": n, "text": plain(m.group(1)),
                             "url": m.group(2), "claim": sentence(line, m.start(), m.end()),
                             "quotes": " ‖ ".join(qs)})
    with open(OUT / "links.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} links, {len({r['url'] for r in rows})} distinct URLs, {len({r['page'] for r in rows})} pages")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
