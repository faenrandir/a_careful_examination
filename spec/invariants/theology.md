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

### V63 — Every quotation and reference links to where it stands

`links.csv` has a row for every parallel. An Internet Archive parallel links to a page of its
item (`/page/`) on which `links.py` found its quotation; a King James parallel links to its verse
in the Church's online edition, and its quotation was found in that verse; only a source that is
neither links to the whole work. `bom_links.csv` has a row for every Book of Mormon reference in
the catalogue, linking to verses that exist.

Test: tests/test_bom_theology.py::test_quotations_and_references_link_to_their_place

### V64 — The surprise labels, the companion page, and the slides follow the data

`review/surprise.csv` rates every doctrine of the catalogue, from at least two runs of each of two
models, and `catalogue.csv` gives every doctrine the surprise label that `build.py`'s rule derives
from its grade and ratings: "none" exactly for grades D and N, and "high" only for grades A and B.
The companion page `/book-of-mormon-theology-catalogue/` holds the generated catalogue and
challenge tables and links back to the analysis page, which links to it and to the slides. Every
split-screen slide in `deck.toml` names a doctrine of the catalogue and parallels it has, and every
quotation on a slide occurs in the verse or verified parallel it is drawn from (`deck.py` refuses to
build otherwise).

Test: tests/test_bom_theology.py::test_surprise_companion_and_slides_follow_the_data
