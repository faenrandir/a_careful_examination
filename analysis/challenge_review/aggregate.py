# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib>=3.9"]
#
# [tool.uv]
# exclude-newer = "2026-11-01T00:00:00Z"
# ///
"""Aggregate the blind review (protocol §7; §V.45, §I.17).

    uv run analysis/challenge_review/aggregate.py phase1

Reads the valid replies in static/documents/challenge_review/<phase>/responses/ and the site's
ratings in challenge.toml, and writes to <phase>/: results.csv (one row per question), flags.csv
(every finding, one row per field of each reply that is not "none"), stats.json,
fig_ratings.svg, and figures.sha256 (the hash of the inputs and of every output).
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import statistics
import sys
import tomllib
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
import check  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "static" / "documents" / "challenge_review"
REGISTRY = ROOT / "static" / "documents" / "new_bom_challenge" / "challenge.toml"
SCORE = {"weak": 1, "partial": 2, "adequate": 3, "strong": 4}
LEVELS = ["weak", "partial", "adequate", "strong"]
MODELS = ["opus", "glm", "nemotron", "nemosuper"]
STANCES = ["neutral", "believing", "skeptical"]
CRITERIA = ["parts_answered", "substance", "plausible", "consistent_with_model"]
FLAG_FIELDS = ["facts", "overstated", "understated", "bias", "path_to_strong", "other"]

PAPER, INK, MUTED, RULE = "#fdfcfa", "#191919", "#666666", "#e3e0da"
# One-hue sequential ramp (light to dark) for the ordinal scale.
RAMP = {"weak": "#d6e6f8", "partial": "#9cc3ee", "adequate": "#5a9be5", "strong": "#1f5fae"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "svg.hashsalt": "review",
                     "svg.fonttype": "none", "figure.facecolor": PAPER, "axes.facecolor": PAPER,
                     "savefig.facecolor": PAPER, "text.color": INK, "axes.edgecolor": RULE,
                     "xtick.color": MUTED, "ytick.color": MUTED})


def is_none(v: str) -> bool:
    return re.sub(r"[^a-z ]", "", v.lower()).strip() in {"none", "already strong", "n a", "na", ""}


def load(phase: str) -> list[dict]:
    runs = []
    for md in sorted((OUT / phase / "responses").glob("*.md")):
        if md.name.endswith(".failed.md"):
            continue
        m = re.match(r"^([a-z]+)_([a-z]+)_b(\d+)(?:_r(\d+))?$", md.stem)
        model, role, b = m.group(1), m.group(2), int(m.group(3))
        if role == "factcheck":
            continue
        runs.append({"model": model, "stance": role, "batch": b, "repeat": int(m.group(4) or 1),
                     "stem": md.stem, "reply": check.parse(md.read_text(encoding="utf-8"))})
    return runs


def site_ratings(phase: str) -> dict:
    """The site's ratings as they stood when the phase ran, frozen in <phase>/site_ratings.csv.

    The file is written from challenge.toml when a phase starts, so that later revisions of the
    ratings do not change what the phase's referees are compared with."""
    f = OUT / phase / "site_ratings.csv"
    if not f.exists():
        with f.open("w", newline="") as out:
            w = csv.writer(out)
            w.writerow(["question", "rating"])
            for q in tomllib.loads(REGISTRY.read_text())["question"]:
                w.writerow([q["n"], q["rating"]])
    return {int(r["question"]): {"rating": r["rating"]} for r in csv.DictReader(f.open())}


def digest(phase: str) -> str:
    h = hashlib.sha256()
    files = sorted((OUT / phase / "responses").glob("*.md")) + [OUT / phase / "site_ratings.csv"]
    for f in files:
        if f.name.endswith(".failed.md") or "_factcheck_" in f.name:
            continue
        h.update(f.name.encode() + b"\0" + f.read_bytes() + b"\0")
    return h.hexdigest()


def main(argv: list[str]) -> int:
    phase = argv[0]
    d = OUT / phase
    reg = site_ratings(phase)
    runs = load(phase)
    per_q = defaultdict(list)
    flags = []
    for r in runs:
        for n, q in r["reply"]["questions"].items():
            rating = check.first_word(q.get("rating", ""))
            if rating not in SCORE:
                continue
            row = {"model": r["model"], "stance": r["stance"], "repeat": r["repeat"],
                   "rating": rating,
                   "meets": all(check.first_word(q.get(c, "")) == "yes" for c in CRITERIA)}
            per_q[n].append(row)
            for f in FLAG_FIELDS:
                v = q.get(f, "")
                if v and not is_none(v) and not v.lower().startswith("none available"):
                    flags.append({"question": n, "field": f, "run": r["stem"], "text": v})
    results, scores_all = [], []
    for n in sorted(reg):
        rows = per_q.get(n, [])
        ours = reg[n]["rating"]
        sc = [SCORE[x["rating"]] for x in rows]
        dist = Counter(x["rating"] for x in rows)
        res = {"question": n, "ours": ours, "runs": len(rows),
               **{lvl: dist.get(lvl, 0) for lvl in LEVELS},
               "median": statistics.median(sc) if sc else "",
               "mean": round(statistics.mean(sc), 2) if sc else "",
               "agree": round(sum(x["rating"] == ours for x in rows) / len(rows), 2) if rows else "",
               "diff": round(statistics.mean(sc) - SCORE[ours], 2) if sc else "",
               "meets_criteria": round(sum(x["meets"] for x in rows) / len(rows), 2) if rows else ""}
        for m in MODELS:
            s = [SCORE[x["rating"]] for x in rows if x["model"] == m]
            res[f"mean_{m}"] = round(statistics.mean(s), 2) if s else ""
        for s_ in STANCES:
            s = [SCORE[x["rating"]] for x in rows if x["stance"] == s_]
            res[f"mean_{s_}"] = round(statistics.mean(s), 2) if s else ""
        results.append(res)
        scores_all += [(x["model"], x["stance"], SCORE[x["rating"]] - SCORE[ours]) for x in rows]
    with open(d / "results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(results)
    with open(d / "flags.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["question", "field", "run", "text"], lineterminator="\n")
        w.writeheader()
        w.writerows(sorted(flags, key=lambda x: (x["question"], x["field"], x["run"])))
    general = Counter()
    for r in runs:
        g = r["reply"]["general"]
        for k in ("comprehensive", "consistent"):
            general[f"{k}_{check.first_word(g.get(k, ''))}"] += 1
    by = lambda key: {k: round(statistics.mean(v), 2) for k, v in  # noqa: E731
                      sorted(_group(scores_all, key).items())}
    rated = [x for x in results if x["runs"]]
    stats = {
        "phase": phase, "valid_runs": len(runs), "ratings": sum(x["runs"] for x in results),
        "questions_rated": len(rated),
        "agreement": round(sum(x["agree"] * x["runs"] for x in rated)
                           / max(1, sum(x["runs"] for x in rated)), 3),
        "mean_diff": round(statistics.mean(d_ for *_, d_ in scores_all), 3) if scores_all else None,
        "mean_diff_by_model": by(0), "mean_diff_by_stance": by(1),
        "questions_panel_median_below_ours": [x["question"] for x in rated
                                              if x["median"] < SCORE[x["ours"]]],
        "questions_panel_median_above_ours": [x["question"] for x in rated
                                              if x["median"] > SCORE[x["ours"]]],
        "meets_criteria_share": round(statistics.mean(x["meets_criteria"] for x in rated), 3)
        if rated else None,
        "general": dict(sorted(general.items())), "flags": len(flags),
    }
    outs = ["results.csv", "flags.csv", "stats.json", "fig_ratings.svg"]
    if any(r["repeat"] > 1 for r in runs):
        var_rows, pooled = variance_split(per_q, sorted(reg))
        with open(d / "variance.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(var_rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(var_rows)
        stats["variance_share_pooled"] = pooled
        outs.append("variance.csv")
    (d / "stats.json").write_text(json.dumps(stats, indent=1) + "\n")
    dg = digest(phase)
    figure(results, d / "fig_ratings.svg", dg)
    (d / "figures.sha256").write_text(
        f"input {dg}\n" + "".join(f"{hashlib.sha256((d / o).read_bytes()).hexdigest()}  {o}\n"
                                  for o in outs))
    print(json.dumps({k: v for k, v in stats.items() if k != "general"}, indent=1))
    return 0


VAR_PARTS = ("model", "stance", "interaction", "residual")


def variance_split(per_q: dict, questions: list[int]) -> tuple[list[dict], dict]:
    """Protocol §7, phase 3: for each question, the sums of squares of the scores split into
    model, stance, model x stance, and residual parts (two-way layout with repeats). Only
    models with two scored repeats in every stance cell enter, so the layout is balanced."""
    rows, totals = [], dict.fromkeys(VAR_PARTS + ("total",), 0.0)
    for n in questions:
        cells = defaultdict(list)
        for x in per_q.get(n, []):
            if x["repeat"] <= 2:
                cells[(x["model"], x["stance"])].append(SCORE[x["rating"]])
        models = [m for m in MODELS if all(len(cells[(m, st)]) == 2 for st in STANCES)]
        row = {"question": n, "models": " ".join(models)}
        if len(models) < 2:
            rows.append({**row, **{f"ss_{k}": "" for k in VAR_PARTS + ("total",)},
                         **{f"share_{k}": "" for k in VAR_PARTS}})
            continue
        ys = [(m, st, y) for m in models for st in STANCES for y in cells[(m, st)]]
        grand = statistics.mean(y for *_, y in ys)
        mm = {m: statistics.mean(y for m2, _, y in ys if m2 == m) for m in models}
        sm = {st: statistics.mean(y for _, s2, y in ys if s2 == st) for st in STANCES}
        cm = {(m, st): statistics.mean(cells[(m, st)]) for m in models for st in STANCES}
        ss = {"model": sum((mm[m] - grand) ** 2 for m, _, _ in ys),
              "stance": sum((sm[st] - grand) ** 2 for _, st, _ in ys),
              "interaction": sum((cm[(m, st)] - mm[m] - sm[st] + grand) ** 2 for m, st, _ in ys),
              "residual": sum((y - cm[(m, st)]) ** 2 for m, st, y in ys),
              "total": sum((y - grand) ** 2 for *_, y in ys)}
        for k in totals:
            totals[k] += ss[k]
        row.update({f"ss_{k}": round(v, 4) for k, v in ss.items()})
        row.update({f"share_{k}": round(ss[k] / ss["total"], 3) if ss["total"] else ""
                    for k in VAR_PARTS})
        rows.append(row)
    pooled = {k: round(totals[k] / totals["total"], 3) if totals["total"] else None
              for k in VAR_PARTS}
    return rows, pooled


def _group(rows, i):
    g = defaultdict(list)
    for r in rows:
        g[r[i]].append(r[2])
    return g


def figure(results: list[dict], path: Path, dg: str) -> None:
    fig, ax = plt.subplots(figsize=(6.4, 9.2))
    for i, r in enumerate(results):
        y = len(results) - i
        left = 0
        total = max(1, r["runs"])
        for lvl in LEVELS:
            w = r[lvl] / total
            if w:
                ax.barh(y, w, left=left, height=0.78, color=RAMP[lvl], edgecolor=PAPER, lw=1)
            left += w
        ax.text(1.02, y, r["ours"], va="center", fontsize=7, color=INK)
    ax.set_yticks(range(len(results), 0, -1))
    ax.set_yticklabels([f"Q{r['question']}" for r in results], fontsize=6.5)
    ax.set_xlim(0, 1)
    ax.set_ylim(0.4, len(results) + 1.6)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
    ax.set_xticklabels(["0", "25%", "50%", "75%", "100%"])
    ax.set_xlabel("Share of referee runs giving each rating")
    ax.text(1.02, len(results) + 1.0, "Site's\nrating", fontsize=7, color=MUTED, va="center")
    handles = [plt.Rectangle((0, 0), 1, 1, color=RAMP[lvl]) for lvl in LEVELS]
    ax.legend(handles, LEVELS, ncol=4, loc="upper left", bbox_to_anchor=(0, 1.035),
              frameon=False, fontsize=7.5)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.subplots_adjust(left=0.08, right=0.86, top=0.95, bottom=0.06)
    fig.savefig(path, format="svg", metadata={"Date": None, "Creator": None})
    plt.close(fig)
    text = re.sub(r"<!-- input-sha256: [0-9a-f]+ -->\n", "", path.read_text())
    path.write_text(text.replace("<svg ", f"<!-- input-sha256: {dg} -->\n<svg ", 1))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
