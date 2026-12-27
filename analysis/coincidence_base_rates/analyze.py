"""Measure the base rates behind three name coincidences in the challenge (§V.42).

    bash analysis/coincidence_base_rates/all.sh      # fetch.py, then this script

Reads the extracts in static/documents/coincidence_base_rates/ (written by fetch.py) and writes,
in the same folder, fig1_nahom.svg, fig2_jershon.svg, fig3_egyptian.svg, stats.json,
tables/summary.md (the page's summary table), and figures.sha256 (the SHA-256 of the inputs and
of every output; the tests check it). Its packages are pinned in pyproject.toml and uv.lock.

The three tests (the page states them):

Nahom (question 35). A name's consonant skeleton drops vowels, w, y, and the Arabic 'ayn and
hamza, and merges sounds that transliteration or the apologetic argument treats as one (h with
its Arabic counterparts, k with c, q, ch, and kh, s with z and sh, t with th, b with v, g with j).
For every Book of Mormon name not in the Bible whose skeleton has exactly three consonants, as
NHM does, count the places in Yemen (and in Yemen, Oman, and Saudi Arabia) with a word in their
names that has the same skeleton. Compare with random three-consonant skeletons drawn from the
consonant frequencies of the Book of Mormon's names.

Jershon (question 36). For every name, map its first three consonants to the Hebrew letters they
could represent and find the primitive roots in Strong's dictionary that fit, as yrsh fits
Jershon. A name has a "pun" when a word from one of those roots' English definitions occurs in
the verses where the name occurs or the verse on either side, counting only definition words no
more common in the Book of Mormon than "inherit", the word in the Jershon claim. Compare with the
same count after the names' verses are shuffled among the names.

Further Jershon tests (added 22 December 2026, after the blind review of the challenge answers
asked for them). (a) The pun test again, with the frequency threshold set by "possess" instead
of "inherit". (b) For every land the book names whose name is not a biblical word, the share of
the verses naming it as a land that contain "inherit" (or "inherit" or "possess"), in the verse
or with the verse on either side; Jershon against the other lands pooled, by the binomial tail.
(c) The strength of each name's best pun (the binomial tail of the number of its verses, with the
verse on either side, containing one definition word, against that word's share of all such
windows), and how often the strongest pun among all names, after the names' verses are shuffled,
is at least as strong as Jershon's. (d) How many names are one letter (one substitution,
insertion, or deletion) from a biblical name, by length, against Oahspe's names.

Egyptian names (question 34). A name resembles an Egyptian name when its skeleton (at least
three consonants) equals, or differs by one consonant from, the skeleton of a word in the name
of an ancient Egyptian person in Wikidata. Compare the Book of Mormon's names with the invented
names of Oahspe (1882) and with names generated at random from the Book of Mormon's own letter
patterns.

Random draws use fixed seeds, so the outputs repeat exactly. The tests never import this file.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import random
import re
import sys
import tomllib
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "static" / "documents" / "coincidence_base_rates"
from fetch import NEAR_KM  # noqa: E402  the radius around Nihm used to build geonames_tokens.tsv
INPUTS = ["bom_names.csv", "bom_stem_verses.csv", "bom_windows.csv", "egyptian_names.csv",
          "geonames_tokens.tsv", "oahspe_names.csv", "strongs_roots.csv", "bom_verse_stems.csv",
          "bom_lands.csv", "kjv_names.csv"]
SEED = 549
PERMUTATIONS = 2000
PSEUDO_NAMES = 2000
RANDOM_SKELETONS = 20000

PAPER = "#fdfcfa"
INK = "#191919"
MUTED = "#666666"
RULE = "#e3e0da"
BORDER = "#c9c3b8"
# Categorical slots 1-3 of the reference palette (validated in the eruption analysis).
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": BORDER,
    "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK,
    "svg.hashsalt": "coincidence-base-rates", "svg.fonttype": "none",
    "figure.facecolor": PAPER, "axes.facecolor": PAPER, "savefig.facecolor": PAPER,
})


# ---------------------------------------------------------------- shared

def read_csv(name: str, delimiter: str = ",") -> list[dict]:
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=delimiter))


def input_digest() -> str:
    h = hashlib.sha256()
    for name in INPUTS:
        h.update(name.encode() + b"\0" + (DATA / name).read_bytes() + b"\0")
    return h.hexdigest()


DIGRAPHS = [("kh", "K"), ("ch", "K"), ("sh", "S"), ("th", "T"), ("ph", "F"), ("gh", "G"),
            ("dh", "D")]
LETTERS = {"b": "B", "v": "B", "c": "K", "k": "K", "q": "K", "d": "D", "f": "F", "g": "G",
           "j": "G", "h": "H", "l": "L", "m": "M", "n": "N", "p": "P", "r": "R", "s": "S",
           "z": "S", "t": "T", "x": "KS"}


def skeleton(word: str) -> str:
    s = re.sub(r"[^a-z]", "", word.lower())
    for a, b in DIGRAPHS:
        s = s.replace(a, b)
    out = "".join(LETTERS.get(c, c if c.isupper() else "") for c in s)
    return re.sub(r"(.)\1+", r"\1", out)


def wilson(k: int, n: int) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    z = 1.96
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def pct(x: float) -> float:
    return round(100 * x, 1)


def bom_names() -> list[dict]:
    return read_csv("bom_names.csv")


# ---------------------------------------------------------------- Nahom

def nahom(names: list[dict]) -> dict:
    ye: Counter = Counter()
    arabia: Counter = Counter()
    near: Counter = Counter()
    for r in read_csv("geonames_tokens.tsv", "\t"):
        sk = skeleton(r["token"])
        if len(sk) == 3:
            ye[sk] += int(r["YE"])
            arabia[sk] += int(r["YE"]) + int(r["OM"]) + int(r["SA"])
            near[sk] += int(r["near_nihm"])
    three = [(r["name"], skeleton(r["name"])) for r in names if len(skeleton(r["name"])) == 3]
    rows = [{"name": n, "skeleton": s, "yemen": ye[s], "arabia": arabia[s], "near_nihm": near[s]}
            for n, s in three]
    freq = Counter(c for r in names for c in skeleton(r["name"]))
    letters, weights = zip(*sorted(freq.items()))
    rng = random.Random(SEED)
    draws = ["".join(rng.choices(letters, weights, k=3)) for _ in range(RANDOM_SKELETONS)]
    draws = [d for d in draws if len(re.sub(r"(.)\1+", r"\1", d)) == 3]
    space = [a + b + c for a in letters for b in letters for c in letters
             if a != b and b != c]
    nhm = next(r for r in rows if r["name"] == "Nahom")
    return {
        "names_with_three_consonants": len(rows),
        "match_in_yemen": sum(r["yemen"] > 0 for r in rows),
        "match_in_arabia": sum(r["arabia"] > 0 for r in rows),
        "share_match_in_yemen": pct(sum(r["yemen"] > 0 for r in rows) / len(rows)),
        "share_match_in_arabia": pct(sum(r["arabia"] > 0 for r in rows) / len(rows)),
        "match_near_nihm": sum(r["near_nihm"] > 0 for r in rows),
        "share_match_near_nihm": pct(sum(r["near_nihm"] > 0 for r in rows) / len(rows)),
        "random_share_match_near_nihm": pct(sum(near[d] > 0 for d in draws) / len(draws)),
        "nahom_places_yemen": nhm["yemen"], "nahom_places_arabia": nhm["arabia"],
        "nahom_places_near_nihm": nhm["near_nihm"],
        "median_places_near_nihm": sorted(r["near_nihm"] for r in rows)[len(rows) // 2],
        "names_with_more_places_near_nihm": sum(r["near_nihm"] > nhm["near_nihm"] for r in rows),
        "median_places_yemen": sorted(r["yemen"] for r in rows)[len(rows) // 2],
        "rank_of_nahom_in_yemen": 1 + sum(r["yemen"] > nhm["yemen"] for r in rows),
        "random_share_match_in_yemen": pct(sum(ye[d] > 0 for d in draws) / len(draws)),
        "random_draws": len(draws),
        "skeleton_space_share_in_yemen": pct(sum(ye[s] > 0 for s in space) / len(space)),
        "names": sorted(rows, key=lambda r: (-r["yemen"], r["name"])),
    }


def fig_nahom(st: dict, digest: str) -> None:
    rows = st["names"]
    bins = [(0, 0, "0"), (1, 9, "1–9"), (10, 49, "10–49"), (50, 99, "50–99"),
            (100, 10**9, "100+")]
    counts = [sum(lo <= r["near_nihm"] <= hi for r in rows) for lo, hi, _ in bins]
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    xs = range(len(bins))
    nb = next(i for i, (lo, hi, _) in enumerate(bins)
              if lo <= st["nahom_places_near_nihm"] <= hi)
    ax.bar(xs, counts, width=0.7, color=[ORANGE if i == nb else BLUE for i in xs],
           edgecolor=PAPER, lw=1)
    for i, c in enumerate(counts):
        ax.text(i, c + 0.4, str(c), ha="center", fontsize=8)
    ax.annotate(f"includes Nahom (NHM):\n{st['nahom_places_near_nihm']} places",
                (nb, counts[nb] + 4.5), ha="center", fontsize=8, color=MUTED)
    ax.set_xticks(list(xs))
    ax.set_xticklabels([b[2] for b in bins])
    ax.set_xlabel("Places within 150 km of Nihm whose names contain a word with the same\n"
                  "three-consonant skeleton as the Book of Mormon name")
    ax.set_ylabel("Book of Mormon names")
    ax.set_ylim(0, max(counts) * 1.4)
    ax.grid(axis="y", color=RULE, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    save_svg(fig, "fig1_nahom.svg", digest)


# ---------------------------------------------------------------- Jershon

HEBREW = {"b": "ב", "v": "בו", "c": "כקס", "k": "כק", "q": "ק", "d": "ד", "f": "פ", "g": "ג",
          "j": "יג", "h": "הח", "l": "ל", "m": "מ", "n": "נ", "p": "פ", "r": "ר", "s": "סשצז",
          "z": "זצ", "t": "תט", "w": "ו", "x": "כס"}
HEB_DIGRAPHS = {"sh": "ש", "ch": "כח", "th": "ת", "ph": "פ", "kh": "כח"}
STOP = {"also", "used", "with", "that", "from", "which", "compare", "same", "make", "made",
        "being", "become", "figuratively", "literally", "properly", "especially", "intensively",
        "causatively", "applied", "sense", "various", "senses", "very", "great", "good", "come",
        "into", "upon", "self", "thing", "things", "only", "like", "have", "other", "away"}


def hebrew_slots(name: str) -> list[str]:
    s = name.lower()
    slots, i = [], 0
    while i < len(s) and len(slots) < 3:
        if s[i:i + 2] in HEB_DIGRAPHS:
            slots.append(HEB_DIGRAPHS[s[i:i + 2]])
            i += 2
            continue
        c = s[i]
        if c == "y" and i == 0:
            slots.append("י")
        elif c in HEBREW:
            slots.append(HEBREW[c])
        i += 1
    return slots


def gloss_stems(root: dict) -> set[str]:
    words = re.findall(r"[a-z]+", (root["strongs_def"] + " " + root["kjv_def"]).lower())
    return {w[:5] for w in words if len(w) >= 4 and w not in STOP}


def candidate_glosses(names, roots, allowed) -> dict[str, list[tuple[str, set[str]]]]:
    """For each name, the fitting primitive roots and their rare definition stems."""
    out = {}
    for n in names:
        slots = hebrew_slots(n)
        cands = []
        for r in roots:
            c = r["consonants"]
            if len(c) == 3 and all(c[k] in slots[k] for k in range(3)):
                g = (gloss_stems(r) & allowed) - {n.lower()[:5]}
                if g:
                    cands.append((r["strongs"], g))
        out[n] = cands
    return out


def puns(cands, windows) -> dict[str, list[str]]:
    return {n: [f"{s}:{'/'.join(sorted(g & windows[n]))}" for s, g in cs if g & windows[n]]
            for n, cs in cands.items()}


def allowed_stems(threshold_stem: str) -> tuple[int, set[str]]:
    verses = {r["stem"]: int(r["verses"]) for r in read_csv("bom_stem_verses.csv")}
    threshold = verses[threshold_stem]
    return threshold, {s for s, v in verses.items() if v <= threshold and s != "__total__"}


def jershon(names: list[dict], threshold_stem: str = "inher") -> dict:
    roots = read_csv("strongs_roots.csv")
    windows = {r["name"]: set(r["stems"].split()) for r in read_csv("bom_windows.csv")}
    verses = {r["stem"]: int(r["verses"]) for r in read_csv("bom_stem_verses.csv")}
    threshold = verses[threshold_stem]
    allowed = {s for s, v in verses.items() if v <= threshold and s != "__total__"}
    eligible = [r["name"] for r in names if len(hebrew_slots(r["name"])) >= 3]
    cands = candidate_glosses(eligible, roots, allowed)
    real = puns(cands, windows)
    hit_rate = sum(bool(h) for h in real.values()) / len(real)
    rng = random.Random(SEED)
    perm_rates = []
    order = list(eligible)
    for _ in range(PERMUTATIONS):
        shuffled = order[:]
        rng.shuffle(shuffled)
        w2 = {a: windows[b] for a, b in zip(order, shuffled)}
        res = puns(cands, w2)
        perm_rates.append(sum(bool(h) for h in res.values()) / len(res))
    perm_rates.sort()
    return {
        "names_tested": len(real),
        "inherit_stem_verses": threshold, "verses": verses["__total__"],
        "names_with_a_fitting_root": sum(bool(c) for c in cands.values()),
        "names_with_pun": sum(bool(h) for h in real.values()),
        "share_with_pun": pct(hit_rate),
        "shuffled_mean_share": pct(sum(perm_rates) / len(perm_rates)),
        "shuffled_95": [pct(perm_rates[int(0.025 * len(perm_rates))]),
                        pct(perm_rates[int(0.975 * len(perm_rates)) - 1])],
        "shuffled_share_at_least_real": round(
            sum(r >= hit_rate for r in perm_rates) / len(perm_rates), 3),
        "jershon": real.get("Jershon", []),
        "examples": {n: h for n, h in sorted(real.items()) if h},
    }


def fig_jershon(st: dict, digest: str) -> None:
    fig, ax = plt.subplots(figsize=(5.6, 2.6))
    lo, hi = st["shuffled_95"]
    vals = [st["share_with_pun"], st["shuffled_mean_share"]]
    ax.barh([1, 0], vals, height=0.55, color=[BLUE, ORANGE], edgecolor=PAPER)
    ax.errorbar([st["shuffled_mean_share"]], [0], xerr=[[vals[1] - lo], [hi - vals[1]]],
                color=INK, capsize=4, lw=1)
    ax.text(vals[0] + 0.8, 1, f"{vals[0]:.1f}%", va="center", fontsize=8.5)
    ax.text(hi + 0.8, 0, f"{vals[1]:.1f}% (95% of shuffles: {lo:.1f}–{hi:.1f}%)", va="center",
            fontsize=8.5)
    ax.set_yticks([1, 0])
    ax.set_yticklabels(["Names in their\nown verses", "Names with verses\nshuffled at random"])
    ax.set_xlim(0, 40)
    ax.set_xlabel("Names with a Hebrew-root \"pun\" in nearby verses (%)")
    ax.grid(axis="x", color=RULE, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    save_svg(fig, "fig2_jershon.svg", digest)


def binom_tail(k: int, n: int, p: float) -> float:
    """P(X >= k) for X ~ Binomial(n, p)."""
    if k <= 0:
        return 1.0
    return min(1.0, sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1)))


def verse_windows() -> tuple[list[str], list[set[str]]]:
    rows = read_csv("bom_verse_stems.csv")
    stems = [set(r["stems"].split()) for r in rows]
    wins = [set().union(*(stems[j] for j in (i - 1, i, i + 1) if 0 <= j < len(stems)))
            for i in range(len(stems))]
    return [r["ref"] for r in rows], wins


def land_rates(refs: list[str], wins: list[set[str]]) -> dict:
    lands = {r["land"]: [int(x) for x in r["verses"].split()] for r in read_csv("bom_lands.csv")}
    stems_of = {"inherit": {"inher"}, "inherit_or_possess": {"inher", "posse"}}
    vstems = [set(r["stems"].split()) for r in read_csv("bom_verse_stems.csv")]
    out = {"lands": len(lands), "land_verses": sum(len(v) for v in lands.values())}
    for label, want in stems_of.items():
        for scope in ("same_verse", "with_neighbours"):
            src = vstems if scope == "same_verse" else wins
            hits = {n: sum(bool(src[i] & want) for i in vs) for n, vs in lands.items()}
            k, n = hits["Jershon"], len(lands["Jershon"])
            ko = sum(h for m, h in hits.items() if m != "Jershon")
            no = sum(len(v) for m, v in lands.items() if m != "Jershon")
            ranked = sorted((n2 for n2 in lands if len(lands[n2]) >= 5),
                            key=lambda m: -hits[m] / len(lands[m]))
            out[f"{label}_{scope}"] = {
                "jershon": [k, n], "other_lands": [ko, no], "other_share": pct(ko / no),
                "binomial_p": round(binom_tail(k, n, ko / no), 4),
                "jershon_rank_among_lands_with_5_verses": [ranked.index("Jershon") + 1,
                                                           len(ranked)],
                "per_land": {m: [hits[m], len(lands[m])] for m in sorted(lands)}}
    out["jershon_inherit_verses"] = [refs[i] for i in lands["Jershon"]
                                     if wins[i] & {"inher"}]
    return out


def best_puns(names: list[dict], wins: list[set[str]], threshold_stem: str) -> dict:
    roots = read_csv("strongs_roots.csv")
    _, allowed = allowed_stems(threshold_stem)
    where = {r["name"]: [int(x) for x in r["verses"].split()] for r in names}
    eligible = [r["name"] for r in names if len(hebrew_slots(r["name"])) >= 3]
    cands = candidate_glosses(eligible, roots, allowed)
    words = {}
    for n, cs in cands.items():
        words[n] = []
        for strongs, glosses in cs:
            for g in sorted(glosses):
                hit = [g in w for w in wins]
                words[n].append((f"{strongs}:{g}", hit, sum(hit) / len(hit)))

    def strongest(assign: dict[str, list[int]]) -> dict[str, tuple[float, str, int, int]]:
        out = {}
        for n, lst in words.items():
            vs = assign[n]
            best = (1.0, "", 0, len(vs), 0.0)
            for label, hit, p0 in lst:
                k = sum(hit[i] for i in vs)
                p = binom_tail(k, len(vs), p0)
                if p < best[0]:
                    best = (p, label, k, len(vs), p0)
            out[n] = best
        return out

    real = strongest(where)
    top = sorted(real.items(), key=lambda kv: kv[1][0])[:6]
    jp = real["Jershon"][0]
    rng = random.Random(SEED)
    at_least = 0
    for _ in range(PERMUTATIONS):
        shuffled = eligible[:]
        rng.shuffle(shuffled)
        res = strongest({a: where[b] for a, b in zip(eligible, shuffled)})
        at_least += min(v[0] for v in res.values()) <= jp
    return {
        "threshold_stem": threshold_stem,
        "jershon": {"p": float(f"{jp:.3g}"), "word": real["Jershon"][1],
                    "verses_with_word": real["Jershon"][2], "verses": real["Jershon"][3],
                    "word_share_of_all_windows": pct(real["Jershon"][4])},
        "jershon_rank": 1 + sorted(v[0] for v in real.values()).index(jp),
        "strongest_six": [[n, float(f"{v[0]:.3g}"), v[1], v[2], v[3]] for n, v in top],
        "shuffles_whose_strongest_pun_is_at_least_as_strong": round(at_least / PERMUTATIONS, 3),
    }


def one_edit(a: str, b: str) -> bool:
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    if len(a) > len(b):
        a, b = b, a
    return any(b[:i] + b[i + 1:] == a for i in range(len(b)))


def biblical_neighbours(names: list[dict]) -> dict:
    bible = [r["name"].lower() for r in read_csv("kjv_names.csv")]
    groups = {"book_of_mormon": [r["name"] for r in names],
              "oahspe": [r["name"] for r in read_csv("oahspe_names.csv")]}
    bands = [(3, 4), (5, 5), (6, 6), (7, 99)]
    out = {"kjv_names": len(bible)}
    for g, ns in groups.items():
        near = {n: sorted(b for b in bible if one_edit(n.lower(), b)) for n in ns}
        first = {n for n, bs in near.items()
                 if any(len(b) == len(n) and b[0] != n[0].lower() and b[1:] == n.lower()[1:]
                        for b in bs)}
        rows = {}
        for lo, hi in bands:
            band = [n for n in ns if lo <= len(n) <= hi]
            k = sum(bool(near[n]) for n in band)
            rows[f"{lo}-{hi}" if hi < 99 else f"{lo}+"] = {
                "names": len(band), "one_edit_from_biblical": k,
                "share": pct(k / len(band)) if band else 0.0,
                "first_letter_changed": sum(n in first for n in band)}
        k_all = sum(bool(v) for v in near.values())
        out[g] = {"names": len(ns), "one_edit_from_biblical": k_all, "share": pct(k_all / len(ns)),
                  "by_length": rows,
                  "long_names_one_edit": {n: near[n] for n in ns if len(n) >= 7 and near[n]}}
    b, o = out["book_of_mormon"]["by_length"]["7+"], out["oahspe"]["by_length"]["7+"]
    out["long_names_fisher_one_sided_p"] = round(fisher_greater(
        b["one_edit_from_biblical"], b["names"], o["one_edit_from_biblical"], o["names"]), 3)
    return out


def fisher_greater(k1: int, n1: int, k2: int, n2: int) -> float:
    """One-sided Fisher exact test: the chance, with the margins fixed, that the first group has
    k1 or more successes (hypergeometric upper tail)."""
    total, succ = n1 + n2, k1 + k2
    denom = math.comb(total, n1)
    return sum(math.comb(succ, k) * math.comb(total - succ, n1 - k)
               for k in range(k1, min(succ, n1) + 1)) / denom


def jershon_followup(names: list[dict]) -> dict:
    refs, wins = verse_windows()
    wide = jershon(names, "posse")
    keep = ("inherit_stem_verses", "names_with_pun", "share_with_pun", "shuffled_mean_share",
            "shuffled_95", "shuffled_share_at_least_real", "jershon")
    return {
        "possess_threshold": {k: wide[k] for k in keep},
        "lands": land_rates(refs, wins),
        "best_pun": best_puns(names, wins, "inher"),
        "best_pun_possess_threshold": best_puns(names, wins, "posse"),
        "biblical_neighbours": biblical_neighbours(names),
    }


# ---------------------------------------------------------------- Egyptian names

EGY_STOP = {"king", "queen", "high", "priest", "prince", "princess", "vizier", "lady", "wife",
            "son", "daughter", "great", "royal", "the", "of", "and", "god", "pharaoh", "general",
            "scribe", "chief", "overseer", "mother", "father", "steward", "elder", "younger"}
ROMAN = re.compile(r"^[IVXL]+$")


def egyptian_skeletons() -> dict[str, str]:
    out = {}
    for r in read_csv("egyptian_names.csv"):
        for s in [r["label"]] + [a for a in r["aliases"].split("|") if a]:
            for tok in re.findall(r"[A-Za-z]+", s):
                if len(tok) < 3 or tok.lower() in EGY_STOP or ROMAN.match(tok):
                    continue
                if not tok[0].isupper():
                    continue
                sk = skeleton(tok)
                if len(sk) >= 3:
                    out.setdefault(sk, tok)
    return out


def within_one(a: str, b: str) -> bool:
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) <= 1
    if len(a) > len(b):
        a, b = b, a
    return any(b[:i] + b[i + 1:] == a for i in range(len(b)))


def resemblance(names: list[str], egy: dict[str, str]) -> dict:
    by_len = defaultdict(list)
    for sk in egy:
        by_len[len(sk)].append(sk)
    tested, exact, near, ex = 0, 0, 0, {}
    for n in names:
        sk = skeleton(n)
        if len(sk) < 3:
            continue
        tested += 1
        if sk in egy:
            exact += 1
            near += 1
            ex[n] = egy[sk]
            continue
        cands = by_len[len(sk) - 1] + by_len[len(sk)] + by_len[len(sk) + 1]
        m = next((c for c in sorted(cands) if within_one(sk, c)), None)
        if m:
            near += 1
            ex[n] = egy[m]
    return {"tested": tested, "exact": exact, "near": near,
            "share_exact": pct(exact / tested), "share_near": pct(near / tested),
            "exact_ci": [pct(x) for x in wilson(exact, tested)],
            "near_ci": [pct(x) for x in wilson(near, tested)], "matches": ex,
            "by_length": by_length_rates(names, egy, by_len)}


def by_length_rates(names, egy, by_len) -> dict[int, list[int]]:
    """Per skeleton length (3, 4, 5+): [names, exact matches, matches within one consonant]."""
    out: dict[int, list[int]] = {}
    for n in names:
        sk = skeleton(n)
        if len(sk) < 3:
            continue
        k = min(len(sk), 5)
        row = out.setdefault(k, [0, 0, 0])
        row[0] += 1
        if sk in egy:
            row[1] += 1
            row[2] += 1
        elif any(within_one(sk, c) for c in by_len[len(sk) - 1] + by_len[len(sk)]
                 + by_len[len(sk) + 1]):
            row[2] += 1
    return dict(sorted(out.items()))


def standardized(group: dict, weights: dict[int, list[int]]) -> dict:
    """A group's rates reweighted to the Book of Mormon's mix of skeleton lengths."""
    total = sum(w[0] for w in weights.values())
    res = {}
    for i, key in ((1, "exact"), (2, "near")):
        s = 0.0
        for k, w in weights.items():
            g = group["by_length"].get(k)
            if g and g[0]:
                s += w[0] / total * g[i] / g[0]
        res[f"standardized_{key}"] = pct(s)
    return res


def pseudo_names(names: list[str], k: int) -> list[str]:
    rng = random.Random(SEED)
    model = defaultdict(Counter)
    for n in names:
        s = "^^" + n.lower() + "$"
        for i in range(2, len(s)):
            model[s[i - 2:i]][s[i]] += 1
    existing = {n.lower() for n in names}
    out = set()
    while len(out) < k:
        ctx, s = "^^", ""
        while True:
            nxt = model[ctx]
            c = rng.choices(list(nxt), list(nxt.values()))[0]
            if c == "$":
                break
            s += c
            ctx = ctx[1] + c
        if 4 <= len(s) <= 12 and s not in existing:
            out.add(s.capitalize())
    return sorted(out)


def egyptian(names: list[dict]) -> dict:
    egy = egyptian_skeletons()
    bom = [r["name"] for r in names]
    oah = [r["name"] for r in read_csv("oahspe_names.csv")]
    pseudo = pseudo_names(bom, PSEUDO_NAMES)
    res = {"egyptian_skeletons": len(egy),
           "bom": resemblance(bom, egy), "oahspe": resemblance(oah, egy),
           "pseudo": resemblance(pseudo, egy)}
    res["pseudo"].pop("matches")
    for g in ("oahspe", "pseudo"):
        res[g].update(standardized(res[g], res["bom"]["by_length"]))
    four = {}
    for n in ("Korihor", "Paanchi", "Pahoran", "Pacumeni"):
        four[n] = {"skeleton": skeleton(n), "match": res["bom"]["matches"].get(n, "")}
    res["four"] = four
    return res


def fig_egyptian(st: dict, digest: str) -> None:
    groups = [("Book of Mormon names", BLUE, st["bom"]["share_exact"], st["bom"]["share_near"]),
              ("Oahspe (1882) invented names", ORANGE, st["oahspe"]["standardized_exact"],
               st["oahspe"]["standardized_near"]),
              ("Names generated from Book of Mormon letter patterns", AQUA,
               st["pseudo"]["standardized_exact"], st["pseudo"]["standardized_near"])]
    fig, ax = plt.subplots(figsize=(6.4, 3.3))
    w = 0.26
    for i, (lab, col, ex, near) in enumerate(groups):
        xs = [j + (i - 1) * (w + 0.02) for j in (0, 1)]
        ax.bar(xs, [ex, near], width=w, color=col, edgecolor=PAPER, lw=1, label=lab)
        for x, v in zip(xs, [ex, near]):
            ax.text(x, v + 1.5, f"{v:.0f}%", ha="center", fontsize=8)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Same consonant skeleton", "Skeleton within one consonant"])
    ax.set_ylabel("Resemble an ancient Egyptian\nperson's name (%)")
    ax.set_ylim(0, 100)
    ax.legend(loc="upper left", frameon=False, fontsize=8)
    ax.grid(axis="y", color=RULE, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    save_svg(fig, "fig3_egyptian.svg", digest)


# ---------------------------------------------------------------- output

def save_svg(fig, name: str, digest: str) -> None:
    path = DATA / name
    fig.savefig(path, format="svg", metadata={"Date": None, "Creator": None})
    plt.close(fig)
    text = re.sub(r"<!-- input-sha256: [0-9a-f]+ -->\n", "", path.read_text())
    path.write_text(text.replace("<svg ", f"<!-- input-sha256: {digest} -->\n<svg ", 1))


def summary_table(st: dict) -> str:
    n, j, e = st["nahom"], st["jershon"], st["egyptian"]
    lo, hi = j["shuffled_95"]
    return "\n".join([
        "| Argument | Book of Mormon rate | Chance or control rate |", "|---|---|---|",
        f"| A three-consonant name matches a place within {st['params']['near_km']} km of Nihm | {n['share_match_near_nihm']:.0f}% of names "
        f"({n['match_near_nihm']} of {n['names_with_three_consonants']}) | {n['random_share_match_near_nihm']:.0f}% of random skeletons |",
        f"| A name has a Hebrew-root pun in its surrounding verses | {j['share_with_pun']}% of names "
        f"({j['names_with_pun']} of {j['names_tested']}) | {j['shuffled_mean_share']}% with verses shuffled (95% range {lo}–{hi}%) |",
        f"| A name has the skeleton of an Egyptian person's name | {e['bom']['share_exact']}% ({e['bom']['exact']} of {e['bom']['tested']}) "
        f"| {e['oahspe']['standardized_exact']}% Oahspe; {e['pseudo']['standardized_exact']}% generated names |"])


def main() -> int:
    digest = input_digest()
    names = bom_names()
    st = {"params": {"near_km": NEAR_KM, "permutations": PERMUTATIONS, "pseudo_names": PSEUDO_NAMES,
                     "random_skeletons": RANDOM_SKELETONS, "interval_percent": 95},
          "book_of_mormon_names": len(names), "nahom": nahom(names), "jershon": jershon(names),
          "egyptian": egyptian(names), "jershon_followup": jershon_followup(names)}
    (DATA / "stats.json").write_text(json.dumps(st, indent=1, ensure_ascii=False) + "\n")
    fig_nahom(st["nahom"], digest)
    fig_jershon(st["jershon"], digest)
    fig_egyptian(st["egyptian"], digest)
    (DATA / "tables").mkdir(exist_ok=True)
    (DATA / "tables" / "summary.md").write_text(summary_table(st) + "\n")
    outs = ["fig1_nahom.svg", "fig2_jershon.svg", "fig3_egyptian.svg", "stats.json", "tables/summary.md"]
    lines = [f"input {digest}"] + [
        f"{hashlib.sha256((DATA / o).read_bytes()).hexdigest()}  {o}" for o in outs]
    (DATA / "figures.sha256").write_text("\n".join(lines) + "\n")
    print(f"wrote {len(outs)} outputs; input-sha256 {digest[:12]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
