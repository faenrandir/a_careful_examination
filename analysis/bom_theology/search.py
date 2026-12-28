"""Search the local corpus of texts published before 1830 for a doctrine's wording (§T.37).

    python3 analysis/bom_theology/search.py DOCTRINE_ID 'regex' ['regex' ...] [--context 300] [--max 8]

Each regex is matched case-insensitively against every text in analysis/bom_theology/cache/corpus/
(fetched by fetch.py), after joining OCR line breaks and hyphenated words. Hits are printed with
their surrounding text, file and character offset. Every query, with its number of hits per text,
is appended to static/documents/bom_theology/searches.csv. In the texts whose OCR reads the long s
as f (quality "fair" in corpus.csv), f and s are treated as one letter in text and pattern alike.
The log, so that a doctrine graded N carries the
record of what was searched. Standard library only.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "analysis" / "bom_theology" / "cache" / "corpus"
LOG = ROOT / "static" / "documents" / "bom_theology" / "searches.csv"


def load(path: Path) -> str:
    t = path.read_text(encoding="utf-8", errors="replace").replace("ſ", "s")
    t = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", t)
    return re.sub(r"\s+", " ", t)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("doctrine")
    ap.add_argument("patterns", nargs="+")
    ap.add_argument("--context", type=int, default=300)
    ap.add_argument("--max", type=int, default=8)
    a = ap.parse_args()
    fair = {r["name"] for r in csv.DictReader(open(ROOT / "analysis" / "bom_theology" / "corpus.csv", encoding="utf-8"))
            if r["quality"] == "fair"}
    texts = {p.stem: load(p) for p in sorted(CORPUS.glob("*.txt"))}
    # In OCR that reads the long s as f, f and s are searched as one letter (D-longs-a).
    texts = {n: (t.lower().replace("f", "s") if n in fair else t) for n, t in texts.items()}
    new = not LOG.exists()
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        if new:
            w.writerow(["date", "doctrine", "pattern", "texts_searched", "hits", "texts_with_hits"])
        for pat in a.patterns:
            rx = re.compile(pat, re.I)
            rx_fs = re.compile(pat.lower().replace("f", "s"), re.I)
            total, where = 0, []
            for name, t in texts.items():
                hits = list((rx_fs if name in fair else rx).finditer(t))
                if not hits:
                    continue
                total += len(hits)
                where.append(f"{name}:{len(hits)}")
                for m in hits[: a.max]:
                    s, e = max(0, m.start() - a.context), min(len(t), m.end() + a.context)
                    print(f"--- {name} @{m.start()}\n{t[s:e]}\n")
            print(f"=== {pat!r}: {total} hits in {len(where)} of {len(texts)} texts {' '.join(where)}")
            w.writerow([dt.date.today().isoformat(), a.doctrine, pat, len(texts), total, " ".join(where)])
    return 0


if __name__ == "__main__":
    sys.exit(main())
