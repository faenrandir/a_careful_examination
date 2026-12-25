"""Run blind reviewers on the challenge response (§T.25, §I.17), at no cost.

    python3 analysis/challenge_review/run_review.py run phase1 opus neutral 3
    python3 analysis/challenge_review/run_review.py run phase1 glm factcheck 3   # (refused: factcheck is opus only)
    python3 analysis/challenge_review/run_review.py batch phase1 glm          # every missing run of one model
    python3 analysis/challenge_review/run_review.py batch phase3 opus neutral,believing,skeptical 2
    python3 analysis/challenge_review/run_review.py audit                     # neutrality audit (protocol §7)
    python3 analysis/challenge_review/run_review.py batch recheck1 nemotron neutral,believing,skeptical 2
                                       # a recheck round: only the batches in recheck1/packets/

Models:
  opus      Claude Opus 5.5 through the Claude Code CLI on the maintainer's subscription. Each run
            starts `claude -p` in a new empty temporary directory with no setting sources (so no
            CLAUDE.md, memory, settings, hooks, or plugins), no MCP servers, and no tools; the
            fact-checker gets only WebFetch and WebSearch. The prompt is the only message.
  glm       Z.ai GLM 5.3, and
  nemotron  NVIDIA Nemotron 3 Ultra, and
  nemosuper NVIDIA Nemotron 3.5 Super VL (used in recheck rounds while the Ultra route was down),
            through OpenRouter's free tier: only ids ending in ":free" are sent, every request
            caps the price at 0, and a reply that reports any cost stops the run.

Each reply is saved as static/documents/challenge_review/<phase>/responses/<model>_<role>_bNN.md,
its full record (requests, raw response, served model, usage) as .json beside it, and a row in
<phase>/run_log.csv. A reply that fails check.py gets one correction message in the same
conversation; if it still fails, the run is logged as failed and its reply kept as
<stem>.failed.md. Standard library only (§C.6).
"""

from __future__ import annotations

import csv
import fcntl
import datetime as dt
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

import build_packets
import check

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "static" / "documents" / "challenge_review"
URL = "https://openrouter.ai/api/v1/chat/completions"
KEY_FILE = Path.home() / ".config" / "openrouter" / "key"
FREE_MODELS = {"glm": "z-ai/glm-5.3:free", "nemotron": "nvidia/nemotron-3-ultra-550b-a55b:free",
               "nemosuper": "nvidia/nemotron-3.5-super-vl:free"}
OPUS = "claude-opus-5-5"
ROLES = ("neutral", "believing", "skeptical", "factcheck")
SYSTEM = "Follow the instructions in the user's message."
MAX_TOKENS = 32_000
LOG_FIELDS = ("run", "date", "model_requested", "model_served", "provider", "prompt_sha256",
              "status", "corrections", "cost_usd", "input_tokens", "output_tokens", "seconds")


def stem(model: str, role: str, batch: int, rep: int = 1) -> str:
    """Run name; a repeat after the first gets the suffix _r<rep> (phase 3 has two repeats)."""
    return f"{model}_{role}_b{batch:02d}" + (f"_r{rep}" if rep > 1 else "")


def paths(phase: str, model: str, role: str, batch: int, rep: int = 1) -> tuple[Path, Path]:
    d = OUT / phase / "responses"
    d.mkdir(parents=True, exist_ok=True)
    s = stem(model, role, batch, rep)
    return d / f"{s}.md", d / f"{s}.json"


# ------------------------------------------------------------------ Claude Code (subscription)

def claude_cmd(role: str, resume: str | None = None) -> list[str]:
    tools = "WebFetch,WebSearch" if role == "factcheck" else ""
    cmd = ["claude", "-p", "--model", OPUS, "--effort", "high", "--output-format", "json",
           "--setting-sources", "", "--strict-mcp-config", "--tools", tools,
           "--system-prompt", SYSTEM]
    if tools:
        cmd += ["--allowedTools", "WebFetch", "WebSearch"]
    if resume:
        cmd += ["--resume", resume]
    return cmd


def opus_turn(text: str, role: str, workdir: Path, record: dict, resume: str | None = None) -> str:
    cmd = claude_cmd(role, resume)
    t0 = time.time()
    p = subprocess.run(cmd, input=text, capture_output=True, text=True, cwd=workdir,
                       timeout=3 * 3600)
    try:
        raw = json.loads(p.stdout)
    except json.JSONDecodeError:
        sys.exit(f"claude -p did not return JSON (exit {p.returncode}):\n{p.stdout[:500]}\n{p.stderr[:500]}")
    record["exchanges"].append({"command": cmd, "cwd_kind": "new empty temporary directory",
                                "response": raw, "seconds": round(time.time() - t0)})
    if raw.get("is_error") or not raw.get("result"):
        sys.exit(f"claude -p returned an error: {str(raw)[:500]}")
    record["session_id"] = raw.get("session_id")
    return raw["result"]


# ------------------------------------------------------------------ OpenRouter (free tier)

def api_key() -> str:
    key = os.environ.get("OPENROUTER_API_KEY") or (KEY_FILE.read_text().strip()
                                                   if KEY_FILE.exists() else "")
    if not key:
        sys.exit(f"set OPENROUTER_API_KEY or put the key in {KEY_FILE}")
    return key


def free_body(model: str, messages: list[dict]) -> dict:
    model_id = FREE_MODELS[model]
    if not model_id.endswith(":free"):
        sys.exit(f"refusing {model_id}: only free models may be called")
    return {"model": model_id, "messages": messages, "max_tokens": MAX_TOKENS,
            "reasoning": {"effort": "high"}, "usage": {"include": True},
            "provider": {"max_price": {"prompt": 0, "completion": 0}}}


def post(body: dict) -> dict:
    """One request; rate limits, server errors and dropped connections are retried up to nine
    times, waiting a minute longer each time. Any other refusal stops the run."""
    for attempt in range(10):
        req = urllib.request.Request(URL, data=json.dumps(body).encode(), method="POST",
                                     headers={"Authorization": f"Bearer {api_key()}",
                                              "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=1800) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")
            if (e.code != 429 and e.code < 500) or attempt == 9:
                sys.exit(f"OpenRouter refused the request: HTTP {e.code}\n{detail[:800]}")
            print(f"HTTP {e.code}; retrying in {60 * (attempt + 1)} s", file=sys.stderr)
            time.sleep(60 * attempt)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if attempt == 9:
                sys.exit(f"the request failed: {e}")
            print(f"{e}; retrying in 60 s", file=sys.stderr)
        time.sleep(60)
    raise AssertionError("unreachable")


def free_turn(model: str, messages: list[dict], record: dict) -> str:
    body = free_body(model, messages)
    for attempt in range(4):
        t0 = time.time()
        raw = post(body)
        cost = float((raw.get("usage") or {}).get("cost") or 0)
        if cost > 0:
            record["exchanges"].append({"request": body, "response": raw})
            sys.exit(f"stopping: the reply reports a cost of ${cost}")
        choice = (raw.get("choices") or [{}])[0]
        text = (choice.get("message") or {}).get("content")
        if text and choice.get("finish_reason") != "error":
            record["exchanges"].append({"request": body, "response": raw,
                                        "seconds": round(time.time() - t0)})
            if choice.get("finish_reason") != "stop":
                print(f"warning: finish_reason {choice.get('finish_reason')}", file=sys.stderr)
            return text
        record.setdefault("provider_errors", []).append({"request": body, "response": raw})
        print("no reply text; retrying in 60 s", file=sys.stderr)
        time.sleep(60)
    sys.exit("the provider returned no reply; nothing was saved")


# ------------------------------------------------------------------ runs

def log(phase: str, row: dict) -> None:
    path = OUT / phase / "run_log.csv"
    lock = open(OUT / phase / ".run_log.lock", "w")
    fcntl.flock(lock, fcntl.LOCK_EX)
    rows = []
    if path.exists():
        with open(path, newline="", encoding="utf-8") as f:
            rows = [r for r in csv.DictReader(f) if r["run"] != row["run"]]
    rows.append(row)
    rows.sort(key=lambda r: r["run"])
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=LOG_FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    lock.close()


def relog(phase: str) -> int:
    """Rebuild run_log.csv from the saved .json records (several runners may write at once)."""
    d = OUT / phase / "responses"
    rows = []
    for js in sorted(d.glob("*.json")):
        record = json.loads(js.read_text(encoding="utf-8"))
        s = js.stem
        status = "ok" if (d / f"{s}.md").exists() else "failed"
        model = record["model"]
        rows.append({"run": s, "date": record["date"],
                     "model_requested": OPUS if model == "opus" else FREE_MODELS[model],
                     "prompt_sha256": record["prompt_sha256"], "status": status,
                     "corrections": 1 if record.get("correction") else 0,
                     **summarize(model, record)})
    with open(OUT / phase / "run_log.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=LOG_FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} runs logged")
    return 0


def summarize(model: str, record: dict) -> dict:
    served, provider, cost, tin, tout, secs = set(), set(), 0.0, 0, 0, 0
    for ex in record["exchanges"]:
        raw = ex["response"]
        secs += ex.get("seconds", 0)
        if model == "opus":
            served |= set((raw.get("modelUsage") or {}).keys())
            provider.add("Claude Code subscription")
            u = raw.get("usage") or {}
            tin += u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) \
                + u.get("cache_creation_input_tokens", 0)
            tout += u.get("output_tokens", 0)
        else:
            served.add(raw.get("model", ""))
            provider.add(raw.get("provider", ""))
            u = raw.get("usage") or {}
            cost += float(u.get("cost") or 0)
            tin += u.get("prompt_tokens", 0)
            tout += u.get("completion_tokens", 0)
    return {"model_served": " ".join(sorted(served)), "provider": " ".join(sorted(provider)),
            "cost_usd": f"{cost:.4f}", "input_tokens": tin, "output_tokens": tout,
            "seconds": secs}


def freeze_ratings(phase: str) -> None:
    """Write <phase>/site_ratings.csv from challenge.toml before the phase's first run."""
    f = OUT / phase / "site_ratings.csv"
    if f.exists():
        return
    f.parent.mkdir(parents=True, exist_ok=True)
    import tomllib
    reg = tomllib.loads((ROOT / "static/documents/new_bom_challenge/challenge.toml").read_text())
    with f.open("w", newline="") as out:
        w = csv.writer(out)
        w.writerow(["question", "rating"])
        for q in reg["question"]:
            w.writerow([q["n"], q["rating"]])


def use_round(phase: str) -> list[int]:
    """A recheck round reads its own packets and frozen copies; return the batches it has."""
    if (OUT / phase / "packets").is_dir():
        build_packets.use(phase)
        return sorted(int(p.stem[-2:]) for p in (OUT / phase / "packets").glob("batch_*.md"))
    return list(range(1, build_packets.BATCHES + 1))


def run(phase: str, model: str, role: str, batch: int, rep: int = 1) -> int:
    if role == "factcheck" and model != "opus":
        sys.exit("the fact-checker runs on opus only (it needs web tools)")
    use_round(phase)
    md, js = paths(phase, model, role, batch, rep)
    freeze_ratings(phase)
    prompt = build_packets.prompt(role, batch)
    record = {"phase": phase, "model": model, "role": role, "batch": batch, "repeat": rep,
              "date": dt.date.today().isoformat(),
              "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(), "exchanges": []}
    workdir = Path(tempfile.mkdtemp(prefix="review-"))
    try:
        if model == "opus":
            reply = opus_turn(prompt, role, workdir, record)
        else:
            messages = [{"role": "user", "content": prompt}]
            reply = free_turn(model, messages, record)
        md.write_text(reply, encoding="utf-8")
        corrections = 0
        found = check.check(md, role, batch)
        if found:
            corrections = 1
            msg = check.correction(found)
            record["correction"] = msg
            if model == "opus":
                reply = opus_turn(msg, role, workdir, record, resume=record["session_id"])
            else:
                messages += [{"role": "assistant", "content": reply},
                             {"role": "user", "content": msg}]
                reply = free_turn(model, messages, record)
            md.write_text(reply, encoding="utf-8")
            found = check.check(md, role, batch)
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
    status = "ok" if not found else "failed"
    if found:
        md.rename(md.with_suffix(".failed.md"))
    js.write_text(json.dumps(record, indent=1, ensure_ascii=False), encoding="utf-8")
    log(phase, {"run": stem(model, role, batch, rep), "date": record["date"],
                "model_requested": OPUS if model == "opus" else FREE_MODELS[model],
                "prompt_sha256": record["prompt_sha256"], "status": status,
                "corrections": corrections, **summarize(model, record)})
    print(f"{stem(model, role, batch, rep)}: {status}" + (f" ({'; '.join(found)})" if found else ""))
    return 0 if status == "ok" else 1


def batch_all(phase: str, model: str, roles: tuple[str, ...], reps: int = 1) -> int:
    """Every missing run of one model. For a free model, a run the provider refuses is skipped
    and left missing, so a later call retries it; an Opus error stops the batch."""
    missing = 0
    for rep in range(1, reps + 1):
        for b in use_round(phase):
            for role in roles:
                if role == "factcheck" and model != "opus":
                    continue
                md, _ = paths(phase, model, role, b, rep)
                if md.exists() or md.with_suffix(".failed.md").exists():
                    continue
                try:
                    run(phase, model, role, b, rep)
                except SystemExit as e:
                    if model == "opus":
                        raise
                    missing += 1
                    print(f"{stem(model, role, b, rep)}: skipped ({str(e)[:200]})", file=sys.stderr)
    return 1 if missing else 0


def audit(model: str = "nemotron") -> int:
    """Protocol §7: the neutral prompt without its stance paragraph and reply format, sent to a
    free non-Claude model, asking for wording that favors either side."""
    p = build_packets.prompt("neutral", 1)
    stance = build_packets.read("stance_neutral.md")
    p = p.replace(stance, "[stance paragraph removed]")
    p = p.split("# Reply format")[0]
    request = (build_packets.read("audit_request.md") + "\n\n---\n\n" + p)
    out = OUT / "audits"
    out.mkdir(parents=True, exist_ok=True)
    (out / "audit_request_v1.md").write_text(request, encoding="utf-8")
    record = {"exchanges": []}
    reply = free_turn(model, [{"role": "user", "content": request}], record)
    (out / f"audit_{model}.md").write_text(reply, encoding="utf-8")
    (out / f"audit_{model}.json").write_text(json.dumps(record, indent=1, ensure_ascii=False))
    print(f"wrote {out / f'audit_{model}.md'}")
    return 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["run"]:
        return run(argv[1], argv[2], argv[3], int(argv[4]), int(argv[5]) if len(argv) > 5 else 1)
    if argv[:1] == ["batch"]:
        roles = tuple(argv[3].split(",")) if len(argv) > 3 and argv[3] else ROLES
        reps = int(argv[4]) if len(argv) > 4 else 1
        return batch_all(argv[1], argv[2], roles, reps)
    if argv[:1] == ["relog"]:
        return relog(argv[1])
    if argv[:1] == ["audit"]:
        return audit(*argv[1:2])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
