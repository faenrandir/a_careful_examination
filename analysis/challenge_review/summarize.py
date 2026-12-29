"""Summarize the blind review across its rounds (§V.45; analysis standard §V.49-§V.56).

    bash analysis/challenge_review/all.sh      # aggregate.py for each round, then this script

Reads, under static/documents/challenge_review/, the replies and frozen site ratings of each
round (through aggregate.py's loaders), each round's stats.json and flags.csv, and the
hand-made triage files of phase 1 and phase 3. Writes:

summary.json                 the counts the page quotes that no round's stats.json holds.
tables/triage.md             phase 3 flags by kind, with the verdicts of their triage.
tables/recheck_q18.md        Opus 5.5's ratings of question 18 in phase 3 and each recheck round.
tables/recheck7.md           the answers whose median rating in recheck7 (all 50, after the
                             2026-12-28 revisions) differs from the site's rating or from phase 3.
tables/recheck8.md           the same for recheck8 (batches 2, 4, 6, 7, 8, after the revisions
                             of the seven answers whose Opus median fell in recheck7).
outputs.sha256               the hash of every output.

The triage verdicts are judgments recorded by hand in the triage files; this script only counts
them, after mapping each verdict to one of the classes in VERDICT_CLASSES.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import aggregate  # noqa: E402
import check  # noqa: E402

OUT = aggregate.OUT
SCORE, LEVELS = aggregate.SCORE, aggregate.LEVELS
RECHECKS = [f"recheck{i}" for i in range(1, 7)]
Q18 = 18
SPLIT_QUESTIONS = [7, 34]

# Kinds of flag, in the order of the table, with the field in flags.csv and the triage file.
KINDS = [("facts", "Factual concerns", "triage.csv"),
         ("overstated", "Overstatements", "triage_overstated.csv"),
         ("understated", "Understatements", "triage_understated.csv"),
         ("bias", "Charges of bias", "triage_bias.csv"),
         ("other", "Other suggestions", "triage_other.csv"),
         ("path_to_strong", "What would make an answer strong", "triage_path_to_strong.csv")]
VERDICT_CLASSES = ["confirmed", "already addressed", "not adopted", "rejected", "not verified",
                   "deferred", "no bias found"]
CLASS_LABELS = {"confirmed": "Confirmed in whole or in part", "already addressed": "Already addressed",
                "not adopted": "Not adopted", "rejected": "Rejected", "not verified": "Not verified",
                "deferred": "Deferred", "no bias found": "No bias found"}


def verdict_class(v: str) -> str:
    v = v.strip().lower()
    if v.startswith(("confirmed", "partly")):
        return "confirmed"
    if v.startswith("rejected"):
        return "rejected"
    if v.startswith(("resolved", "already")):
        return "already addressed"
    if v.startswith(("not adopted", "not acted on", "not changed")):
        return "not adopted"
    if v.startswith(("not verified", "no change (unverified)")):
        return "not verified"
    if v in ("deferred", "no bias found"):
        return v
    raise ValueError(f"unmapped verdict {v!r}")


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def ratings(phase: str, question: int) -> list[dict]:
    """Every valid rating of one question in one round, with its model and stance."""
    out = []
    for r in aggregate.load(phase):
        q = r["reply"]["questions"].get(question)
        if q is None:
            continue
        rating = check.first_word(q.get("rating", ""))
        if rating in SCORE:
            out.append({"model": r["model"], "stance": r["stance"], "rating": rating})
    return out


def median_label(m: float) -> str:
    return LEVELS[int(m) - 1] if m == int(m) else "between"


def triage_summary(flags: list[dict]) -> dict:
    by_field = Counter(x["field"] for x in flags)
    out = {}
    for field, _, fname in KINDS:
        rows = read_csv(OUT / "phase3" / fname)
        classes = Counter(verdict_class(r["verdict"]) for r in rows)
        out[field] = {"flags": by_field[field], "findings": len(rows),
                      **{c: classes.get(c, 0) for c in VERDICT_CLASSES}}
    bias = [x["text"] for x in flags if x["field"] == "bias"]
    out["bias"]["flags_beginning_none"] = sum(bool(re.match(r"(?i)^[\s\-*]*none\b", t)) for t in bias)
    return out


def table_triage(tri: dict) -> str:
    cols = [c for c in VERDICT_CLASSES if any(tri[f][c] for f, _, _ in KINDS)]
    lines = ["| Kind of flag | Flags | Findings | " + " | ".join(CLASS_LABELS[c] for c in cols) + " |",
             "|---|---|---|" + "---|" * len(cols)]
    for field, label, _ in KINDS:
        t = tri[field]
        lines.append(f"| {label} | {t['flags']} | {t['findings']} | " + " | ".join(str(t[c]) for c in cols) + " |")
    tot = {k: sum(tri[f][k] for f, _, _ in KINDS) for k in ["flags", "findings", *cols]}
    lines.append(f"| **All** | **{tot['flags']}** | **{tot['findings']}** | "
                 + " | ".join(f"**{tot[c]}**" for c in cols) + " |")
    return "\n".join(lines)


def q18_rounds() -> list[dict]:
    rows = []
    for phase in ["phase3", *RECHECKS]:
        opus = [SCORE[x["rating"]] for x in ratings(phase, Q18) if x["model"] == "opus"]
        dist = Counter(opus)
        m = statistics.median(opus)
        rows.append({"round": phase, "runs": len(opus), "partial": dist[2], "adequate": dist[3],
                     "other": len(opus) - dist[2] - dist[3], "mean": round(statistics.mean(opus), 2),
                     "median": m, "median_label": median_label(m)})
    return rows


def table_q18(rows: list[dict]) -> str:
    lines = ["| Round | Partial | Adequate | Opus mean | Opus median |", "|---|---|---|---|---|"]
    for r in rows:
        name = "Phase 3 (Opus runs only)" if r["round"] == "phase3" else f"`{r['round']}`"
        if r["round"] != "phase3" and r["runs"] != 6:
            name += f" ({r['runs']} runs)"
        lines.append(f"| {name} | {r['partial']} | {r['adequate']} | {r['mean']:.2f} | {r['median_label']} |")
    return "\n".join(lines)


# The answers revised between a recheck round and the round before it, from the commit that
# revised them (cecbcec75, for recheck8).
REVISED_BEFORE = {"recheck8": [6, 17, 19, 26, 30, 35, 38]}


def recheck_summary(rnd: str, prev: str | None = None) -> tuple[dict, str]:
    """Each answer's median in a full recheck round, by model and pooled, against the site and
    phase 3; with prev, Opus's median is also compared with its median in that earlier round."""
    site = aggregate.site_ratings(rnd)
    res3 = {int(r["question"]): r for r in read_csv(OUT / "phase3" / "results.csv")}
    runs = aggregate.load(rnd)
    rows, counts = [], Counter()
    for n in sorted(site):
        rs = ratings(rnd, n)
        if not rs:
            continue
        pooled = statistics.median(SCORE[x["rating"]] for x in rs)
        by = {m: statistics.median(SCORE[x["rating"]] for x in rs if x["model"] == m)
              for m in sorted({x["model"] for x in rs})}
        ours, p3 = SCORE[site[n]["rating"]], float(res3[n]["median"])
        rel = "equal" if pooled == ours else ("below" if pooled < ours else "above")
        counts[rel] += 1
        counts["vs_phase3_" + ("same" if pooled == p3 else ("lower" if pooled < p3 else "higher"))] += 1
        if pooled != ours or pooled != p3:
            rows.append(f"| {n} | {site[n]['rating']} | {median_label(p3)} | {median_label(pooled)} | "
                        + " | ".join(median_label(by.get(m, 0)) if m in by else "—" for m in ("opus", "nemosuper"))
                        + f" | {len(rs)} |")
    opus = {"same": [], "lower": [], "higher": []}
    prev_cmp = {"same": [], "lower": [], "higher": []}
    o3, o7 = [], []
    for n in sorted(site):
        a = [SCORE[x["rating"]] for x in ratings("phase3", n) if x["model"] == "opus"]
        b = [SCORE[x["rating"]] for x in ratings(rnd, n) if x["model"] == "opus"]
        if not a or not b:
            continue
        o3 += a
        o7 += b
        ma, mb = statistics.median(a), statistics.median(b)
        opus["same" if ma == mb else ("lower" if mb < ma else "higher")].append(n)
        if prev:
            c = [SCORE[x["rating"]] for x in ratings(prev, n) if x["model"] == "opus"]
            if c:
                mc = statistics.median(c)
                prev_cmp["same" if mc == mb else ("lower" if mb < mc else "higher")].append(n)
    summ = {"runs_by_model": dict(sorted(Counter(r["model"] for r in runs).items())),
            "questions": sum(counts[k] for k in ("equal", "below", "above")),
            "median_equal_site": counts["equal"], "median_below_site": counts["below"],
            "median_above_site": counts["above"], "vs_phase3_same": counts["vs_phase3_same"],
            "vs_phase3_lower": counts["vs_phase3_lower"], "vs_phase3_higher": counts["vs_phase3_higher"],
            "opus_vs_phase3": {k: len(v) for k, v in opus.items()},
            "opus_lower_questions": opus["lower"], "opus_higher_questions": opus["higher"],
            "opus_mean_phase3": round(statistics.mean(o3), 2), f"opus_mean_{rnd}": round(statistics.mean(o7), 2),
            "nemosuper_adequate_share": round(sum(x["rating"] == "adequate" for n in site for x in ratings(rnd, n)
                                                  if x["model"] == "nemosuper") / max(1, sum(1 for n in site for x in ratings(rnd, n) if x["model"] == "nemosuper")), 2)}
    if prev:
        # Change in each answer's summed Opus score (six runs) since the earlier round, split into
        # the answers revised between the rounds and those left unchanged, as a measure of the
        # variation between repeats.
        delta = {}
        for n in sorted(site):
            a = [SCORE[x["rating"]] for x in ratings(prev, n) if x["model"] == "opus"]
            b = [SCORE[x["rating"]] for x in ratings(rnd, n) if x["model"] == "opus"]
            if a and b:
                delta[n] = sum(b) - sum(a)
        rev = REVISED_BEFORE.get(rnd, [])
        unchanged = [d for n, d in delta.items() if n not in rev]
        summ["revised_questions"] = rev
        summ["opus_score_change_revised"] = {str(n): delta[n] for n in rev if n in delta}
        summ["opus_score_change_unchanged_range"] = [min(unchanged), max(unchanged)] if unchanged else []
        summ["opus_score_change_unchanged_nonzero"] = sum(d != 0 for d in unchanged)
        summ["opus_score_change_unchanged_count"] = len(unchanged)
        summ[f"opus_mean_{prev}_same_questions"] = round(statistics.mean(
            SCORE[x["rating"]] for n in delta for x in ratings(prev, n) if x["model"] == "opus"), 2)
        summ[f"opus_vs_{prev}"] = {k: len(v) for k, v in prev_cmp.items()}
        summ[f"opus_lower_than_{prev}"] = prev_cmp["lower"]
        summ[f"opus_higher_than_{prev}"] = prev_cmp["higher"]
    table = (f"| Question | Site | Phase 3 median | {rnd.capitalize()} median | Opus 5.5 | Nemotron 3.5 Super VL | Runs |\n"
             "|---|---|---|---|---|---|---|\n" + "\n".join(rows))
    return summ, table


def main() -> int:
    p1, p3 = (json.loads((OUT / p / "stats.json").read_text()) for p in ("phase1", "phase3"))
    s1, s3 = (aggregate.site_ratings(p) for p in ("phase1", "phase3"))
    runs1, runs3 = aggregate.load("phase1"), aggregate.load("phase3")
    flags3 = read_csv(OUT / "phase3" / "flags.csv")
    tri = triage_summary(flags3)
    triage1 = Counter(verdict_class(r["verdict"]) for r in read_csv(OUT / "phase1" / "triage.csv"))
    lowered = sorted(n for n in s1 if s1[n]["rating"] == "strong" and s3[n]["rating"] == "adequate")
    q18_p3 = ratings("phase3", Q18)
    q18_r6 = ratings("recheck6", Q18)
    rounds = q18_rounds()
    first_five = [r for r in rounds if r["round"] in RECHECKS[:5]]
    res3 = {int(r["question"]): r for r in read_csv(OUT / "phase3" / "results.csv")}
    summary = {
        "phase1": {
            "runs_by_model": dict(sorted(Counter(r["model"] for r in runs1).items())),
            "questions_median_below_site": len(p1["questions_panel_median_below_ours"]),
            "triage": dict(triage1), "triage_findings": sum(triage1.values()),
            "ratings_lowered_strong_to_adequate": len(lowered), "lowered_questions": lowered,
        },
        "phase3": {
            "models": len({r["model"] for r in runs3}),
            "runs_per_question": round(p3["ratings"] / p3["questions_rated"]),
            "questions_median_equal_site": p3["questions_rated"]
            - len(p3["questions_panel_median_below_ours"]) - len(p3["questions_panel_median_above_ours"]),
            "general_share": {k: round(v / p3["valid_runs"], 3) for k, v in p3["general"].items()},
            "split_questions": {str(n): {"strong": int(res3[n]["strong"]), "adequate": int(res3[n]["adequate"])}
                                for n in SPLIT_QUESTIONS},
            "q18_by_model": {m: dict(Counter(x["rating"] for x in q18_p3 if x["model"] == m))
                             for m in sorted({x["model"] for x in q18_p3})},
            "q18_opus_glm_partial": sum(x["model"] in ("opus", "glm") and x["rating"] == "partial" for x in q18_p3),
            "q18_opus_glm_runs": sum(x["model"] in ("opus", "glm") for x in q18_p3),
        },
        "triage": tri,
        "q18": {
            "rounds": rounds,
            "first_five_partial": sum(r["partial"] for r in first_five),
            "first_five_runs": sum(r["runs"] for r in first_five),
            "first_five_median_below_adequate": sum(r["median"] < 3 for r in first_five),
            "first_five_mean_range": [min(r["mean"] for r in first_five[1:]), max(r["mean"] for r in first_five[1:])],
            "recheck6_runs": len(q18_r6),
            "recheck6_median": statistics.median(SCORE[x["rating"]] for x in q18_r6),
            "recheck6_by_model": {m: {**dict(Counter(x["rating"] for x in q18_r6 if x["model"] == m)),
                                      "mean": round(statistics.mean(SCORE[x["rating"]] for x in q18_r6
                                                                    if x["model"] == m), 2)}
                                  for m in sorted({x["model"] for x in q18_r6})},
            "recheck6_opus_believing_partial": sum(x["model"] == "opus" and x["stance"] == "believing"
                                                   and x["rating"] == "partial" for x in q18_r6),
            "recheck6_opus_believing_runs": sum(x["model"] == "opus" and x["stance"] == "believing" for x in q18_r6),
        },
    }
    outs = ["summary.json", "tables/triage.md", "tables/recheck_q18.md"]
    for rnd, prev in (("recheck7", None), ("recheck8", "recheck7")):
        if (OUT / rnd / "responses").exists():
            summary[rnd], tab = recheck_summary(rnd, prev)
            (OUT / "tables").mkdir(exist_ok=True)
            (OUT / "tables" / f"{rnd}.md").write_text(tab + "\n", encoding="utf-8")
            outs.append(f"tables/{rnd}.md")
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    (OUT / "tables").mkdir(exist_ok=True)
    (OUT / "tables" / "triage.md").write_text(table_triage(tri) + "\n", encoding="utf-8")
    (OUT / "tables" / "recheck_q18.md").write_text(table_q18(rounds) + "\n", encoding="utf-8")
    (OUT / "outputs.sha256").write_text("".join(
        f"{hashlib.sha256((OUT / o).read_bytes()).hexdigest()}  {o}\n" for o in outs), encoding="utf-8")
    print(f"wrote {len(outs)} outputs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
