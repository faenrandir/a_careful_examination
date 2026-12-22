"""Check a reviewer's reply against the reply format (§V.44, §I.17).

    python3 analysis/challenge_review/check.py <reply.md> <role> <batch>

<role> is neutral, believing, skeptical, or factcheck. Prints "ok", or a correction message to
send, unchanged, in the same conversation. Exits 0 when the reply is valid, 1 when it needs a
correction. `parse()` returns the reply as a dict, for aggregate.py (which copies it; the
tests never import this file). Standard library only.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ENUMS = {
    "rating": {"strong", "adequate", "partial", "weak"},
    "parts_answered": {"yes", "partly", "no"},
    "substance": {"yes", "partly", "no"},
    "plausible": {"yes", "partly", "no"},
    "consistent_with_model": {"yes", "partly", "no"},
}
QFIELDS = ["rating", "confidence", "parts_answered", "substance", "plausible",
           "consistent_with_model", "facts", "overstated", "understated", "bias",
           "path_to_strong", "other"]
GFIELDS = ["comprehensive", "consistent", "overall", "recognized_text", "recognized_author",
           "outside_sources"]
GENUMS = {"comprehensive": {"yes", "partly", "no"}, "consistent": {"yes", "partly", "no"}}
VERDICTS = {"supported", "partly supported", "contradicted", "could not check"}


def blocks(text: str) -> dict[str, str]:
    """Split a reply into its '### Q<n>' and '### General' blocks (code fences ignored)."""
    text = text.replace("```", "")
    parts = re.split(r"^#{2,4}\s*(Q\s*\d+|General)\b[^\n]*$", text, flags=re.M | re.I)
    out: dict[str, str] = {}
    for i in range(1, len(parts) - 1, 2):
        key = parts[i].replace(" ", "").upper() if parts[i].upper().startswith("Q") else "General"
        out.setdefault(key, "")
        out[key] += parts[i + 1]
    return out


def fields(block: str, names: list[str]) -> dict[str, str]:
    pattern = r"^\s*[*_]*(" + "|".join(names) + r")[*_]*\s*:\s*"
    pieces = re.split(pattern, block, flags=re.M | re.I)
    out = {}
    for i in range(1, len(pieces) - 1, 2):
        out[pieces[i].lower()] = pieces[i + 1].strip()
    return out


def first_word(value: str) -> str:
    m = re.match(r"[*_\s]*([a-z]+(?: supported| not check)?)", value.lower())
    return m.group(1) if m else ""


def parse(text: str) -> dict:
    b = blocks(text)
    out = {"questions": {}, "general": fields(b.get("General", ""), GFIELDS)}
    for key, block in b.items():
        if key.startswith("Q"):
            out["questions"][int(key[1:])] = fields(block, QFIELDS)
    return out


def problems_referee(text: str, numbers: list[int]) -> list[str]:
    p = parse(text)
    found = []
    for n in numbers:
        q = p["questions"].get(n)
        if q is None:
            found.append(f"There is no block for Q{n}.")
            continue
        for f in QFIELDS:
            if not q.get(f):
                found.append(f"Q{n} has no `{f}` field.")
        for f, allowed in ENUMS.items():
            if q.get(f) and first_word(q[f]) not in allowed:
                found.append(f"Q{n}: `{f}` must be one of {', '.join(sorted(allowed))}.")
        try:
            c = float(re.match(r"[\d.]+", q.get("confidence", "")).group(0))
            if not 0 <= c <= 1:
                raise ValueError
        except (AttributeError, ValueError):
            found.append(f"Q{n}: `confidence` must be a number from 0 to 1.")
    extra = sorted(set(p["questions"]) - set(numbers))
    if extra:
        found.append(f"The reply has blocks for questions not in this batch: {extra}.")
    g = p["general"]
    for f in GFIELDS:
        if not g.get(f):
            found.append(f"The General block has no `{f}` field.")
    for f, allowed in GENUMS.items():
        if g.get(f) and first_word(g[f]) not in allowed:
            found.append(f"General: `{f}` must be one of {', '.join(sorted(allowed))}.")
    return found


def problems_factcheck(text: str, numbers: list[int]) -> list[str]:
    b = blocks(text)
    found = []
    for n in numbers:
        block = b.get(f"Q{n}")
        if block is None:
            found.append(f"There is no block for Q{n}.")
            continue
        verdicts = re.findall(r"verdict\s*:\s*([a-z ]+)", block, flags=re.I)
        if not verdicts:
            found.append(f"Q{n} lists no checked statements.")
        bad = [v.strip() for v in verdicts if v.strip().lower() not in VERDICTS]
        if bad:
            found.append(f"Q{n} has verdicts outside the allowed values: {bad}.")
    return found


def correction(found: list[str]) -> str:
    return ("Your reply does not follow the reply format in these respects:\n\n"
            + "\n".join(f"- {x}" for x in found)
            + "\n\nPlease send the whole reply again, corrected, in the format given. "
              "Do not change your judgments except to fix these problems.")


def batch_numbers(batch: int) -> list[int]:
    return list(range(5 * (batch - 1) + 1, 5 * batch + 1))


def check(path: Path, role: str, batch: int) -> list[str]:
    text = path.read_text(encoding="utf-8")
    nums = batch_numbers(batch)
    return problems_factcheck(text, nums) if role == "factcheck" else problems_referee(text, nums)


def main(argv: list[str]) -> int:
    found = check(Path(argv[0]), argv[1], int(argv[2]))
    if not found:
        print("ok")
        return 0
    print(correction(found))
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
