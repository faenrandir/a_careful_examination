"""The statement registry is complete, its exports are current, and its page keeps its anchors
(spec/invariants/statements.md). Standard library and pytest only (§C.6)."""

import re
from pathlib import Path

import export_statements as reg

FIXTURES = Path(__file__).resolve().parent / "fixtures"
PAGE = Path("how-those-who-leave-are-viewed") / "index.html"
SORTS = ("theme", "published-desc", "published-asc", "said-desc", "said-asc")


def test_registry_is_complete():
    """§V.20: every registry record fills its fields from the vocabularies and its references resolve."""
    errors = reg.validate(reg.load())
    assert not errors, "\n".join(errors)


def test_validation_catches_a_bad_record():
    """§V.20: the validator rejects an unknown code, a missing source, and an undated statement."""
    data = reg.load()
    bad = dict(data["statement"][0], cause=["not-a-cause"], source="no-such-source", said="")
    bad.pop("said_note", None)
    data["statement"] = [bad] + data["statement"][1:]
    errors = "\n".join(reg.validate(data))
    assert "not in the vocabulary" in errors
    assert "does not exist" in errors
    assert "no said date" in errors


def test_exports_regenerate_from_registry():
    """§V.21: export_statements.py reproduces statements.csv and statements.json byte for byte."""
    for name, text in reg.outputs(reg.load()).items():
        checked_in = (reg.DATA_DIR / name).read_text(encoding="utf-8")
        assert checked_in == text, f"{name} is stale; run python3 scripts/export_statements.py"


def test_published_anchors_survive(site):
    """§V.22: every element id the page had on 2026-12-14 still exists on the built page."""
    html = (site / PAGE).read_text(encoding="utf-8")
    ids = set(re.findall(r' id="([^"]+)"', html))
    expected = (FIXTURES / "how_those_who_leave_anchors.txt").read_text(encoding="utf-8").split()
    missing = [a for a in expected if a not in ids]
    assert not missing, f"anchors lost from {PAGE}: {missing}"
    claims = {c["id"] for c in reg.load()["claim"]}
    assert claims <= ids, f"claims with no heading on the page: {sorted(claims - ids)}"


def test_statements_carry_sort_keys(site):
    """§V.23: each statement appears once with its sort keys, and the script handles every order."""
    html = (site / PAGE).read_text(encoding="utf-8")
    items = re.findall(r'<div class="statement" id="(s\d{3})"([^>]*)>', html)
    expected = [s["id"] for s in reg.load()["statement"]]
    assert sorted(i for i, _ in items) == sorted(expected), "statements missing or repeated on the page"
    for sid, attrs in items:
        for key in ("data-said", "data-published", "data-type", "data-status"):
            assert key in attrs, f"{sid} lacks {key}"
    for mode in SORTS:
        assert f'data-sort="{mode}"' in html, f"no control for ?sort={mode}"
    assert "sorts = ['theme', 'published-desc', 'published-asc', 'said-desc', 'said-asc']" in html
    assert "<p>" not in html.split('id="statement-controls"')[1].split("</script>")[0], (
        "Markdown split the page script into paragraphs; remove blank lines from it"
    )
