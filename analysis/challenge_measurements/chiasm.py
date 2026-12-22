"""Edwards-and-Edwards chiastic likelihoods for question 37 (D-chiasm).

Boyd and Farrell Edwards, "Does Chiasmus Appear in the Book of Mormon by Chance?",
BYU Studies 43, no. 2 (2004), score a chiasm by L, the share of random reorderings of a
passage's repeated literary elements that are chiastic with as many levels; for a simple
chiasm (n elements, each appearing exactly twice) L = 1 / (2n - 1)!!. Their Rule 2 requires
the two appearances of an element to share the same essential word.

Two measurements:

1. The Saxton letter. The chiasms proposed on this site for Joseph Smith's letter to Noah
   Saxton of 4 January 1833 pair highlighted phrases. Each proposed pair is kept only if its
   two phrases share a content word (Rule 2), and the surviving pairs of each structure are
   scored as a simple chiasm. Ignoring extra appearances makes this a lower bound on L, the
   value most favourable to design.

2. A power check of a mechanical version. Elements are taken mechanically (the longest
   recurring phrase of up to three content words, else a single word), the number of
   levels is found by interval dynamic programming, and L by Monte Carlo. Run on Edwards's
   own control chiasms, it fails to detect them, so its results for other texts cannot
   decide anything. The check is kept so that no one reads the mechanical numbers as
   evidence.

Run: python3 analysis/challenge_measurements/chiasm.py
"""

from __future__ import annotations

import hashlib
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "static/documents/challenge_measurements"
SAXTON_PAGE = ROOT / ("content/documents/book_of_mormon/chiasmus/"
                      "letter-to-noah-saxton-formatted-according-to-parallelistic-patterns.md")
sys.path.insert(0, str(ROOT / "analysis/coincidence_base_rates"))
import fetch as F  # noqa: E402

SEED = 549
TRIALS = 2000
MAX_PHRASE = 3

# Edwards and Edwards (2004), table 1 and examples: L at their level of ideas (for Mosiah
# 5:10-12 they give a value "only slightly smaller" than 0.0011).
EDWARDS_L = {"Helaman 6:9-11": 0.000096, "Mosiah 3:18-19": 0.0011, "Mosiah 5:10-12": 0.0011,
             "Leviticus 24:13-23": 0.0000074, "Alma 36:1-30": 0.00000049}

STOP = set("""
a an and the of to in on at by for from with without into unto upon over under as that this
these those which who whom whose what when where while whither thus so then than but or nor
not no yea behold now also even if because though therefore wherefore yet all any every
some many much more most such own same other another each both either neither
i me my mine we us our ours ye you your yours thou thee thy thine he him his she her it its
they them their theirs one ones o oh
is am are was were be been being have hath has had having do doth did done shall should
will would may might must can could let lest saith said say says
there here how why very thereof whereby herein again ever never always
""".split())


def stem(word: str) -> str:
    w = word.lower()
    for suffix in ("eth", "est", "ing", "ed", "es", "s"):
        if w.endswith(suffix) and len(w) - len(suffix) >= 3:
            return w[: -len(suffix)]
    return w


def content_stems(text: str) -> list[str]:
    words = re.findall(r"[A-Za-z]+", text)
    return [stem(w) for w in words if w.lower() not in STOP and len(w) > 2]


def double_factorial_odd(n: int) -> int:
    out = 1
    for k in range(1, 2 * n, 2):
        out *= k
    return out


# --- 1. The Saxton letter under Rule 2 -------------------------------------------------

def letter_block() -> str:
    page = SAXTON_PAGE.read_text()
    pre = page[page.index("<pre>") + 5: page.index("</pre>")]
    return re.sub(r"\[\[.*?\]\]", " ", pre, flags=re.S)


def saxton_structures() -> list[dict]:
    """The proposed structures: for each, the highlighted phrase of each labelled line."""
    structs: list[dict] = []
    cur: dict | None = None
    key = None
    for line in letter_block().split("\n"):
        m = re.match(r"^\s*([A-Z]{1,2})('?)\s", line)
        if m:
            label, prime = m.group(1), bool(m.group(2))
            if label == "A" and not prime:
                cur = {}
                structs.append(cur)
            key = (label, prime)
            if cur is not None:
                cur.setdefault(key, "")
        spans = re.findall(r'font-weight: ?bold">(.*?)</span>', line)
        if spans and cur is not None and key is not None:
            cur[key] += " " + " ".join(spans)
    return structs


def saxton_rule2() -> list[dict]:
    rows = []
    for k, st in enumerate(saxton_structures(), 1):
        pairs = [(lab, st[(lab, False)], st[(lab, True)])
                 for lab, prime in sorted(st) if not prime and (lab, True) in st]
        kept = []
        for lab, a, b in pairs:
            shared = sorted(set(content_stems(re.sub(r"<[^>]+>", "", a)))
                            & set(content_stems(re.sub(r"<[^>]+>", "", b))))
            if shared:
                kept.append({"level": lab, "shared": shared})
        n = len(kept)
        rows.append({"structure": k, "proposed_pairs": len(pairs), "rule2_pairs": n,
                     "kept": kept, "L_lower_bound": 1 / double_factorial_odd(n) if n else 1.0})
    return rows


# --- 2. Power check of a mechanical version ---------------------------------------------

def phrases(stems: list[str]) -> list[str]:
    grams: dict[tuple, int] = {}
    for n in range(2, MAX_PHRASE + 1):
        for k in range(len(stems) - n + 1):
            g = tuple(stems[k:k + n])
            grams[g] = grams.get(g, 0) + 1
    out, k = [], 0
    while k < len(stems):
        for n in range(MAX_PHRASE, 1, -1):
            g = tuple(stems[k:k + n])
            if len(g) == n and grams.get(g, 0) >= 2:
                out.append(" ".join(g))
                k += n
                break
        else:
            out.append(stems[k])
            k += 1
    return out


def element_sequence(stems: list[str]) -> list[str]:
    items = phrases(stems)
    counts: dict[str, int] = {}
    for s in items:
        counts[s] = counts.get(s, 0) + 1
    seq = [s for s in items if counts[s] >= 2]
    collapsed = [s for k, s in enumerate(seq) if k == 0 or seq[k - 1] != s]
    counts2: dict[str, int] = {}
    for s in collapsed:
        counts2[s] = counts2.get(s, 0) + 1
    return [s for s in collapsed if counts2[s] >= 2]


def levels(seq: list[str]) -> int:
    """Nested equal-label pairs with a distinct label at each level (interval DP; exact for
    simple chiasms, a fixed lower bound otherwise, applied alike to text and reorderings)."""
    m = len(seq)
    if m < 2:
        return 0
    lab = {s: k for k, s in enumerate(sorted(set(seq)))}
    x = [lab[s] for s in seq]
    cnt = [[0] * m for _ in range(m)]
    used = [[0] * m for _ in range(m)]
    for length in range(2, m + 1):
        for a in range(m - length + 1):
            b = a + length - 1
            if cnt[a + 1][b] >= cnt[a][b - 1]:
                best, bu = cnt[a + 1][b], used[a + 1][b]
            else:
                best, bu = cnt[a][b - 1], used[a][b - 1]
            if x[a] == x[b]:
                bit = 1 << x[a]
                ic, iu = (0, 0) if length == 2 else (cnt[a + 1][b - 1], used[a + 1][b - 1])
                if not iu & bit and ic + 1 > best:
                    best, bu = ic + 1, iu | bit
            cnt[a][b], used[a][b] = best, bu
    return cnt[0][m - 1]


def mechanical_L(text: str, rng: random.Random) -> dict:
    seq = element_sequence(content_stems(text))
    n = levels(seq)
    work, hits = list(seq), 0
    for _ in range(TRIALS):
        rng.shuffle(work)
        hits += levels(work) >= n
    return {"appearances": len(seq), "elements": len(set(seq)), "levels": n,
            "L": hits / TRIALS}


def passages() -> dict[str, str]:
    bom = F.cached("bom.txt").decode()
    index = dict(zip(F.bom_refs(bom), F.bom_verses(bom)))

    def span(book: str, ch: int, a: int, b: int) -> str:
        return " ".join(index[f"{book} {ch}:{v}"] for v in range(a, b + 1))

    kjv = F.cached("kjv.txt").decode(errors="ignore")
    title = "The Third Book of Moses: Called Leviticus"
    start = kjv.index(title, kjv.index(title) + len(title))
    lev = kjv[start: kjv.index("The Fourth Book of Moses", start)]
    lev24 = re.sub(r"\d+:\d+", " ", lev[lev.index("24:13 "): lev.index("25:1 ")])
    letter = re.sub(r'<span style="text-decoration: line-through;">.*?</span>', "",
                    letter_block())
    letter = re.sub(r"<[^>]+>", "", letter)
    letter = re.sub(r"(?m)^\s*[A-Z]{1,2}'?(?=\s)", " ", letter)
    return {"Helaman 6:9-11": span("Helaman", 6, 9, 11),
            "Mosiah 3:18-19": span("Mosiah", 3, 18, 19),
            "Mosiah 5:10-12": span("Mosiah", 5, 10, 12),
            "Leviticus 24:13-23": lev24,
            "Alma 36:1-30": span("Alma", 36, 1, 30),
            "Saxton letter (whole)": letter}


def main() -> int:
    rule2 = saxton_rule2()
    mech = {}
    for name, text in passages().items():
        r = mechanical_L(text, random.Random(SEED))
        r["edwards_L"] = EDWARDS_L.get(name)
        mech[name] = r
        print(name, r, flush=True)
    out = {
        "saxton_rule2": rule2,
        "saxton_summary": {"structures": len(rule2),
                           "proposed_pairs": sum(r["proposed_pairs"] for r in rule2),
                           "rule2_pairs": sum(r["rule2_pairs"] for r in rule2),
                           "max_rule2_pairs": max(r["rule2_pairs"] for r in rule2),
                           "min_L_lower_bound": min(r["L_lower_bound"] for r in rule2)},
        "mechanical_power_check": mech,
        "note": ("The mechanical version fails to detect Edwards's control chiasms (compare "
                 "L with edwards_L), so its values for Alma 36 and the Saxton letter are "
                 "uninformative."),
    }
    target = OUT / "q37_chiasm.json"
    target.write_text(json.dumps(out, indent=1) + "\n")
    lines = [f"{hashlib.sha256(F.cached(n)).hexdigest()}  source:{n}" for n in ("bom.txt", "kjv.txt")]
    lines.append(f"{hashlib.sha256(target.read_bytes()).hexdigest()}  q37_chiasm.json")
    (OUT / "q37_chiasm.sha256").write_text("\n".join(lines) + "\n")
    print(json.dumps(out["saxton_summary"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
