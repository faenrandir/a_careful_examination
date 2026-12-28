# Theology catalogue invariants

Covers the catalogue of the Book of Mormon's doctrines and their parallels before 1830 (§T.37):
`static/documents/bom_theology/` and the page /book-of-mormon-theology-and-its-milieu/.

### V58 — Every doctrine is placed and graded

Every `[[doctrine]]` in `catalogue.toml` has a unique id, a category from the fixed list, at least
one verse reference in the form `Book chapter:verse`, and a grade from A, B, C, D, N, or "not yet
searched".

Test: tests/test_bom_theology.py::test_every_doctrine_is_placed_and_graded

### V59 — A graded doctrine rests on a verified source before 1830

A doctrine graded A to D has at least one parallel, every parallel's year of first publication is
before 1830, and every parallel appears in `verify.csv` with its quotation found in the fetched
source.

Test: tests/test_bom_theology.py::test_graded_doctrines_rest_on_verified_sources

### V60 — A doctrine graded N records its searches

A doctrine graded N has at least four logged searches in `searches.csv`.

Test: tests/test_bom_theology.py::test_grade_n_records_its_searches

### V61 — Every claim of new theology has a verdict

Every `[[claim]]` in `claims.toml` names only doctrines that exist in the catalogue and has a
verdict. A claim names no doctrine only when its verdict is that it is general or that the book does
not teach what it claims.

Test: tests/test_bom_theology.py::test_every_claim_has_a_verdict

### V62 — Both readings cover the book

Every row of `inventory_A.tsv` and `inventory_B.tsv` names a doctrine of the catalogue, "quotation",
or "none", and every doctrine of the catalogue is named by at least one row, except those whose
`found_by` is "claims check" or "completeness challenge" (added when a published claim or the
review named a teaching both readings missed).

Test: tests/test_bom_theology.py::test_inventories_map_to_the_catalogue
