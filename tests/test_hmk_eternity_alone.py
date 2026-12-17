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
    """§V.16: every row uses the codebook, letter quotes occur once without overlap, and the replies
    are valid and balanced."""
    errors = weights.validate(weights.load())
    assert not errors, "\n".join(errors)


def test_validation_catches_a_misquoted_letter_row():
    """§V.16: a letter quote that is not in the transcript fails validation."""
    data = weights.load()
    data["rows"] = [dict(r) for r in data["rows"]]
    row = next(r for r in data["rows"] if r["id"] == "L14")
    row["quote"] = "The step I now am taking is for eternity alone"
    assert any("L14 quote" in e for e in weights.validate(data))


def test_validation_catches_an_unbalanced_design():
    """§V.16: a missing reply leaves its model × stance cell short, which fails validation."""
    data = weights.load()
    data["replies"] = {k: v for k, v in data["replies"].items() if k != "gemini_con_r3"}
    errors = weights.validate(data)
    assert any("same number of runs" in e for e in errors)
    assert any("gemini_con_r3 has no reply" in e for e in errors)


def test_pooling_is_the_mean_of_the_runs_log_odds():
    """§V.26: each run's posterior is its prior times its cluster weights, a one-row cluster takes
    its row's rating, the pooled log odds is the mean over runs, and the variance splits exactly."""
    s = {"clusters": [{"id": "K1", "code": "K1"}, {"id": "K2", "code": "K2"}],
         "members": {"K1": ["A", "B"], "K2": ["C"]}}
    runs = []
    # log2 posterior odds = model (+1/-1) + stance (+3/-1) + repeat (+1/-1), with no interaction.
    for model, a in (("m1", 1), ("m2", -1)):
        for stance, b in (("s1", 3), ("s2", -1)):
            for repeat, e in ((1, 1), (2, -1)):
                reply = {"prior": 2 / 3 if e > 0 else 1 / 3,
                         "rows": {"A": ("eo", 4.0, "", ""), "B": ("neither", 1.0, "", ""),
                                  "C": ("eo", 8.0, "", "") if b > 0 else ("te", 2.0, "", "")},
                         "clusters": {"K1": ("eo", 2.0, "", "") if a > 0 else ("te", 2.0, "", "")}}
                run = weights.run_ratings(reply, s)
                assert abs(weights.posterior(run) - (a + b + e)) < 1e-12
                runs.append({"model": model, "stance": stance, **run})
    pooled = weights.pool(runs)
    assert abs(pooled["log2_odds"] - 1) < 1e-12 and abs(weights.prob(pooled["log2_odds"]) - 2 / 3) < 1e-12
    assert abs(pooled["prior"]) < 1e-12
    assert abs(pooled["clusters"]["K1"]) < 1e-12 and abs(pooled["clusters"]["K2"] - 1) < 1e-12
    want = {"model": 8, "stance": 32, "interaction": 0, "repeat": 8, "total": 48}
    for k, v in want.items():
        assert abs(pooled["ss"][k] - v) < 1e-9, (k, pooled["ss"][k])


def test_sensitivity_rows_come_from_the_same_runs():
    """§V.26: the sensitivity rows are the mean and median of the runs' probabilities, over all runs
    and over the neutral runs, the pool without each model, and the pooled weights applied to other
    starting probabilities."""
    # log2 posterior odds: m1 neutral 0, m1 pro 2, m2 neutral -2, m2 pro 4; one cluster, prior 0.
    logs = {("m1", "neutral"): 0, ("m1", "pro"): 2, ("m2", "neutral"): -2, ("m2", "pro"): 4}
    runs = [{"model": m, "stance": s, "prior": 0.0, "clusters": {"K": v}} for (m, s), v in logs.items()]
    pooled = weights.pool(runs)
    assert abs(pooled["log2_odds"] - 1) < 1e-12
    sens = weights.sensitivity(runs, pooled)
    p = {k: weights.prob(v) for k, v in logs.items()}
    assert abs(sens["linear"] - sum(p.values()) / 4) < 1e-12
    assert abs(sens["median"] - (p[("m1", "neutral")] + p[("m1", "pro")]) / 2) < 1e-12
    assert abs(sens["neutral_linear"] - (p[("m1", "neutral")] + p[("m2", "neutral")]) / 2) < 1e-12
    assert abs(sens["neutral_median"] - sens["neutral_linear"]) < 1e-12
    assert abs(sens["without"]["m1"] - weights.prob(1)) < 1e-12
    assert abs(sens["without"]["m2"] - weights.prob(1)) < 1e-12
    # The pooled evidence is 1 in log2 (odds × 2), so a 50% start ends at 2/3 and 25% at 2/5.
    assert abs(sens["from_prior"][0.5] - 2 / 3) < 1e-12
    assert abs(sens["from_prior"][0.25] - 0.4) < 1e-12


def test_results_regenerate_from_inputs():
    """§V.17: weights.py reproduces every output file byte for byte."""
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


def test_prompts_regenerate_and_carry_no_judgment():
    """§V.24: the prompts regenerate, differ only in stance, show no weights, and match the hash
    frozen in protocol.md."""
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

    prompt = prompts["prompt_neutral.md"]
    assert not re.search(r"\d\s*×", prompt), "a weight-like value appears in the prompts"

    prior = next(i for i in data["items"] if i["id"] == "prior")["facts"]
    assert "X17" in prior and "rated in Section 6" in prior, (
        "the starting-probability section must name X17, which reports eternity-only sealings (§B.11)")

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


def test_provider_error_is_retried_not_saved(monkeypatch):
    """§V.25: a response that ends in a provider error with no text is kept as a provider error and
    the request is sent again; only the next response becomes the reply (§B.13)."""
    sys.path.insert(0, str(REPO_ROOT / "analysis" / "hmk_eternity_alone"))
    import run_api

    error = {"model": "m", "provider": "p", "choices": [
        {"finish_reason": "error", "message": {"role": "assistant", "content": None}}]}
    good = {"model": "m", "provider": "p", "choices": [
        {"finish_reason": "stop", "message": {"role": "assistant", "content": "the reply"}}]}
    responses = [error, good]
    monkeypatch.setattr(run_api, "post", lambda body: responses.pop(0))
    monkeypatch.setattr(run_api.time, "sleep", lambda s: None)
    record = {"exchanges": []}
    assert run_api.exchange("grok", run_api.first_messages2("redacted"), record) == "the reply"
    assert [x["response"] for x in record["exchanges"]] == [good]
    assert [x["response"] for x in record["provider_errors"]] == [error]


def test_correction_message_names_the_response_section():
    """§V.25: the correction message points at the prompt section that holds the response
    template, not at the clusters section (§B.10)."""
    for kind, path in (("rated", build_dossier.REVIEW_DIR / "prompt_neutral.md"),
                       ("holistic", build_dossier.REVIEW2_DIR / "prompt_holistic.md")):
        section = re.search(r"^## (\d+)\. Your response$", path.read_text(encoding="utf-8"), re.M)[1]
        assert f"exactly as in Section {section}." in review.correction_message(["x"], kind), kind


def test_correction_message_names_unfenced_blocks():
    """§V.25: a block whose header line stands outside every code fence is called unfenced in the
    correction message, not missing (§B.12); a fenced reply is unchanged."""
    text = (build_dossier.REVIEW_DIR / "responses" / "claude_neutral_r1.md").read_text(encoding="utf-8")
    bare = re.sub(r"^\s*```[^\n]*$", "", text, flags=re.M)
    errors, fatal = review.validate(review.parse(bare))
    assert not fatal and len(errors) == 4
    assert all("not inside a fenced code block" in e for e in errors), errors
    assert "fenced code block" in review.correction_message(errors)
    assert review.parse(text)["unfenced"] == set() and review.validate(review.parse(text)) == ([], [])


def _rated_arm_rows_are_valid(arm: str) -> list[str]:
    """§V.16's row checks on one rated arm's dossier: the dossier's own checks, letter quotes that
    do not overlap, and no cluster that mixes letter and other rows."""
    data = build_dossier.load_arm(arm)
    errors = build_dossier.validate(data)
    spans = sorted((*weights.letter_span(data["letter"], r["quote"]), r["id"])
                   for r in data["rows"] if r["section"] in build_dossier.LETTER_SECTIONS)
    errors += [f"{a} and {b} overlap" for (_, end, a), (start, _, b) in zip(spans, spans[1:])
               if start < end]
    errors += [f"{c} mixes letter and other rows" for c, s in weights.section_of(data).items()
               if s == "mixed"]
    return errors


def test_round2_prompts_differ_only_as_their_arm_states():
    """§V.27: the round-2 files regenerate and match the frozen hash; the holistic prompt is round
    1's neutral prompt with only the stated changes; the redacted letter only removes text; and each
    rated arm's dossier passes the row checks."""
    review2 = build_dossier.REVIEW2_DIR
    written = build_dossier.outputs2()
    assert "prompt_advocate.md" in written, "the advocate arm's rows and items are missing"
    for name, text in written.items():
        assert (review2 / name).read_text(encoding="utf-8") == text, name
    protocol = (review2 / "protocol.md").read_text(encoding="utf-8")
    assert f"round2-prompts-sha256: {build_dossier.prompt_hash2()}\n" in protocol
    assert build_dossier.arm_prompt_path("baseline") == build_dossier.REVIEW_DIR / "prompt_neutral.md"

    neutral = (build_dossier.REVIEW_DIR / "prompt_neutral.md").read_text(encoding="utf-8")
    head = written["prompt_holistic.md"].split("## 9. Your response")[0]
    for old, new in (*build_dossier.HOLISTIC_CHANGES, build_dossier.HOLISTIC_PRIOR_CHANGE):
        assert head.count(new) == 1, new[:60]
        head = head.replace(new, old)
    head = head.replace("letter above. The curator",
                        "letter above. Rate each one in the context of the whole letter. The curator")
    want = neutral.split("## 9. Clusters")[0].split("\n")
    got = head.split("\n")
    assert len(got) == len(want)
    for w, g in zip(want, got):
        assert g == w or (w.startswith("Phrase rated: ") and g == "Key passage: " + w[14:]), (w, g)

    letter = build_dossier.load()["letter"]
    redacted = written["redacted/letter.txt"]
    assert "[…]" not in letter and redacted.count("[…]") == len(build_dossier.REDACTIONS)
    position = 0
    for piece in re.split(r" ?\[…\] ?", redacted):
        found = letter.find(piece, position)
        assert found >= position, piece[:60]
        position = found + len(piece)
    base = build_dossier.load()
    arm = build_dossier.load_arm("redacted")
    removed = set(build_dossier.REDACTED_CLUSTERS)
    assert [r["id"] for r in arm["rows"]] == [r["id"] for r in base["rows"]
                                              if r["cluster"] not in removed]
    assert {r["id"] for r in base["rows"] if r["cluster"] in removed} == {
        "L03", "L04", "L05", "L09", "L10", "L11", "L18", "L19", "L20", "L21", "L22", "L23"}

    advocate = written["prompt_advocate.md"]
    assert advocate.split("## 4. ")[0] == neutral.split("## 4. ")[0]
    assert advocate.split("````text")[1].split("````")[0] == neutral.split("````text")[1].split("````")[0]
    for name in ("redacted", "advocate"):
        assert _rated_arm_rows_are_valid(name) == [], name


def _holistic_reply(letter="te,3", other="te,2", prior="0.1", posterior="0.02", q3="No, none."):
    """A complete holistic reply in the template's format."""
    return "\n".join([
        "```csv", build_dossier.PART_HEADER, f"letter,{letter},a reason",
        f'other,{other},"a reason, with a comma"', "```",
        "```csv", build_dossier.PRIOR_HEADER, f"{prior},a reason", "```",
        "```csv", build_dossier.POSTERIOR_HEADER, f"{posterior},a reason", "```",
        "```csv", build_dossier.FLAG_HEADER, "```",
        "```csv", build_dossier.DISCLOSURE_HEADER, "Q1,No", "Q2,Unsure", f'Q3,"{q3}"',
        "Q4,a model", "```"])


def test_round2_reply_validation():
    """§V.28: a holistic reply needs both parts, valid ratings, and both probabilities; a rated arm's
    reply is checked against that arm's rows; and no output is written until every run is in."""
    assert review.validate2(_holistic_reply(), "holistic") == ([], [])
    text = _holistic_reply().replace("letter,te,3,a reason\n", "")
    assert any("part letter is not rated" in e for e in review.validate2(text, "holistic")[0])
    assert any("strength 1 exactly" in e
               for e in review.validate2(_holistic_reply(other="neither,2"), "holistic")[0])
    assert any("overall probability" in e
               for e in review.validate2(_holistic_reply(posterior="1"), "holistic")[0])
    text = _holistic_reply().replace(build_dossier.POSTERIOR_HEADER, "overall,rationale")
    assert any("posterior block" in e for e in review.validate2(text, "holistic")[0])
    assert review.validate2(_holistic_reply(q3="Yes, I searched."), "holistic")[1]

    # The round-1 reply rates rows L03 to L23 that the redacted arm removes.
    errors, _ = review.validate2(_reply(), "redacted")
    assert any("L03" in e for e in errors)
    assert review.validate2(_reply(), "baseline") == ([], [])

    assert review.run_name2(Path("grok_holistic_r2.md")) == {
        "model": "grok", "arm": "holistic", "repeat": 2}
    for bad in ("grok_holistic_r3.md", "claude_pro_r1.md", "gpt_holistic_r1.md"):
        assert review.run_name2(Path(bad)) is None, bad
    assert len(review.plan2()) == 42
    assert {m for m, a, _ in review.plan2() if a == "baseline"} == set(review.ADDED_MODELS)

    data2 = {"replies": {"grok_holistic_r1": _holistic_reply()}, "run_log": []}
    errors = weights.validate2(data2)
    assert any("grok_holistic_r1 needs exactly one row" in e for e in errors)
    assert any("muse_advocate_r2.md is missing" in e for e in errors)
    assert weights.outputs2(weights.load(), data2) == {}


def test_round2_comparisons_follow_the_protocol():
    """§V.29: each model counts once in an arm's pool; the gap, coherence, redaction check, dossier
    effect, and robustness list are computed as preregistered."""
    def run(model, arm, posterior, **kw):
        return {"model": model, "arm": arm, "posterior": posterior, **kw}

    base = [run("claude", "baseline", -4, letter=-2, other=-1, c01=1, kept_letter=1),
            run("claude", "baseline", -6, letter=-2, other=-1, c01=1, kept_letter=3),
            run("grok", "baseline", -2, letter=0, other=-1, c01=2, kept_letter=1)]
    rs2 = [run("claude", "holistic", -3, letter=-1, other=-1, c01=None, product=-4),
           run("grok", "holistic", -1, letter=1, other=0, c01=None, product=-0.5),
           run("claude", "redacted", -1, letter=1, other=-1, c01=2),
           run("grok", "redacted", 0, letter=-1, other=-1, c01=0),
           run("claude", "advocate", 2, letter=1, other=1, c01=1),
           run("grok", "advocate", 4, letter=1, other=1, c01=1)]
    cmp = weights.compare2(base, rs2)
    assert cmp["pooled"] == {"baseline": -3.5, "holistic": -2, "redacted": -0.5, "advocate": 3}
    assert cmp["gap_letter"] == {"claude": 1, "grok": 1}
    assert cmp["gap_evidence"] == {"claude": 1, "grok": 2}
    assert cmp["coherence"] == {"claude": 1, "grok": -0.5}
    assert cmp["dossier_effect"] == {"claude": 7, "grok": 6}
    assert cmp["predicted_redacted"] == {"claude": 2, "grok": 1}
    rows = {r["key"]: r["value"] for r in weights.round2_summary(cmp, rs2)}
    assert rows["redaction_check"] == "does not favor EO"
    assert rows["arms_above_half"] == "advocate"
    assert rows["gap_evidence_log2"] == "1.500" and rows["dossier_effect_log2"] == "6.500"

    data = weights.load()
    rs1 = weights.runs(data)
    added = run("grok", "baseline", 0.5)
    baseline = weights.baseline_runs(data, rs1, [added, rs2[0]])
    assert sorted(r["posterior"] for r in baseline if r["model"] == "claude") == sorted(
        weights.posterior(r) for r in rs1 if r["model"] == "claude" and r["stance"] == "neutral")
    assert [r for r in baseline if r["model"] == "grok"] == [added]


def test_rerun_compares_with_the_first_runs():
    """§V.29: the repeated first round is compared with v1/ by model and pooled, and v1/ compared
    with itself shows no change."""
    v1 = weights.load(weights.V1_DIR)
    rows = weights.rerun(v1, weights.runs(v1), None)
    assert [r["model"] for r in rows] == [weights.MODEL_LABEL[m] for m in review.MODELS] + ["All models"]
    for r in rows:
        assert abs(float(r["posterior_change_log2"])) == 0 and abs(float(r["prior_change_log2"])) == 0
        assert r["x17_first"] == r["x17_repeat"]
    assert rows[-1]["runs"] == "27"
