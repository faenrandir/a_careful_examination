"""Rate how familiar each doctrine of the theology catalogue is to a present-day reader (§T.39).

    python3 analysis/bom_theology/surprise.py packets          # write the frozen prompts
    python3 analysis/bom_theology/surprise.py run sonnet 3 1   # batch 3, repeat 1, on one model
    python3 analysis/bom_theology/surprise.py batch nemosuper  # every missing run of one model
    python3 analysis/bom_theology/surprise.py tally            # surprise.csv and surprise.json

The construct: how unexpected the teaching is to a present-day American adult who knows
mainstream Christianity (Catholic, mainline and evangelical Protestant) but is not a Latter-day
Saint. Each referee sees only the doctrine's statement, not its grade, sources, or verses, and
gives two ratings:

F  familiarity today, 1 to 5, on the anchored scale in FAMILIARITY;
L  whether such a reader would take the teaching for a distinctively Latter-day Saint one: yes,
   partly, or no.

The prompt gives six anchor teachings, none of them in the catalogue, with fixed answers. The
doctrines go in batches of 40, in an order shuffled with a fixed seed. Two models rate every
batch twice: Claude Sonnet 5.5 through `claude -p` (the challenge review's Claude route, with
the model changed; bwv549 asked for Sonnet in place of Opus on 2026-12-29) and NVIDIA Nemotron 3.5
Super VL through OpenRouter's free tier. Replies are saved under review/surprise/.

tally writes review/surprise.csv (one row per doctrine: each model's two ratings as "F L", the median F, and L:
yes or no when more than half the runs say so, otherwise partly) and review/surprise.json (agreement: Krippendorff's alpha, ordinal, for F over all
runs and between the two models' medians). The surprise label itself is derived from F, L and the
grade by build.py.
"""

from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import random
import re
import statistics
import sys
import tempfile
import tomllib
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "analysis" / "challenge_review"))
import run_review as rr  # noqa: E402  (opus_turn, free_turn: the challenge review's routes)

DATA = ROOT / "static" / "documents" / "bom_theology"
OUT = DATA / "review" / "surprise"
SEED, BATCH, REPEATS = 20261229, 40, 2
MODELS = ("sonnet", "nemosuper")
SONNET = "claude-sonnet-5-5"

FAMILIARITY = """5 = taught in most present-day churches and widely known to churchgoers.
4 = widely known, and still argued between churches or traditions today.
3 = known to theologically literate Christians, but seldom preached or discussed today.
2 = obscure today: found mainly in historical theology or in small groups.
1 = unknown to present-day Christians outside Latter-day Saint teaching, or contrary to every mainstream tradition."""

ANCHORS = """- Christ died for the sins of the world. | 5 | no
- Infants should be baptized. | 4 | no
- Souls are purified in purgatory before entering heaven. | 4 | no
- The Sabbath should be kept on Saturday, the seventh day. | 2 | no
- The living may be baptized on behalf of the dead. | 1 | yes
- God the Father has a body of flesh and bones. | 1 | yes"""

PROMPT = """You are helping to describe how a set of religious teachings would strike a present-day reader. The reader is an American adult today who knows mainstream Christianity (Catholic, mainline Protestant, and evangelical) reasonably well but is not a Latter-day Saint.

For each teaching below, give two ratings.

F. How familiar the teaching is to that reader today:
{familiarity}

L. Would that reader take the teaching for a distinctively Latter-day Saint (Mormon) teaching? yes, partly, or no.

Rate the teaching itself, not its wording. Where a teaching names people or places from the Book of Mormon (Nephites, Lamanites, Lehi, Zarahemla), rate the general idea it expresses, for example "a branch of Israel was led to America" or "a righteous people built a temple like Solomon's". Judge only how the teaching stands today, not whether it is true or how old it is.

Examples, with their ratings (teaching | F | L):
{anchors}

Reply with exactly one line per teaching and nothing else, in this form:
id | F | L

{entries}"""

LINE = re.compile(r"^\W*([a-z0-9][a-z0-9_-]*)\s*\|\s*([1-5])\s*\|\s*(yes|partly|no)\b", re.I)
# One Nemotron reply wrote some ids with underscores for hyphens; the ids have no underscores, so
# the two are read as one.


def catalogue() -> list[dict]:
    return tomllib.loads((DATA / "catalogue.toml").read_text(encoding="utf-8"))["doctrine"]


def packets() -> int:
    cat = catalogue()
    order = [d["id"] for d in cat]
    random.Random(SEED).shuffle(order)
    byid = {d["id"]: d for d in cat}
    (OUT / "prompts").mkdir(parents=True, exist_ok=True)
    sums = []
    for n in range(0, len(order), BATCH):
        entries = "\n".join(f"{i} | {byid[i]['statement']}" for i in order[n:n + BATCH])
        name = f"surprise_{n // BATCH + 1:02d}.md"
        text = PROMPT.format(familiarity=FAMILIARITY, anchors=ANCHORS, entries=entries)
        (OUT / "prompts" / name).write_text(text, encoding="utf-8")
        sums.append(f"{hashlib.sha256(text.encode()).hexdigest()}  {name}")
    (OUT / "prompts.sha256").write_text("\n".join(sums) + "\n", encoding="utf-8")
    print(f"{len(sums)} batches of up to {BATCH}")
    return 0


def run(model: str, batch: int, rep: int) -> int:
    prompt = (OUT / "prompts" / f"surprise_{batch:02d}.md").read_text(encoding="utf-8")
    md = OUT / "responses" / f"{model}_b{batch:02d}_r{rep}.md"
    if md.exists():
        return 0
    md.parent.mkdir(parents=True, exist_ok=True)
    record = {"model": model, "batch": batch, "repeat": rep, "date": dt.date.today().isoformat(),
              "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(), "exchanges": []}
    if model == "sonnet":
        rr.OPUS = SONNET  # claude_cmd reads the model id from this name
        with tempfile.TemporaryDirectory() as tmp:
            text = rr.opus_turn(prompt, "neutral", Path(tmp), record)
    else:
        text = rr.free_turn(model, [{"role": "user", "content": prompt}], record)
    md.write_text(text.strip() + "\n", encoding="utf-8")
    md.with_suffix(".json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {md.name}", flush=True)
    return 0


def batch(model: str) -> int:
    n = len(list((OUT / "prompts").glob("surprise_*.md")))
    for rep in range(1, REPEATS + 1):
        for b in range(1, n + 1):
            run(model, b, rep)
    return 0


def alpha_ordinal(units: list[list[int]]) -> float:
    """Krippendorff's alpha, ordinal metric, for units each rated by two or more raters."""
    values = sorted({v for u in units for v in u})
    o = Counter()
    for u in units:
        m = len(u)
        if m < 2:
            continue
        for i, a in enumerate(u):
            for j, b in enumerate(u):
                if i != j:
                    o[(a, b)] += 1 / (m - 1)
    n_c = Counter()
    for (a, _), w in o.items():
        n_c[a] += w
    total = sum(n_c.values())

    def delta(c: int, k: int) -> float:
        lo, hi = sorted((c, k))
        s = sum(n_c[g] for g in values if lo <= g <= hi) - (n_c[lo] + n_c[hi]) / 2
        return s * s

    d_o = sum(w * delta(a, b) for (a, b), w in o.items())
    d_e = sum(n_c[c] * n_c[k] * delta(c, k) for c in values for k in values) / (total - 1)
    return 1 - d_o / d_e if d_e else 1.0


def tally() -> int:
    ids = [d["id"] for d in catalogue()]
    runs: dict[str, dict[str, tuple[int, str]]] = {}
    for md in sorted((OUT / "responses").glob("*.md")):
        got = {}
        for line in md.read_text(encoding="utf-8").splitlines():
            m = LINE.match(line.strip())
            if m and m.group(1).replace("_", "-") in ids:
                got[m.group(1).replace("_", "-")] = (int(m.group(2)), m.group(3).lower())
        runs[md.stem] = got
    names = sorted(runs)
    rows, units, pairs = [], [], []
    for i in ids:
        fs = {r: runs[r][i] for r in names if i in runs[r]}
        f_all = [v[0] for v in fs.values()]
        ls = Counter(v[1] for v in fs.values())
        half = len(fs) / 2
        l_major = "yes" if ls["yes"] > half else "no" if ls["no"] > half else "partly" if fs else ""
        by_model = {m: [v[0] for r, v in fs.items() if r.startswith(m)] for m in MODELS}
        units.append(f_all)
        if all(by_model.values()):
            pairs.append([round(statistics.median(by_model[m]) + 0.01) for m in MODELS])
        rows.append({"id": i, "runs": len(fs), "f_median": float(statistics.median(f_all)) if f_all else "",
                     "f_min": min(f_all, default=""), "f_max": max(f_all, default=""),
                     "l_majority": l_major,
                     **{f"f_{m}": float(statistics.median(by_model[m])) if by_model[m] else "" for m in MODELS},
                     **{f"{m}_r{k}": next((f"{v[0]} {v[1]}" for r, v in fs.items()
                                           if r.startswith(m + "_") and r.endswith(f"_r{k}")), "")
                        for m in MODELS for k in range(1, REPEATS + 1)}})
    with open(DATA / "review" / "surprise.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    missing = [r["id"] for r in rows if r["runs"] < len(MODELS) * REPEATS]
    summ = {"runs": len(names), "doctrines": len(ids), "fully_rated": len(ids) - len(missing),
            "alpha_all_runs": round(alpha_ordinal(units), 3),
            "alpha_between_models": round(alpha_ordinal(pairs), 3),
            "f_median_counts": dict(sorted(Counter(str(r["f_median"]) for r in rows).items())),
            "l_counts": dict(Counter(r["l_majority"] for r in rows))}
    (DATA / "review" / "surprise.json").write_text(json.dumps(summ, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summ))
    if missing:
        print(f"{len(missing)} doctrines lack a rating in some run: {missing[:10]}", file=sys.stderr)
    return 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["packets"]:
        return packets()
    if argv[:1] == ["run"] and len(argv) == 4:
        return run(argv[1], int(argv[2]), int(argv[3]))
    if argv[:1] == ["batch"] and len(argv) == 2:
        return batch(argv[1])
    if argv[:1] == ["tally"]:
        return tally()
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
