"""Combine the judged weights for "Was Helen Mar Kimball's sealing for eternity alone?" (§I.8).

    python3 analysis/hmk_eternity_alone/weights.py

Validates the hand-curated inputs in static/documents/hmk_eternity_alone/ (§D.7, §V.16) and writes
results.csv (the prior-to-posterior steps), summary.csv (headline numbers, ranges, break-even
points), and table.csv (the evidence rows as the article shows them). The outputs are a pure
function of the inputs (§V.17). Standard library only (§C.6).

Every weight is a likelihood ratio P(evidence | eternity-only) / P(evidence | time-and-eternity),
stored as a number >= 1 plus the hypothesis it favors. Rows from one source are correlated, so rows
are never multiplied: each row belongs to a cluster, and only cluster weights combine with the prior.
"""

from __future__ import annotations

import csv
import hashlib
import io
import math
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = REPO_ROOT / "static" / "documents" / "hmk_eternity_alone"

INPUTS = ("evidence.csv", "clusters.csv", "reliance.csv", "links.csv", "letter_1881.txt")
OUTPUTS = ("results.csv", "summary.csv", "table.csv")

EVIDENCE_COLUMNS = ("id", "section", "label", "quote", "bears_on", "favors", "weight", "cluster",
                    "note", "source", "locator", "url", "verification")
CLUSTER_COLUMNS = ("cluster", "section", "label", "favors", "weight", "low", "high", "reason")
RELIANCE_COLUMNS = ("id", "author", "work", "year", "stance", "quote", "locator", "url",
                    "verification")
LINK_COLUMNS = ("from_id", "to_id", "relation")

LETTER_SECTIONS = ("letter-prose", "letter-poem", "letter-after")
SECTIONS = (*LETTER_SECTIONS, "other")
SECTION_LABEL = {"letter-prose": "1881 letter, prose", "letter-poem": "1881 letter, poem",
                 "letter-after": "1881 letter, after the poem", "other": "Other evidence"}
BEARS_ON = ("belief", "arrangement", "motive", "context")
FAVORS = ("eo", "te", "neither")
CLUSTER_FAVORS = (*FAVORS, "prior")
CLUSTER_SECTIONS = ("letter", "other", "both")
VERIFICATION = ("transcript", "retrieved", "secondary", "site-notes")
STANCES = ("relies", "reports", "betrothal", "time-and-eternity", "this-life-effect", "base-rate")
RELATIONS = ("frames", "echoes", "retracts")
OPTIONAL = {"locator"}

FAVORS_LABEL = {"eo": "EO", "te": "not EO", "neither": ""}


# --- input --------------------------------------------------------------------------------------


def read_csv(name: str, data_dir: Path = DATA_DIR) -> list[dict[str, str]]:
    with open(data_dir / name, newline="", encoding="utf-8") as f:
        return [{k: (v or "").strip() for k, v in row.items()} for row in csv.DictReader(f)]


def load(data_dir: Path = DATA_DIR) -> dict:
    data = {name: read_csv(name, data_dir) for name in INPUTS if name.endswith(".csv")}
    data["letter_1881.txt"] = (data_dir / "letter_1881.txt").read_text(encoding="utf-8")
    return data


def input_hash(data_dir: Path = DATA_DIR) -> str:
    """SHA-256 over the input files, in a fixed order; every figure carries it (§V.18)."""
    digest = hashlib.sha256()
    for name in INPUTS:
        digest.update(name.encode())
        digest.update((data_dir / name).read_bytes())
    return digest.hexdigest()


# --- validation (§V.16) ---------------------------------------------------------------------------


def _number(text: str) -> float | None:
    try:
        return float(text)
    except ValueError:
        return None


def _check_rows(name, rows, columns, errors) -> bool:
    if not rows:
        errors.append(f"{name}: no rows")
        return False
    if tuple(rows[0].keys()) != columns:
        errors.append(f"{name}: columns {tuple(rows[0].keys())} != {columns}")
        return False
    for i, row in enumerate(rows, start=2):
        for col in columns:
            if col not in OPTIONAL and not row[col]:
                errors.append(f"{name} line {i}: empty {col}")
    return True


def letter_span(letter: str, quote: str) -> tuple[int, int] | None:
    """Where a letter row's quote sits in the transcript, or None unless it occurs exactly once."""
    if letter.count(quote) != 1:
        return None
    start = letter.index(quote)
    return start, start + len(quote)


def validate(data: dict) -> list[str]:
    errors: list[str] = []
    evidence, clusters = data["evidence.csv"], data["clusters.csv"]
    reliance, links, letter = data["reliance.csv"], data["links.csv"], data["letter_1881.txt"]
    ok = all([
        _check_rows("evidence.csv", evidence, EVIDENCE_COLUMNS, errors),
        _check_rows("clusters.csv", clusters, CLUSTER_COLUMNS, errors),
        _check_rows("reliance.csv", reliance, RELIANCE_COLUMNS, errors),
        _check_rows("links.csv", links, LINK_COLUMNS, errors),
    ])
    if not ok:
        return errors

    by_cluster = {}
    for c in clusters:
        name = c["cluster"]
        if name in by_cluster:
            errors.append(f"clusters.csv: {name} defined twice")
        by_cluster[name] = c
        if c["section"] not in CLUSTER_SECTIONS:
            errors.append(f"clusters.csv: {name} section {c['section']!r}")
        if c["favors"] not in CLUSTER_FAVORS:
            errors.append(f"clusters.csv: {name} favors {c['favors']!r}")
        w, lo, hi = (_number(c[k]) for k in ("weight", "low", "high"))
        if None in (w, lo, hi):
            errors.append(f"clusters.csv: {name} weight, low and high must be numbers")
            continue
        if not lo <= w <= hi:
            errors.append(f"clusters.csv: {name} needs low <= weight <= high")
        if c["favors"] == "prior" and not (0 < lo and hi < 1):
            errors.append(f"clusters.csv: {name} prior must lie strictly between 0 and 1")
        if c["favors"] in ("eo", "te") and lo < 1:
            errors.append(f"clusters.csv: {name} weights are >= 1; favors gives the direction")
        if c["favors"] == "neither" and not w == lo == hi == 1:
            errors.append(f"clusters.csv: {name} favors neither, so its weight is 1")
    if sum(c["favors"] == "prior" for c in clusters) != 1:
        errors.append("clusters.csv: exactly one prior row is required")

    ids, spans = set(), []
    for e in evidence:
        rid = e["id"]
        if rid in ids:
            errors.append(f"evidence.csv: {rid} defined twice")
        ids.add(rid)
        is_letter = e["section"] in LETTER_SECTIONS
        if e["section"] not in SECTIONS:
            errors.append(f"evidence.csv: {rid} section {e['section']!r}")
        if rid[0] != ("L" if is_letter else "X"):
            errors.append(f"evidence.csv: {rid} should start with {'L' if is_letter else 'X'}")
        if e["bears_on"] not in BEARS_ON:
            errors.append(f"evidence.csv: {rid} bears_on {e['bears_on']!r}")
        if e["favors"] not in FAVORS:
            errors.append(f"evidence.csv: {rid} favors {e['favors']!r}")
        if e["verification"] not in VERIFICATION:
            errors.append(f"evidence.csv: {rid} verification {e['verification']!r}")
        w = _number(e["weight"])
        if w is None or w < 1:
            errors.append(f"evidence.csv: {rid} weight must be a number >= 1")
        elif (e["favors"] == "neither") != (w == 1):
            errors.append(f"evidence.csv: {rid} weight 1 exactly when it favors neither")
        c = by_cluster.get(e["cluster"])
        if c is None:
            errors.append(f"evidence.csv: {rid} names unknown cluster {e['cluster']!r}")
        else:
            want = "letter" if is_letter else "other"
            if c["section"] not in (want, "both"):
                errors.append(f"evidence.csv: {rid} is in the {want} section, cluster {c['cluster']} is not")
            if e["favors"] not in (c["favors"], "neither"):
                errors.append(f"evidence.csv: {rid} favors {e['favors']}, its cluster {c['favors']}")
        if is_letter:
            span = letter_span(letter, e["quote"])
            if span is None:
                errors.append(f"evidence.csv: {rid} quote is not in letter_1881.txt exactly once")
            else:
                spans.append((*span, rid))
    spans.sort()
    for (_, end, a), (start, _, b) in zip(spans, spans[1:]):
        if start < end:
            errors.append(f"evidence.csv: quotes of {a} and {b} overlap in the letter")

    # A cluster carries no more than its rows together and no less than its strongest row.
    for c in clusters:
        if c["favors"] not in ("eo", "te"):
            continue
        ws = [float(e["weight"]) for e in evidence
              if e["cluster"] == c["cluster"] and e["favors"] == c["favors"] and _number(e["weight"])]
        if not ws:
            errors.append(f"clusters.csv: {c['cluster']} has no rows favoring {c['favors']}")
        elif not max(ws) <= float(c["weight"]) <= math.prod(ws) + 1e-9:
            errors.append(f"clusters.csv: {c['cluster']} weight must lie between its strongest row "
                          f"({max(ws)}) and the product of its rows ({math.prod(ws):.3f})")
    used = {e["cluster"] for e in evidence}
    for c in clusters:
        if c["cluster"] not in used:
            errors.append(f"clusters.csv: {c['cluster']} has no evidence rows")

    letter_ids = {e["id"] for e in evidence if e["section"] in LETTER_SECTIONS}
    for lk in links:
        for end in ("from_id", "to_id"):
            if lk[end] not in letter_ids:
                errors.append(f"links.csv: {lk[end]} is not a letter row")
        if lk["relation"] not in RELATIONS:
            errors.append(f"links.csv: relation {lk['relation']!r}")

    rids = set()
    for r in reliance:
        if r["id"] in rids:
            errors.append(f"reliance.csv: {r['id']} defined twice")
        rids.add(r["id"])
        if r["stance"] not in STANCES:
            errors.append(f"reliance.csv: {r['id']} stance {r['stance']!r}")
        if r["verification"] not in VERIFICATION:
            errors.append(f"reliance.csv: {r['id']} verification {r['verification']!r}")
    return errors


# --- computation ------------------------------------------------------------------------------------


def signed_log2(favors: str, weight: float) -> float:
    """Positive toward eternity-only, negative toward time-and-eternity, 0 for neither."""
    return {"eo": 1, "te": -1}.get(favors, 0) * math.log2(weight)


def odds(p: float) -> float:
    return p / (1 - p)


def prob(o: float) -> float:
    return o / (1 + o)


def _fmt(x: float, places: int = 3) -> str:
    return f"{x:.{places}f}"


def weighted_clusters(data) -> list[dict]:
    """Directional clusters in waterfall order: the letter, then other evidence; EO first, then by size."""
    rows = [c for c in data["clusters.csv"] if c["favors"] in ("eo", "te")]
    order = {"letter": 0, "other": 1}
    return sorted(rows, key=lambda c: (order[c["section"]], c["favors"] != "eo",
                                       -float(c["weight"]), c["cluster"]))


def prior_row(data) -> dict:
    return next(c for c in data["clusters.csv"] if c["favors"] == "prior")


def section_lr(data, section: str, pick: str = "weight") -> float:
    """Combined likelihood ratio (EO over not-EO) of one section's clusters."""
    lr = 1.0
    for c in weighted_clusters(data):
        if c["section"] == section:
            w = float(c[pick])
            lr *= w if c["favors"] == "eo" else 1 / w
    return lr


def scenario(data, prior: float, favor: str | None = None) -> float:
    """Posterior probability of eternity-only. favor='eo' (or 'te') sets every cluster to the end
    of its range most favorable to that hypothesis; None uses the central weights."""
    o = odds(prior)
    for c in weighted_clusters(data):
        if favor is None:
            w = float(c["weight"])
        else:
            w = float(c["high"] if c["favors"] == favor else c["low"])
        o *= w if c["favors"] == "eo" else 1 / w
    return prob(o)


def compute(data) -> list[dict[str, str]]:
    """The waterfall: the prior, each cluster's step in log2 odds, and the posterior (§V.17)."""
    p = prior_row(data)
    lo = math.log2(odds(float(p["weight"])))
    steps = [{"step": "0", "kind": "prior", "cluster": p["cluster"], "section": p["section"],
              "label": p["label"], "favors": "", "weight": p["weight"], "log2_step": "",
              "log2_odds": _fmt(lo), "probability": _fmt(float(p["weight"]))}]
    for i, c in enumerate(weighted_clusters(data), start=1):
        step = signed_log2(c["favors"], float(c["weight"]))
        lo += step
        steps.append({"step": str(i), "kind": "cluster", "cluster": c["cluster"],
                      "section": c["section"], "label": c["label"], "favors": c["favors"],
                      "weight": c["weight"], "log2_step": _fmt(step), "log2_odds": _fmt(lo),
                      "probability": _fmt(prob(2 ** lo))})
    steps.append({"step": str(len(steps)), "kind": "posterior", "cluster": "", "section": "",
                  "label": "Posterior", "favors": "", "weight": "", "log2_step": "",
                  "log2_odds": _fmt(lo), "probability": _fmt(prob(2 ** lo))})
    return steps


def summary(data) -> list[dict[str, str]]:
    p = prior_row(data)
    prior, p_lo, p_hi = (float(p[k]) for k in ("weight", "low", "high"))
    letter, other = section_lr(data, "letter"), section_lr(data, "other")
    total = letter * other
    posterior = prob(odds(prior) * total)
    belief = next(c for c in data["clusters.csv"] if c["cluster"] == "belief")
    w_belief = float(belief["weight"])
    # The weight of the belief cluster that would bring the central posterior to 50%.
    breakeven_belief = w_belief / (odds(prior) * total)
    breakeven_prior = prob(1 / total)
    rows = [
        ("prior", prior, "Starting probability of eternity-only, from the reference class"),
        ("prior_low", p_lo, "Low end of the prior's range"),
        ("prior_high", p_hi, "High end of the prior's range"),
        ("letter_lr", letter, "Combined weight of the 1881 letter (EO over not-EO; below 1 favors not-EO)"),
        ("other_lr", other, "Combined weight of the other evidence"),
        ("total_lr", total, "Combined weight of all evidence"),
        ("posterior", posterior, "Posterior probability of eternity-only, central weights"),
        ("posterior_prior_low", prob(odds(p_lo) * total), "Posterior with the low prior"),
        ("posterior_prior_high", prob(odds(p_hi) * total), "Posterior with the high prior"),
        ("posterior_eo_end", scenario(data, p_hi, "eo"),
         "Posterior with the prior and every cluster at the end of its range that favors EO"),
        ("posterior_te_end", scenario(data, p_lo, "te"),
         "Posterior with the prior and every cluster at the end of its range that favors not-EO"),
        ("letter_only_posterior", prob(odds(prior) * letter), "Posterior from the prior and the 1881 letter alone"),
        ("breakeven_belief_weight", breakeven_belief,
         "Weight the 'eternity alone' belief cluster would need for a 50% posterior"),
        ("breakeven_prior", breakeven_prior, "Prior that would give a 50% posterior with the central weights"),
    ]
    return [{"key": k, "value": _fmt(v), "meaning": m} for k, v, m in rows]


def weight_label(row: dict[str, str]) -> str:
    if row["cluster"] == "prior":
        return "informs prior"
    if row["favors"] == "neither":
        return "1.0×"
    return f"{float(row['weight']):.2f}".rstrip("0").rstrip(".") + "× → " + FAVORS_LABEL[row["favors"]]


TABLE_COLUMNS = ("id", "section", "label", "quote", "weight", "cluster", "note", "source",
                 "verification")


def table(data) -> list[dict[str, str]]:
    clusters = {c["cluster"]: c["label"] for c in data["clusters.csv"]}
    out = []
    for e in data["evidence.csv"]:
        src = e["source"] + (f", {e['locator']}" if e["locator"] else "")
        out.append({"id": e["id"], "section": e["section"], "label": e["label"],
                    "quote": e["quote"], "weight": weight_label(e),
                    "cluster": clusters[e["cluster"]], "note": e["note"], "source": src,
                    "verification": e["verification"]})
    return out


# --- output ------------------------------------------------------------------------------------------


RESULT_COLUMNS = ("step", "kind", "cluster", "section", "label", "favors", "weight", "log2_step",
                  "log2_odds", "probability")
SUMMARY_COLUMNS = ("key", "value", "meaning")


def to_csv(rows: list[dict[str, str]], columns) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(columns), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def outputs(data) -> dict[str, str]:
    """The text of every output file, keyed by file name (§V.17)."""
    return {
        "results.csv": to_csv(compute(data), RESULT_COLUMNS),
        "summary.csv": to_csv(summary(data), SUMMARY_COLUMNS),
        "table.csv": to_csv(table(data), TABLE_COLUMNS),
    }


def main() -> int:
    data = load()
    errors = validate(data)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        print(f"{len(errors)} validation errors", file=sys.stderr)
        return 1
    for name, text in outputs(data).items():
        (DATA_DIR / name).write_text(text, encoding="utf-8")
    s = {r["key"]: r["value"] for r in summary(data)}
    print(f"{len(data['evidence.csv'])} evidence rows; prior {s['prior']}, letter LR "
          f"{s['letter_lr']}, other LR {s['other_lr']}, posterior {s['posterior']}; "
          f"wrote {', '.join(OUTPUTS)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
