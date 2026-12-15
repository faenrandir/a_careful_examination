# Statement registry invariants

Covers the registry of statements about those who leave (§D.8), its exports (§I.9), and the page
built from it, /how-those-who-leave-are-viewed/ (§I.10).

### V20 — Every registry record is complete and uses the vocabulary

`statements.toml` has the four groups in order; every source, claim, and statement has a unique
id and its required fields; every coded field holds values from the vocabularies in
`scripts/export_statements.py`; every statement names an existing claim and source; every claim
has a statement; dates are `YYYY[-MM[-DD]]` (a statement's `said` may be `YYYY/YYYY`); a statement
with no `said` date has a `said_note`; and a removed source says where its text went.

Test: tests/test_statements.py::test_registry_is_complete

### V21 — The exports regenerate from the registry

Running `export_statements.py` on the checked-in `statements.toml` reproduces the checked-in
`statements.csv` and `statements.json` byte for byte, so a download never disagrees with the page.

Test: tests/test_statements.py::test_exports_regenerate_from_registry

### V22 — The page keeps every anchor it had when it moved to the registry

Every element id on /how-those-who-leave-are-viewed/ as released on 2026-12-14 (listed in
`tests/fixtures/how_those_who_leave_anchors.txt`) still exists on the built page, so links into
the page keep working after headings move into the registry (§C.2). A claim's `id` is its anchor.

Test: tests/test_statements.py::test_published_anchors_survive

### V23 — Every statement carries its sort keys and every order is handled

Every statement on the built page carries `data-said`, `data-published`, `data-type`, and
`data-status`, and appears once; the page script handles each `?sort=` value of §I.10.

Test: tests/test_statements.py::test_statements_carry_sort_keys
