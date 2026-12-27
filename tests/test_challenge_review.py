"""Checks on the blind review of the challenge response (spec/invariants/challenge_review.md)."""

from __future__ import annotations

import csv
import hashlib
import json
import re
import subprocess
import tomllib
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "static" / "documents" / "challenge_review"
SCRIPTS = ROOT / "analysis" / "challenge_review"
PHASES = sorted(p.name for p in DATA.glob("phase*") if p.is_dir())


def manifest(path: Path) -> dict[str, str]:
    out = {}
    for line in path.read_text().splitlines():
        value, name = line.split("  ", 1)
        out[name] = value
    return out


def test_packets_are_blind_and_prompts_match_manifest():
    """§V.43: no packet shows a rating, a component, or the author's username, every question
    appears once, and each assembled prompt matches prompts.sha256."""
    seen = []
    for p in sorted((DATA / "packets").glob("*.md")):
        text = p.read_text(encoding="utf-8")
        assert "bwv549" not in text.lower(), p.name
        assert "{{ <" not in text and "## Rating" not in text and "rating-" not in text, p.name
        assert not re.search(r"^\*\*(Strong|Adequate|Partial|Weak)\.\*\*", text, re.M), p.name
        if p.name.startswith("batch_"):
            seen += [int(n) for n in re.findall(r"^## Question (\d+)$", text, re.M)]
    assert sorted(seen) == list(range(1, 51))
    for name, value in manifest(DATA / "prompts.sha256").items():
        role, n = name.rsplit("_", 1)
        out = subprocess.run([sys.executable, str(SCRIPTS / "build_packets.py"), "prompt", role, n],
                             capture_output=True, check=True).stdout
        assert hashlib.sha256(out).hexdigest() == value, f"{name}: rebuild the packets"


@pytest.mark.parametrize("phase", PHASES)
def test_counted_replies_passed_the_check(phase):
    """§V.44: every logged run is either a valid reply (it passes check.py) or a kept failed
    reply, and every run used its phase's frozen prompt."""
    d = DATA / phase
    frozen = manifest(d / "prompts.sha256")
    if not (d / "run_log.csv").exists():
        pytest.skip(f"{phase} has not started")
    with open(d / "run_log.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert rows
    for r in rows:
        model, role, b = re.sub(r"_r\d+$", "", r["run"]).rsplit("_", 2)
        assert r["prompt_sha256"] == frozen[f"{role}_{b[1:]}"], r["run"]
        record = json.loads((d / "responses" / f"{r['run']}.json").read_text())
        assert record["prompt_sha256"] == r["prompt_sha256"]
        if r["status"] == "ok":
            md = d / "responses" / f"{r['run']}.md"
            res = subprocess.run([sys.executable, str(SCRIPTS / "check.py"), str(md), role,
                                  str(int(b[1:]))], capture_output=True, text=True)
            assert res.returncode == 0, f"{r['run']}: {res.stdout[:300]}"
        else:
            assert (d / "responses" / f"{r['run']}.failed.md").exists(), r["run"]
        if model != "opus":
            assert float(r["cost_usd"]) == 0, f"{r['run']} cost money"


@pytest.mark.parametrize("phase", [p for p in PHASES if (DATA / p / "figures.sha256").exists()])
def test_results_were_computed_from_current_replies(phase):
    """§V.45: the results manifest matches the current replies and the site's ratings as frozen
    for the phase."""
    d = DATA / phase
    h = hashlib.sha256()
    files = sorted((d / "responses").glob("*.md"))
    files = [f for f in files if not f.name.endswith(".failed.md") and "_factcheck_" not in f.name]
    files.append(d / "site_ratings.csv")
    for f in files:
        h.update(f.name.encode() + b"\0" + f.read_bytes() + b"\0")
    lines = (d / "figures.sha256").read_text().splitlines()
    assert lines[0] == f"input {h.hexdigest()}", "rerun aggregate.py"
    for line in lines[1:]:
        value, name = line.split("  ", 1)
        assert hashlib.sha256((d / name).read_bytes()).hexdigest() == value, name


def test_text_measurements_match_sources():
    """§V.46: the Q24/Q25/Q37 measurements were computed from the recorded texts, unedited."""
    meas = ROOT / "static" / "documents" / "challenge_measurements"
    rates = ROOT / "static" / "documents" / "coincidence_base_rates"
    recorded = {d["name"]: d["sha256"]
                for d in tomllib.loads((rates / "sources.toml").read_text())["download"]}
    lines = (meas / "outputs.sha256").read_text().splitlines()
    assert len(lines) == 8, "two sources, four data files, and two generated tables"
    lines += (meas / "q37_chiasm.sha256").read_text().splitlines()
    for line in lines:
        value, name = line.split("  ", 1)
        if name.startswith("source:"):
            assert recorded[name[len("source:"):]] == value, name
        else:
            assert hashlib.sha256((meas / name).read_bytes()).hexdigest() == value, name
