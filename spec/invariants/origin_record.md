# Documentary record invariants

Covers the documentary record of the Book of Mormon's origin: its data (§D.13), its commands
(§I.15), and its page /documentary-record-of-book-of-mormon-origins/.

### V39 — Every claim in the record cites a catalogued document and defined codes

Each row of `claims.csv` names, in `ref`, a document in `emd_documents.csv` (as `EMD
<volume>:<start page>`) or in `early_documents.csv`; its `claim` is defined for its `topic` in
`topics.toml`, as is each side of every conflict; and its stance and access take the fixed values
`believer`, `critic`, `outsider` and `first-hand`, `reported`. `emd_documents.csv` numbers each
collection's documents without gaps.

Test: tests/test_bom_origin_record.py::test_claims_resolve

### V40 — Every record figure was drawn from the current data

The `input` line of `figures.sha256` equals the hash of the four inputs (name, NUL, bytes, NUL, in
the order `summarize.py` lists them), every other line equals the hash of the output it names, and
each SVG figure's stamp carries the same input hash.

Test: tests/test_bom_origin_record.py::test_figures_carry_current_input_hash
