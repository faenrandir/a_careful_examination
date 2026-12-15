"""Parse and check one reviewer reply for the eternity-alone analysis (§I.8, §V.25).

    python3 analysis/hmk_eternity_alone/review.py check review/responses/claude_neutral_r1.md

A reply is the reviewer's full answer, pasted as Markdown into
static/documents/hmk_eternity_alone/review/responses/<model>_<stance>_r<n>.md. The reply is the
record: nothing is extracted into other files. `check` validates it against the dossier's structure
and, if it fails, prints a correction message to send to the same chat. A reply that reports using
search or tools cannot be corrected; it is discarded and run again in a fresh chat.
Standard library only (§C.6).
"""

from __future__ import annotations

import csv
import io
import math
import re
import sys
from pathlib import Path

import build_dossier

RESPONSES_DIR = build_dossier.REVIEW_DIR / "responses"
MODELS = ("claude", "chatgpt", "gemini")
REPEATS = (1, 2, 3)
NAME = re.compile(r"^(?P<model>[a-z]+)_(?P<stance>[a-z]+)_r(?P<repeat>\d+)$")
FAVORS = ("eo", "te", "neither")
FLAG_KINDS = ("missing", "cluster", "other")
LOG_TOLERANCE = 0.01  # in log2 units, about 0.7%, so that rounded products pass

HEADERS = {
    "rows": build_dossier.ROW_HEADER,
    "clusters": build_dossier.CLUSTER_HEADER,
    "prior": build_dossier.PRIOR_HEADER,
    "flags": build_dossier.FLAG_HEADER,
    "disclosure": build_dossier.DISCLOSURE_HEADER,
}


# --- parsing ------------------------------------------------------------------------------------


def _squash(line: str) -> str:
    return re.sub(r"\s+", "", line).lower()


def blocks(text: str) -> dict[str, list[list[str]]]:
    """The reply's CSV blocks, keyed by section, each as a list of data rows (header removed)."""
    found: dict[str, list[list[str]]] = {}
    for body in re.findall(r"^\s*(?:```|~~~)[^\n]*\n(.*?)^\s*(?:```|~~~)\s*$", text, re.M | re.S):
        lines = [ln for ln in body.splitlines() if ln.strip()]
        if not lines:
            continue
        header = _squash(lines[0])
        for section, want in HEADERS.items():
            if header == _squash(want) and section not in found:
                reader = csv.reader(io.StringIO("\n".join(lines[1:])), skipinitialspace=True)
                found[section] = [[c.strip() for c in row] for row in reader if any(row)]
    return found


def _strength(text: str) -> float | None:
    try:
        value = float(text.strip().rstrip("x×X").strip())
    except ValueError:
        return None
    return value if math.isfinite(value) else None


def signed_log2(favors: str, strength: float) -> float:
    """Positive toward eternity-only, negative toward time-and-eternity, 0 for neither."""
    return {"eo": 1, "te": -1}.get(favors, 0) * math.log2(strength)


def parse(text: str) -> dict:
    """The reply as ratings: rows and clusters as (favors, strength, rationale), and the rest."""
    b = blocks(text)
    reply = {"missing_blocks": [s for s in ("rows", "clusters", "prior", "disclosure") if s not in b],
             "rows": {}, "clusters": {}, "duplicates": [], "malformed": [], "prior": None,
             "prior_rationale": "", "flags": [], "disclosure": {}}
    for section in ("rows", "clusters"):
        for row in b.get(section, []):
            if len(row) < 3:
                reply["malformed"].append(f"{section}: {','.join(row)}")
                continue
            key = row[0]
            rationale = ",".join(row[3:]).strip()
            entry = (row[1].strip().lower(), _strength(row[2]), rationale, row[2])
            if key in reply[section]:
                reply["duplicates"].append(key)
            reply[section][key] = entry
    prior_rows = b.get("prior", [])
    if prior_rows:
        reply["prior"] = _strength(prior_rows[0][0]) if prior_rows[0] else None
        reply["prior_rationale"] = ",".join(prior_rows[0][1:]).strip()
    for row in b.get("flags", []):
        reply["flags"].append({"kind": row[0].lower() if row else "",
                               "items": row[1] if len(row) > 1 else "",
                               "comment": ",".join(row[2:]).strip()})
    for row in b.get("disclosure", []):
        if row:
            answer = ",".join(row[1:])
            answer = answer.split("ANSWER:", 1)[1] if "ANSWER:" in answer else answer
            reply["disclosure"][row[0].upper()] = answer.strip()
    return reply


# --- validation (§V.25) ---------------------------------------------------------------------------


def _check_rating(key: str, entry, errors: list[str], what: str) -> bool:
    favors, strength, rationale, raw = entry
    ok = True
    if favors not in FAVORS:
        errors.append(f"{what} {key}: favors must be eo, te or neither, not {favors!r}")
        ok = False
    if strength is None or strength < 1:
        errors.append(f"{what} {key}: strength must be a number of at least 1, not {raw!r}")
        ok = False
    elif ok and (favors == "neither") != (strength == 1):
        errors.append(f"{what} {key}: use strength 1 exactly when favors is neither")
        ok = False
    if not rationale:
        errors.append(f"{what} {key}: give a one-sentence rationale")
    return ok


def cluster_bounds(member_logs: list[float]) -> tuple[float, float, float]:
    """(lowest, highest, weakest magnitude) a cluster's signed log2 may take, given its rows.

    The cluster may not exceed its rows multiplied as if independent in either direction. If every
    row that has a direction points the same way, it may not be weaker than its strongest row."""
    lo = sum(x for x in member_logs if x < 0)
    hi = sum(x for x in member_logs if x > 0)
    directed = [x for x in member_logs if x != 0]
    same_way = directed and (all(x > 0 for x in directed) or all(x < 0 for x in directed))
    floor = max(abs(x) for x in directed) if same_way else 0.0
    return lo, hi, floor


def validate(reply: dict, data: dict | None = None) -> tuple[list[str], list[str]]:
    """(errors a correction can fix, fatal problems that require a fresh run)."""
    data = data or build_dossier.load()
    s = build_dossier.structure(data)
    errors: list[str] = []
    fatal: list[str] = []
    for section in reply["missing_blocks"]:
        errors.append(f"the {section} block is missing or its header line is not "
                      f"'{HEADERS[section]}'")
    errors += [f"line not understood: {m}" for m in reply["malformed"]]
    errors += [f"{key} is rated more than once" for key in reply["duplicates"]]

    rows_ok: dict[str, float] = {}
    for rid in s["rated_rows"]:
        if rid not in reply["rows"]:
            if "rows" not in reply["missing_blocks"]:
                errors.append(f"row {rid} is not rated")
        elif _check_rating(rid, reply["rows"][rid], errors, "row"):
            favors, strength, _, _ = reply["rows"][rid]
            rows_ok[rid] = signed_log2(favors, strength)
    errors += [f"row {k} is not in the dossier" for k in reply["rows"] if k not in s["rated_rows"]]

    codes = {c["code"]: c["id"] for c in s["rated_clusters"]}
    for code, cid in codes.items():
        if code not in reply["clusters"]:
            if "clusters" not in reply["missing_blocks"]:
                errors.append(f"cluster {code} is not rated")
            continue
        if not _check_rating(code, reply["clusters"][code], errors, "cluster"):
            continue
        members = s["members"][cid]
        if not all(m in rows_ok for m in members):
            continue
        favors, strength, _, _ = reply["clusters"][code]
        value = signed_log2(favors, strength)
        lo, hi, floor = cluster_bounds([rows_ok[m] for m in members])
        if not lo - LOG_TOLERANCE <= value <= hi + LOG_TOLERANCE:
            errors.append(f"cluster {code} ({favors},{strength:g}) is stronger than its rows "
                          f"{', '.join(members)} multiplied together allow")
        elif abs(value) < floor - LOG_TOLERANCE:
            errors.append(f"cluster {code} ({favors},{strength:g}) is weaker than its strongest "
                          f"row; all its rows point the same way")
    errors += [f"cluster {k} is not one of {', '.join(codes)}" for k in reply["clusters"]
               if k not in codes]

    if "prior" not in reply["missing_blocks"]:
        p = reply["prior"]
        if p is None or not 0 < p < 1:
            errors.append("the starting probability must be a number strictly between 0 and 1")
        if not reply["prior_rationale"]:
            errors.append("give a one-sentence rationale for the starting probability")
    for f in reply["flags"]:
        if f["kind"] not in FLAG_KINDS:
            errors.append(f"flag kind must be missing, cluster or other, not {f['kind']!r}")

    if "disclosure" not in reply["missing_blocks"]:
        for q, _ in build_dossier.DISCLOSURE_QUESTIONS:
            if not reply["disclosure"].get(q):
                errors.append(f"disclosure question {q} is not answered")
        if reply["disclosure"].get("Q3", "").lower().startswith("yes"):
            fatal.append("the reviewer reports using search, tools or outside sources (Q3)")
    return errors, fatal


def run_name(path: Path) -> dict | None:
    """model, stance and repeat from a reply's file name, or None if it does not follow the scheme."""
    m = NAME.match(path.stem)
    if not m or m["model"] not in MODELS or m["stance"] not in build_dossier.STANCES \
            or int(m["repeat"]) not in REPEATS:
        return None
    return {"model": m["model"], "stance": m["stance"], "repeat": int(m["repeat"])}


def correction_message(errors: list[str]) -> str:
    lines = ["Thank you. Your reply has these problems:", ""]
    lines += [f"- {e}" for e in errors]
    lines += ["", "Please send all five CSV blocks again with these problems fixed. Do not change "
              "any other value. Keep the header lines exactly as in Section 9."]
    return "\n".join(lines)


def check(path: Path) -> int:
    if run_name(path) is None:
        print(f"{path.name}: name it <model>_<stance>_r<n>.md with model in {MODELS}, stance in "
              f"{build_dossier.STANCES} and n in {REPEATS}", file=sys.stderr)
        return 1
    errors, fatal = validate(parse(path.read_text(encoding="utf-8")))
    if fatal:
        print(f"{path.name}: DISCARD and rerun in a fresh chat: {'; '.join(fatal)}")
        return 2
    if errors:
        print(f"{path.name}: {len(errors)} problems. Send this to the same chat, paste the "
              f"corrected reply into the file, and note the correction in run_log.csv:\n")
        print(correction_message(errors))
        return 1
    print(f"{path.name}: OK")
    return 0


def main(argv: list[str]) -> int:
    if len(argv) < 3 or argv[1] != "check":
        print(__doc__, file=sys.stderr)
        return 1
    return max(check(Path(p)) for p in argv[2:])


if __name__ == "__main__":
    sys.exit(main(sys.argv))
