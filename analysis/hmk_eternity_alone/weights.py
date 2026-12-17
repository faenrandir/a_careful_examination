"""Pool the blinded reviewers' ratings for "Was Helen Mar Kimball's sealing for eternity alone?" (§I.8).

    python3 analysis/hmk_eternity_alone/weights.py

Checks the inputs in static/documents/hmk_eternity_alone/ and every reply in review/responses/
(§D.7, §V.16, §V.25), and writes:

    results.csv    the pooled steps from the starting probability through each cluster
    clusters.csv   each cluster's pooled weight and its range across runs
    table.csv      each evidence row as the article shows it, with its pooled weight and range
    reviewers.csv  each run's starting probability, combined weights, and posterior
    cells.csv      the posterior of each model and stance, with the range of the runs behind it
    ratings.csv    every rating of every run, with its rationale
    flags.csv      every flag the reviewers raised, unedited
    summary.csv    the headline numbers

A rating is a likelihood ratio P(evidence | EO) / P(evidence | TE), given as a strength >= 1 and the
hypothesis it favors. Rows from one source are correlated, so only cluster ratings combine with the
starting probability; a cluster with one row takes that row's rating. The headline is the mean of
the runs' log posterior odds (protocol §6, §V.26). The outputs are a pure function of the inputs
(§V.17). Standard library only (§C.6).
"""

from __future__ import annotations

import csv
import hashlib
import io
import math
import sys
from pathlib import Path
from statistics import mean, median

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_dossier  # noqa: E402
import review  # noqa: E402

DATA_DIR = build_dossier.DATA_DIR
RESPONSES = Path("review") / "responses"

INPUTS = ("evidence.csv", "reliance.csv", "links.csv", "letter_1881.txt", "review/rows.csv",
          "review/items.csv", "review/run_log.csv")
OUTPUTS = ("results.csv", "clusters.csv", "table.csv", "reviewers.csv", "cells.csv",
           "ratings.csv", "flags.csv", "summary.csv")

EVIDENCE_COLUMNS = ("id", "label", "url", "verification")
RELIANCE_COLUMNS = ("id", "author", "work", "year", "stance", "quote", "locator", "url",
                    "verification")
LINK_COLUMNS = ("from_id", "to_id", "relation")

LETTER_SECTIONS = build_dossier.LETTER_SECTIONS
VERIFICATION = ("transcript", "retrieved", "secondary", "site-notes")
STANCES = ("relies", "reports", "betrothal", "time-and-eternity", "this-life-effect", "base-rate")
RELATIONS = ("frames", "echoes", "retracts")
MODEL_LABEL = {"claude": "Claude Fable 5.2", "chatgpt": "GPT-6.3 Astra", "gemini": "Gemini 4 Argon"}
# Exploratory only, chosen after the runs from the reviewers' flags and not part of the registered
# protocol: every run flagged that these letter clusters tell one story and that C14 repeats C04.
# Each case keeps the strongest cluster of a merged group (in signed log2) and drops the others.
EXPLORATORY = (
    ("drop_c14", (), ("C14",), "C14 dropped as a repeat of C04"),
    ("merge_c03_c05", ("C03", "C04", "C05"), ("C14",),
     "C03, C04 and C05 merged into their strongest, and C14 dropped"),
    ("merge_c01_c05", ("C01", "C02", "C03", "C04", "C05"), ("C14",),
     "C01 to C05 merged into their strongest, and C14 dropped"),
)
# Sensitivity only, added after the runs and not part of the registered protocol: the pooled
# evidence applied to these starting probabilities instead of the reviewers' own.
SENSITIVITY_PRIORS = (0.05, 0.25, 0.5, 0.75)
UNRATED_LABEL = {"prior": "Starting probability (not rated as evidence)",
                 "commentary": "Modern commentary (not rated)"}


# --- input --------------------------------------------------------------------------------------


def read_csv(name: str, data_dir: Path = DATA_DIR) -> list[dict[str, str]]:
    with open(data_dir / name, newline="", encoding="utf-8") as f:
        return [{k: (v or "").strip() for k, v in row.items()} for row in csv.DictReader(f)]


def reply_paths(data_dir: Path = DATA_DIR) -> list[Path]:
    return sorted((data_dir / RESPONSES).glob("*.md"))


def load(data_dir: Path = DATA_DIR) -> dict:
    data = build_dossier.load(data_dir)
    for name in ("evidence.csv", "reliance.csv", "links.csv"):
        data[name] = read_csv(name, data_dir)
    data["run_log"] = read_csv("review/run_log.csv", data_dir)
    data["replies"] = {p.stem: p.read_text(encoding="utf-8") for p in reply_paths(data_dir)}
    return data


def input_hash(data_dir: Path = DATA_DIR) -> str:
    """SHA-256 over the inputs and the replies, in a fixed order; every figure carries it (§V.18)."""
    digest = hashlib.sha256()
    names = [*INPUTS, *(str(p.relative_to(data_dir)) for p in reply_paths(data_dir))]
    for name in names:
        digest.update(name.encode())
        digest.update((data_dir / name).read_bytes())
    return digest.hexdigest()


# --- validation (§V.16) ---------------------------------------------------------------------------


def _check_columns(name, rows, columns, errors) -> bool:
    if not rows or tuple(rows[0].keys()) != columns:
        errors.append(f"{name}: columns must be {columns}")
        return False
    return True


def section_of(data: dict) -> dict[str, str]:
    """Each rated cluster's section: 'letter' if all its rows are in the 1881 letter, else 'other'."""
    s = build_dossier.structure(data)
    rows = {r["id"]: r for r in data["rows"]}
    out = {}
    for c in s["clusters"]:
        kinds = {rows[m]["section"] in LETTER_SECTIONS for m in s["members"][c["id"]]}
        out[c["code"]] = "letter" if kinds == {True} else "other" if kinds == {False} else "mixed"
    return out


def validate(data: dict) -> list[str]:
    errors = build_dossier.validate(data)
    if errors:
        return errors
    ok = all([_check_columns("evidence.csv", data["evidence.csv"], EVIDENCE_COLUMNS, errors),
              _check_columns("reliance.csv", data["reliance.csv"], RELIANCE_COLUMNS, errors),
              _check_columns("links.csv", data["links.csv"], LINK_COLUMNS, errors)])
    if not ok:
        return errors

    rows = {r["id"]: r for r in data["rows"]}
    ev_ids = [e["id"] for e in data["evidence.csv"]]
    if sorted(ev_ids) != sorted(rows):
        errors.append("evidence.csv: must list each row of review/rows.csv exactly once")
    for e in data["evidence.csv"]:
        if not e["url"]:
            errors.append(f"evidence.csv: {e['id']} has no url")
        if e["verification"] not in VERIFICATION:
            errors.append(f"evidence.csv: {e['id']} verification {e['verification']!r}")
        letter = rows.get(e["id"], {}).get("section") in LETTER_SECTIONS
        if letter != bool(e["label"]):
            errors.append(f"evidence.csv: {e['id']} needs a label if and only if it is a letter row")

    spans = sorted((*letter_span(data["letter"], r["quote"]), r["id"])
                   for r in data["rows"] if r["section"] in LETTER_SECTIONS)
    for (_, end, a), (start, _, b) in zip(spans, spans[1:]):
        if start < end:
            errors.append(f"rows.csv: quotes of {a} and {b} overlap in the letter")
    for code, section in section_of(data).items():
        if section == "mixed":
            errors.append(f"items.csv: cluster {code} mixes letter and other rows")

    for lk in data["links.csv"]:
        for end in ("from_id", "to_id"):
            if rows.get(lk[end], {}).get("section") not in LETTER_SECTIONS:
                errors.append(f"links.csv: {lk[end]} is not a letter row")
        if lk["relation"] not in RELATIONS:
            errors.append(f"links.csv: relation {lk['relation']!r}")

    rids = set()
    for r in data["reliance.csv"]:
        if r["id"] in rids:
            errors.append(f"reliance.csv: {r['id']} defined twice")
        rids.add(r["id"])
        if r["stance"] not in STANCES:
            errors.append(f"reliance.csv: {r['id']} stance {r['stance']!r}")
        if r["verification"] not in VERIFICATION:
            errors.append(f"reliance.csv: {r['id']} verification {r['verification']!r}")

    errors += validate_replies(data)
    return errors


def letter_span(letter: str, quote: str) -> tuple[int, int]:
    start = letter.index(quote)
    return start, start + len(quote)


def validate_replies(data: dict) -> list[str]:
    """Every reply is named for its run, passes review.py (§V.25), has a log row, and every model ×
    stance cell has the same number of repeats, at least two."""
    errors = []
    logged = [r["run"] for r in data["run_log"]]
    cells: dict[tuple[str, str], int] = {}
    for name, text in data["replies"].items():
        run = review.run_name(Path(name + ".md"))
        if run is None:
            errors.append(f"responses: {name}.md does not follow <model>_<stance>_r<n>.md")
            continue
        problems, fatal = review.validate(review.parse(text), data)
        errors += [f"responses: {name}: {p}" for p in problems + fatal]
        if logged.count(name) != 1:
            errors.append(f"run_log.csv: {name} needs exactly one row")
        key = (run["model"], run["stance"])
        cells[key] = cells.get(key, 0) + 1
    counts = {cells.get((m, s), 0) for m in review.MODELS for s in build_dossier.STANCES}
    if len(counts) != 1 or min(counts) < 2:
        errors.append(f"responses: every model × stance cell needs the same number of runs, at "
                      f"least two; found {sorted(cells.items())}")
    errors += [f"run_log.csv: {r} has no reply" for r in logged if r not in data["replies"]]
    return errors


# --- computation (§V.26) ----------------------------------------------------------------------------


def odds(p: float) -> float:
    return p / (1 - p)


def prob(log2_odds: float) -> float:
    return 1 / (1 + 2 ** -log2_odds)


def run_ratings(reply: dict, s: dict) -> dict:
    """One run as signed log2 weights: the starting odds, every row, and every cluster. A cluster
    with one row takes that row's rating."""
    rows = {k: review.signed_log2(v[0], v[1]) for k, v in reply["rows"].items()}
    clusters = {}
    for c in s["clusters"]:
        members = s["members"][c["id"]]
        if len(members) > 1:
            favors, strength = reply["clusters"][c["code"]][:2]
            clusters[c["code"]] = review.signed_log2(favors, strength)
        else:
            clusters[c["code"]] = rows[members[0]]
    return {"prior": math.log2(odds(reply["prior"])), "rows": rows, "clusters": clusters}


def posterior(run: dict) -> float:
    """A run's log2 posterior odds: its starting odds times every cluster's weight."""
    return run["prior"] + sum(run["clusters"].values())


def pool(runs: list[dict]) -> dict:
    """The pooled estimate and the split of its variability (protocol §6).

    Each run is a dict with model, stance, prior and clusters (signed log2). The pooled log odds is
    the mean of the runs' log posterior odds, which equals the pooled prior plus the sum of the
    pooled cluster weights. The sums of squares are those of a balanced two-way layout."""
    models = list(dict.fromkeys(r["model"] for r in runs))
    stances = list(dict.fromkeys(r["stance"] for r in runs))
    y = [posterior(r) for r in runs]
    grand = mean(y)
    cell = {(m, s): mean(posterior(r) for r in runs if (r["model"], r["stance"]) == (m, s))
            for m in models for s in stances}
    by_model = {m: mean(cell[(m, s)] for s in stances) for m in models}
    by_stance = {s: mean(cell[(m, s)] for m in models) for s in stances}
    reps = len(runs) // len(cell)
    ss = {
        "model": len(stances) * reps * sum((by_model[m] - grand) ** 2 for m in models),
        "stance": len(models) * reps * sum((by_stance[s] - grand) ** 2 for s in stances),
        "interaction": reps * sum((cell[(m, s)] - by_model[m] - by_stance[s] + grand) ** 2
                                  for m in models for s in stances),
        "repeat": sum((posterior(r) - cell[(r["model"], r["stance"])]) ** 2 for r in runs),
        "total": sum((v - grand) ** 2 for v in y),
    }
    codes = list(runs[0]["clusters"])
    return {"log2_odds": grand, "prior": mean(r["prior"] for r in runs),
            "clusters": {c: mean(r["clusters"][c] for r in runs) for c in codes},
            "cell": cell, "by_model": by_model, "by_stance": by_stance, "ss": ss}


def sensitivity(runs: list[dict], pooled: dict) -> dict:
    """Checks reported beside the registered estimate and not part of it (§V.26): two other pooling
    rules over all runs and over the neutral runs, the pool without each model, and the pooled
    evidence applied to the starting probabilities in SENSITIVITY_PRIORS."""
    probs = [prob(posterior(r)) for r in runs]
    neutral = [prob(posterior(r)) for r in runs if r["stance"] == "neutral"]
    evidence = sum(pooled["clusters"].values())
    models = list(dict.fromkeys(r["model"] for r in runs))
    return {
        "linear": mean(probs),
        "median": median(probs),
        "neutral_linear": mean(neutral),
        "neutral_median": median(neutral),
        "without": {m: prob(mean(posterior(r) for r in runs if r["model"] != m)) for m in models},
        "from_prior": {p: prob(math.log2(odds(p)) + evidence) for p in SENSITIVITY_PRIORS},
    }


def merged_posterior(run: dict, merge: tuple[str, ...], drop: tuple[str, ...]) -> float:
    """A run's log2 posterior odds with the clusters in `merge` replaced by the strongest of them
    and the clusters in `drop` left out (exploratory; see EXPLORATORY)."""
    kept = {c: v for c, v in run["clusters"].items() if c not in merge and c not in drop}
    merged = max((run["clusters"][c] for c in merge), key=abs, default=0.0)
    return run["prior"] + sum(kept.values()) + merged


def runs(data: dict) -> list[dict]:
    """Every run in model, stance, repeat order, with its parsed reply and ratings."""
    s = build_dossier.structure(data)
    log = {r["run"]: r for r in data["run_log"]}
    out = []
    for name, text in data["replies"].items():
        reply = review.parse(text)
        out.append({"run": name, **review.run_name(Path(name + ".md")), "reply": reply,
                    "served": log[name]["model_shown"], **run_ratings(reply, s)})
    order = {m: i for i, m in enumerate(review.MODELS)} | {
        s: i for i, s in enumerate(build_dossier.STANCES)}
    return sorted(out, key=lambda r: (order[r["model"]], order[r["stance"]], r["repeat"]))


# --- formatting ---------------------------------------------------------------------------------------


def _num(x: float) -> str:
    return f"{x:.3f}" if x == 0 or abs(x) >= 0.01 else f"{x:.2g}"


def factor(log2: float) -> str:
    """A signed log2 weight as the article shows it: '2.2× → EO', '1.6× → TE', or '1.0×'."""
    if round(2 ** abs(log2), 2) == 1:
        return "1.0×"
    w = f"{2 ** abs(log2):.2f}".rstrip("0").rstrip(".")
    return f"{w}× → {'EO' if log2 > 0 else 'TE'}"


def factor_range(values: list[float]) -> str:
    lo, hi = factor(min(values)), factor(max(values))
    return lo if lo == hi else f"{lo} to {hi}"


def percent(p: float) -> str:
    if p < 0.001:
        return "<0.1%"
    if p > 0.999:
        return ">99.9%"
    if p < 0.01:
        return f"{100 * p:.2f}%"
    return f"{100 * p:.1f}%" if p < 0.1 else f"{100 * p:.0f}%"


def percent_range(values: list[float]) -> str:
    return f"{percent(prob(mean(values)))} ({percent(prob(min(values)))} to {percent(prob(max(values)))})"


# --- outputs ------------------------------------------------------------------------------------------


def cluster_order(data: dict, pooled: dict) -> list[str]:
    """Clusters in waterfall order: the letter, then other evidence; EO first, then by size."""
    sections = section_of(data)
    return sorted(pooled["clusters"], key=lambda c: (sections[c] != "letter",
                                                     pooled["clusters"][c] <= 0,
                                                     -abs(pooled["clusters"][c]), c))


def _favors(log2: float) -> str:
    return "eo" if log2 > 0 else "te" if log2 < 0 else "neither"


def results(data: dict, rs: list[dict], pooled: dict) -> list[dict[str, str]]:
    labels = {c["code"]: c["label"] for c in build_dossier.structure(data)["clusters"]}
    sections = section_of(data)
    lo = pooled["prior"]
    steps = [{"step": "0", "kind": "prior", "cluster": "", "section": "",
              "label": "Starting probability", "favors": "", "weight": "", "log2_step": "",
              "log2_odds": f"{lo:.3f}", "probability": _num(prob(lo))}]
    for i, c in enumerate(cluster_order(data, pooled), start=1):
        step = pooled["clusters"][c]
        lo += step
        steps.append({"step": str(i), "kind": "cluster", "cluster": c, "section": sections[c],
                      "label": labels[c], "favors": _favors(step), "weight": f"{2 ** abs(step):.3f}",
                      "log2_step": f"{step:.3f}", "log2_odds": f"{lo:.3f}",
                      "probability": _num(prob(lo))})
    steps.append({"step": str(len(steps)), "kind": "posterior", "cluster": "", "section": "",
                  "label": "Posterior", "favors": "", "weight": "", "log2_step": "",
                  "log2_odds": f"{lo:.3f}", "probability": _num(prob(lo))})
    return steps


def clusters(data: dict, rs: list[dict], pooled: dict) -> list[dict[str, str]]:
    s = build_dossier.structure(data)
    sections = section_of(data)
    out = []
    for c in s["clusters"]:
        code = c["code"]
        values = [r["clusters"][code] for r in rs]
        neutral = [r["clusters"][code] for r in rs if r["stance"] == "neutral"]
        out.append({"cluster": code, "section": sections[code], "label": c["label"],
                    "rows": " ".join(s["members"][c["id"]]), "description": c["facts"],
                    "favors": _favors(pooled["clusters"][code]),
                    "log2": f"{pooled['clusters'][code]:.3f}",
                    "weight": factor(pooled["clusters"][code]), "range": factor_range(values),
                    "range_neutral": factor_range(neutral),
                    "runs_eo": str(sum(v > 0 for v in values)),
                    "runs_te": str(sum(v < 0 for v in values))})
    return out


def table(data: dict, rs: list[dict], pooled: dict) -> list[dict[str, str]]:
    s = build_dossier.structure(data)
    ev = {e["id"]: e for e in data["evidence.csv"]}
    labels = {c["id"]: c["label"] for c in s["clusters"]} | UNRATED_LABEL
    out = []
    for r in data["rows"]:
        values = [run["rows"][r["id"]] for run in rs if r["id"] in run["rows"]]
        neutral = [run["rows"][r["id"]] for run in rs
                   if r["id"] in run["rows"] and run["stance"] == "neutral"]
        item = s["items"].get(r["id"])
        out.append({"id": r["id"], "section": r["section"],
                    "label": ev[r["id"]]["label"] or item["label"], "quote": r["quote"],
                    "cluster": labels[r["cluster"]],
                    "weight": factor(mean(values)) if values else "",
                    "range": factor_range(values) if values else "",
                    "range_neutral": factor_range(neutral) if neutral else "",
                    "source": r["source"] + (f", {r['locator']}" if r["locator"] else ""),
                    "url": ev[r["id"]]["url"], "verification": ev[r["id"]]["verification"]})
    return out


def reviewers(data: dict, rs: list[dict], pooled: dict) -> list[dict[str, str]]:
    sections = section_of(data)
    out = []
    for r in rs:
        part = {sec: sum(v for c, v in r["clusters"].items() if sections[c] == sec)
                for sec in ("letter", "other")}
        out.append({"run": r["run"], "model": r["model"], "stance": r["stance"],
                    "repeat": str(r["repeat"]), "served": r["served"],
                    "prior": _num(r["reply"]["prior"]), "letter_lr": _num(2 ** part["letter"]),
                    "other_lr": _num(2 ** part["other"]), "log2_odds": f"{posterior(r):.3f}",
                    "posterior": _num(prob(posterior(r)))})
    return out


def cells(data: dict, rs: list[dict], pooled: dict) -> list[dict[str, str]]:
    stances = build_dossier.STANCES
    out = []
    for m in review.MODELS:
        row = {"model": MODEL_LABEL[m]}
        for s in stances:
            row[s] = percent_range([posterior(r) for r in rs if (r["model"], r["stance"]) == (m, s)])
        row["all"] = percent_range([posterior(r) for r in rs if r["model"] == m])
        out.append(row)
    row = {"model": "All models"}
    for s in stances:
        row[s] = percent_range([posterior(r) for r in rs if r["stance"] == s])
    row["all"] = percent_range([posterior(r) for r in rs])
    return out + [row]


def ratings(data: dict, rs: list[dict], pooled: dict) -> list[dict[str, str]]:
    out = []
    for r in rs:
        reply = r["reply"]
        out.append({"run": r["run"], "kind": "prior", "item": "prior", "favors": "",
                    "strength": f"{reply['prior']:g}", "log2": f"{r['prior']:.3f}",
                    "rationale": reply["prior_rationale"]})
        for kind in ("rows", "clusters"):
            for item, (favors, strength, rationale, _) in reply[kind].items():
                out.append({"run": r["run"], "kind": kind[:-1], "item": item, "favors": favors,
                            "strength": f"{strength:g}",
                            "log2": f"{review.signed_log2(favors, strength):.3f}",
                            "rationale": rationale})
    return out


def flags(data: dict, rs: list[dict], pooled: dict) -> list[dict[str, str]]:
    return [{"run": r["run"], **f} for r in rs for f in r["reply"]["flags"]]


def summary(data: dict, rs: list[dict], pooled: dict) -> list[dict[str, str]]:
    labels = {c["code"]: c["label"] for c in build_dossier.structure(data)["clusters"]}
    sections = section_of(data)
    y = [posterior(r) for r in rs]
    part = {sec: sum(v for c, v in pooled["clusters"].items() if sections[c] == sec)
            for sec in ("letter", "other")}
    evidence = part["letter"] + part["other"]
    top = max(pooled["clusters"], key=lambda c: pooled["clusters"][c])
    ss = pooled["ss"]
    sens = sensitivity(rs, pooled)
    rows = [
        ("runs", len(rs), "Reviewer runs pooled (models × stances × repeats)"),
        ("prior", prob(pooled["prior"]), "Pooled starting probability of eternity-only (mean of the runs' log odds)"),
        ("prior_min", min(r["reply"]["prior"] for r in rs), "Lowest starting probability of any run"),
        ("prior_max", max(r["reply"]["prior"] for r in rs), "Highest starting probability of any run"),
        ("letter_lr", 2 ** part["letter"], "Pooled weight of the 1881 letter (EO over TE; below 1 favors TE)"),
        ("other_lr", 2 ** part["other"], "Pooled weight of the other evidence"),
        ("total_lr", 2 ** evidence, "Pooled weight of all evidence"),
        ("posterior", prob(pooled["log2_odds"]), "Posterior probability of eternity-only, pooled over all runs"),
        ("posterior_log2_odds", pooled["log2_odds"], "The same, as log2 odds"),
        ("letter_only_posterior", prob(pooled["prior"] + part["letter"]),
         "Pooled posterior from the starting probability and the 1881 letter alone"),
        ("posterior_min", prob(min(y)), "Lowest posterior of any run"),
        ("posterior_max", prob(max(y)), "Highest posterior of any run"),
        ("runs_above_half", sum(v > 0 for v in y), "Runs whose posterior exceeds 50%"),
        ("cells_above_half", sum(v > 0 for v in pooled["cell"].values()),
         "Model × stance cells whose pooled posterior exceeds 50%"),
        *((f"posterior_{m}", prob(pooled["by_model"][m]), f"Pooled posterior, {MODEL_LABEL[m]} runs")
          for m in review.MODELS),
        *((f"posterior_{s}", prob(pooled["by_stance"][s]), f"Pooled posterior, {s} stance runs")
          for s in build_dossier.STANCES),
        *((f"share_{k}", ss[k] / ss["total"], f"Share of the variance in log posterior odds due to {k}")
          for k in ("model", "stance", "interaction", "repeat")),
        *((f"exploratory_{key}", prob(mean(merged_posterior(r, merge, drop) for r in rs)),
           f"Exploratory, not registered: pooled posterior with {what}")
          for key, merge, drop, what in EXPLORATORY),
        ("sensitivity_linear", sens["linear"],
         "Sensitivity, not registered: mean of the runs' posterior probabilities"),
        ("sensitivity_median", sens["median"],
         "Sensitivity, not registered: median of the runs' posterior probabilities"),
        ("sensitivity_neutral_linear", sens["neutral_linear"],
         "Sensitivity, not registered: mean of the neutral runs' posterior probabilities"),
        ("sensitivity_neutral_median", sens["neutral_median"],
         "Sensitivity, not registered: median of the neutral runs' posterior probabilities"),
        *((f"sensitivity_without_{m}", sens["without"][m],
           f"Sensitivity, not registered: pooled posterior without the {MODEL_LABEL[m]} runs")
          for m in review.MODELS),
        *((f"sensitivity_prior_{round(100 * p):02d}", sens["from_prior"][p],
           f"Sensitivity, not registered: posterior from a starting probability of "
           f"{round(100 * p)}% with the pooled weights")
          for p in SENSITIVITY_PRIORS),
        ("breakeven_prior", prob(-evidence), "Starting probability that would give a 50% posterior with the pooled weights"),
        ("breakeven_top_weight", 2 ** (pooled["clusters"][top] - pooled["log2_odds"]),
         f"Weight the cluster most favorable to EO ({labels[top]}) would need for a 50% posterior"),
    ]
    return [{"key": k, "value": str(v) if isinstance(v, int) else _num(v), "meaning": m}
            for k, v, m in rows]


COLUMNS = {
    "results.csv": ("step", "kind", "cluster", "section", "label", "favors", "weight", "log2_step",
                    "log2_odds", "probability"),
    "clusters.csv": ("cluster", "section", "label", "rows", "description", "favors", "log2",
                     "weight", "range", "range_neutral", "runs_eo", "runs_te"),
    "table.csv": ("id", "section", "label", "quote", "cluster", "weight", "range", "range_neutral",
                  "source", "url", "verification"),
    "reviewers.csv": ("run", "model", "stance", "repeat", "served", "prior", "letter_lr",
                      "other_lr", "log2_odds", "posterior"),
    "cells.csv": ("model", *build_dossier.STANCES, "all"),
    "ratings.csv": ("run", "kind", "item", "favors", "strength", "log2", "rationale"),
    "flags.csv": ("run", "kind", "items", "comment"),
    "summary.csv": ("key", "value", "meaning"),
}
BUILDERS = {"results.csv": results, "clusters.csv": clusters, "table.csv": table,
            "reviewers.csv": reviewers, "cells.csv": cells, "ratings.csv": ratings,
            "flags.csv": flags, "summary.csv": summary}


def to_csv(rows: list[dict[str, str]], columns) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(columns), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def outputs(data: dict) -> dict[str, str]:
    """The text of every output file, keyed by file name (§V.17)."""
    rs = runs(data)
    pooled = pool(rs)
    return {name: to_csv(BUILDERS[name](data, rs, pooled), COLUMNS[name]) for name in OUTPUTS}


def main() -> int:
    data = load()
    errors = validate(data)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        print(f"{len(errors)} validation errors", file=sys.stderr)
        return 1
    for name, text in outputs(data).items():
        (DATA_DIR / name).write_text(text, encoding="utf-8")
    s = {r["key"]: r["value"] for r in summary(data, runs(data), pool(runs(data)))}
    print(f"{s['runs']} runs; prior {s['prior']}, letter LR {s['letter_lr']}, other LR "
          f"{s['other_lr']}, posterior {s['posterior']}; wrote {', '.join(OUTPUTS)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
