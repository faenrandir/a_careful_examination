"""Build the blind review packets and prompts for the challenge response (§T.25, §V.43, §I.17).

    python3 analysis/challenge_review/build_packets.py              # write packets and manifest
    python3 analysis/challenge_review/build_packets.py prompt neutral 3      # print one prompt
    python3 analysis/challenge_review/build_packets.py prompt factcheck 3
    python3 analysis/challenge_review/build_packets.py recheck recheck1 4    # a recheck round

A recheck round re-rates revised answers after phase 3 (protocol, "Recheck rounds"): it writes
<round>/packets/batch_NN.md for the batches named, from the live answers, freezes the live model
page and rubric in <round>/frozen/, and writes <round>/prompts.sha256. run_review.py uses a
round's own packets and frozen copies whenever <round>/packets/ exists.

Writes, under static/documents/challenge_review/:

packets/batch_NN.md     the blind referee's material for questions 5(NN-1)+1 to 5NN: each
                        question verbatim with Huston's section instruction, and the answer's
                        short answer and body, without its rating section, provenance block, or
                        any component, with "bwv549" replaced by "the author" and internal link
                        targets removed (the link text stays; external links stay).
packets/factcheck_NN.md the same answers for the fact-checker, with every link kept and internal
                        links made absolute on the public site.
prompts.sha256          the SHA-256 of every assembled prompt (instructions for the role and
                        stance, the challenge's terms, the rubric, the model, the batch).

The instructions (instructions_<stance>.md, instructions_factcheck.md, reply_format.md,
common.md) are hand-written and stored beside the packets; this script only assembles them.
A prompt is assembled as: common (with the stance paragraph substituted) + terms + rubric +
model + batch + reply format, so that the stance paragraph is the only difference between the
three referee prompts of a batch. Standard library only.
"""

from __future__ import annotations

import hashlib
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONTENT = ROOT / "content" / "bom_challenge_questions"
REGISTRY = ROOT / "static" / "documents" / "new_bom_challenge" / "challenge.toml"
CHALLENGE = ROOT / "static" / "documents" / "new_bom_challenge" / "challenge_2026-12-21.txt"
OUT = ROOT / "static" / "documents" / "challenge_review"
SITE = "https://faenrandir.github.io/a_careful_examination"
STANCES = ("neutral", "believing", "skeptical")
BATCH = 5
BATCHES = 10


def body(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    return text.split("+++", 2)[2].strip()


def strip_page(text: str, internal: str) -> str:
    """Remove components and the rating section; flatten HTML; rewrite internal links.
    `internal` is "drop" (keep the link text only) or "absolute" (link to the public site)."""
    text = re.sub(r"\{\{ <[^>]*/> \}\}\n?", "", text)
    text = re.sub(r"## Rating \{#rating\}.*?(?=\n## |\Z)", "", text, flags=re.S)
    text = re.sub(r"<summary>(.*?)</summary>", r"**\1**", text)
    text = re.sub(r"</?details>\n?", "", text)
    text = re.sub(r"\s*\{#[a-z0-9-]+\}", "", text)
    if internal == "drop":
        text = re.sub(r"\[([^\]]+)\]\((/[^)]*)\)", r"\1", text)
    else:
        text = re.sub(r"\]\((/[^)]*)\)", lambda m: f"]({SITE}{m.group(1)})", text)
    text = re.sub(r"\bbwv549's\b", "the author's", text)
    text = re.sub(r"\bbwv549\b", "the author", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


FROZEN = OUT / "frozen"
PACKETS = OUT / "packets"


def use(round_name: str) -> None:
    """Read packets and frozen copies from a recheck round's own folder."""
    global FROZEN, PACKETS
    FROZEN = OUT / round_name / "frozen"
    PACKETS = OUT / round_name / "packets"


def terms() -> str:
    """Huston's definitions, verbatim from the frozen copy (his contact line omitted)."""
    paras = [p.strip() for p in CHALLENGE.read_text(encoding="utf-8-sig").split("\n\n") if p.strip()]
    start = next(i for i, p in enumerate(paras) if p.startswith("By “alternative explanation,”"))
    end = next(i for i, p in enumerate(paras) if p.startswith("Note that applicants"))
    return "\n\n".join(paras[start:end + 1])


def rubric() -> str:
    """The rating scale, from the frozen copy once a phase is frozen (the live page may change)."""
    if (FROZEN / "rubric.md").exists():
        return (FROZEN / "rubric.md").read_text(encoding="utf-8").rstrip("\n")
    m = body(CONTENT / "methods.md")
    table = re.search(r"\| Rating \| Meaning \|.*?(?=\n\n)", m, flags=re.S).group(0)
    table = re.sub(r'<span class="rating rating-[a-z]+">([a-z]+)</span>', r"\1", table)
    return "\n".join(line for line in table.splitlines() if "pending" not in line)


def model() -> str:
    """The model page as the referees see it, from the frozen copy once a phase is frozen."""
    if (FROZEN / "model.md").exists():
        return (FROZEN / "model.md").read_text(encoding="utf-8").rstrip("\n")
    return strip_page(body(CONTENT / "model.md"), "drop")


def question_block(q: dict, sections: dict, internal: str) -> str:
    sec = sections[q["section"]]
    page = strip_page(body(CONTENT / f"q{q['n']:02d}.md"), internal)
    parts = [f"## Question {q['n']}", "", f"*Section {sec['id']}: {sec['title']}.*", "",
             "> " + q["text"].replace("\n\n", "\n>\n> ")]
    if sec.get("intro"):
        parts += ["", f"*Huston's instruction for Section {sec['id']}:* {sec['intro']}"]
    parts += ["", "### Short answer", "", q["short_answer"].strip(), "", page]
    return "\n".join(parts)


def batches() -> tuple[list[list[dict]], dict]:
    reg = tomllib.loads(REGISTRY.read_text(encoding="utf-8"))
    qs = sorted(reg["question"], key=lambda q: q["n"])
    return [qs[i:i + BATCH] for i in range(0, len(qs), BATCH)], {s["id"]: s for s in reg["section"]}


def write_packets() -> None:
    (OUT / "packets").mkdir(parents=True, exist_ok=True)
    groups, sections = batches()
    assert len(groups) == BATCHES
    for i, group in enumerate(groups, 1):
        for kind, internal in (("batch", "drop"), ("factcheck", "absolute")):
            text = "\n\n---\n\n".join(question_block(q, sections, internal) for q in group)
            (OUT / "packets" / f"{kind}_{i:02d}.md").write_text(text + "\n", encoding="utf-8")


def read(name: str) -> str:
    return (OUT / name).read_text(encoding="utf-8").strip()


def prompt(role: str, n: int) -> str:
    kind = "factcheck" if role == "factcheck" else "batch"
    packet = (PACKETS / f"{kind}_{n:02d}.md").read_text(encoding="utf-8").strip()
    qs = re.findall(r"^## Question (\d+)$", packet, flags=re.M)
    first, last = qs[0], qs[-1]
    if role == "factcheck":
        head = read("instructions_factcheck.md")
        parts = [head, "# The answers to check", packet, read("reply_format_factcheck.md")]
    else:
        common = read("common.md").replace("{{STANCE}}", read(f"stance_{role}.md"))
        parts = [common, "# The challenge's terms (Huston's words, verbatim)", terms(),
                 "# The submission's rating scale", rubric(),
                 "# The submission's model (its own description, verbatim)", model(),
                 "# The answers to review", packet, read("reply_format.md")]
    text = "\n\n".join(parts) + "\n"
    return text.replace("{{FIRST}}", first).replace("{{LAST}}", last)


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def recheck(round_name: str, numbers: list[int]) -> None:
    """Write a recheck round's packets, frozen model and rubric, and prompt manifest."""
    use(round_name)
    live_model = strip_page(body(CONTENT / "model.md"), "drop")
    m = body(CONTENT / "methods.md")
    table = re.search(r"\| Rating \| Meaning \|.*?(?=\n\n)", m, flags=re.S).group(0)
    table = re.sub(r'<span class="rating rating-[a-z]+">([a-z]+)</span>', r"\1", table)
    live_rubric = "\n".join(line for line in table.splitlines() if "pending" not in line)
    FROZEN.mkdir(parents=True, exist_ok=True)
    PACKETS.mkdir(parents=True, exist_ok=True)
    for name, text in (("model.md", live_model), ("rubric.md", live_rubric)):
        if not (FROZEN / name).exists():
            (FROZEN / name).write_text(text + "\n", encoding="utf-8")
    groups, sections = batches()
    for n in numbers:
        text = "\n\n---\n\n".join(question_block(q, sections, "drop") for q in groups[n - 1])
        (PACKETS / f"batch_{n:02d}.md").write_text(text + "\n", encoding="utf-8")
    lines = [f"{sha(prompt(role, n))}  {role}_{n:02d}" for n in numbers for role in STANCES]
    (OUT / round_name / "prompts.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {round_name}: batches {numbers}; manifest sha256 {sha(chr(10).join(lines))[:12]}")


def main(argv: list[str]) -> int:
    if argv[:1] == ["recheck"]:
        recheck(argv[1], [int(x) for x in argv[2:]])
        return 0
    if argv[:1] == ["prompt"]:
        sys.stdout.write(prompt(argv[1], int(argv[2])))
        return 0
    write_packets()
    lines = []
    for n in range(1, BATCHES + 1):
        for role in STANCES + ("factcheck",):
            lines.append(f"{sha(prompt(role, n))}  {role}_{n:02d}")
    (OUT / "prompts.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {BATCHES} batches; prompts manifest sha256 {sha(chr(10).join(lines))[:12]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
