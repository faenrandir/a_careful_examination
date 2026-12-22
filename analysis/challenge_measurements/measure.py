"""Measure the Book of Mormon's internal repeats (question 24) and its narrator's forward
references (question 25), with the distance of each in print and in the order of dictation.

    python3 analysis/coincidence_base_rates/fetch.py     # once, to fill the text cache
    python3 analysis/challenge_measurements/measure.py

Reads the Book of Mormon and the King James Bible (Project Gutenberg #17 and #10) from the cache
that analysis/coincidence_base_rates/fetch.py fills, using that script's verse parser, and writes
to static/documents/challenge_measurements/:

q24_repeats.csv       every word-for-word repeat of 12 or more words between two places at least
                      100 verses apart, excluding any sequence whose 10-word pieces mostly occur
                      in the King James Bible; one row per distinct text, with every place it
                      occurs, its kind (dating formula, formula found in three or more places,
                      or a repeat found in two places), and for two-place repeats the distance in
                      print and in dictation.
q25_forward_references.csv  the narrator's promises to tell something later, and his returns to
                      a thread left earlier, each with where it is fulfilled and the distances.
q25_candidates.csv    every verse the search pattern finds, with whether it was catalogued and
                      why not, so that the selection can be checked.
stats.json            the counts the pages quote.
outputs.sha256        the SHA-256 of the two source texts and of every output (tests check it).

Dictation order. The evidence of the manuscript and the scribes indicates that the 1829
dictation began with Mosiah, after the loss of the 116 pages, ran to the end of Moroni, and ended
with 1 Nephi to Words of Mormon in June. The script measures dictation distance in words along
that order, and converts words to weeks at the average rate (the whole text in the twelve weeks
from 7 April to the end of June 1829); a week figure is a rough guide, since the pace varied.
Print distance is given in words and in pages of the 1830 edition (588 pages for the whole text).
Standard library only.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "analysis" / "coincidence_base_rates"))
import fetch  # noqa: E402

OUT = ROOT / "static" / "documents" / "challenge_measurements"
N = 10                 # piece length for finding repeats
MIN_WORDS = 12         # shortest repeat reported
MIN_VERSES_APART = 100
PAGES_1830 = 588
WEEKS = 12
DICTATION_ORDER = ["Mosiah", "Alma", "Helaman", "3 Nephi", "4 Nephi", "Mormon", "Ether", "Moroni",
                   "1 Nephi", "2 Nephi", "Jacob", "Enos", "Jarom", "Omni", "Words of Mormon"]
WORD = re.compile(r"[a-z]+")
CONNECTORS = ("it came to pass", "and now it came", "and thus ended")
SPELLING = {"saviour": "savior", "honour": "honor", "labour": "labor", "favour": "favor",
            "neighbour": "neighbor", "behaviour": "behavior", "colour": "color"}

# The narrator's forward references and returns, read from the candidates below and the
# verses around them. outcome: fulfilled; fulfilled by a later narrator; fulfilled at once.
FORWARD = [
    ("1 Nephi 1:17", "1 Nephi 10:1", "Nephi", "promise",
     "I shall make an account of my proceedings", "fulfilled",
     "Nephi gives his own account after abridging his father's record."),
    ("1 Nephi 19:5", "2 Nephi 5:31", "Nephi", "promise",
     "an account of my making these plates shall be given hereafter", "fulfilled",
     "The making of the small plates is told in 2 Nephi 5:28-33."),
    ("Omni 1:12", "Omni 1:12", "Amaleki", "promise",
     "I will speak unto you somewhat concerning Mosiah", "fulfilled at once", ""),
    ("Mosiah 21:35", "Mosiah 25:18", "Mormon", "promise",
     "an account of their baptism shall be given hereafter", "fulfilled",
     "Alma baptizes Limhi and his people."),
    ("Mosiah 28:9", "Alma 17:1", "Mormon", "promise",
     "I shall give an account of their proceedings hereafter", "fulfilled",
     "The mission of the sons of Mosiah, Alma 17-26."),
    ("Mosiah 28:19", "Ether 1:1", "Mormon", "promise",
     "this account shall be written hereafter", "fulfilled by a later narrator",
     "The Jaredite record is abridged by Moroni, not Mormon."),
    ("Alma 35:13", "Alma 43:3", "Mormon", "promise",
     "an account shall be given of their wars hereafter", "fulfilled",
     "The return names the same year, the eighteenth of the judges."),
    ("Alma 51:10", "Alma 51:34", "Mormon", "promise",
     "we shall see that his promise which he made was rash", "fulfilled",
     "Amalickiah, who swore to drink Moroni's blood (Alma 49:27), is killed."),
    ("Helaman 2:12", "Helaman 3:23", "Mormon", "promise",
     "more of this Gadianton shall be spoken hereafter", "fulfilled",
     "Gadianton is named again in Helaman 3:23 and his band from Helaman 6:18."),
    ("Helaman 2:13", "Mormon 2:27", "Mormon", "promise",
     "in the end of this book ye shall see that this Gadianton did prove the overthrow",
     "fulfilled",
     "Fulfilled in Mormon's record as a whole (4 Nephi 1:42-46, Mormon 2:27-28), not by the "
     "end of the book of Helaman."),
    ("3 Nephi 10:19", "3 Nephi 11:1", "Mormon", "promise",
     "an account of his ministry shall be given hereafter", "fulfilled", ""),
    ("3 Nephi 18:37", "Moroni 2:3", "Mormon", "promise",
     "I will show unto you hereafter that this record is true", "fulfilled by a later narrator",
     "Moroni 2:1-3 gives the words the multitude 'heard not, but the disciples heard'."),
    ("Alma 3:4", "Alma 3:13", "Mormon", "return",
     "we will return again to the Amlicites", "fulfilled",
     "Returns after a digression on the Lamanites' mark (Alma 3:6-12)."),
    ("Alma 21:17", "Alma 22:1", "Mormon", "return",
     "we will return to the account of Aaron and his brethren", "fulfilled", ""),
    ("Alma 46:33", "Alma 47:1", "Mormon", "return",
     "we will return in our record to Amalickiah", "fulfilled", ""),
]

# Why a candidate verse is not catalogued.
NOT_CATALOGUED = {
    "doctrine": "speaks of the future in doctrine or prophecy, not of the record",
    "speech": "a character's words about what he will do or say",
    "quotation": "in a passage quoted from the Bible",
    "convention": "a naming convention, not a promise to tell something",
    "fulfilment": "the fulfilment of an earlier promise, catalogued with it",
    "immediate": "introduces what follows at once",
}
CANDIDATE = re.compile(
    r"hereafter|(?:shall|will) (?:be )?(?:give|given|write|written|speak|spoken|show|shown|tell|"
    r"told|record|recorded|make|return|proceed)\b[^.;:]{0,60}\b(?:account|record|hereafter|more|"
    r"this book|concerning)|(?:we|ye) shall see|I (?:now )?(?:return|proceed) (?:to|unto|with)|"
    r"(?:we|I) will return|more (?:of|concerning) (?:this|these|them|him|their)|"
    r"(?:an|the) account (?:of [^.;]{0,40})?(?:shall|will) be", re.I)
CANDIDATE_REASONS = {
    "1 Nephi 14:25": "speech", "1 Nephi 22:5": "doctrine", "2 Nephi 9:4": "doctrine",
    "2 Nephi 23:12": "quotation", "2 Nephi 25:3": "doctrine", "2 Nephi 25:7": "immediate",
    "2 Nephi 26:16": "doctrine", "2 Nephi 28:30": "doctrine", "Jacob 1:14": "convention",
    "Mosiah 14:2": "quotation", "Mosiah 15:17": "doctrine", "Mosiah 24:14": "speech",
    "Alma 20:15": "speech", "Alma 37:21": "speech", "2 Nephi 29:5": "speech",
    "Alma 34:34": "speech", "3 Nephi 20:28": "speech", "3 Nephi 24:7": "quotation",
    "Alma 37:25": "speech", "Alma 43:2": "immediate", "Alma 43:3": "fulfilment",
    "3 Nephi 21:2": "speech", "3 Nephi 21:5": "speech",
    "3 Nephi 29:4": "doctrine", "Mormon 8:4": "immediate", "Mormon 8:9": "immediate",
    "Ether 2:13": "immediate", "Ether 5:1": "doctrine", "Ether 5:6": "doctrine",
    "Ether 8:24": "doctrine", "Moroni 7:48": "doctrine", "Moroni 10:27": "doctrine",
}


def words(text: str) -> list[str]:
    return [SPELLING.get(w, w) for w in WORD.findall(text.lower().replace("’", "").replace("'", ""))]


def load() -> tuple[list[str], list[str], list[str]]:
    bom = fetch.cached("bom.txt").decode("utf-8")
    verses, refs = fetch.bom_verses(bom), fetch.bom_refs(bom)
    assert len(verses) == len(refs) == 6604, len(verses)
    kjv = words(fetch.gutenberg_body(fetch.cached("kjv.txt").decode("utf-8")))
    return verses, refs, kjv


class Positions:
    """Word offsets of each verse in print order and in dictation order."""

    def __init__(self, verses: list[str], refs: list[str]):
        self.refs = refs
        self.index = {r: i for i, r in enumerate(refs)}
        lengths = [len(words(v)) for v in verses]
        self.total = sum(lengths)
        self.print_at, at = [], 0
        for n in lengths:
            self.print_at.append(at)
            at += n
        book = [r.rsplit(" ", 1)[0] for r in refs]
        order = sorted(range(len(refs)), key=lambda i: (DICTATION_ORDER.index(book[i]), i))
        self.dict_at = [0] * len(refs)
        at = 0
        for i in order:
            self.dict_at[i] = at
            at += lengths[i]

    def distances(self, a: int, b: int) -> dict:
        """a is the earlier verse in print."""
        pw = self.print_at[b] - self.print_at[a]
        dw = self.dict_at[b] - self.dict_at[a]
        return {"print_words": pw, "print_pages_1830": round(pw / self.total * PAGES_1830),
                "dictation_words": dw, "dictation_weeks": round(dw / self.total * WEEKS, 1),
                "dictated_in_print_order": dw >= 0}


def q24(verses: list[str], refs: list[str], kjv: list[str], pos: Positions) -> tuple[list, dict]:
    toks, vi = [], []
    for i, v in enumerate(verses):
        for w in words(v):
            toks.append(w)
            vi.append(i)
    kset = {tuple(kjv[j:j + N]) for j in range(len(kjv) - N + 1)}
    k5 = {tuple(kjv[j:j + 5]) for j in range(len(kjv) - 4)}
    grams = defaultdict(list)
    for j in range(len(toks) - N + 1):
        grams[tuple(toks[j:j + N])].append(j)
    diag = defaultdict(list)
    for ps in grams.values():
        for x in range(len(ps)):
            for y in range(x + 1, len(ps)):
                diag[ps[y] - ps[x]].append(ps[x])
    runs = []
    for off, starts in diag.items():
        starts = sorted(set(starts))
        s = prev = starts[0]
        for x in starts[1:] + [None]:
            if x is not None and x == prev + 1:
                prev = x
                continue
            runs.append((s, s + off, prev - s + N))
            if x is not None:
                s = prev = x
    texts = defaultdict(set)
    for a, b, length in runs:
        if length < MIN_WORDS or vi[b] - vi[a] < MIN_VERSES_APART:
            continue
        pieces = [tuple(toks[a + k:a + k + N]) for k in range(length - N + 1)]
        if sum(p in kset for p in pieces) * 2 >= len(pieces):
            continue
        texts[" ".join(toks[a:a + length])].update((a, b))
    # Keep a text only if no longer reported text contains it at the same places.
    rows = []
    for text in sorted(texts, key=lambda t: (-len(t.split()), t)):
        places = sorted(texts[text])
        if any(text in r["text"] and set(vi[p] for p in places) <= set(r["_verses"])
               for r in rows):
            continue
        first = tuple(text.split()[:N])
        occurrences = len({vi[p] for p in grams[first]})
        if "reign of the judges" in text or "year of the" in text:
            kind = "dating formula"
        elif occurrences >= 3:
            kind = "formula (three or more places)"
        else:
            kind = "two places"
        tw = text.split()
        five = [tuple(tw[k:k + 5]) for k in range(len(tw) - 4)]
        row = {"text": text, "words": len(tw), "kind": kind,
               "connector": any(c in text for c in CONNECTORS),
               "kjv_5word_share": round(sum(f in k5 for f in five) / len(five), 2),
               "places": "; ".join(refs[vi[p]] for p in places), "occurrences": occurrences,
               "_verses": [vi[p] for p in places]}
        if kind == "two places" and len(places) == 2:
            a, b = sorted(vi[p] for p in places)
            row.update(pos.distances(a, b))
        rows.append(row)
    two = [r for r in rows if r["kind"] == "two places" and "dictation_words" in r]
    stats = {
        "rule": {"min_words": MIN_WORDS, "min_verses_apart": MIN_VERSES_APART, "piece": N},
        "distinct_texts": len(rows),
        "by_kind": dict(Counter(r["kind"] for r in rows)),
        "two_place_repeats": len(two),
        "two_place_out_of_print_order": sum(not r["dictated_in_print_order"] for r in two),
        "two_place_within_2_weeks_of_dictation": sum(abs(r["dictation_weeks"]) <= 2 for r in two),
        "longest": [[r["words"], r["places"], r["kind"]] for r in rows[:5]],
        "two_place_over_2_weeks": [
            [r["places"], r["words"], r["dictation_weeks"], r["connector"], r["kjv_5word_share"]]
            for r in two if abs(r["dictation_weeks"]) > 2],
        "two_place_over_2_weeks_with_connector_or_half_kjv": sum(
            abs(r["dictation_weeks"]) > 2 and (r["connector"] or r["kjv_5word_share"] >= 0.5)
            for r in two),
    }
    return rows, stats


def q25(verses: list[str], refs: list[str], pos: Positions) -> tuple[list, list, dict]:
    rows = []
    for start, end, narrator, kind, phrase, outcome, note in FORWARD:
        a, b = pos.index[start], pos.index[end]
        assert phrase.split()[0].lower() in verses[a if kind == "promise" else b].lower(), start
        d = pos.distances(a, b)
        rows.append({"reference": start, "fulfilled_at": end, "narrator": narrator, "kind": kind,
                     "phrase": phrase, "outcome": outcome, **d, "note": note})
    catalogued = ({r["reference"] for r in rows if r["kind"] == "promise"}
                  | {r["fulfilled_at"] for r in rows if r["kind"] == "return"})
    cands = []
    for i, v in enumerate(verses):
        m = CANDIDATE.search(v)
        if not m:
            continue
        ref = refs[i]
        reason = "" if ref in catalogued else NOT_CATALOGUED[CANDIDATE_REASONS[ref]]
        cands.append({"reference": ref, "matched": m.group(0), "catalogued": ref in catalogued,
                      "reason": reason})
    promises = [r for r in rows if r["kind"] == "promise"]
    deferred = [r for r in promises if r["outcome"] != "fulfilled at once"]
    stats = {
        "candidates": len(cands), "promises": len(promises), "returns": len(rows) - len(promises),
        "outcomes": dict(Counter(r["outcome"] for r in promises)),
        "deferred_promises": len(deferred),
        "deferred_dictation_weeks": sorted(r["dictation_weeks"] for r in deferred),
        "deferred_within_1_week": sum(r["dictation_weeks"] <= 1 for r in deferred),
        "unfulfilled": sum(r["outcome"] == "unfulfilled" for r in promises),
    }
    return rows, cands, stats


def write_csv(name: str, rows: list[dict]) -> None:
    keys = [k for k in rows[0] if not k.startswith("_")]
    for r in rows:
        keys += [k for k in r if k not in keys and not k.startswith("_")]
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, keys, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    verses, refs, kjv = load()
    pos = Positions(verses, refs)
    reps, s24 = q24(verses, refs, kjv, pos)
    fwd, cands, s25 = q25(verses, refs, pos)
    write_csv("q24_repeats.csv", reps)
    write_csv("q25_forward_references.csv", fwd)
    write_csv("q25_candidates.csv", cands)
    stats = {"verses": len(verses), "words": pos.total, "q24": s24, "q25": s25}
    (OUT / "stats.json").write_text(json.dumps(stats, indent=1) + "\n")
    lines = [f"{hashlib.sha256(fetch.cached(n)).hexdigest()}  source:{n}"
             for n in ("bom.txt", "kjv.txt")]
    lines += [f"{hashlib.sha256((OUT / n).read_bytes()).hexdigest()}  {n}"
              for n in ("q24_repeats.csv", "q25_forward_references.csv", "q25_candidates.csv",
                        "stats.json")]
    (OUT / "outputs.sha256").write_text("\n".join(lines) + "\n")
    print(json.dumps(stats, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
