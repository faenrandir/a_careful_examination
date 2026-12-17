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
    rerun.csv      the first round compared with its first runs, kept in v1/ (protocol §8)

and, once every second-round reply is present (§T.14, review2/protocol.md):

    round2_runs.csv     each second-round run's ratings and posterior
    round2_models.csv   each model's pooled result in each arm, beside its baseline
    round2_summary.csv  the preregistered second-round comparisons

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
           "ratings.csv", "flags.csv", "summary.csv", "rerun.csv")
V1_DIR = DATA_DIR / "v1"
RERUN_CLUSTER = "C18"  # X17, one of the two corrections (review/protocol.md §8)

EVIDENCE_COLUMNS = ("id", "label", "url", "verification")
RELIANCE_COLUMNS = ("id", "author", "work", "year", "stance", "quote", "locator", "url",
                    "verification")
LINK_COLUMNS = ("from_id", "to_id", "relation")

LETTER_SECTIONS = build_dossier.LETTER_SECTIONS
VERIFICATION = ("transcript", "retrieved", "secondary", "site-notes")
STANCES = ("relies", "reports", "betrothal", "time-and-eternity", "this-life-effect", "base-rate")
RELATIONS = ("frames", "echoes", "retracts")
MODEL_LABEL = {"claude": "Claude Fable 5.2", "chatgpt": "GPT-6.3 Astra", "gemini": "Gemini 4 Argon",
               "grok": "Grok 4.7", "deepseek": "DeepSeek V4 Pro", "muse": "Muse Spark 1.3"}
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


INPUTS2 = ("review2/advocate/rows.csv", "review2/advocate/items.csv", "review2/run_log.csv")


def input_hash(data_dir: Path = DATA_DIR) -> str:
    """SHA-256 over both rounds' inputs and replies, in a fixed order; every figure carries it
    (§V.18). A second-round file that does not exist yet is left out."""
    digest = hashlib.sha256()
    replies2 = sorted((data_dir / "review2" / "responses").glob("*.md"))
    names = [*INPUTS, *(str(p.relative_to(data_dir)) for p in reply_paths(data_dir)),
             *(n for n in INPUTS2 if (data_dir / n).exists()),
             *(str(p.relative_to(data_dir)) for p in replies2)]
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
    text = build_dossier.letter_text(quote)
    start = letter.index(text)
    return start, start + len(text)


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


def rerun(data: dict, rs: list[dict], pooled: dict, v1_dir: Path = V1_DIR) -> list[dict[str, str]]:
    """The repeated first round beside the first runs, by model and pooled (protocol §8, §V.29):
    the posterior from the mean log odds, the starting probability from the mean starting log odds,
    and X17's weight, each with the change in log2."""
    first = runs(load(v1_dir))
    out = []
    for model in (*review.MODELS, None):
        a = [r for r in first if model in (None, r["model"])]
        b = [r for r in rs if model in (None, r["model"])]
        post = (mean(posterior(r) for r in a), mean(posterior(r) for r in b))
        start = (mean(r["prior"] for r in a), mean(r["prior"] for r in b))
        x17 = (mean(r["clusters"][RERUN_CLUSTER] for r in a), mean(r["clusters"][RERUN_CLUSTER] for r in b))
        out.append({"model": MODEL_LABEL[model] if model else "All models", "runs": str(len(b)),
                    "posterior_first": percent(prob(post[0])), "posterior_repeat": percent(prob(post[1])),
                    "posterior_change_log2": f"{post[1] - post[0]:.2f}",
                    "prior_first": percent(prob(start[0])), "prior_repeat": percent(prob(start[1])),
                    "prior_change_log2": f"{start[1] - start[0]:.2f}",
                    "x17_first": factor(x17[0]), "x17_repeat": factor(x17[1])})
    return out


COLUMNS = {
    "rerun.csv": ("model", "runs", "posterior_first", "posterior_repeat", "posterior_change_log2",
                  "prior_first", "prior_repeat", "prior_change_log2", "x17_first", "x17_repeat"),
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
            "flags.csv": flags, "summary.csv": summary, "rerun.csv": rerun}


def to_csv(rows: list[dict[str, str]], columns) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(columns), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def outputs(data: dict) -> dict[str, str]:
    """The text of every round-1 output file, keyed by file name (§V.17)."""
    rs = runs(data)
    pooled = pool(rs)
    return {name: to_csv(BUILDERS[name](data, rs, pooled), COLUMNS[name]) for name in OUTPUTS}


# --- second round (§T.14, §V.28, §V.29) ------------------------------------------------------------

ROUND2_OUTPUTS = ("round2_runs.csv", "round2_models.csv", "round2_summary.csv")
ARM_LABEL = {"baseline": "Baseline", "holistic": "Whole letter", "redacted": "Redacted letter",
             "advocate": "Advocate's dossier"}


def load2(data_dir: Path = DATA_DIR) -> dict:
    """The second round's replies and run log."""
    responses = data_dir / "review2" / "responses"
    log_path = data_dir / "review2" / "run_log.csv"
    return {"replies": {q.stem: q.read_text(encoding="utf-8")
                        for q in sorted(responses.glob("*.md"))} if responses.exists() else {},
            "run_log": read_csv("review2/run_log.csv", data_dir) if log_path.exists() else []}


def planned2() -> list[str]:
    return [f"{m}_{a}_r{n}" for m, a, n in review.plan2()]


def validate2(data2: dict) -> list[str]:
    """Every second-round reply is a planned run, passes its arm's check (§V.28), and has exactly one
    log row, and every planned run has a reply."""
    errors = []
    logged = [r["run"] for r in data2["run_log"]]
    planned = planned2()
    for name, text in data2["replies"].items():
        run = review.run_name2(Path(name + ".md"))
        if run is None or name not in planned:
            errors.append(f"review2/responses: {name}.md is not a planned run")
            continue
        problems, fatal = review.validate2(text, run["arm"])
        errors += [f"review2/responses: {name}: {e}" for e in problems + fatal]
        if logged.count(name) != 1:
            errors.append(f"review2/run_log.csv: {name} needs exactly one row")
    errors += [f"review2/responses: {name}.md is missing" for name in planned
               if name not in data2["replies"]]
    return errors


def _log2_odds(p: float) -> float:
    return math.log2(odds(p))


def letter_split(clusters: dict[str, float], sections: dict[str, str], kept: tuple[str, ...]) -> dict:
    """A rated run's letter and other weights, its C01 rating, and its weight over the letter
    clusters that the redacted arm keeps (all signed log2)."""
    return {"letter": sum(v for c, v in clusters.items() if sections[c] == "letter"),
            "other": sum(v for c, v in clusters.items() if sections[c] != "letter"),
            "c01": clusters.get("C01"),
            "kept_letter": sum(v for c, v in clusters.items() if c in kept)}


def kept_letter_clusters(data_dir: Path = DATA_DIR) -> tuple[str, ...]:
    arm = build_dossier.load_arm("redacted", data_dir)
    return tuple(c for c, sec in section_of(arm).items() if sec == "letter")


def runs2(data2: dict, data_dir: Path = DATA_DIR) -> list[dict]:
    """Every second-round run as signed log2 values. A rated run has its prior, clusters, letter and
    other weights, and posterior; a holistic run has its prior, its two ratios, their product, and
    its stated overall probability, which is the arm's result."""
    kept = kept_letter_clusters(data_dir)
    log = {r["run"]: r for r in data2["run_log"]}
    out = []
    for name, text in data2["replies"].items():
        run = review.run_name2(Path(name + ".md"))
        reply = review.parse(text, review.arm_kind(run["arm"]))
        base = {"run": name, **run, "served": log.get(name, {}).get("model_shown", "")}
        if run["arm"] == "holistic":
            letter = review.signed_log2(*reply["parts"]["letter"][:2])
            other = review.signed_log2(*reply["parts"]["other"][:2])
            prior = _log2_odds(reply["prior"])
            out.append({**base, "prior": prior, "letter": letter, "other": other, "c01": None,
                        "product": prior + letter + other,
                        "posterior": _log2_odds(reply["posterior"])})
        else:
            arm = build_dossier.load_arm(run["arm"], data_dir)
            r = run_ratings(reply, build_dossier.structure(arm))
            out.append({**base, "prior": r["prior"], "clusters": r["clusters"],
                        **letter_split(r["clusters"], section_of(arm), kept),
                        "posterior": posterior(r)})
    order = {m: i for i, m in enumerate(review.MODELS2)} | {a: i for i, a in enumerate(build_dossier.ARMS)}
    return sorted(out, key=lambda r: (order[r["arm"]], order[r["model"]], r["repeat"]))


def baseline_runs(data: dict, rs1: list[dict], rs2: list[dict]) -> list[dict]:
    """Each model's baseline: round 1's neutral runs for the round-1 models, and the baseline arm for
    the added models (§T.14)."""
    sections = section_of(data)
    kept = kept_letter_clusters()
    out = [{"model": r["model"], "arm": "baseline", "prior": r["prior"], "posterior": posterior(r),
            **letter_split(r["clusters"], sections, kept)}
           for r in rs1 if r["stance"] == "neutral"]
    return out + [r for r in rs2 if r["arm"] == "baseline"]


def model_means(rs: list[dict], key: str) -> dict[str, float]:
    """The mean of `key` over each model's runs, for the models present, in panel order."""
    return {m: mean(r[key] for r in rs if r["model"] == m)
            for m in review.MODELS2 if any(r["model"] == m for r in rs)}


def pooled_over_models(means: dict[str, float]) -> float:
    """Each model counts once, whatever its number of runs (§V.29)."""
    return mean(means.values())


def compare2(base: list[dict], rs2: list[dict]) -> dict:
    """The preregistered second-round comparisons (review2/protocol.md §5), in signed log2."""
    arm = {a: [r for r in rs2 if r["arm"] == a] for a in ("holistic", "redacted", "advocate")}
    post = {"baseline": model_means(base, "posterior")} | {
        a: model_means(rs, "posterior") for a, rs in arm.items()}
    letter = {"baseline": model_means(base, "letter")} | {
        a: model_means(rs, "letter") for a, rs in arm.items()}
    evidence_base = {m: letter["baseline"][m] + v for m, v in model_means(base, "other").items()}
    evidence_hol = {m: letter["holistic"][m] + v for m, v in model_means(arm["holistic"], "other").items()}
    out = {
        "posterior": post,
        "letter": letter,
        "predicted_redacted": model_means(base, "kept_letter"),
        "c01": {"baseline": model_means(base, "c01"), "redacted": model_means(arm["redacted"], "c01")},
        "holistic_product": model_means(arm["holistic"], "product"),
        "gap_letter": {m: letter["holistic"][m] - letter["baseline"][m] for m in letter["holistic"]},
        "gap_evidence": {m: evidence_hol[m] - evidence_base[m] for m in evidence_hol},
    }
    out["coherence"] = {m: post["holistic"][m] - out["holistic_product"][m] for m in post["holistic"]}
    out["dossier_effect"] = {m: post["advocate"][m] - post["baseline"][m] for m in post["advocate"]}
    out["pooled"] = {a: pooled_over_models(v) for a, v in post.items()}
    return out


def round2_runs(rs2: list[dict]) -> list[dict[str, str]]:
    return [{"run": r["run"], "model": r["model"], "arm": r["arm"], "repeat": str(r["repeat"]),
             "served": r["served"], "prior": _num(prob(r["prior"])),
             "letter_lr": _num(2 ** r["letter"]), "other_lr": _num(2 ** r["other"]),
             "c01": factor(r["c01"]) if r["c01"] is not None else "",
             "product_posterior": _num(prob(r["product"])) if "product" in r else "",
             "log2_odds": f"{r['posterior']:.3f}", "posterior": _num(prob(r["posterior"]))}
            for r in rs2]


def round2_models(cmp: dict) -> list[dict[str, str]]:
    out = []
    for m in cmp["posterior"]["holistic"]:
        out.append({"model": MODEL_LABEL[m],
                    **{a: percent(prob(cmp["posterior"][a][m])) for a in ARM_LABEL},
                    "letter_baseline": factor(cmp["letter"]["baseline"][m]),
                    "letter_holistic": factor(cmp["letter"]["holistic"][m]),
                    "letter_redacted": factor(cmp["letter"]["redacted"][m]),
                    "letter_predicted": factor(cmp["predicted_redacted"][m]),
                    "c01_baseline": factor(cmp["c01"]["baseline"][m]),
                    "c01_redacted": factor(cmp["c01"]["redacted"][m])})
    pooled = {a: pooled_over_models(cmp["posterior"][a]) for a in ARM_LABEL}
    out.append({"model": "All models", **{a: percent(prob(pooled[a])) for a in ARM_LABEL},
                **{f"letter_{a}": factor(pooled_over_models(cmp["letter"][a]))
                   for a in ("baseline", "holistic", "redacted")},
                "letter_predicted": factor(pooled_over_models(cmp["predicted_redacted"])),
                "c01_baseline": factor(pooled_over_models(cmp["c01"]["baseline"])),
                "c01_redacted": factor(pooled_over_models(cmp["c01"]["redacted"]))})
    return out


def round2_summary(cmp: dict, rs2: list[dict]) -> list[dict[str, str]]:
    pooled = cmp["pooled"]
    p = {k: pooled_over_models(v) for k, v in cmp.items()
         if k in ("gap_letter", "gap_evidence", "coherence", "dossier_effect", "predicted_redacted")}
    redacted_letter = pooled_over_models(cmp["letter"]["redacted"])
    above = [a for a, v in pooled.items() if v > 0]
    rows = [
        ("runs", len(rs2), "Second-round runs"),
        *((f"posterior_{a}", prob(pooled[a]), f"Pooled posterior, {ARM_LABEL[a].lower()} arm "
           "(each model counts once)") for a in ARM_LABEL),
        ("posterior_holistic_product", prob(pooled_over_models(cmp["holistic_product"])),
         "Pooled posterior from the whole-letter arm's starting probability and two ratios"),
        ("gap_letter_log2", p["gap_letter"], "Whole-letter weight minus the baseline's letter "
         "clusters multiplied, pooled, in log2 (positive is toward EO)"),
        ("gap_evidence_log2", p["gap_evidence"], "The same for all the evidence"),
        ("coherence_log2", p["coherence"], "Whole-letter arm: stated overall log2 odds minus the "
         "product of its starting odds and two ratios"),
        ("redacted_letter_lr", 2 ** redacted_letter, "Pooled weight of the redacted letter "
         "(EO over TE)"),
        ("predicted_redacted_letter_lr", 2 ** p["predicted_redacted"], "The baseline's weight for "
         "the letter clusters the redacted arm keeps"),
        ("redaction_check", "favors EO" if redacted_letter > 0 else "does not favor EO",
         "Preregistered check: the redacted letter's pooled weight favors EO"),
        ("c01_baseline_lr", 2 ** pooled_over_models(cmp["c01"]["baseline"]),
         "Pooled C01 weight in the baseline"),
        ("c01_redacted_lr", 2 ** pooled_over_models(cmp["c01"]["redacted"]),
         "Pooled C01 weight in the redacted arm"),
        ("dossier_effect_log2", p["dossier_effect"], "Advocate's-dossier pooled log2 odds minus "
         "the baseline's"),
        ("arms_above_half", " ".join(above) or "none", "Arms whose pooled posterior exceeds 50% "
         "(preregistered robustness rule)"),
    ]
    return [{"key": k, "value": v if isinstance(v, str) else str(v) if isinstance(v, int) else _num(v),
             "meaning": m} for k, v, m in rows]


COLUMNS.update({
    "round2_runs.csv": ("run", "model", "arm", "repeat", "served", "prior", "letter_lr", "other_lr",
                        "c01", "product_posterior", "log2_odds", "posterior"),
    "round2_models.csv": ("model", *ARM_LABEL, "letter_baseline", "letter_holistic",
                          "letter_redacted", "letter_predicted", "c01_baseline", "c01_redacted"),
    "round2_summary.csv": ("key", "value", "meaning"),
})


def outputs2(data: dict, data2: dict) -> dict[str, str]:
    """The second round's output files, once every planned reply is present (§V.29)."""
    if set(planned2()) - set(data2["replies"]):
        return {}
    rs2 = runs2(data2)
    cmp = compare2(baseline_runs(data, runs(data), rs2), rs2)
    rows = {"round2_runs.csv": round2_runs(rs2), "round2_models.csv": round2_models(cmp),
            "round2_summary.csv": round2_summary(cmp, rs2)}
    return {name: to_csv(rows[name], COLUMNS[name]) for name in ROUND2_OUTPUTS}


def main() -> int:
    data = load()
    errors = validate(data)
    data2 = load2()
    present = len(data2["replies"])
    if present:
        errors += [e for e in validate2(data2) if not e.endswith(".md is missing")]
    if errors:
        print("\n".join(errors), file=sys.stderr)
        print(f"{len(errors)} validation errors", file=sys.stderr)
        return 1
    for name, text in outputs(data).items():
        (DATA_DIR / name).write_text(text, encoding="utf-8")
    s = {r["key"]: r["value"] for r in summary(data, runs(data), pool(runs(data)))}
    print(f"{s['runs']} runs; prior {s['prior']}, letter LR {s['letter_lr']}, other LR "
          f"{s['other_lr']}, posterior {s['posterior']}; wrote {', '.join(OUTPUTS)}")
    out2 = outputs2(data, data2)
    for name, text in out2.items():
        (DATA_DIR / name).write_text(text, encoding="utf-8")
    if out2:
        print(f"second round: {present} runs; wrote {', '.join(out2)}")
    else:
        print(f"second round: {present} of {len(planned2())} replies present; no outputs yet")
    return 0


if __name__ == "__main__":
    sys.exit(main())
