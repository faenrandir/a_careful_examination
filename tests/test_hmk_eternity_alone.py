"""The eternity-alone analysis's data are complete, and its outputs come from that data.

Standard library and pytest only (§C.6): the stdlib module `weights.py` is imported here, and the
matplotlib figure script never is. Its figures are checked through the input hash they carry.
"""

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "analysis" / "hmk_eternity_alone"))

import build_dossier  # noqa: E402
import review  # noqa: E402
import weights  # noqa: E402


def test_evidence_rows_are_complete_and_quote_the_letter():
    """§V.16: every row uses the codebook, every letter quote occurs once, clusters bound their rows."""
    errors = weights.validate(weights.load())
    assert not errors, "\n".join(errors)


def test_validation_catches_a_misquoted_letter_row():
    """§V.16: a letter quote that is not in the transcript fails validation."""
    data = weights.load()
    data["evidence.csv"] = [dict(r) for r in data["evidence.csv"]]
    row = next(r for r in data["evidence.csv"] if r["id"] == "L14")
    row["quote"] = "The step I now am taking is for eternity alone"
    assert any("L14 quote" in e for e in weights.validate(data))


def test_validation_catches_a_cluster_heavier_than_its_rows():
    """§V.16: a cluster weight above the product of its rows fails validation."""
    data = weights.load()
    data["clusters.csv"] = [dict(c) for c in data["clusters.csv"]]
    belief = next(c for c in data["clusters.csv"] if c["cluster"] == "belief")
    belief["weight"] = belief["high"] = "9.0"
    assert any("belief weight must lie between" in e for e in weights.validate(data))


def test_results_regenerate_from_inputs():
    """§V.17: weights.py reproduces results.csv, summary.csv and table.csv byte for byte."""
    for name, text in weights.outputs(weights.load()).items():
        checked_in = (weights.DATA_DIR / name).read_text(encoding="utf-8")
        assert checked_in == text, f"{name} is stale; run python3 analysis/hmk_eternity_alone/weights.py"


def test_figures_carry_current_input_hash():
    """§V.18: every figure of the analysis was drawn from the checked-in inputs."""
    figures = sorted(weights.DATA_DIR.glob("fig*.svg"))
    assert len(figures) >= 3, "missing figures; run uv run analysis/hmk_eternity_alone/figures.py"
    current = weights.input_hash()
    for fig in figures:
        found = re.search(r"input-sha256: ([0-9a-f]{64})", fig.read_text(encoding="utf-8"))
        assert found, f"{fig.name} carries no input hash"
        assert found.group(1) == current, (
            f"{fig.name} was drawn from other data; run uv run analysis/hmk_eternity_alone/figures.py"
        )


# --- the blinded review (§V.24, §V.25) ------------------------------------------------------------


def _shingles(text: str, n: int = 8) -> set[str]:
    words = re.findall(r"[a-z0-9]+", text.lower().replace("\u2019", "'"))
    return {" ".join(words[i:i + n]) for i in range(len(words) - n + 1)}


def test_prompts_regenerate_and_carry_no_judgment():
    """§V.24: the prompts regenerate, differ only in stance, leak no curator reasoning, and match
    the hash frozen in protocol.md."""
    data = build_dossier.load()
    assert not build_dossier.validate(data)
    prompts = build_dossier.outputs(data)
    for name, text in prompts.items():
        checked_in = (build_dossier.REVIEW_DIR / name).read_text(encoding="utf-8")
        assert checked_in == text, f"{name} is stale; run python3 analysis/hmk_eternity_alone/build_dossier.py"

    start, end = (re.escape(m) for m in build_dossier.STANCE_MARK)
    stances = [prompts[f"prompt_{s}.md"] for s in build_dossier.STANCES]
    bodies = {re.sub(f"{start}.*?{end}", "", text, flags=re.S) for text in stances}
    assert len(bodies) == 1, "the prompts differ outside the stance paragraph"

    sources = data["letter"] + " ".join(r["quote"] for r in data["rows"])
    sources += " ".join(i["context"] for i in data["items"])
    allowed = _shingles(sources)
    judged = [r.get("note", "") for r in weights.read_csv("evidence.csv")]
    judged += [r.get("reason", "") for r in weights.read_csv("clusters.csv")]
    curator = set().union(*(_shingles(j) for j in judged)) - allowed
    prompt = prompts["prompt_neutral.md"]
    leaked = curator & _shingles(prompt)
    assert not leaked, f"curator reasoning in the prompts: {sorted(leaked)[:5]}"
    assert not re.search(r"\d\s*×", prompt), "a weight-like value appears in the prompts"

    protocol = (build_dossier.REVIEW_DIR / "protocol.md").read_text(encoding="utf-8")
    frozen = re.search(r"prompts-sha256: ([0-9a-f]{64})", protocol)
    assert frozen and frozen.group(1) == build_dossier.prompt_hash(), (
        "the prompts changed after preregistration; record the change in protocol.md"
    )


def _reply(rows=None, clusters=None, prior="0.1", q3="No, none."):
    """A complete reply in the template's format; rows and clusters default to neither,1."""
    s = build_dossier.structure(build_dossier.load())
    rows = rows or {}
    clusters = clusters or {}
    lines = ["```csv", build_dossier.ROW_HEADER]
    lines += [f"{r},{rows.get(r, 'neither,1')},a reason" for r in s["rated_rows"]]
    lines += ["```", "", "```csv", build_dossier.CLUSTER_HEADER]
    lines += [f"{c['code']},{clusters.get(c['code'], 'neither,1')},\"a reason, with a comma\""
              for c in s["rated_clusters"]]
    lines += ["```", "```csv", build_dossier.PRIOR_HEADER, f"{prior},a reason", "```",
              "```csv", build_dossier.FLAG_HEADER, "missing,,something else", "```",
              "```csv", build_dossier.DISCLOSURE_HEADER, "Q1,No", "Q2,Unsure", f'Q3,"{q3}"',
              "Q4,a model", "```"]
    return "\n".join(lines)


def test_reply_validation():
    """§V.25: a complete reply passes; missing items, bad values, out-of-bounds clusters, and a
    reported search are caught."""
    def check(text):
        return review.validate(review.parse(text))

    # C01 holds L12 to L17. Rows eo 1.2, eo 1.8, eo 1.2 (the rest neither) allow 1.8 to 2.592.
    rows = {"L13": "eo,1.2", "L14": "eo,1.8", "L16": "eo,1.2"}
    assert check(_reply(rows, {"C01": "eo,2.2"})) == ([], [])
    errors, _ = check(_reply(rows, {"C01": "eo,3"}))
    assert any("C01" in e and "stronger" in e for e in errors)
    errors, _ = check(_reply(rows, {"C01": "eo,1.5"}))
    assert any("C01" in e and "weaker" in e for e in errors)
    errors, _ = check(_reply(rows, {"C01": "te,1.1"}))
    assert any("C01" in e for e in errors)

    # Rows that point both ways bound the cluster on both sides, with no floor.
    mixed = {"L13": "eo,1.5", "L14": "te,1.5"}
    assert check(_reply(mixed, {"C01": "neither,1"})) == ([], [])
    errors, _ = check(_reply(mixed, {"C01": "te,1.6"}))
    assert any("C01" in e for e in errors)

    text = _reply().replace("L05,neither,1,a reason\n", "")
    assert any("row L05 is not rated" in e for e in check(text)[0])
    assert any("strength 1 exactly" in e for e in check(_reply({"L01": "eo,1"}))[0])
    assert any("between 0 and 1" in e for e in check(_reply(prior="1.2"))[0])
    assert check(_reply(q3="Yes, I searched."))[1], "a reported search must be fatal"
    assert review.run_name(Path("gemini_con_r3.md")) == {"model": "gemini", "stance": "con", "repeat": 3}
    assert review.run_name(Path("gemini_skeptic_r3.md")) is None


def test_api_run_sends_only_the_prompt():
    """§V.24: an API run sends the stance's prompt file unchanged as the only message, to a pinned
    model, with no system prompt, tools, plugins, or web search."""
    sys.path.insert(0, str(REPO_ROOT / "analysis" / "hmk_eternity_alone"))
    import run_api

    for stance in build_dossier.STANCES:
        messages = run_api.first_messages(stance)
        prompt = (build_dossier.REVIEW_DIR / f"prompt_{stance}.md").read_text(encoding="utf-8")
        assert messages == [{"role": "user", "content": prompt}]
        for model in review.MODELS:
            body = run_api.request_body(model, messages)
            assert set(body) == {"model", "messages", "reasoning", "max_tokens", "usage"}
            assert body["model"] == run_api.API_MODELS[model] and ":" not in body["model"]
