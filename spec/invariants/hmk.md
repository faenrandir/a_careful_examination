# Eternity-alone analysis invariants

Covers the weighted-evidence analysis of Helen Mar Kimball's sealing in `analysis/hmk_eternity_alone/`
and its data (§D.7).

### V16 — Every evidence row is complete and quotes the letter exactly

Every row of `evidence.csv`, `clusters.csv`, `reliance.csv`, and `links.csv` fills its required
columns from the vocabulary in `weights.py`. Every 1881-letter row's `quote` occurs exactly once in
`letter_1881.txt` and overlaps no other row's quote. A row favors its cluster's hypothesis or
neither, and a cluster's weight lies between its strongest row and the product of its rows.

Test: tests/test_hmk_eternity_alone.py::test_evidence_rows_are_complete_and_quote_the_letter

### V17 — The analysis results regenerate from the data

Running `weights.py` on the checked-in inputs reproduces `results.csv`, `summary.csv`, and
`table.csv` byte for byte, so no published number can drift from the weights.

Test: tests/test_hmk_eternity_alone.py::test_results_regenerate_from_inputs

### V18 — Every analysis figure was drawn from the current data

Each `fig*.svg` in the analysis folder carries the SHA-256 of the inputs it was drawn from, and that
hash equals the hash of the checked-in inputs.

Test: tests/test_hmk_eternity_alone.py::test_figures_carry_current_input_hash

### V24 — The reviewer prompts carry the sources and no curator judgment

`build_dossier.py` regenerates the three `review/prompt_*.md` files byte for byte; they differ
only inside the stance markers; no eight-word run from a `note` or `reason` appears in them unless
a source text has it; and `review/protocol.md` records their SHA-256.

Test: tests/test_hmk_eternity_alone.py::test_prompts_regenerate_and_carry_no_judgment

### V25 — A reviewer reply counts only if it rates everything validly

`review.py` accepts a reply only if it rates every rated row and multi-row cluster once (`favors`
eo/te/neither, `strength` ≥ 1, exactly 1 for neither), gives a prior in (0, 1), and answers the
disclosure questions. A cluster's signed log lies between the sums of its rows' negative and
positive logs, and is no weaker than its strongest row when all point one way. Replies that
report search or tools are discarded.

Test: tests/test_hmk_eternity_alone.py::test_reply_validation
