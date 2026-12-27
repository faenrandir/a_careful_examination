#!/usr/bin/env python3
"""Validate the classification survey's inputs, derive scores, and compute every analysis.

Standard library only (§C.6), so the tests can import it. Inputs and outputs live in
`static/documents/mormonism_classification/` (§D.6); the command is described in §I.7.

    python3 analysis/mormonism_classification/survey.py

Validation is §V.13; byte-for-byte regeneration of the outputs is §V.14.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = REPO_ROOT / "static" / "documents" / "mormonism_classification"
INPUTS = ("sources.csv", "classifications.csv", "candidates.csv", "search_log.csv")
OUTPUTS = ("results.csv", "table.csv", "stats.json", "tables/flow.md")

# --- codebook -----------------------------------------------------------------------------------

STRATA = (
    "reference-work",
    "survey-text",
    "scholarly-study",
    "classification-scheme",
    "popular",
)

#: Academic score, part 1: the base for the author's credential.
CREDENTIAL_BASE = {
    "doctorate-academic": 4,  # relevant doctorate and an academic post
    "editorial-board": 4,  # edited scholarly reference work or research organization's scheme
    "doctorate": 3,  # relevant doctorate without an academic post, or another doctorate
    "masters": 2,
    "none": 1,  # no graduate training, or none known
}

#: Academic score, part 2: the adjustment for the venue.
VENUE_ADJUSTMENT = {
    "peer-reviewed": 1,
    "university-press": 1,
    "scholarly-reference": 1,
    "trade-press": 0,
    "confessional-press": 0,
    "research-org": 0,
    "ministry-or-popular": -1,
}

STAKES = ("none", "lds", "traditional-christian")
STAKE_LEVELS = ("none", "personal", "institutional", "apologetic")
AIMS = ("descriptive", "normative")

GROUPS = (
    "lds",
    "jehovahs-witnesses",
    "christian-science",
    "oneness-pentecostal",
    "unitarian",
)
VERDICTS = (
    "christian",
    "christian-qualified",
    "distinct-tradition",
    "not-christian",
    "depends",
)
INSIDE = frozenset({"christian", "christian-qualified"})
OUTSIDE = frozenset({"distinct-tradition", "not-christian"})
FRAMES = ("descriptive", "theological", "both")
BASES = ("explicit", "placement")
VERIFICATIONS = ("full-text", "preview", "snippet", "secondary")
DECISIONS = ("included", "excluded")
#: Why an excluded candidate was left out, in the order of the flow table, with its label. When a
#: reason gives two grounds and one is that the text could not be reached, it is coded unreachable.
EXCLUSIONS = {
    "unreachable": "Excluded: full text not reachable (paywall or refused automated access)",
    "no-classification": "Excluded: no classification relative to Christianity",
    "duplicate": "Excluded: duplicate, or a second work by an included author",
    "official": "Excluded: official LDS Church publication",
    "anonymous": "Excluded: anonymous or pseudonymous author",
    "language": "Excluded: not in English",
    "wikipedia": "Excluded: Wikipedia",
}

#: A score of this or more counts as high in the quadrant analysis.
HIGH = 4
#: Subsets smaller than this are flagged in results.csv and greyed out in the figures.
SMALL_N = 5

SOURCE_COLUMNS = (
    "source_id",
    "stratum",
    "authors",
    "year",
    "title",
    "container",
    "url",
    "credential",
    "venue",
    "stake",
    "stake_level",
    "aim",
    "author_facts",
    "academic_override",
    "objectivity_override",
    "override_reason",
)
CLASSIFICATION_COLUMNS = (
    "source_id",
    "group",
    "verdict",
    "frame",
    "basis",
    "quote",
    "locator",
    "quote_url",
    "verification",
    "coding_note",
)
CANDIDATE_COLUMNS = ("candidate", "found_via", "decision", "reason", "exclusion", "source_id")
SEARCH_COLUMNS = ("query_id", "date", "database", "query", "screened", "note")

OPTIONAL = {
    "academic_override",
    "objectivity_override",
    "override_reason",
    "coding_note",
    "source_id",  # in candidates.csv, empty when excluded
    "reason",  # in candidates.csv, empty when included
    "exclusion",  # in candidates.csv, empty when included
    "note",
    "url",
}

# --- input ------------------------------------------------------------------------------------


def read_csv(name: str, data_dir: Path = DATA_DIR) -> list[dict[str, str]]:
    with open(data_dir / name, newline="", encoding="utf-8") as f:
        return [
            {k: (v or "").strip() for k, v in row.items()} for row in csv.DictReader(f)
        ]


def load(data_dir: Path = DATA_DIR) -> dict[str, list[dict[str, str]]]:
    return {name: read_csv(name, data_dir) for name in INPUTS}


def input_hash(data_dir: Path = DATA_DIR) -> str:
    """SHA-256 over the input files, in a fixed order; figures carry it (§V.15)."""
    digest = hashlib.sha256()
    for name in INPUTS:
        digest.update(name.encode())
        digest.update((data_dir / name).read_bytes())
    return digest.hexdigest()


# --- validation (§V.13) ---------------------------------------------------------------------------


def _check_columns(name, rows, columns, errors):
    if rows and tuple(rows[0].keys()) != columns:
        errors.append(f"{name}: columns {tuple(rows[0].keys())} != {columns}")
        return False
    return True


def _check_vocab(where, row, field, allowed, errors):
    if row.get(field, "") not in allowed:
        errors.append(f"{where}: {field}={row.get(field)!r} not in {sorted(allowed)}")


def validate(data: dict[str, list[dict[str, str]]]) -> list[str]:
    errors: list[str] = []
    sources = data["sources.csv"]
    classes = data["classifications.csv"]
    candidates = data["candidates.csv"]
    searches = data["search_log.csv"]
    ok = all(
        _check_columns(n, data[n], c, errors)
        for n, c in (
            ("sources.csv", SOURCE_COLUMNS),
            ("classifications.csv", CLASSIFICATION_COLUMNS),
            ("candidates.csv", CANDIDATE_COLUMNS),
            ("search_log.csv", SEARCH_COLUMNS),
        )
    )
    if not ok:
        return errors

    ids = Counter(s["source_id"] for s in sources)
    errors += [f"sources.csv: source_id {i!r} defined {n} times" for i, n in ids.items() if n > 1]

    for s in sources:
        where = f"sources.csv[{s['source_id']}]"
        for col in SOURCE_COLUMNS:
            if col not in OPTIONAL and not s[col]:
                errors.append(f"{where}: {col} is empty")
        _check_vocab(where, s, "stratum", STRATA, errors)
        _check_vocab(where, s, "credential", CREDENTIAL_BASE, errors)
        _check_vocab(where, s, "venue", VENUE_ADJUSTMENT, errors)
        _check_vocab(where, s, "stake", STAKES, errors)
        _check_vocab(where, s, "stake_level", STAKE_LEVELS, errors)
        _check_vocab(where, s, "aim", AIMS, errors)
        if (s["stake"] == "none") != (s["stake_level"] == "none"):
            errors.append(f"{where}: stake and stake_level must both be none or both not none")
        if not s["year"].isdigit():
            errors.append(f"{where}: year {s['year']!r} is not a year")
        for col in ("academic_override", "objectivity_override"):
            if s[col]:
                if s[col] not in {"1", "2", "3", "4", "5"}:
                    errors.append(f"{where}: {col} must be 1..5")
                if not s["override_reason"]:
                    errors.append(f"{where}: {col} has no override_reason")

    seen_pairs = Counter((c["source_id"], c["group"]) for c in classes)
    errors += [
        f"classifications.csv: {pair} appears {n} times" for pair, n in seen_pairs.items() if n > 1
    ]
    lds_sources = {c["source_id"] for c in classes if c["group"] == "lds"}
    for i, c in enumerate(classes, start=2):
        where = f"classifications.csv line {i} [{c['source_id']}/{c['group']}]"
        for col in CLASSIFICATION_COLUMNS:
            if col not in OPTIONAL and not c[col]:
                errors.append(f"{where}: {col} is empty")
        if c["source_id"] not in ids:
            errors.append(f"{where}: source_id does not exist in sources.csv")
        _check_vocab(where, c, "group", GROUPS, errors)
        _check_vocab(where, c, "verdict", VERDICTS, errors)
        _check_vocab(where, c, "frame", FRAMES, errors)
        _check_vocab(where, c, "basis", BASES, errors)
        _check_vocab(where, c, "verification", VERIFICATIONS, errors)
        if not c["quote_url"].startswith(("http://", "https://")):
            errors.append(f"{where}: quote_url is not a URL")
    for s in sources:
        if s["source_id"] not in lds_sources:
            errors.append(f"sources.csv[{s['source_id']}]: no classification of the LDS group")

    for i, c in enumerate(candidates, start=2):
        where = f"candidates.csv line {i}"
        _check_vocab(where, c, "decision", DECISIONS, errors)
        if not c["candidate"] or not c["found_via"]:
            errors.append(f"{where}: candidate and found_via are required")
        if c["decision"] == "included" and c["source_id"] not in ids:
            errors.append(f"{where}: included candidate names unknown source_id {c['source_id']!r}")
        if c["decision"] == "excluded" and not c["reason"]:
            errors.append(f"{where}: excluded candidate has no reason")
        if c["decision"] == "excluded" and c["exclusion"] not in EXCLUSIONS:
            errors.append(f"{where}: exclusion {c['exclusion']!r} is not one of {sorted(EXCLUSIONS)}")
        if c["decision"] == "included" and c["exclusion"]:
            errors.append(f"{where}: included candidate has an exclusion")
    included = Counter(c["source_id"] for c in candidates if c["decision"] == "included")
    for s in sources:
        if included[s["source_id"]] != 1:
            errors.append(
                f"sources.csv[{s['source_id']}]: listed as included {included[s['source_id']]} "
                "times in candidates.csv (expected 1)"
            )
    query_ids = Counter(q["query_id"] for q in searches)
    errors += [f"search_log.csv: query_id {q!r} repeated" for q, n in query_ids.items() if n > 1]
    for q in searches:
        if not all(q[c] for c in SEARCH_COLUMNS if c not in OPTIONAL):
            errors.append(f"search_log.csv[{q['query_id']}]: a required column is empty")
    return errors


# --- scores -------------------------------------------------------------------------------------


def academic_score(source: dict[str, str]) -> int:
    if source["academic_override"]:
        return int(source["academic_override"])
    raw = CREDENTIAL_BASE[source["credential"]] + VENUE_ADJUSTMENT[source["venue"]]
    return max(1, min(5, raw))


def objectivity_score(source: dict[str, str]) -> int:
    if source["objectivity_override"]:
        return int(source["objectivity_override"])
    level = source["stake_level"]
    if level == "apologetic":
        return 1
    if level == "none":
        return 5
    if source["aim"] == "normative":
        return 2
    if level == "institutional" or source["venue"] == "confessional-press":
        return 3
    return 4  # personal affiliation, descriptive aim, non-confessional venue


def first_author_key(authors: str) -> str:
    """Grouping key for one-vote-per-author: the first author's surname or the body's name."""
    first = authors.split(";")[0].strip()
    return first.split(",")[0].strip().lower()


# --- analysis rows ------------------------------------------------------------------------------


def joined(data, group: str = "lds", include_secondary: bool = False) -> list[dict]:
    """Classification rows of one group joined to their source, with derived scores."""
    sources = {s["source_id"]: s for s in data["sources.csv"]}
    rows = []
    for c in data["classifications.csv"]:
        if c["group"] != group:
            continue
        if c["verification"] == "secondary" and not include_secondary:
            continue
        s = sources[c["source_id"]]
        rows.append(
            {
                **s,
                **c,
                "academic": academic_score(s),
                "objectivity": objectivity_score(s),
                "collapsed": collapse(c["verdict"]),
                "decade": f"{int(s['year']) // 10 * 10}s",
            }
        )
    rows.sort(key=lambda r: (r["source_id"]))
    return rows


def collapse(verdict: str) -> str:
    if verdict in INSIDE:
        return "inside"
    if verdict in OUTSIDE:
        return "outside"
    return "undecided"


def wilson(k: float, n: int, z: float = 1.959964) -> tuple[float, float]:
    """Wilson score 95% interval for a proportion k/n."""
    if n == 0:
        return (math.nan, math.nan)
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


RESULT_COLUMNS = (
    "analysis",
    "subset",
    "n",
    *(v.replace("-", "_") for v in VERDICTS),
    "inside",
    "outside",
    "share_inside",
    "ci_low",
    "ci_high",
    "flag",
)


def _fmt(x: float) -> str:
    return "" if math.isnan(x) else f"{x:.3f}"


def summarize(analysis: str, subset: str, rows: list[dict], weights=None) -> dict[str, str]:
    """One results.csv row. With weights, verdict columns hold weighted sums and no interval."""
    w = weights or [1] * len(rows)
    counts = defaultdict(float)
    for r, wt in zip(rows, w):
        counts[r["verdict"]] += wt
    total = sum(w)
    inside = sum(counts[v] for v in INSIDE)
    outside = sum(counts[v] for v in OUTSIDE)
    share = inside / total if total else math.nan
    lo, hi = wilson(inside, len(rows)) if weights is None else (math.nan, math.nan)

    def num(x):
        return f"{x:.2f}" if weights is not None else str(int(x))

    out = {"analysis": analysis, "subset": subset, "n": str(len(rows))}
    for v in VERDICTS:
        out[v.replace("-", "_")] = num(counts[v])
    out.update(
        inside=num(inside),
        outside=num(outside),
        share_inside=_fmt(share),
        ci_low=_fmt(lo),
        ci_high=_fmt(hi),
        flag="small-n" if len(rows) < SMALL_N else "",
    )
    return out


def quadrant(r: dict) -> str:
    a = "H" if r["academic"] >= HIGH else "L"
    o = "H" if r["objectivity"] >= HIGH else "L"
    return a + o


QUADRANTS = ("HH", "HL", "LH", "LL")

#: The parts of the phrase the maintainer remembered ("a non-trinitarian branch of restorationist
#: Christianity"), counted across the LDS quotations: each label lists word alternatives that
#: must all appear.
_RESTORATIONIST = ("restorationis",)
_NONTRINITARIAN = ("nontrinitarian", "non-trinitarian", "non-nicene")
PHRASES = {
    "restorationist": (_RESTORATIONIST,),
    "non-trinitarian": (_NONTRINITARIAN,),
    "both": (_RESTORATIONIST, _NONTRINITARIAN),
}


def compute(data) -> list[dict[str, str]]:
    rows = joined(data)
    out = [summarize("all", "all", rows)]

    for q in QUADRANTS:
        out.append(summarize("quadrant", q, [r for r in rows if quadrant(r) == q]))

    for a in range(1, 6):
        for o in range(1, 6):
            sub = [r for r in rows if r["academic"] >= a and r["objectivity"] >= o]
            out.append(summarize("threshold", f"A>={a} O>={o}", sub))

    out.append(
        summarize(
            "weighted",
            "academic*objectivity/25",
            rows,
            weights=[r["academic"] * r["objectivity"] / 25 for r in rows],
        )
    )

    for field, values in (
        ("frame", FRAMES),
        ("stratum", STRATA),
        ("stake", STAKES),
        ("basis", BASES),
        ("decade", sorted({r["decade"] for r in rows})),
    ):
        for v in values:
            out.append(summarize(field, v, [r for r in rows if r[field] == v]))

    latest: dict[str, dict] = {}
    for r in sorted(rows, key=lambda r: (int(r["year"]), r["source_id"])):
        latest[first_author_key(r["authors"])] = r
    out.append(summarize("one-per-author", "latest work", list(latest.values())))

    for stake in ("lds", "traditional-christian"):
        out.append(summarize("exclude-stake", stake, [r for r in rows if r["stake"] != stake]))
    out.append(summarize("exclude-stake", "any", [r for r in rows if r["stake"] == "none"]))
    out.append(summarize("with-secondary", "all", joined(data, include_secondary=True)))

    for g in GROUPS:
        out.append(summarize("group", g, joined(data, group=g)))

    lds_by_source = {r["source_id"]: r["collapsed"] for r in rows}
    for g in GROUPS[1:]:
        comparators = joined(data, group=g)
        for side in ("inside", "outside", "undecided"):
            sub = [c for c in comparators if lds_by_source.get(c["source_id"]) == side]
            out.append(summarize(f"consistency-{g}", f"lds {side}", sub))

    for label, words in PHRASES.items():
        hits = [r for r in rows if all(any(w in r["quote"].lower() for w in alt) for alt in words)]
        out.append(summarize("phrase", label, hits))
    return out


TABLE_COLUMNS = (
    "source_id",
    "group",
    "citation",
    "stratum",
    "academic",
    "objectivity",
    "stake",
    "verdict",
    "frame",
    "basis",
    "quote",
    "locator",
    "verification",
    "quote_url",
)


def citation(s: dict[str, str]) -> str:
    return f"{s['authors']} ({s['year']}). {s['title']}. {s['container']}."


def table(data) -> list[dict[str, str]]:
    rows = []
    for g in GROUPS:
        for r in joined(data, group=g, include_secondary=True):
            rows.append(
                {
                    "source_id": r["source_id"],
                    "group": g,
                    "citation": citation(r),
                    "stratum": r["stratum"],
                    "academic": str(r["academic"]),
                    "objectivity": str(r["objectivity"]),
                    "stake": r["stake"],
                    "verdict": r["verdict"],
                    "frame": r["frame"],
                    "basis": r["basis"],
                    "quote": r["quote"],
                    "locator": r["locator"],
                    "verification": r["verification"],
                    "quote_url": r["quote_url"],
                }
            )
    order = {g: i for i, g in enumerate(GROUPS)}
    rows.sort(
        key=lambda r: (
            order[r["group"]],
            -int(r["academic"]),
            -int(r["objectivity"]),
            r["source_id"],
        )
    )
    return rows


def flow(data) -> dict[str, int]:
    """Counts for the article's flow table."""
    cands = data["candidates.csv"]
    return {
        "queries": len(data["search_log.csv"]),
        "candidates": len(cands),
        "excluded": sum(c["decision"] == "excluded" for c in cands),
        "included": sum(c["decision"] == "included" for c in cands),
        **{f"excluded_{k.replace('-', '_')}": sum(c["exclusion"] == k for c in cands) for k in EXCLUSIONS},
    }


def flow_table(data) -> str:
    """tables/flow.md: the flow of candidate works (the page's Table 1)."""
    f = flow(data)
    lines = ["| Step | Count |", "|---|---|", f"| Queries run | {f['queries']} |",
             f"| Candidate works screened | {f['candidates']} |"]
    lines += [f"| {label} | {f['excluded_' + k.replace('-', '_')]} |" for k, label in EXCLUSIONS.items()]
    lines.append(f"| Included | {f['included']} |")
    return "\n".join(lines) + "\n"


def stats(data) -> dict:
    """stats.json: every number the page quotes (§V.52). Shares are fractions."""
    rows = joined(data)

    def part(sub: list[dict]) -> dict:
        n = len(sub)
        inside = sum(r["collapsed"] == "inside" for r in sub)
        return {"n": n, "inside": inside, "outside": sum(r["collapsed"] == "outside" for r in sub),
                "share_inside": round(inside / n, 4) if n else None}

    out: dict = {"flow": flow(data), "sources_included": flow(data)["included"]}
    for r in compute(data):
        cell = {k: float(v) for k, v in r.items() if k not in ("analysis", "subset", "flag") and v != ""}
        out.setdefault(r["analysis"], {})[r["subset"]] = cell
    hi_a = part([r for r in rows if r["academic"] >= HIGH])
    lo_a = part([r for r in rows if r["academic"] < HIGH])
    hi_o = part([r for r in rows if r["objectivity"] >= HIGH])
    lo_o = part([r for r in rows if r["objectivity"] < HIGH])
    desc = part([r for r in rows if r["frame"] == "descriptive"])
    theo = part([r for r in rows if r["frame"] == "theological"])
    hh = part([r for r in rows if quadrant(r) == "HH"])
    ll = part([r for r in rows if quadrant(r) == "LL"])
    o3 = [part([r for r in rows if r["academic"] >= a and r["objectivity"] >= 3])["share_inside"] for a in range(1, 6)]
    hh_rows = [r for r in rows if quadrant(r) == "HH"]
    none = [r for r in rows if r["stake"] == "none"]
    out["contrasts"] = {
        "academic_high": hi_a, "academic_low": lo_a, "objectivity_high": hi_o, "objectivity_low": lo_o,
        "difference_frame": round(desc["share_inside"] - theo["share_inside"], 4),
        "difference_academic": round(hi_a["share_inside"] - lo_a["share_inside"], 4),
        "difference_objectivity": round(hi_o["share_inside"] - lo_o["share_inside"], 4),
        "difference_extreme_quadrants": round(hh["share_inside"] - ll["share_inside"], 4),
        "objectivity_3_share_min": min(o3), "objectivity_3_share_max": max(o3),
        "theological_inside_by_lds": sum(r["frame"] == "theological" and r["collapsed"] == "inside"
                                         and r["stake"] == "lds" for r in rows),
        "high_high_descriptive": sum(r["frame"] == "descriptive" for r in hh_rows),
        "high_high_qualified": sum(r["verdict"] == "christian-qualified" for r in hh_rows),
    }
    out["no_stake"] = {
        "n": len(none), "inside": sum(r["collapsed"] == "inside" for r in none),
        "classification_schemes": sum(r["stratum"] == "classification-scheme" for r in none),
        "specialists": sum(r["credential"].startswith("doctorate") for r in none),
        "other_reference_entries": sum(r["stratum"] != "classification-scheme"
                                       and not r["credential"].startswith("doctorate") for r in none),
    }
    lds = {r["source_id"]: r["collapsed"] for r in rows}
    comparators = [c for g in GROUPS[1:] for c in joined(data, group=g)]
    works = {c["source_id"] for c in comparators}
    out["comparison"] = {
        "works": len(works),
        "disagreements": sum(c["collapsed"] != lds.get(c["source_id"]) for c in comparators),
    }
    return out


# --- output -------------------------------------------------------------------------------------


def to_csv(rows: list[dict[str, str]], columns) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(columns), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def outputs(data) -> dict[str, str]:
    """The text of every output file, keyed by file name (§V.14)."""
    return {
        "results.csv": to_csv(compute(data), RESULT_COLUMNS),
        "table.csv": to_csv(table(data), TABLE_COLUMNS),
        "stats.json": json.dumps(stats(data), indent=1) + "\n",
        "tables/flow.md": flow_table(data),
    }


def main() -> int:
    data = load()
    errors = validate(data)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        print(f"{len(errors)} validation errors", file=sys.stderr)
        return 1
    for name, text in outputs(data).items():
        (DATA_DIR / name).parent.mkdir(parents=True, exist_ok=True)
        (DATA_DIR / name).write_text(text, encoding="utf-8")
    f = flow(data)
    print(
        f"{f['queries']} queries, {f['candidates']} candidates, {f['included']} included, "
        f"{f['excluded']} excluded; wrote {', '.join(OUTPUTS)}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
