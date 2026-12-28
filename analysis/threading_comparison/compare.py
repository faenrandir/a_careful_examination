"""Compare the narrative threading of the Book of Mormon with books of its era (§T.34).

    bash analysis/threading_comparison/all.sh      # fetch_texts.py, this script, then figures.py

Extends analysis/narrative_modularity (§T.29), which compared the Book of Mormon with Genesis to
2 Kings only, to fifteen texts in three groups: imitation scripture and pseudo-history of 1809 to
1822, novels of 1814 to 1837, and long chronicles and a dictated revelation. The measures are those
of §T.29 (span, longest silence, whether the first mention says what the name is, and runs of
blocks against shuffled blocks), imported from analysis/narrative_modularity/modularity.py.

Texts. Project Gutenberg plain texts, or the Internet Archive's OCR of an early edition, cleaned
by one procedure (clean()): the main text is cut out between hand-set start and end lines
(TEXTS), notes and footnotes are removed, running heads, page numbers and headings are dropped,
and words hyphenated across OCR line ends are rejoined. The OCR error rate of each text is
measured as the share of its lower-case words that occur in none of the clean texts
(ocr_rate()).

Units. The Book of Mormon and the Bible are read by verse, as in §T.29, and also, like every other
text, in sentence groups: consecutive sentences joined until a group has at least UNIT_WORDS
words. Every comparison in the tables uses sentence groups, so all texts are cut alike.

Names. The §T.29 rule (a word capitalized wherever it occurs and never in lower case), applied to
every text, with three additions that the novels need: titles and the names of days and months
are left out (NOT_NAMES), words for the deity are left out of every text (DEITY), and a word must
occur at least once not at the start of a sentence.

Windows. Each text is measured on windows of WINDOW words of consecutive units (as many
non-overlapping windows as fit, spread evenly over the text), so that measures that depend on
length are compared at one length; a text's value is the mean over its windows. A second set uses
LONG_WINDOW-word windows for the texts long enough to have one.

Writes, to static/documents/threading_comparison/: texts.csv (each text and its cleaning and OCR
rate), windows.csv (every window's measures), stats.json, tables/*.md, mentions.json (for the
figure) and outputs.sha256. Standard library only.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "analysis" / "narrative_modularity"))
sys.path.insert(0, str(HERE))
import modularity as m  # noqa: E402  (also puts coincidence_base_rates and challenge_measurements on the path)
import fetch_texts  # noqa: E402

fetch = m.fetch
OUT = ROOT / "static" / "documents" / "threading_comparison"
UNIT_WORDS = 40
WINDOW = 35_000
LONG_WINDOW = 100_000
MIN_MENTIONS = m.MIN_MENTIONS
NOT_NAMES = m.NOT_NAMES | {
    "Mr", "Mrs", "Messrs", "Miss", "Sir", "Dr", "Esq", "Madam", "Madame", "St", "Mons", "Monsieur",
    "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday", "January",
    "February", "March", "April", "June", "July", "August", "September", "October", "November",
    "December", "Chap", "Vol", "Ibid"}
DEITY = m.DEITY | {"God", "Heaven", "Providence", "Deity", "Jehovah", "Holy", "Spirit", "Ghost",
                   "Divinity", "Supreme"}

# key: (label, group, first published, source, cache file, start line regex, which match, end regex)
# group: "scripture" (imitation scripture and pseudo-history), "novel", "chronicle" (long chronicles
# and a dictated revelation). The start and end regexes cut the main text from front matter, tables
# of contents and back matter; the match index skips a table of contents that repeats the heading.
TEXTS = {
    "late_war": ("The Late War (Hunt)", "scripture", 1816, "Internet Archive OCR, 1816 edition",
                 "late_war.txt", r"^CHAP\.\s+I\.\s*$", 0, r"^ERATA"),
    "napoleon": ("The First Book of Napoleon", "scripture", 1809, "Internet Archive OCR, 1809 edition",
                 "napoleon.txt", r"^CHAP\. I\.\s*$", 1, None),
    "eri": ("Chronicles of Eri (O'Connor)", "scripture", 1822, "Internet Archive OCR, 1822 edition",
            "eri1.txt+eri2.txt", r"^PART THE FIRST\.", 0, r"^THE\s+END\."),
    "knickerbocker": ("Knickerbocker's History of New York (Irving)", "scripture", 1809,
                      "Project Gutenberg #13042", "knickerbocker.txt", r"^CHAPTER I\.\s*$", 0, None),
    "spalding": ("Manuscript Story (Spalding)", "scripture", 1812, "Internet Archive OCR, 1885 edition",
                 "spalding.txt", r"^INTRODUCTION\.\s*$", 0, r"^NOTE\.\W+This\s+was\s+found"),
    "waverley": ("Waverley (Scott)", "novel", 1814, "Project Gutenberg #2034", "waverley.txt",
                 r"^CHAPTER I\s*$", 0, r"^NOTES\s*$"),
    "emma": ("Emma (Austen)", "novel", 1815, "Project Gutenberg #158", "emma.txt",
             r"^\s*CHAPTER I\.?\s*$", 3, None),
    "ivanhoe": ("Ivanhoe (Scott)", "novel", 1819, "Project Gutenberg #82", "ivanhoe.txt",
                r"^\s*CHAPTER I\.?\s*$", 1, r"^NOTE TO CHAPTER I\."),
    "midlothian": ("The Heart of Mid-Lothian (Scott)", "novel", 1818, "Project Gutenberg #6944",
                   "midlothian.txt", r"^\s*CHAPTER FIRST\.", 0, r"^\s*NOTES TO THE HEART"),
    "pioneers": ("The Pioneers (Cooper)", "novel", 1823, "Project Gutenberg #2275", "pioneers.txt",
                 r"^\s*CHAPTER I\.", 0, None),
    "mohicans": ("The Last of the Mohicans (Cooper)", "novel", 1826, "Project Gutenberg #940",
                 "mohicans.txt", r"^\s*CHAPTER I\.?\s*$", 1, None),
    "pickwick": ("The Pickwick Papers (Dickens)", "novel", 1837, "Project Gutenberg #580",
                 "pickwick.txt", r"^\s*CHAPTER I\.", 1, None),
    "josephus": ("The Wars of the Jews (Josephus, tr. Whiston)", "chronicle", 1737,
                 "Project Gutenberg #2850", "josephus_wars.txt", r"^\s*PREFACE", 1, None),
    "chronicles": ("1 Chronicles to Esther (KJV)", "chronicle", 1611, "Project Gutenberg #10", None,
                   None, 0, None),
    "davis": ("The Principles of Nature (A. J. Davis, dictated)", "chronicle", 1847,
              "Internet Archive OCR, 1847 edition", "davis.txt", r"^PART\s+I\s*$", 0, r"^THE\s+END\."),
}
# Sections of notes inside the main text: from a line matching the first regex to the next line
# matching the second.
NOTE_BLOCKS = {
    "eri": (r"^NOTES?\s+TO\s+CHAPTER", r"^CHAP(?:TER)?[.,]?\s"),
    "knickerbocker": (r"^FOOTNOTES:", r"^(CHAPTER|BOOK)\s"),
    "waverley": (r"^FOOTNOTES?:?\s*$", r"^CHAPTER\s"),
}
OCR = {"late_war", "napoleon", "eri", "spalding", "davis"}
CHRONICLES_TITLES = ["The First Book of the Chronicles", "The Second Book of the Chronicles", "Ezra",
                     "The Book of Nehemiah", "The Book of Esther", "The Book of Job"]

HEADING = re.compile(r"^\s*(CHAP|CHAPT|CHAT|CHAPTER|BOOK|PART|VOLUME|SECTION)\b[\s.,]", re.I)
SENTENCE = re.compile(r"(?<=[.!?;:])[\"'’”)]*\s+(?=[\"'‘“(]*(?:\d+\s+)?[A-Z])")
WORD = m.NAME


# ---------------------------------------------------------------- texts

def raw_lines(key: str) -> list[str]:
    files = TEXTS[key][4].split("+")
    lines: list[str] = []
    for f in files:
        text = fetch_texts.cached(f).decode("utf-8", errors="replace").lstrip("\ufeff")
        if "*** START OF" in text:
            text = fetch.gutenberg_body(text)
        lines += text.splitlines()
    return lines


def clean(key: str) -> tuple[str, dict]:
    """The main text of a work as one string, and a record of what the cleaning removed."""
    label, group, year, source, _, start_rx, nth, end_rx = TEXTS[key]
    lines = raw_lines(key)
    starts = [i for i, l in enumerate(lines) if re.search(start_rx, l)]
    a = starts[nth]
    b = len(lines)
    if end_rx:
        ends = [i for i, l in enumerate(lines) if i > a and re.search(end_rx, l)]
        b = ends[-1] if key == "eri" else ends[0]
    lines = lines[a:b]
    rec = {"lines_kept": len(lines)}
    if key in NOTE_BLOCKS:
        open_rx, close_rx = NOTE_BLOCKS[key]
        out, skipping, dropped = [], False, 0
        for l in lines:
            if re.search(open_rx, l.strip()):
                skipping = True
            elif skipping and re.search(close_rx, l.strip()):
                skipping = False
            if skipping:
                dropped += 1
            else:
                out.append(l)
        lines, rec["note_lines_dropped"] = out, dropped
    # running heads: short lines that recur, compared without digits and punctuation
    norm = [re.sub(r"[^A-Za-z]+", " ", l).strip().upper() for l in lines]
    counts = Counter(n for n, l in zip(norm, lines) if n and len(l.split()) <= 8)
    heads = {n for n, c in counts.items() if c >= 8}
    out = []
    for l, n in zip(lines, norm):
        s = l.strip()
        if not s:
            out.append("")
            continue
        if (n in heads or HEADING.match(s) or not re.search(r"[a-z]", s)
                or re.fullmatch(r"[\W\d]*\w{0,3}[\W\d]*", s)):
            continue
        out.append(s)
    text = "\n".join(out)
    if key in OCR:
        text = re.sub(r"(\w)[-—¬]\s*\n\s*(\w)", r"\1\2", text)   # rejoin words hyphenated at line ends
    text = re.sub(r"\[(?:Footnote|Illustration)[^\]]*\]", " ", text, flags=re.S)
    text = re.sub(r"\[\d+\]|\{\d+\}", " ", text)
    text = re.sub(r"[_*]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    rec["words"] = len(WORD.findall(text))
    return text, rec


def kjv_books(titles: list[str], skip_header=m.HEADER_LINES) -> tuple[list[str], list[str]]:
    body = fetch.gutenberg_body(fetch.cached("kjv.txt").decode("utf-8")).splitlines()
    starts = [[i for i, l in enumerate(body) if l.strip() == t][-1] for t in titles]
    verses, refs = [], []
    for b in range(len(titles) - 1):
        text = " ".join(l.strip() for l in body[starts[b] + 1:starts[b + 1]]
                        if l.strip() and l.strip() not in skip_header)
        parts = re.split(r"(?:(?<=\s)|^)(\d+:\d+)\s", text)
        for k in range(1, len(parts), 2):
            refs.append(f"{titles[b]} {parts[k]}")
            verses.append(parts[k + 1].strip())
    return verses, refs


def sentence_units(text: str) -> list[str]:
    """Consecutive sentences joined until each unit has at least UNIT_WORDS words."""
    units, cur, n = [], [], 0
    for s in SENTENCE.split(text):
        cur.append(s)
        n += len(WORD.findall(s))
        if n >= UNIT_WORDS:
            units.append(" ".join(cur))
            cur, n = [], 0
    if cur:
        units.append(" ".join(cur))
    return units


def ocr_rate(text: str, lexicon: set[str]) -> float:
    words = [w for w in WORD.findall(text) if w.islower() and len(w) >= 3]
    return round(100 * sum(w not in lexicon for w in words) / max(1, len(words)), 2)


# ---------------------------------------------------------------- names

def sentence_starts(units: list[str]) -> set[tuple[int, int]]:
    """(unit, character offset) of each sentence's first word."""
    out = set()
    for u, text in enumerate(units):
        for mt in re.finditer(r"(?:^|[.!?;:][\"'’”)]*\s+)[\"'‘“(]*([A-Za-z])", text):
            out.add((u, mt.start(1)))
    return out


def names_in(units: list[str]) -> dict[str, list[int]]:
    """Each proper name and the units that name it (the rule in the module docstring)."""
    lower, caps, inner = set(), defaultdict(set), set()
    starts = sentence_starts(units)
    for u, text in enumerate(units):
        for mt in WORD.finditer(text):
            w = mt.group()
            if w.islower():
                lower.add(w)
            elif w[0].isupper() and len(w) > 1 and not w.isupper():
                caps[w].add(u)
                if (u, mt.start()) not in starts:
                    inner.add(w)
    return {w: sorted(us) for w, us in caps.items()
            if w.lower() not in lower and w in inner and w not in NOT_NAMES and w not in DEITY
            and all(p[:1].isupper() for p in w.split("-")) and len(us) >= MIN_MENTIONS}


# ---------------------------------------------------------------- measures

MEASURES = ["long_range_percent", "long_gap_percent", "typed_first_percent", "runs_to_shuffled",
            "local_percent", "median_span_share", "elements"]


def measure_units(label: str, units: list[str], refs: list[str] | None = None) -> dict:
    refs = refs or [str(i) for i in range(len(units))]
    r = m.Reading(label, units, refs, list(range(len(units))))
    names = names_in(units)
    if len(names) < 10:
        return {"elements": len(names)}
    st, _ = m.reading_stats(r, names, units)
    return {k: st[k] for k in MEASURES} | {"words": st["words"]}


def windows(units: list[str], size: int) -> list[tuple[int, int]]:
    """Unit ranges of as many non-overlapping windows of `size` words as fit, spread evenly."""
    lengths = [len(WORD.findall(u)) for u in units]
    total = sum(lengths)
    k = total // size
    if k == 0:
        return []
    cum = [0]
    for n in lengths:
        cum.append(cum[-1] + n)
    starts = [round(i * (total - size) / (k - 1)) if k > 1 else 0 for i in range(k)]
    out = []
    for s in starts:
        a = next(i for i, c in enumerate(cum) if c >= s)
        b = next((i for i, c in enumerate(cum) if c >= cum[a] + size), len(units))
        out.append((a, b))
    return out


def summarize(rows: list[dict]) -> dict:
    out = {"windows": len(rows)}
    for k in MEASURES:
        vals = [r[k] for r in rows if k in r]
        if vals:
            out[k] = round(statistics.mean(vals), 3)
            out[k + "_range"] = [round(min(vals), 3), round(max(vals), 3)]
    return out


# ---------------------------------------------------------------- tables

LABELS = {"long_range_percent": "Long-range names (%)", "long_gap_percent": "Silent a quarter, then back (%)",
          "typed_first_percent": "Said what it is at first mention (%)",
          "runs_to_shuffled": "Episodes, share of shuffled", "local_percent": "Local names (%)"}
GROUPS = {"bom": "The Book of Mormon", "scripture": "Imitation scripture and pseudo-history",
          "novel": "Novels", "chronicle": "Chronicles and a dictated revelation",
          "bible": "Genesis to 2 Kings"}


def table_texts(texts: list[dict], size_key: str) -> str:
    cols = ["long_range_percent", "long_gap_percent", "typed_first_percent", "runs_to_shuffled"]
    lines = ["| Text | Group | Year | Windows | " + " | ".join(LABELS[c] for c in cols) + " |",
             "|---|---|---|---|" + "---|" * len(cols)]
    for t in texts:
        s = t[size_key]
        if not s.get("windows"):
            continue
        cells = []
        for c in cols:
            v = s.get(c)
            cells.append("" if v is None else (f"{v:.2f}" if c == "runs_to_shuffled" else f"{v:.1f}"))
        name = f"**{t['label']}**" if t["key"] == "bom" else t["label"]
        lines.append(f"| {name} | {GROUPS[t['group']]} | {t['year']} | {s['windows']} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def table_ranks(ranks: dict) -> str:
    lines = ["| Measure | Rank of the Book of Mormon (1 = highest) | Texts | Range of the other texts | Book of Mormon |",
             "|---|---|---|---|---|"]
    for c, r in ranks.items():
        fmt = (lambda v: f"{v:.2f}") if c == "runs_to_shuffled" else (lambda v: f"{v:.1f}")
        lines.append(f"| {LABELS[c]} | {r['rank']} | {r['n']} | {fmt(r['others_min'])}–{fmt(r['others_max'])} | {fmt(r['bom'])} |")
    return "\n".join(lines)


def table_bom_windows(rows: list[dict]) -> str:
    lines = ["| Window | Books covered | Long-range names (%) | Silent a quarter, then back (%) | Said what it is (%) | Episodes, share of shuffled |",
             "|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        lines.append(f"| {i} | {r['covers']} | {r['long_range_percent']:.1f} | {r['long_gap_percent']:.1f} | "
                     f"{r['typed_first_percent']:.1f} | {r['runs_to_shuffled']:.2f} |")
    return "\n".join(lines)


# ---------------------------------------------------------------- main

def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    bv, br = m.bom()
    gv, gr = m.bible_verses()
    cv, cr = kjv_books(CHRONICLES_TITLES)
    cleaned = {k: clean(k) for k in TEXTS if k != "chronicles"}
    clean_lex = set()
    for k, (text, _) in cleaned.items():
        if k not in OCR:
            clean_lex |= {w for w in WORD.findall(text) if w.islower()}
    bible_lex = {w for v in gv + cv for w in WORD.findall(v) if w.islower()}
    bom_lex = {w for v in bv for w in WORD.findall(v) if w.islower()}
    lexicon = clean_lex | bible_lex | bom_lex

    corpus = {"bom": ("The Book of Mormon", "bom", 1830, "Project Gutenberg #17", " ".join(bv)),
              "bible": ("Genesis to 2 Kings (KJV)", "bible", 1611, "Project Gutenberg #10", " ".join(gv)),
              "chronicles": (TEXTS["chronicles"][0], "chronicle", 1611, TEXTS["chronicles"][3], " ".join(cv))}
    for k, (text, _) in cleaned.items():
        label, group, year, source = TEXTS[k][:4]
        corpus[k] = (label, group, year, source, text)

    texts, window_rows = [], []
    for k, (label, group, year, source, text) in corpus.items():
        units = sentence_units(text)
        rec = cleaned[k][1] if k in cleaned else {}
        if k in OCR:
            others = set()
            for k2, (t2, _) in cleaned.items():
                if k2 not in OCR:
                    others |= {w for w in WORD.findall(t2) if w.islower()}
            rate = ocr_rate(text, others | bible_lex | bom_lex)
        else:
            # a clean text's own rate, against every other clean text, as the baseline
            others = set(bible_lex if k != "bible" else set()) | (bom_lex if k != "bom" else set())
            for k2, (t2, _) in cleaned.items():
                if k2 not in OCR and k2 != k:
                    others |= {w for w in WORD.findall(t2) if w.islower()}
            if k == "chronicles":
                others = (others - bible_lex) | {w for v in gv for w in WORD.findall(v) if w.islower()}
            if k == "bible":
                others |= {w for v in cv for w in WORD.findall(v) if w.islower()}
            rate = ocr_rate(text, others)
        entry = {"key": k, "label": label, "group": group, "year": year, "source": source,
                 "words": len(WORD.findall(text)), "units": len(units), "ocr_rate": rate, **rec}
        for size_key, size in (("window", WINDOW), ("long_window", LONG_WINDOW)):
            rows = []
            for a, b in windows(units, size):
                res = measure_units(f"{k} {a}-{b}", units[a:b])
                if "runs_to_shuffled" not in res:
                    continue
                res |= {"text": k, "size": size, "first_unit": a, "last_unit": b - 1}
                rows.append(res)
            entry[size_key] = summarize(rows)
            window_rows += rows
        whole = measure_units(k, units)
        entry["whole"] = whole
        texts.append(entry)
        print(k, entry["words"], "ocr", rate, "w40k", entry["window"].get("windows"),
              {c: entry["window"].get(c) for c in ("long_range_percent", "runs_to_shuffled")}, flush=True)

    # the Book of Mormon by verse in its WINDOW-word windows, with the books each covers
    bom_units_text = sentence_units(" ".join(bv))
    verse_rows = []
    cum, at = [], 0
    for v in bv:
        cum.append(at)
        at += len(WORD.findall(v))
    vcum = [0]
    for v in bv:
        vcum.append(vcum[-1] + len(WORD.findall(v)))
    for a, b in windows(bv, WINDOW):
        res = measure_units(f"bom verses {a}-{b}", bv[a:b], br[a:b])
        books = []
        for ref in br[a:b]:
            bk = m.book_of(ref)
            if not books or books[-1] != bk:
                books.append(bk)
        res["covers"] = f"{br[a]} to {br[b - 1]}"
        res["books"] = books
        verse_rows.append(res)
    bom_verse_summary = summarize(verse_rows)
    bible_verse_rows = [measure_units(f"bible verses {a}-{b}", gv[a:b], gr[a:b]) for a, b in windows(gv, WINDOW)]
    bible_verse_summary = summarize(bible_verse_rows)

    # ranks of the Book of Mormon among the texts, on the WINDOW-word windows
    ranks = {}
    for c in ["long_range_percent", "long_gap_percent", "typed_first_percent", "runs_to_shuffled"]:
        vals = [(t["window"][c], t["key"]) for t in texts if c in t["window"]]
        vals.sort(reverse=True)
        bom_v = next(v for v, k in vals if k == "bom")
        others = [v for v, k in vals if k != "bom"]
        ranks[c] = {"rank": 1 + sum(v > bom_v for v in others), "n": len(vals), "bom": bom_v,
                    "others_min": min(others), "others_max": max(others),
                    "others_median": round(statistics.median(others), 3),
                    "within_range": min(others) <= bom_v <= max(others)}
    by_group = {}
    for g in ("scripture", "novel", "chronicle"):
        ts = [t for t in texts if t["group"] == g and t["window"].get("windows")]
        by_group[g] = {c: round(statistics.mean(t["window"][c] for t in ts), 3)
                       for c in ["long_range_percent", "long_gap_percent", "typed_first_percent", "runs_to_shuffled"]}
        by_group[g]["texts"] = len(ts)

    # nearest texts: Euclidean distance over the four measures, each standardized across the texts
    cols4 = ["long_range_percent", "long_gap_percent", "typed_first_percent", "runs_to_shuffled"]
    have = [t for t in texts if all(c in t["window"] for c in cols4)]
    mu = {c: statistics.mean(t["window"][c] for t in have) for c in cols4}
    sd = {c: statistics.pstdev(t["window"][c] for t in have) for c in cols4}
    z = {t["key"]: [(t["window"][c] - mu[c]) / sd[c] for c in cols4] for t in have}
    nearest = sorted(((round(sum((a - b) ** 2 for a, b in zip(z["bom"], z[k])) ** 0.5, 2), k)
                      for k in z if k != "bom"))
    # the same without the first-mention measure, which follows genre and formula (see the page)
    nearest3 = sorted(((round(sum((a - b) ** 2 for i, (a, b) in enumerate(zip(z["bom"], z[k])) if i != 2) ** 0.5, 2), k)
                       for k in z if k != "bom"))

    order = ["bom", "bible", "late_war", "napoleon", "eri", "knickerbocker", "spalding", "waverley",
             "emma", "midlothian", "ivanhoe", "pioneers", "mohicans", "pickwick", "josephus",
             "chronicles", "davis"]
    texts.sort(key=lambda t: order.index(t["key"]))
    stats = {
        "params": {"unit_words": UNIT_WORDS, "window_words": WINDOW, "long_window_words": LONG_WINDOW,
                   "min_mentions": MIN_MENTIONS, "block_words": m.BLOCK, "permutations": m.PERMUTATIONS,
                   "long_share_percent": round(100 * m.LONG_SHARE), "texts": len(texts),
                   "comparison_texts": len(texts) - 1,
                   "windowed_texts": sum(bool(t["window"].get("windows")) for t in texts),
                   "windowed_comparison_texts": sum(bool(t["window"].get("windows")) for t in texts) - 1,
                   "long_windowed_texts": sum(bool(t["long_window"].get("windows")) for t in texts)},
        "texts": {t["key"]: {k: v for k, v in t.items() if k != "key"} for t in texts},
        "ranks_40k": ranks,
        "by_group_40k": by_group,
        "bom_verse_windows": bom_verse_summary,
        "bible_verse_windows": bible_verse_summary,
        "bom_verse_window_rows": [{k: r[k] for k in ("covers", "long_range_percent", "long_gap_percent",
                                                     "typed_first_percent", "runs_to_shuffled", "elements")}
                                  for r in verse_rows],
        "nearest_40k": [{"text": k, "distance": d} for d, k in nearest],
        "nearest_40k_without_first_mention": [{"text": k, "distance": d} for d, k in nearest3],
        "max_ocr_rate": max(t["ocr_rate"] for t in texts if t["key"] in OCR),
        "max_clean_rate": max(t["ocr_rate"] for t in texts if t["key"] not in OCR),
    }
    (OUT / "stats.json").write_text(json.dumps(stats, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    with open(OUT / "texts.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["text", "label", "group", "year", "source", "words", "units", "ocr_rate_percent",
                    "windows_40k"] + [f"{c}_40k" for c in MEASURES[:5]] + ["windows_100k"]
                   + [f"{c}_100k" for c in MEASURES[:5]])
        for t in texts:
            w.writerow([t["key"], t["label"], t["group"], t["year"], t["source"], t["words"], t["units"],
                        t["ocr_rate"], t["window"].get("windows", 0)] + [t["window"].get(c, "") for c in MEASURES[:5]]
                       + [t["long_window"].get("windows", 0)] + [t["long_window"].get(c, "") for c in MEASURES[:5]])
    with open(OUT / "windows.csv", "w", newline="", encoding="utf-8") as f:
        cols = ["text", "size", "first_unit", "last_unit", "words"] + MEASURES
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(window_rows)
    (OUT / "tables").mkdir(exist_ok=True)
    (OUT / "tables" / "texts_40k.md").write_text(table_texts(texts, "window") + "\n", encoding="utf-8")
    (OUT / "tables" / "texts_100k.md").write_text(table_texts(texts, "long_window") + "\n", encoding="utf-8")
    (OUT / "tables" / "ranks.md").write_text(table_ranks(ranks) + "\n", encoding="utf-8")
    (OUT / "tables" / "bom_windows.md").write_text(table_bom_windows(verse_rows) + "\n", encoding="utf-8")
    outs = ["stats.json", "texts.csv", "windows.csv", "tables/texts_40k.md", "tables/texts_100k.md",
            "tables/ranks.md", "tables/bom_windows.md"]
    lines = [f"{hashlib.sha256(fetch_texts.cached(n)).hexdigest()}  ../../../analysis/threading_comparison/cache/{n}"
             for n in fetch_texts.SOURCES]
    lines += [f"{hashlib.sha256(fetch.cached(n)).hexdigest()}  ../../../analysis/coincidence_base_rates/cache/{n}"
              for n in ("bom.txt", "kjv.txt")]
    lines += [f"{hashlib.sha256((OUT / o).read_bytes()).hexdigest()}  {o}" for o in outs]
    (OUT / "outputs.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("nearest:", nearest[:5], "without first mention:", nearest3[:5])
    print(json.dumps({"ranks": ranks, "by_group": by_group, "bom_verse": bom_verse_summary,
                      "bible_verse": bible_verse_summary}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
