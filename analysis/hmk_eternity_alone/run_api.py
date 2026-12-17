"""Run one blinded reviewer through the OpenRouter API (§T.13, §V.24, §I.8).

    export OPENROUTER_API_KEY=...
    python3 analysis/hmk_eternity_alone/run_api.py run chatgpt neutral 1
    python3 analysis/hmk_eternity_alone/run_api.py correct chatgpt neutral 1

    python3 analysis/hmk_eternity_alone/run_api.py batch1
    python3 analysis/hmk_eternity_alone/run_api.py advocate
    python3 analysis/hmk_eternity_alone/run_api.py run2 grok holistic 1
    python3 analysis/hmk_eternity_alone/run_api.py correct2 grok holistic 1
    python3 analysis/hmk_eternity_alone/run_api.py batch2

<model> is claude, chatgpt, or gemini; in the second round also grok, deepseek, or muse (§T.14).
The key comes from OPENROUTER_API_KEY or, if that is unset, from ~/.config/openrouter/key.

`run` sends the stance's prompt file, unchanged, as the only message: no system prompt, no tools,
no web search. It saves the reply as responses/<model>_<stance>_r<n>.md, where review.py reads
it, and the whole exchange (requests, raw responses, served model, provider, token use) beside it
as <model>_<stance>_r<n>.json, and writes its row in run_log.csv. `correct` checks the reply with review.py and, if it has problems,
sends the correction message in the same conversation and replaces the reply. All three reviewer models
run here (protocol §2).

The second round (§T.14, review2/protocol.md) uses the same request for every arm and model.
`advocate` sends review2/advocate/request.md to the advocate model and saves its reply. `run2` and
`correct2` work like `run` and `correct` on review2/responses/<model>_<arm>_r<n>.md and
review2/run_log.csv. `batch1` repeats every round-1 reply not
made with the current prompt (review/protocol.md §8). `batch2` runs every missing second-round reply in order, sends one correction
when a reply can be corrected, and stops at the first reply that still fails or must be
discarded. Standard library only (§C.6).
"""

from __future__ import annotations

import csv
import datetime
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import build_dossier
import review

URL = "https://openrouter.ai/api/v1/chat/completions"
API_MODELS = {"claude": "anthropic/claude-fable-5.2", "chatgpt": "openai/gpt-6.3-astra",
              "gemini": "google/gemini-4-argon", "grok": "x-ai/grok-4.7",
              "deepseek": "deepseek/deepseek-v4-pro-0813", "muse": "meta/muse-spark-1.3"}
ADVOCATE_MODEL = "qwen/qwen4-max"
KEY_FILE = Path.home() / ".config" / "openrouter" / "key"
EFFORT = "high"
# Caps reasoning plus reply. OpenRouter holds credit for the maximum before it answers, so an
# uncapped request can be refused (402) even when the reply would cost far less.
MAX_TOKENS = 48_000


def paths(model: str, stance: str, repeat: int) -> tuple[Path, Path]:
    stem = f"{model}_{stance}_r{repeat}"
    return review.RESPONSES_DIR / f"{stem}.md", review.RESPONSES_DIR / f"{stem}.json"


def request_body(model: str, messages: list[dict]) -> dict:
    """The request: a pinned model, the conversation so far, and the reasoning effort. Nothing else.
    `model` is a reviewer's short name or, for the advocate, a full model id."""
    return {"model": API_MODELS.get(model, model), "messages": messages,
            "reasoning": {"effort": EFFORT}, "max_tokens": MAX_TOKENS, "usage": {"include": True}}


def first_messages(stance: str) -> list[dict]:
    prompt = (build_dossier.REVIEW_DIR / f"prompt_{stance}.md").read_text(encoding="utf-8")
    return [{"role": "user", "content": prompt}]


def api_key() -> str:
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key and KEY_FILE.exists():
        key = KEY_FILE.read_text(encoding="utf-8").strip()
    if not key:
        sys.exit(f"set OPENROUTER_API_KEY or put the key in {KEY_FILE}")
    return key


RETRIES = 3


def post(body: dict) -> dict:
    """Send one request. A rate limit, server error, or dropped connection is retried up to RETRIES
    times, a minute apart; any other refusal stops the run."""
    key = api_key()
    for attempt in range(RETRIES + 1):
        req = urllib.request.Request(URL, data=json.dumps(body).encode("utf-8"), method="POST",
                                     headers={"Authorization": f"Bearer {key}",
                                              "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=1800) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")
            if e.code != 429 and e.code < 500 or attempt == RETRIES:
                sys.exit(f"OpenRouter refused the request: HTTP {e.code}\n{detail}")
            print(f"HTTP {e.code}; retrying in 60 s", file=sys.stderr)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if attempt == RETRIES:
                sys.exit(f"the request failed: {e}")
            print(f"{e}; retrying in 60 s", file=sys.stderr)
        time.sleep(60)
    raise AssertionError("unreachable")


def exchange(model: str, messages: list[dict], record: dict) -> str:
    """Send one turn and return the reply's text. A response that ends in a provider error or has
    no text is not a reply: it is kept in the record under provider_errors and the request is sent
    again, up to RETRIES times, a minute apart (§V.25, §B.13)."""
    body = request_body(model, messages)
    for attempt in range(RETRIES + 1):
        raw = post(body)
        choice = (raw.get("choices") or [{}])[0]
        print(f"served by {raw.get('model')} via {raw.get('provider')}; "
              f"finish {choice.get('finish_reason')}; usage {raw.get('usage')}")
        text = (choice.get("message") or {}).get("content")
        if text and choice.get("finish_reason") != "error":
            break
        record.setdefault("provider_errors", []).append({"request": body, "response": raw})
        if attempt == RETRIES:
            sys.exit("the provider returned an error and no reply; nothing was saved")
        print("the provider returned an error and no reply; retrying in 60 s", file=sys.stderr)
        time.sleep(60)
    record["exchanges"].append({"request": body, "response": raw})
    if choice.get("finish_reason") != "stop":
        print("warning: the reply did not finish normally", file=sys.stderr)
    return text


LOG_FIELDS = ("run", "date", "app", "model_shown", "settings", "search_seen", "corrections", "notes")


def log(record: dict, corrections: int, path: Path | None = None) -> None:
    """Add or update this run's row in run_log.csv (protocol §4, step 6), or in `path`."""
    path = path or build_dossier.REVIEW_DIR / "run_log.csv"
    stem = f"{record['model']}_{record.get('stance') or record['arm']}_r{record['repeat']}"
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
    if not path.exists():
        path.write_text(",".join(LOG_FIELDS) + "\n", encoding="utf-8")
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


def drop_log_rows(stem: str, path: Path) -> None:
    """Remove a run's rows from a run log before the run is repeated."""
    if not path.exists():
        return
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fields, rows = reader.fieldnames, [r for r in reader if r["run"] != stem]
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def is_current(model: str, stance: str, repeat: int) -> bool:
    """Whether a saved round-1 reply was made with the stance's current prompt."""
    md, js = paths(model, stance, repeat)
    if not (md.exists() and js.exists()):
        return False
    record = json.loads(js.read_text(encoding="utf-8"))
    return record["exchanges"][0]["request"]["messages"] == first_messages(stance)


def batch1() -> int:
    """Run again every round-1 reply not made with the current prompt (protocol §8), sending one
    correction when a reply can be corrected, and stop at the first reply that still fails."""
    for model in review.MODELS:
        for stance in build_dossier.STANCES:
            for n in review.REPEATS:
                if is_current(model, stance, n):
                    continue
                md, js = paths(model, stance, n)
                print(f"--- {md.stem}", flush=True)
                md.unlink(missing_ok=True)
                js.unlink(missing_ok=True)
                drop_log_rows(md.stem, build_dossier.REVIEW_DIR / "run_log.csv")
                status = run(model, stance, n)
                if status == 1:
                    status = correct(model, stance, n)
                if status != 0:
                    print(f"stopped at {md.stem} (status {status})", file=sys.stderr)
                    return status
    print("every round-1 reply was made with the current prompts")
    return 0


# --- second round (§T.14) -----------------------------------------------------------------------

LOG2 = build_dossier.REVIEW2_DIR / "run_log.csv"
ADVOCATE_DIR = build_dossier.REVIEW2_DIR / "advocate"


def paths2(model: str, arm: str, repeat: int) -> tuple[Path, Path]:
    stem = f"{model}_{arm}_r{repeat}"
    return review.RESPONSES2_DIR / f"{stem}.md", review.RESPONSES2_DIR / f"{stem}.json"


def first_messages2(arm: str) -> list[dict]:
    """The arm's prompt, unchanged, as the only message (§V.27)."""
    prompt = build_dossier.arm_prompt_path(arm).read_text(encoding="utf-8")
    return [{"role": "user", "content": prompt}]


def run2(model: str, arm: str, repeat: int) -> int:
    md, js = paths2(model, arm, repeat)
    if md.exists() or js.exists():
        sys.exit(f"{md.name} exists; delete it and its .json first to rerun this repeat")
    record = {"model": model, "arm": arm, "repeat": repeat, "exchanges": []}
    reply = exchange(model, first_messages2(arm), record)
    md.parent.mkdir(parents=True, exist_ok=True)
    md.write_text(reply, encoding="utf-8")
    js.write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
    log(record, 0, LOG2)
    return review.check2(md)


def correct2(model: str, arm: str, repeat: int) -> int:
    md, js = paths2(model, arm, repeat)
    record = json.loads(js.read_text(encoding="utf-8"))
    errors, fatal = review.validate2(md.read_text(encoding="utf-8"), arm)
    if fatal or not errors:
        return review.check2(md)
    last = record["exchanges"][-1]
    messages = last["request"]["messages"] + [
        {"role": "assistant", "content": last["response"]["choices"][0]["message"]["content"]},
        {"role": "user", "content": review.correction_message(errors, review.arm_kind(arm))}]
    reply = exchange(model, messages, record)
    md.write_text(reply, encoding="utf-8")
    js.write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
    log(record, len(record["exchanges"]) - 1, LOG2)
    return review.check2(md)


def batch2() -> int:
    for model, arm, n in review.plan2():
        md, _ = paths2(model, arm, n)
        if md.exists():
            continue
        print(f"--- {md.stem}", flush=True)
        status = run2(model, arm, n)
        if status == 1:
            status = correct2(model, arm, n)
        if status != 0:
            print(f"stopped at {md.stem} (status {status})", file=sys.stderr)
            return status
    print("every second-round reply is present")
    return 0


def advocate() -> int:
    """Send the advocate request once and save the reply beside it (§T.14, step 1)."""
    reply_md, reply_js = ADVOCATE_DIR / "reply.md", ADVOCATE_DIR / "reply.json"
    if reply_md.exists():
        sys.exit(f"{reply_md} exists; delete it and reply.json first to ask again")
    request = (ADVOCATE_DIR / "request.md").read_text(encoding="utf-8")
    record = {"model": ADVOCATE_MODEL, "exchanges": []}
    reply = exchange(ADVOCATE_MODEL, [{"role": "user", "content": request}], record)
    reply_md.write_text(reply, encoding="utf-8")
    reply_js.write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"saved {reply_md}")
    return 0


def main(argv: list[str]) -> int:
    if argv[1:] == ["advocate"]:
        return advocate()
    if argv[1:] == ["batch2"]:
        return batch2()
    if argv[1:] == ["batch1"]:
        return batch1()
    if len(argv) == 5 and argv[1] in ("run2", "correct2") and argv[2] in review.MODELS2 \
            and argv[3] in build_dossier.ARMS and argv[4].isdigit() \
            and int(argv[4]) in review.REPEATS2:
        action = run2 if argv[1] == "run2" else correct2
        return action(argv[2], argv[3], int(argv[4]))
    if len(argv) != 5 or argv[1] not in ("run", "correct") or argv[2] not in review.MODELS \
            or argv[3] not in build_dossier.STANCES or not argv[4].isdigit() \
            or int(argv[4]) not in review.REPEATS:
        print(__doc__, file=sys.stderr)
        return 1
    action = run if argv[1] == "run" else correct
    return action(argv[2], argv[3], int(argv[4]))


if __name__ == "__main__":
    sys.exit(main(sys.argv))
