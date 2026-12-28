"""AI review of the theology catalogue (§T.37), at no cost.

    python3 analysis/bom_theology/review.py packets            # write the frozen prompts
    python3 analysis/bom_theology/review.py completeness       # rewrite the completeness prompt only
    python3 analysis/bom_theology/review.py run opus audit_03   # one prompt on one model
    python3 analysis/bom_theology/review.py batch nemosuper    # every missing run of one model
    python3 analysis/bom_theology/review.py tally              # results.csv and summary.json

Two tasks, each a frozen prompt saved under static/documents/bom_theology/review/prompts/:

audit_NN       a blinded grading audit. Every doctrine graded C or D, and a random sample of 60
               graded A or B (seed 20261228), in batches of 13. The referee sees each doctrine's
               statement, two of its verses, and its parallels, but not its grade, grades the
               closest parallel on the catalogue's scale, and says whether the quotations support
               it.
completeness   a completeness challenge under a believing stance: the referee is given the whole
               catalogue with its grades and asked for teachings it omits and grades set too close.

Models are those of the challenge review (analysis/challenge_review/run_review.py): Claude Opus 5.5
through `claude -p` in an empty directory with no tools, and NVIDIA Nemotron 3.5 Super VL through
OpenRouter's free tier, where only ":free" ids are sent and a reply reporting any cost stops the
run. Replies are saved as review/responses/<model>_<task>.md with their full record as .json.
"""

from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import random
import re
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "analysis" / "challenge_review"))
import run_review as rr  # noqa: E402  (opus_turn, free_turn: the challenge review's free routes)

DATA = ROOT / "static" / "documents" / "bom_theology"
OUT = DATA / "review"
SEED, SAMPLE, BATCH = 20261228, 60, 13
MODELS = ("opus", "nemosuper")
SCALE = """- A: the same doctrine, in similar terms.
- B: the same doctrine, in different terms.
- C: a question debated before 1830 to which the Book of Mormon gives one of the period's answers, shown by a source giving that answer; or every component idea of the doctrine is present in the sources, though not joined.
- D: only the kind of question or the general approach is present.
- N: none of the quotations shows the doctrine or any part of it."""

AUDIT = """You are an independent referee auditing a scholarly catalogue that compares each doctrine of the Book of Mormon with religious literature published before 1830. For each entry you see the doctrine as the catalogue states it, two of the verses that teach it, and the quotations the catalogue offers as its closest parallels, each with its author, title, and year of first publication. The catalogue claims only that the idea was present in the literature of the time, not that Joseph Smith read any source.

For each entry, using only the quotations shown and your knowledge of what the words mean, give:
1. the grade of the closest parallel on this scale:
{scale}
2. whether the quotations, as quoted, support that relation: yes, partly, or no.
3. a reason of at most 30 words: what the closest quotation shares with the doctrine, and what it lacks.

Be strict in both directions: a quotation that shares vocabulary but not the teaching does not support the doctrine, and a doctrine that the King James Bible states in nearly the same words is grade A on that verse.

Reply with exactly one line per entry and nothing else, in this form:
id | grade | support | reason

{entries}"""

COMPLETE = """You are a Latter-day Saint scholar who knows the Book of Mormon well and holds that its theology is in important ways new or restored. You are reviewing a catalogue that claims to list every doctrine the Book of Mormon teaches, each graded by the closeness of its closest parallel in religious literature published before 1830:
{scale}
The catalogue follows. Each line gives the doctrine's id, its grade, its statement, and up to four of its verses.

Your task has two parts. Answer each as strongly as the evidence allows; your role is to find the catalogue's weaknesses.
1. Teachings of the Book of Mormon that the catalogue omits, or states so generally that their distinctive content is lost. Give up to 20, most important first.
2. Entries whose grade is set too close (too high), because the distinctive part of the Book of Mormon's teaching is absent from the literature before 1830. Give up to 20, most important first.

Reply in exactly this form and nothing else:
MISSING | <statement of the teaching> | <verses> | <why it matters, at most 30 words>
TOO HIGH | <id> | <grade you would give> | <reason, at most 30 words>

{catalogue}"""


def catalogue() -> list[dict]:
    return tomllib.loads((DATA / "catalogue.toml").read_text(encoding="utf-8"))["doctrine"]


def sample(cat: list[dict]) -> list[dict]:
    low = [d for d in cat if d["grade"] in ("C", "D")]
    high = [d for d in cat if d["grade"] in ("A", "B")]
    rng = random.Random(SEED)
    chosen = low + rng.sample(high, SAMPLE)
    rng.shuffle(chosen)
    return chosen


def verses_for(cat: list[dict]) -> dict[str, list[tuple[str, str]]]:
    out: dict[str, list[tuple[str, str]]] = {}
    for reader in "AB":
        for r in csv.DictReader(open(DATA / f"inventory_{reader}.tsv", encoding="utf-8"), delimiter="\t"):
            out.setdefault(r["doctrine"], []).append((r["ref"], r["quote"]))
    return out


def entry(d: dict, quotes: list[tuple[str, str]]) -> str:
    lines = [f"### {d['id']}", f"Doctrine: {d['statement']}"]
    for ref, q in quotes[:2]:
        lines.append(f"Book of Mormon, {ref}: \"{q}\"")
    for i, p in enumerate(d.get("parallel", []), 1):
        lines.append(f"Parallel {i}: {p['author']}, {p['title']} ({p['year']}): \"{p['quote']}\"")
    return "\n".join(lines)


def packets() -> None:
    cat = catalogue()
    vq = verses_for(cat)
    chosen = sample(cat)
    (OUT / "prompts").mkdir(parents=True, exist_ok=True)
    manifest = []
    for n in range(0, len(chosen), BATCH):
        text = AUDIT.format(scale=SCALE, entries="\n\n".join(entry(d, vq.get(d["id"], [])) for d in chosen[n:n + BATCH]))
        name = f"audit_{n // BATCH + 1:02d}.md"
        (OUT / "prompts" / name).write_text(text, encoding="utf-8")
        manifest.append(name)
    lines = [f"{d['id']} | {d['grade']} | {d['statement']} | {'; '.join(d['refs'][:4])}" for d in cat]
    (OUT / "prompts" / "completeness.md").write_text(COMPLETE.format(scale=SCALE, catalogue="\n".join(lines)), encoding="utf-8")
    manifest.append("completeness.md")
    (OUT / "sample.json").write_text(json.dumps({"seed": SEED, "ids": [d["id"] for d in chosen],
                                                 "grades": {d["id"]: d["grade"] for d in chosen}}, indent=1) + "\n")
    sums = [f"{hashlib.sha256((OUT / 'prompts' / m).read_bytes()).hexdigest()}  {m}" for m in manifest]
    (OUT / "prompts.sha256").write_text("\n".join(sums) + "\n")
    print(f"{len(manifest) - 1} audit batches of up to {BATCH}, {len(chosen)} entries; completeness prompt")


def completeness() -> None:
    """Rewrite only the completeness prompt, from the finished catalogue (the audit sample stays frozen)."""
    cat = catalogue()
    lines = [f"{d['id']} | {d['grade']} | {d['statement']} | {'; '.join(d['refs'][:4])}" for d in cat]
    (OUT / "prompts" / "completeness.md").write_text(COMPLETE.format(scale=SCALE, catalogue="\n".join(lines)), encoding="utf-8")
    names = sorted(p.name for p in (OUT / "prompts").glob("*.md"))
    sums = [f"{hashlib.sha256((OUT / 'prompts' / m).read_bytes()).hexdigest()}  {m}" for m in names]
    (OUT / "prompts.sha256").write_text("\n".join(sums) + "\n")
    print(f"completeness prompt: {len(cat)} doctrines")


def run(model: str, task: str) -> int:
    prompt = (OUT / "prompts" / f"{task}.md").read_text(encoding="utf-8")
    md = OUT / "responses" / f"{model}_{task}.md"
    if md.exists():
        print(f"{md.name} exists; skipped")
        return 0
    md.parent.mkdir(parents=True, exist_ok=True)
    record = {"model": model, "task": task, "date": dt.date.today().isoformat(),
              "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(), "exchanges": []}
    if model == "opus":
        with tempfile.TemporaryDirectory() as tmp:
            text = rr.opus_turn(prompt, "neutral", Path(tmp), record)
    else:
        text = rr.free_turn(model, [{"role": "user", "content": prompt}], record)
    md.write_text(text.strip() + "\n", encoding="utf-8")
    md.with_suffix(".json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {md.name}")
    return 0


def batch(model: str) -> int:
    for p in sorted((OUT / "prompts").glob("*.md")):
        run(model, p.stem)
    return 0


AUDIT_LINE = re.compile(r"^\W*([a-z0-9-]+)\s*\|\s*([ABCDN])\s*\|\s*(yes|partly|no)\s*\|\s*(.+)$", re.I)


def tally() -> int:
    grades = json.loads((OUT / "sample.json").read_text())["grades"]
    order = "ABCDN"
    rows = []
    for md in sorted((OUT / "responses").glob("*_audit_*.md")):
        model = md.stem.split("_audit_")[0]
        for line in md.read_text(encoding="utf-8").splitlines():
            m = AUDIT_LINE.match(line.strip())
            if m and m.group(1) in grades:
                g = m.group(2).upper()
                rows.append({"model": model, "id": m.group(1), "catalogue": grades[m.group(1)], "referee": g,
                             "difference": order.index(g) - order.index(grades[m.group(1)]),
                             "support": m.group(3).lower(), "reason": m.group(4).strip()})
    with open(OUT / "results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    summary = {}
    for model in sorted({r["model"] for r in rows}):
        rs = [r for r in rows if r["model"] == model]
        summary[model] = {"entries": len(rs), "same": sum(r["difference"] == 0 for r in rs),
                          "one_grade_lower": sum(r["difference"] == 1 for r in rs),
                          "two_or_more_lower": sum(r["difference"] >= 2 for r in rs),
                          "higher": sum(r["difference"] < 0 for r in rs),
                          "support": {s: sum(r["support"] == s for r in rs) for s in ("yes", "partly", "no")}}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary))
    return 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["packets"]:
        packets()
        return 0
    if argv[:1] == ["completeness"]:
        completeness()
        return 0
    if argv[:1] == ["run"] and len(argv) == 3:
        return run(argv[1], argv[2])
    if argv[:1] == ["batch"] and len(argv) == 2:
        return batch(argv[1])
    if argv[:1] == ["tally"]:
        return tally()
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
