"""Draw the sample of links whose claims are read by hand (§T.30).

    python3 analysis/link_audit/sample.py

Draws SAMPLE link occurrences at random (seed SEED) from links.csv, leaving out links read by hand
for another reason (rows of hand.csv whose note begins neither "Sample #" nor "Full read:", the
latter being the reading of every remaining link that followed the sample), and prints each with its sentence, the source's title, and the passage of the fetched text
that shares the most words with the sentence, to help the reader find the relevant passage. The
verdicts are entered in hand.csv by the reader. The sample of record was drawn from links.csv as
committed in bf8ea6c79; a later extraction changes the pool and so the draw, which is why the drawn
rows are kept in hand.csv. Standard library only.
"""
from __future__ import annotations

import csv
import hashlib
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
from scope import OUT, SCOPE, linked_essays  # noqa: E402  (LINK_AUDIT_SCOPE)
CACHE = ROOT / "analysis" / "link_audit" / "cache"
SAMPLE, SEED, WINDOW = 40, 20261227, 400
STOP = set("the a an and of to in that is was for on as by with it its his her their this from at be or are were not but which who he she they".split())


def words(s: str) -> list[str]:
    return [w for w in re.findall(r"[a-z]{4,}", s.lower()) if w not in STOP]


def main() -> int:
    links = list(csv.DictReader(open(OUT / "links.csv", encoding="utf-8")))
    seen = {(h["page"], h["line"], h["url"]) for h in csv.DictReader(open(OUT / "hand.csv", encoding="utf-8"))
            if not h["note"].startswith(("Sample #", "Full read:"))}
    pool = [r for r in links if (r["page"], r["line"], r["url"]) not in seen]
    fetched = {r["url"]: r for r in csv.DictReader(open(OUT / "fetch.csv", encoding="utf-8"))}
    for n, r in enumerate(random.Random(SEED).sample(pool, SAMPLE), 1):
        text_file = CACHE / f"{hashlib.sha256(r['url'].encode()).hexdigest()[:20]}.txt"
        text = text_file.read_text(encoding="utf-8") if text_file.exists() else ""
        want = set(words(r["claim"]))
        best, where = 0, 0
        for i in range(0, max(1, len(text) - WINDOW), WINDOW // 2):
            score = len(want & set(words(text[i:i + WINDOW])))
            if score > best:
                best, where = score, i
        f = fetched.get(r["url"], {})
        print(f"#{n} {r['page'].split('/')[-1]}:{r['line']} {r['url']}\n  status {f.get('status')} | {f.get('title', '')[:90]}"
              f"\n  CLAIM: {r['claim'][:400]}\n  SOURCE ({best}/{len(want)}): {text[where:where + WINDOW]}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
