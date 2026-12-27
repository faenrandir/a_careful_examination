"""Measure the narrative threads of the Book of Mormon against a shuffled baseline and against
Genesis to 2 Kings (§T.29).

    bash analysis/narrative_modularity/all.sh      # this script, then figures.py

Reads the Book of Mormon and the King James Bible (Project Gutenberg #17 and #10) from the cache
that analysis/coincidence_base_rates/fetch.py fills, using that script's verse parser for the Book
of Mormon and the dictation order of analysis/challenge_measurements/measure.py, and reads the
hand-made list of themes in static/documents/narrative_modularity/themes.toml. Writes, to the same
folder:

elements.csv          every proper name with at least MIN_MENTIONS mentions, in each text, with
                      its mentions, span, longest gap, first verse, and whether the first verse
                      says what it is, in print order and (for the Book of Mormon) in dictation.
mentions.json         the word position of every mention, for figures.py.
themes.csv            the same measures for each hand-listed theme of the Book of Mormon.
stats.json            the counts and parameters the page quotes.
tables/*.md           the page's tables: the measures of the three readings, and the themes.
outputs.sha256        the SHA-256 of the source texts, of themes.toml, and of every output.

Elements. A proper name is a word that is capitalized wherever it occurs in that text and never
occurs in lower case (hyphenated names are one word). The same rule is applied to both texts.
Distinct people who share a name (the several Nephis, Almas, and Moronis) are one element, since
the rule sees words, not persons.

Measures, for each element with at least MIN_MENTIONS verses that name it:
- span: the words from its first mention to its last, as a share of the text;
- longest gap: the most words between two consecutive mentions;
- typed at first mention: whether the first verse that names it also says what it is: a word of
  kinship, office, people, or place, or a naming formula, in the same sentence within TYPED_CHARS
  characters of the name (TYPE_WORDS);
- runs: the text is cut into blocks of BLOCK words at verse boundaries, and the runs of an element
  are the maximal sequences of consecutive blocks that mention it. Shuffling the order of the
  blocks PERMUTATIONS times gives the runs and spans expected if the blocks were in no order; an
  element that returns in many separate episodes has many runs, and a text built of
  self-contained episodes has fewer runs than its shuffles.
Standard library only.
"""

from __future__ import annotations

import csv
import hashlib
import json
import random
import re
import statistics
import sys
import tomllib
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "analysis" / "coincidence_base_rates"))
sys.path.insert(0, str(ROOT / "analysis" / "challenge_measurements"))
import fetch  # noqa: E402
from measure import DICTATION_ORDER, WEEKS  # noqa: E402

OUT = ROOT / "static" / "documents" / "narrative_modularity"
MIN_MENTIONS = 3       # verses naming an element before it is measured
BLOCK = 2000           # words per block for the shuffled baseline
PERMUTATIONS = 1000
SEED = 20261227
LONG_SHARE = 0.25      # a span or gap longer than this share of the text is long-range
LOCAL_WORDS = BLOCK    # an element whose span is shorter than this is local
INTERVAL = 95          # percent interval of the shuffles reported
BIBLE_BOOKS = ["Genesis", "Exodus", "Leviticus", "Numbers", "Deuteronomy", "Joshua", "Judges",
               "Ruth", "1 Samuel", "2 Samuel", "1 Kings", "2 Kings"]
BIBLE_TITLES = ["The First Book of Moses: Called Genesis", "The Second Book of Moses: Called Exodus",
                "The Third Book of Moses: Called Leviticus", "The Fourth Book of Moses: Called Numbers",
                "The Fifth Book of Moses: Called Deuteronomy", "The Book of Joshua", "The Book of Judges",
                "The Book of Ruth", "The First Book of Samuel", "The Second Book of Samuel",
                "The First Book of the Kings", "The Second Book of the Kings"]
HEADER_LINES = {"Otherwise Called:", "Commonly Called:", "The First Book of the Kings",
                "The Second Book of the Kings", "The Third Book of the Kings", "The Fourth Book of the Kings"}
BIBLE_VERSES = 10253   # Genesis to 2 Kings in the King James Version
BOM_VERSES = 6604
SMALL_PLATES = {"1 Nephi", "2 Nephi", "Jacob", "Enos", "Jarom", "Omni", "Words of Mormon"}
WAR_CHAPTERS = ("Alma", 43, 62)

NAME = re.compile(r"[A-Za-z]+(?:-[A-Za-z]+)*")
# Capitalized words the rule lets through that are not names (English words found only at the
# start of a sentence or in a title, and the pronoun-like "Thou" forms).
NOT_NAMES = {"Amen", "Deniest", "Imagining", "Savior", "Saviour", "Selah", "Hosanna", "Thummim",
             "Oh", "Alas", "Woe", "Hereby"}
# Names and titles of the deity. Genesis to 2 Kings names God by words the rule cannot see (LORD,
# God, lord), so the deity is left out of both texts to keep them comparable.
DEITY = {"Lord", "Christ", "Jesus", "Redeemer", "Creator", "Messiah", "Omnipotent", "Almighty"}
# Names that are also English words, which the rule therefore misses, added by hand: the land of
# Desolation (the word "desolation" also occurs in lower case).
EXTRA_NAMES = {"bom": ["Desolation"], "bible": []}
# A first mention "says what it is" when the same sentence (no full stop between) names a kinship, an
# office, a people, or a kind of place within TYPED_CHARS characters of the name, or uses a naming
# formula. The patterns are applied identically to both texts.
TYPE_WORDS = (r"sons?|daughters?|brothers?|brethren|children|wife|wives|husband|father|fathers|mother"
              r"|descendants?|seed|family|families|house|tribe|begat|bare|kings?|queen|prophets?|priests?"
              r"|captains?|judges?|chief|chiefs|dukes|servants?|leaders?|commanders?|man|men|woman|people"
              r"|record|seer|lands?|city|cities|river|hill|valley|wilderness|waters|sea|mount|mountain"
              r"|plains?|borders|coast|country|place|inhabitants|parents|sisters?|nurse|governor"
              r"|named?|names|called|name")
TYPED_CHARS = 60
TYPED_BEFORE = re.compile(rf"\b(?:{TYPE_WORDS})\b[^.]{{0,{TYPED_CHARS}}}$", re.I)
TYPED_AFTER = re.compile(rf"^[^.]{{0,{TYPED_CHARS}}}\b(?:{TYPE_WORDS})\b", re.I)
PLACE_BEFORE = re.compile(
    r"\b(?:lands?|city|cities|valley|wilderness|waters|plains?|borders|hill|river|mount|sea)(?:\s+of)?\W+$", re.I)


# ---------------------------------------------------------------- texts

def bible_verses() -> tuple[list[str], list[str]]:
    """Genesis to 2 Kings in the King James Version, verse by verse, with references."""
    body = fetch.gutenberg_body(fetch.cached("kjv.txt").decode("utf-8")).splitlines()
    starts = []
    for title in BIBLE_TITLES + ["The First Book of the Chronicles"]:
        hits = [i for i, line in enumerate(body) if line.strip() == title]
        starts.append(hits[-1])
    verses, refs = [], []
    for b, book in enumerate(BIBLE_BOOKS):
        text = " ".join(line.strip() for line in body[starts[b] + 1:starts[b + 1]]
                        if line.strip() and line.strip() not in HEADER_LINES)
        parts = re.split(r"(?:(?<=\s)|^)(\d+:\d+)\s", text)
        for k in range(1, len(parts), 2):
            refs.append(f"{book} {parts[k]}")
            verses.append(parts[k + 1].strip())
    assert len(verses) == BIBLE_VERSES, len(verses)
    return verses, refs


def bom() -> tuple[list[str], list[str]]:
    text = fetch.cached("bom.txt").decode("utf-8")
    verses, refs = fetch.bom_verses(text), fetch.bom_refs(text)
    assert len(verses) == len(refs) == BOM_VERSES, len(verses)
    return verses, refs


def book_of(ref: str) -> str:
    return ref.rsplit(" ", 1)[0]


class Reading:
    """One text read in one order: the word position of each verse and the blocks."""

    def __init__(self, label: str, verses: list[str], refs: list[str], order: list[int]):
        self.label, self.verses, self.refs, self.order = label, verses, refs, order
        lengths = [len(NAME.findall(v)) for v in verses]
        self.total = sum(lengths)
        self.at = [0] * len(verses)
        self.block = [0] * len(verses)
        at, start, b = 0, 0, 0
        for i in order:
            if at - start >= BLOCK:
                b, start = b + 1, at
            self.at[i], self.block[i] = at, b
            at += lengths[i]
        self.blocks = b + 1


# ---------------------------------------------------------------- elements

def proper_names(verses: list[str], extra: list[str]) -> dict[str, list[int]]:
    """Each proper name and the verses that name it (see the module docstring)."""
    lower, caps = set(), defaultdict(set)
    for i, v in enumerate(verses):
        for w in NAME.findall(v):
            if w.islower():
                lower.add(w)
            elif w[0].isupper() and len(w) > 1 and not w.isupper():
                caps[w].add(i)
    return {w: sorted(vs) for w, vs in caps.items()
            if (w.lower() not in lower or w in extra) and w not in NOT_NAMES and w not in DEITY
            and all(p[:1].isupper() for p in w.split("-")) and len(vs) >= MIN_MENTIONS}


def theme_verses(verses: list[str], themes: list[dict]) -> dict[str, list[int]]:
    out = {}
    for t in themes:
        rx = re.compile(t["pattern"], re.I)
        out[t["id"]] = [i for i, v in enumerate(verses) if rx.search(v)]
    return out


def typed(verse: str, name: str) -> bool:
    for m in re.finditer(rf"\b{re.escape(name)}\b", verse):
        if TYPED_BEFORE.search(verse[:m.start()]) or TYPED_AFTER.search(verse[m.end():]):
            return True
    return False


def is_place(verses: list[str], name: str, where: list[int]) -> bool:
    hits = sum(any(PLACE_BEFORE.search(verses[i][:m.start()])
                   for m in re.finditer(rf"\b{re.escape(name)}\b", verses[i])) for i in where)
    return hits >= 0.3 * len(where)


def measure(r: Reading, where: list[int]) -> dict:
    pos = sorted(r.at[i] for i in where)
    first = min(where, key=lambda i: r.at[i])
    gaps = [b - a for a, b in zip(pos, pos[1:])]
    occ = {r.block[i] for i in where}
    return {"mentions": len(where), "span": pos[-1] - pos[0], "longest_gap": max(gaps),
            "first": first, "runs": sum(1 for b in occ if b - 1 not in occ), "blocks": len(occ)}


def shuffled(r: Reading, elements: dict[str, list[int]]) -> dict:
    """Runs and median span share when the blocks are put in random order."""
    rng = random.Random(SEED)
    occ = {e: sorted({r.block[i] for i in where}) for e, where in elements.items()}
    # Within-block offsets keep a mention's place inside its block when the blocks move.
    block_start = {}
    for i in r.order:
        block_start.setdefault(r.block[i], r.at[i])
    sizes = [0] * r.blocks
    for i in r.order:
        sizes[r.block[i]] = max(sizes[r.block[i]], r.at[i] - block_start[r.block[i]])
    runs, spans = [], []
    for _ in range(PERMUTATIONS):
        perm = list(range(r.blocks))
        rng.shuffle(perm)
        total_runs = 0
        for blocks in occ.values():
            new = {perm[b] for b in blocks}
            total_runs += sum(1 for b in new if b - 1 not in new)
        runs.append(total_runs)
        # span in blocks, as a share of the blocks
        spans.append(statistics.median(
            (max(perm[b] for b in blocks) - min(perm[b] for b in blocks)) / max(1, r.blocks - 1)
            for blocks in occ.values()))
    runs.sort()
    spans.sort()
    lo = int(PERMUTATIONS * (100 - INTERVAL) / 200)
    return {"runs_mean": round(statistics.mean(runs), 1), "runs_interval": [runs[lo], runs[-lo - 1]],
            "median_span_share_mean": round(statistics.mean(spans), 3),
            "median_span_share_interval": [round(spans[lo], 3), round(spans[-lo - 1], 3)]}


def reading_stats(r: Reading, elements: dict[str, list[int]], verses: list[str]) -> tuple[dict, dict]:
    per = {e: measure(r, where) for e, where in elements.items()}
    for e, m in per.items():
        m["typed_first"] = typed(verses[m["first"]], e)
    n = len(per)
    spans = [m["span"] / r.total for m in per.values()]
    observed_runs = sum(m["runs"] for m in per.values())
    base = shuffled(r, elements)
    block_spans = statistics.median(
        (max(r.block[i] for i in w) - min(r.block[i] for i in w)) / max(1, r.blocks - 1)
        for w in elements.values())
    st = {
        "words": r.total, "blocks": r.blocks, "elements": n,
        "mentions": sum(m["mentions"] for m in per.values()),
        "local": sum(m["span"] < LOCAL_WORDS for m in per.values()),
        "local_percent": round(100 * sum(m["span"] < LOCAL_WORDS for m in per.values()) / n, 1),
        "long_range": sum(s > LONG_SHARE for s in spans),
        "long_range_percent": round(100 * sum(s > LONG_SHARE for s in spans) / n, 1),
        "median_span_share": round(statistics.median(spans), 3),
        "long_gap": sum(m["longest_gap"] > LONG_SHARE * r.total for m in per.values()),
        "long_gap_percent": round(100 * sum(m["longest_gap"] > LONG_SHARE * r.total for m in per.values()) / n, 1),
        "typed_first": sum(m["typed_first"] for m in per.values()),
        "typed_first_percent": round(100 * sum(m["typed_first"] for m in per.values()) / n, 1),
        "runs": observed_runs,
        "runs_per_element": round(observed_runs / n, 2),
        "median_block_span_share": round(block_spans, 3),
        "shuffled": base,
        "runs_to_shuffled": round(observed_runs / base["runs_mean"], 3),
        "runs_below_every_shuffle": observed_runs < base["runs_interval"][0],
    }
    return st, per


BOOTSTRAP = 2000


def compare(a: dict, b: dict, total_a: int, total_b: int) -> dict:
    """Differences a - b in the shares and the median span, with bootstrap intervals over names."""
    def summary(per, total):
        ms = list(per.values())
        n = len(ms)
        return {"local_percent": 100 * sum(m["span"] < LOCAL_WORDS for m in ms) / n,
                "long_range_percent": 100 * sum(m["span"] > LONG_SHARE * total for m in ms) / n,
                "long_gap_percent": 100 * sum(m["longest_gap"] > LONG_SHARE * total for m in ms) / n,
                "typed_first_percent": 100 * sum(m["typed_first"] for m in ms) / n,
                "median_span_share": statistics.median(m["span"] / total for m in ms)}
    rng = random.Random(SEED + 1)
    obs = {k: summary(a, total_a)[k] - summary(b, total_b)[k] for k in summary(a, total_a)}
    la, lb = list(a.values()), list(b.values())
    draws = defaultdict(list)
    for _ in range(BOOTSTRAP):
        sa = {i: m for i, m in enumerate(rng.choices(la, k=len(la)))}
        sb = {i: m for i, m in enumerate(rng.choices(lb, k=len(lb)))}
        x, y = summary(sa, total_a), summary(sb, total_b)
        for k in obs:
            draws[k].append(x[k] - y[k])
    lo = int(BOOTSTRAP * (100 - INTERVAL) / 200)
    out = {}
    for k, v in obs.items():
        d = sorted(draws[k])
        nd = 3 if k == "median_span_share" else 1
        out[k] = {"difference": round(v, nd), "interval": [round(d[lo], nd), round(d[-lo - 1], nd)],
                  "interval_excludes_zero": d[lo] > 0 or d[-lo - 1] < 0}
    return out


# ---------------------------------------------------------------- the Book of Mormon's geography

def chapter_in(ref: str, book: str, lo: int, hi: int) -> bool:
    b, cv = ref.rsplit(" ", 1)
    return b == book and lo <= int(cv.split(":")[0]) <= hi


def geography(verses, refs, elements, dictation: Reading) -> dict:
    places = sorted(e for e, w in elements.items() if is_place(verses, e, w))
    pairs = defaultdict(list)
    co_verses = set()
    for i, v in enumerate(verses):
        here = sorted(p for p in places if i in set(elements[p]))
        for a in range(len(here)):
            for b in range(a + 1, len(here)):
                pairs[(here[a], here[b])].append(i)
                co_verses.add(i)
    week = dictation.total / WEEKS
    within = [p for p, vs in pairs.items()
              if max(dictation.at[i] for i in vs) - min(dictation.at[i] for i in vs) <= 2 * week]
    war = [i for i in co_verses if chapter_in(refs[i], *WAR_CHAPTERS)]
    repeated = {p: vs for p, vs in pairs.items() if len(vs) >= 2}
    repeated_within = [p for p, vs in repeated.items()
                       if max(dictation.at[i] for i in vs) - min(dictation.at[i] for i in vs) <= 2 * week]
    war_words = sum(len(NAME.findall(verses[i])) for i in range(len(verses)) if chapter_in(refs[i], *WAR_CHAPTERS))
    return {"places": len(places), "place_pairs": len(pairs), "co_mention_verses": len(co_verses),
            "pairs_within_two_weeks": len(within),
            "pairs_within_two_weeks_percent": round(100 * len(within) / len(pairs), 1),
            "co_mention_verses_in_war_chapters": len(war),
            "co_mention_verses_in_war_chapters_percent": round(100 * len(war) / len(co_verses), 1),
            "pairs_named_together_twice_or_more": len(repeated),
            "of_those_within_two_weeks": len(repeated_within),
            "of_those_within_two_weeks_percent": round(100 * len(repeated_within) / len(repeated), 1),
            "war_chapters_share_of_words_percent": round(100 * war_words / dictation.total, 1),
            "war_chapters": f"{WAR_CHAPTERS[0]} {WAR_CHAPTERS[1]}-{WAR_CHAPTERS[2]}"}, places


# ---------------------------------------------------------------- outputs

def week_label(words: int, total: int) -> str:
    w = words / (total / WEEKS)
    if w < 1 / 7:
        return "under a day"
    if w < 1:
        d = round(w * 7)
        return "1 day" if d == 1 else f"{d} days"
    return f"{w:.1f} weeks"


def table_summary(st: dict) -> str:
    cols = [("bom_print", "Book of Mormon, print order"), ("bom_dictation", "Book of Mormon, dictation order"),
            ("bible", "Genesis to 2 Kings")]
    rows = [("Words", lambda s: f"{s['words']:,}"),
            (f"Names mentioned in {MIN_MENTIONS} or more verses", lambda s: str(s["elements"])),
            ("Local (all mentions within one block)", lambda s: f"{s['local']} ({s['local_percent']}%)"),
            ("Long-range (span over a quarter of the text)", lambda s: f"{s['long_range']} ({s['long_range_percent']}%)"),
            ("Median span, share of the text", lambda s: f"{s['median_span_share']:.3f}"),
            ("Median span if the blocks were shuffled",
             lambda s: f"{s['shuffled']['median_span_share_mean']:.3f} ({s['shuffled']['median_span_share_interval'][0]:.3f}–{s['shuffled']['median_span_share_interval'][1]:.3f})"),
            ("Silent for over a quarter of the text, then mentioned again", lambda s: f"{s['long_gap']} ({s['long_gap_percent']}%)"),
            ("Runs of blocks (episodes), all names", lambda s: f"{s['runs']:,}"),
            ("Runs if the blocks were shuffled",
             lambda s: f"{s['shuffled']['runs_mean']:,.0f} ({s['shuffled']['runs_interval'][0]:,}–{s['shuffled']['runs_interval'][1]:,})"),
            ("Runs as a share of the shuffled runs", lambda s: f"{s['runs_to_shuffled']:.2f}"),
            ("Said what it is at its first mention", lambda s: f"{s['typed_first']} ({s['typed_first_percent']}%)")]
    lines = ["| Measure | " + " | ".join(c for _, c in cols) + " |", "|---|" + "---|" * len(cols)]
    for label, f in rows:
        lines.append(f"| {label} | " + " | ".join(f(st[k]) for k, _ in cols) + " |")
    return "\n".join(lines)


def table_themes(rows: list[dict]) -> str:
    lines = ["| Theme | Verses | First in print | First in dictation | Books | Longest silence (dictation) |",
             "|---|---|---|---|---|---|"]
    for t in rows:
        lines.append(f"| {t['label']} | {t['mentions']} | {t['first_print']} | {t['first_dictation']} | "
                     f"{t['books']} | {t['longest_gap_dictation_label']} |")
    return "\n".join(lines)


def main() -> int:
    themes = tomllib.loads((OUT / "themes.toml").read_text(encoding="utf-8"))["theme"]
    bv, br = bom()
    kv, kr = bible_verses()
    books = [book_of(r) for r in br]
    dict_order = sorted(range(len(br)), key=lambda i: (DICTATION_ORDER.index(books[i]), i))
    readings = {"bom_print": Reading("Book of Mormon, print", bv, br, list(range(len(bv)))),
                "bom_dictation": Reading("Book of Mormon, dictation", bv, br, dict_order),
                "bible": Reading("Genesis to 2 Kings", kv, kr, list(range(len(kv))))}
    names = {"bom": proper_names(bv, EXTRA_NAMES["bom"]), "bible": proper_names(kv, EXTRA_NAMES["bible"])}
    st, per = {}, {}
    for key, r in readings.items():
        text = "bible" if key == "bible" else "bom"
        st[key], per[key] = reading_stats(r, names[text], r.verses)

    # Names the dictation meets without saying what they are, which the small plates, printed
    # first but dictated last, introduce properly.
    prepared = []
    for e, m in per["bom_dictation"].items():
        p = per["bom_print"][e]
        if (not m["typed_first"] and p["typed_first"] and books[p["first"]] in SMALL_PLATES
                and books[m["first"]] not in SMALL_PLATES):
            prepared.append({"name": e, "mentions": m["mentions"], "first_dictation": br[m["first"]],
                             "first_print": br[p["first"]]})
    prepared.sort(key=lambda x: -x["mentions"])
    # The opposite: names the small plates meet first without saying what they are, which the
    # earlier-dictated books had introduced.
    reverse = sorted((e for e, m in per["bom_dictation"].items()
                      if m["typed_first"] and not per["bom_print"][e]["typed_first"]
                      and books[per["bom_print"][e]["first"]] in SMALL_PLATES
                      and books[m["first"]] not in SMALL_PLATES), key=lambda e: -per["bom_print"][e]["mentions"])

    geo, places = geography(bv, br, names["bom"], readings["bom_dictation"])
    comparison = compare(per["bom_print"], per["bible"], readings["bom_print"].total, readings["bible"].total)

    tv = theme_verses(bv, themes)
    theme_rows = []
    for t in themes:
        where = tv[t["id"]]
        mp = measure(readings["bom_print"], where) if len(where) >= 2 else None
        md = measure(readings["bom_dictation"], where) if len(where) >= 2 else None
        first_p = min(where, key=lambda i: readings["bom_print"].at[i])
        first_d = min(where, key=lambda i: readings["bom_dictation"].at[i])
        gap = md["longest_gap"] if md else 0
        theme_rows.append({"id": t["id"], "label": t["label"], "kind": t["kind"], "mentions": len(where),
                           "first_print": br[first_p], "first_dictation": br[first_d],
                           "books": len({books[i] for i in where}),
                           "span_print_share": round(mp["span"] / readings["bom_print"].total, 3) if mp else 0,
                           "longest_gap_dictation": gap,
                           "longest_gap_dictation_label": week_label(gap, readings["bom_dictation"].total),
                           "verses": " ".join(br[i] for i in where) if len(where) <= 12 else ""})

    # outputs
    with open(OUT / "elements.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["text", "name", "place", "mentions", "span_share_print", "longest_gap_print",
                    "first_print", "typed_first_print", "span_share_dictation", "longest_gap_dictation",
                    "first_dictation", "typed_first_dictation"])
        for e in sorted(names["bom"]):
            p, d = per["bom_print"][e], per["bom_dictation"][e]
            w.writerow(["bom", e, e in places, p["mentions"], round(p["span"] / readings["bom_print"].total, 4),
                        p["longest_gap"], br[p["first"]], p["typed_first"],
                        round(d["span"] / readings["bom_dictation"].total, 4), d["longest_gap"],
                        br[d["first"]], d["typed_first"]])
        for e in sorted(names["bible"]):
            p = per["bible"][e]
            w.writerow(["bible", e, "", p["mentions"], round(p["span"] / readings["bible"].total, 4),
                        p["longest_gap"], kr[p["first"]], p["typed_first"], "", "", "", ""])
    with open(OUT / "themes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(theme_rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(theme_rows)
    mentions = {key: {"total": r.total, "elements": {e: sorted(r.at[i] for i in names["bible" if key == "bible" else "bom"][e])
                                                     for e in names["bible" if key == "bible" else "bom"]}}
                for key, r in readings.items()}
    mentions["book_starts"] = {key: sorted({(r.at[i], book_of(r.refs[i])) for i in r.order
                                            if r.refs[i].endswith(" 1:1")}) for key, r in readings.items()}
    (OUT / "mentions.json").write_text(json.dumps(mentions, separators=(",", ":")) + "\n", encoding="utf-8")

    by = {t["id"]: t for t in theme_rows}
    stats = {
        "params": {"min_mentions": MIN_MENTIONS, "block_words": BLOCK, "permutations": PERMUTATIONS,
                   "seed": SEED, "long_share_percent": round(100 * LONG_SHARE), "interval_percent": INTERVAL,
                   "weeks": WEEKS, "bible_books": len(BIBLE_BOOKS), "bible_verses": BIBLE_VERSES,
                   "bom_verses": BOM_VERSES, "themes": len(themes)},
        **st,
        "prepared_by_small_plates": len(prepared),
        "prepared_by_small_plates_names": [r["name"] for r in prepared],
        "introduced_in_dictation_presupposed_in_small_plates": len(reverse),
        "introduced_in_dictation_presupposed_in_small_plates_names": reverse,
        "figure_names": 30,
        "figure_bins": 400,
        "figure_bin_words": round(readings["bom_print"].total / 400, -1),
        "typed_chars": TYPED_CHARS,
        "geography": geo,
        "bom_print_minus_bible": comparison,
        "bootstrap": BOOTSTRAP,
        "themes": {t["id"]: {k: t[k] for k in ("mentions", "first_print", "first_dictation", "books",
                                                "longest_gap_dictation", "span_print_share")}
                   for t in theme_rows},
        "infant_baptism_verses": by["infant_baptism"]["verses"],
        "twelve_first_print_book": book_of(by["the_twelve"]["first_print"]),
    }
    (OUT / "stats.json").write_text(json.dumps(stats, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / "tables").mkdir(exist_ok=True)
    (OUT / "tables" / "summary.md").write_text(table_summary(stats) + "\n", encoding="utf-8")
    (OUT / "tables" / "themes.md").write_text(table_themes(theme_rows) + "\n", encoding="utf-8")
    outs = ["elements.csv", "themes.csv", "mentions.json", "stats.json", "tables/summary.md",
            "tables/themes.md"]
    lines = [f"{hashlib.sha256(fetch.cached(n)).hexdigest()}  ../../../analysis/coincidence_base_rates/cache/{n}"
             for n in ("bom.txt", "kjv.txt")]
    lines.append(f"{hashlib.sha256((OUT / 'themes.toml').read_bytes()).hexdigest()}  themes.toml")
    lines += [f"{hashlib.sha256((OUT / o).read_bytes()).hexdigest()}  {o}" for o in outs]
    (OUT / "outputs.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({k: stats[k] for k in ("bom_print", "bom_dictation", "bible")}, indent=1))
    print("prepared:", [(r["name"], r["mentions"]) for r in prepared][:30])
    print("geography:", geo)
    print("places:", places)
    print("comparison:", comparison)
    return 0


if __name__ == "__main__":
    sys.exit(main())
