# Eternity-alone analysis invariants

Covers the blinded-review analysis of Helen Mar Kimball's sealing in `analysis/hmk_eternity_alone/`
and its data (§D.7).

### V16 — Every evidence row is complete and quotes the letter exactly

`evidence.csv`, `reliance.csv`, and `links.csv` fill their required columns from the vocabulary in
`weights.py`, and `evidence.csv` lists each row of `review/rows.csv` once. Every 1881-letter row's
`quote` occurs exactly once in `letter_1881.txt` and overlaps no other. No cluster mixes letter
and other rows. Every reply passes §V.25 and has one `run_log.csv` row, and every model × stance
cell has the same number of runs, at least two.

Test: tests/test_hmk_eternity_alone.py::test_evidence_rows_are_complete_and_quote_the_letter

### V17 — The analysis results regenerate from the data

Running `weights.py` on the checked-in inputs and replies reproduces every output file (§D.7)
byte for byte, so no published number can drift from the ratings.

Test: tests/test_hmk_eternity_alone.py::test_results_regenerate_from_inputs

### V18 — Every analysis figure was drawn from the current data

Each `fig*.svg` in the analysis folder carries the SHA-256 of the inputs and replies it was drawn
from, and that hash equals the hash of the checked-in ones.

Test: tests/test_hmk_eternity_alone.py::test_figures_carry_current_input_hash

### V24 — The reviewer prompts carry the sources and no curator judgment

`build_dossier.py` regenerates the three `review/prompt_*.md` files byte for byte; they differ
only inside the stance markers; they show no weight; and `review/protocol.md` records their
SHA-256, frozen before any run.

Test: tests/test_hmk_eternity_alone.py::test_prompts_regenerate_and_carry_no_judgment

### V25 — A reviewer reply counts only if it rates everything validly

`review.py` accepts a reply only if it rates every rated row and multi-row cluster once (`favors`
eo/te/neither, `strength` ≥ 1, exactly 1 for neither), gives a prior in (0, 1), and answers the
disclosure questions. A cluster's signed log lies between the sums of its rows' negative and
positive logs, and is no weaker than its strongest row when all point one way. Replies that
report search or tools are discarded.

Test: tests/test_hmk_eternity_alone.py::test_reply_validation

### V26 — The pooled estimate is the mean of the runs' log odds

Each run's log posterior odds is its starting log odds plus its clusters' signed log weights, where
a one-row cluster takes its row's rating. The pooled log odds is the mean over runs, and the model,
stance, model × stance, and repeat sums of squares add to the total. The unregistered sensitivity
rows come from the same runs: the mean and median of the runs' probabilities, over all runs and over
the neutral runs, the pool without each model, and the pooled cluster weights applied to other
starting probabilities.

Test: tests/test_hmk_eternity_alone.py::test_pooling_is_the_mean_of_the_runs_log_odds
