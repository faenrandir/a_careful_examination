"""The classification survey's data are complete, and its outputs come from that data.

Standard library and pytest only (§C.6): the stdlib module `survey.py` is imported here, and the
matplotlib figure script never is. Its figures are checked through the input hash they carry.
"""

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "analysis" / "mormonism_classification"))

import survey  # noqa: E402


def test_survey_rows_are_complete():
    """§V.13: every survey row fills its columns from the codebook and cites its quotation."""
    errors = survey.validate(survey.load())
    assert not errors, "\n".join(errors)


def test_results_regenerate_from_inputs():
    """§V.14: survey.py reproduces results.csv and table.csv byte for byte."""
    for name, text in survey.outputs(survey.load()).items():
        checked_in = (survey.DATA_DIR / name).read_text(encoding="utf-8")
        assert checked_in == text, (
            f"{name} is stale; run python3 analysis/mormonism_classification/survey.py"
        )


def test_figures_carry_current_input_hash():
    """§V.15: every survey figure was drawn from the checked-in inputs."""
    figures = sorted(survey.DATA_DIR.glob("fig*.svg"))
    assert figures, "no survey figures; run uv run analysis/mormonism_classification/figures.py"
    current = survey.input_hash()
    for fig in figures:
        found = re.search(r"input-sha256: ([0-9a-f]{64})", fig.read_text(encoding="utf-8"))
        assert found, f"{fig.name} carries no input hash"
        assert found.group(1) == current, (
            f"{fig.name} was drawn from other data; run uv run analysis/mormonism_classification/figures.py"
        )


def test_rubric_scores_the_maintainers_anchors():
    """§D.6: the rubric reproduces the three anchors the survey was designed around."""

    def source(**facts):
        base = dict.fromkeys(survey.SOURCE_COLUMNS, "")
        return base | facts

    pastor = source(credential="none", venue="ministry-or-popular", stake="traditional-christian",
                    stake_level="apologetic", aim="normative")
    apologist_phd = source(credential="doctorate-academic", venue="confessional-press",
                           stake="traditional-christian", stake_level="institutional",
                           aim="normative")
    professor = source(credential="doctorate-academic", venue="university-press", stake="none",
                       stake_level="none", aim="descriptive")
    scores = [(survey.academic_score(s), survey.objectivity_score(s))
              for s in (pastor, apologist_phd, professor)]
    assert scores == [(1, 1), (4, 2), (5, 5)]
