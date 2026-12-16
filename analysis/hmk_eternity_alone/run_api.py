"""Run one blinded reviewer through the OpenRouter API (§T.13, §V.24, §I.8).

    export OPENROUTER_API_KEY=...
    python3 analysis/hmk_eternity_alone/run_api.py run chatgpt neutral 1
    python3 analysis/hmk_eternity_alone/run_api.py correct chatgpt neutral 1

<model> is claude, chatgpt, or gemini.

`run` sends the stance's prompt file, unchanged, as the only message: no system prompt, no tools,
no web search. It saves the reply as responses/<model>_<stance>_r<n>.md, where review.py reads
it, and the whole exchange (requests, raw responses, served model, provider, token use) beside it
as <model>_<stance>_r<n>.json, and writes its row in run_log.csv. `correct` checks the reply with review.py and, if it has problems,
sends the correction message in the same conversation and replaces the reply. All three reviewer models
run here (protocol §2). Standard library only (§C.6).
"""

from __future__ import annotations

import csv
import datetime
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

import build_dossier
import review

URL = "https://openrouter.ai/api/v1/chat/completions"
API_MODELS = {"claude": "anthropic/claude-fable-5.2", "chatgpt": "openai/gpt-6.3-astra",
              "gemini": "google/gemini-4-argon"}
EFFORT = "high"
# Caps reasoning plus reply. OpenRouter holds credit for the maximum before it answers, so an
# uncapped request can be refused (402) even when the reply would cost far less.
MAX_TOKENS = 48_000


def paths(model: str, stance: str, repeat: int) -> tuple[Path, Path]:
    stem = f"{model}_{stance}_r{repeat}"
    return review.RESPONSES_DIR / f"{stem}.md", review.RESPONSES_DIR / f"{stem}.json"


def request_body(model: str, messages: list[dict]) -> dict:
    """The request: a pinned model, the conversation so far, and the reasoning effort. Nothing else."""
    return {"model": API_MODELS[model], "messages": messages, "reasoning": {"effort": EFFORT},
            "max_tokens": MAX_TOKENS, "usage": {"include": True}}


def first_messages(stance: str) -> list[dict]:
    prompt = (build_dossier.REVIEW_DIR / f"prompt_{stance}.md").read_text(encoding="utf-8")
    return [{"role": "user", "content": prompt}]


def post(body: dict) -> dict:
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        sys.exit("set OPENROUTER_API_KEY")
    req = urllib.request.Request(URL, data=json.dumps(body).encode("utf-8"), method="POST",
                                 headers={"Authorization": f"Bearer {key}",
                                          "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=1800) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as e:
        sys.exit(f"OpenRouter refused the request: HTTP {e.code}\n{e.read().decode('utf-8', 'replace')}")


def exchange(model: str, messages: list[dict], record: dict) -> str:
    body = request_body(model, messages)
    raw = post(body)
    record["exchanges"].append({"request": body, "response": raw})
    choice = raw["choices"][0]
    print(f"served by {raw.get('model')} via {raw.get('provider')}; "
          f"finish {choice.get('finish_reason')}; usage {raw.get('usage')}")
    if choice.get("finish_reason") != "stop":
        print("warning: the reply did not finish normally", file=sys.stderr)
    return choice["message"]["content"]


def log(record: dict, corrections: int) -> None:
    """Add or update this run's row in run_log.csv (protocol §4, step 6)."""
    path = build_dossier.REVIEW_DIR / "run_log.csv"
    stem = f"{record['model']}_{record['stance']}_r{record['repeat']}"
    first = record["exchanges"][0]
    raw = first["response"]
    cost = sum(x["response"].get("usage", {}).get("cost", 0) for x in record["exchanges"])
    reasoning = sum(x["response"].get("usage", {}).get("completion_tokens_details", {})
                    .get("reasoning_tokens", 0) for x in record["exchanges"])
    row = {"run": stem, "date": datetime.date.today().isoformat(), "app": "OpenRouter API",
           "model_shown": f"{raw.get('model')} via {raw.get('provider')}",
           "settings": f"reasoning.effort={EFFORT}; max_tokens={MAX_TOKENS}; "
                       "no system prompt, tools, or web search",
           "search_seen": "no", "corrections": str(corrections),
           "notes": f"cost ${cost:.4f}; {reasoning} reasoning tokens"}
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fields, rows = reader.fieldnames, list(reader)
    for i, r in enumerate(rows):
        if r["run"] == stem and r["date"] == row["date"] and r["app"] == row["app"]:
            rows[i] = row
            break
    else:
        rows.append(row)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def run(model: str, stance: str, repeat: int) -> int:
    md, js = paths(model, stance, repeat)
    if md.exists() or js.exists():
        sys.exit(f"{md.name} exists; delete it and its .json first to rerun this repeat")
    record = {"model": model, "stance": stance, "repeat": repeat, "exchanges": []}
    messages = first_messages(stance)
    reply = exchange(model, messages, record)
    md.parent.mkdir(parents=True, exist_ok=True)
    md.write_text(reply, encoding="utf-8")
    js.write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
    log(record, 0)
    return review.check(md)


def correct(model: str, stance: str, repeat: int) -> int:
    md, js = paths(model, stance, repeat)
    record = json.loads(js.read_text(encoding="utf-8"))
    errors, fatal = review.validate(review.parse(md.read_text(encoding="utf-8")))
    if fatal or not errors:
        return review.check(md)
    last = record["exchanges"][-1]
    messages = last["request"]["messages"] + [
        {"role": "assistant", "content": last["response"]["choices"][0]["message"]["content"]},
        {"role": "user", "content": review.correction_message(errors)}]
    reply = exchange(model, messages, record)
    md.write_text(reply, encoding="utf-8")
    js.write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"corrections so far: {len(record['exchanges']) - 1}")
    log(record, len(record["exchanges"]) - 1)
    return review.check(md)


def main(argv: list[str]) -> int:
    if len(argv) != 5 or argv[1] not in ("run", "correct") or argv[2] not in API_MODELS \
            or argv[3] not in build_dossier.STANCES or not argv[4].isdigit() \
            or int(argv[4]) not in review.REPEATS:
        print(__doc__, file=sys.stderr)
        return 1
    action = run if argv[1] == "run" else correct
    return action(argv[2], argv[3], int(argv[4]))


if __name__ == "__main__":
    sys.exit(main(sys.argv))
