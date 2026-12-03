# Survey invariants

Covers the classification survey in `analysis/mormonism_classification/` and its data (§D.6).

### V13 — Every survey row is complete and uses the codebook

Every row of `sources.csv` and `classifications.csv` fills its required columns, every coded
column holds a value from the vocabulary in `survey.py`, every classification names an existing
`source_id`, and every quotation is non-empty and carries a `locator`, a `quote_url`, and a
`verification` level. A score override always has a written reason.

Test: tests/test_survey.py::test_survey_rows_are_complete

### V14 — The survey results regenerate from the data

Running `survey.py` on the checked-in inputs reproduces the checked-in `results.csv` and
`table.csv` byte for byte, so no published number can drift from the data.

Test: tests/test_survey.py::test_results_regenerate_from_inputs

### V15 — Every survey figure was drawn from the current data

Each `fig*.svg` in the survey folder carries the SHA-256 of the input CSVs it was drawn from, and
that hash equals the hash of the checked-in inputs.

Test: tests/test_survey.py::test_figures_carry_current_input_hash
