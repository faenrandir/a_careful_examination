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

Each `fig*.svg` in the analysis folder carries the SHA-256 of both rounds' inputs and replies, and
that hash equals the hash of the checked-in ones.

Test: tests/test_hmk_eternity_alone.py::test_figures_carry_current_input_hash

### V24 — The reviewer prompts carry the sources and no curator judgment

`build_dossier.py` regenerates the three `review/prompt_*.md` files byte for byte; they differ
only inside the stance markers; they show no weight; and `review/protocol.md` records their
SHA-256, frozen before any run. The starting-probability section names X17, the rated row that
reports Joseph Smith's sealings as eternity-only, and says it is not counted there.

Test: tests/test_hmk_eternity_alone.py::test_prompts_regenerate_and_carry_no_judgment

### V25 — A reviewer reply counts only if it rates everything validly

`review.py` accepts a reply only if it rates every rated row and multi-row cluster once (`favors`
eo/te/neither, `strength` ≥ 1, exactly 1 for neither), gives a prior in (0, 1), and answers the
disclosure questions. A cluster's signed log lies between the sums of its rows' negative and
positive logs, and is no weaker than its strongest row when all point one way. Replies that
report search or tools are discarded. The correction message names the prompt section that holds
the response template, and calls a block whose header stands outside a code fence unfenced. A
response with a provider error or no text is not a reply; `run_api.py` resends the request.

Test: tests/test_hmk_eternity_alone.py::test_reply_validation

### V26 — The pooled estimate is the mean of the runs' log odds

Each run's log posterior odds is its starting log odds plus its clusters' signed log weights, where
a one-row cluster takes its row's rating. The pooled log odds is the mean over runs, and the model,
stance, model × stance, and repeat sums of squares add to the total. The unregistered sensitivity
rows come from the same runs: the mean and median of the runs' probabilities, over all runs and over
the neutral runs, the pool without each model, and the pooled cluster weights applied to other
starting probabilities.

Test: tests/test_hmk_eternity_alone.py::test_pooling_is_the_mean_of_the_runs_log_odds

### V27 — The second-round prompts differ from round 1's only as their arm states

`build_dossier.py` regenerates every file in `review2/` that it writes, byte for byte, and
`review2/protocol.md` records `prompt_hash2()`, frozen before any run. The baseline arm sends
`review/prompt_neutral.md`. Up to its response section, the holistic prompt equals that prompt with
`HOLISTIC_CHANGES`, the prior-section change, and the unrated-row wording reversed. The redacted
letter is the 1881 letter with each `REDACTIONS` passage replaced by its marker and no text added,
and the redacted arm keeps every row and cluster but those of C03, C04, and C05. The advocate
prompt keeps round 1's rules and letter. Each rated arm's dossier passes §V.16's row checks.

Test: tests/test_hmk_eternity_alone.py::test_round2_prompts_differ_only_as_their_arm_states

### V28 — A second-round reply counts only if it rates its own arm validly

`review.py check2` checks a rated arm's reply by §V.25 against that arm's rows and clusters. A
holistic reply counts only if it rates `letter` and `other` once each by §V.25's rules, gives a
starting and an overall probability in (0, 1), each with a rationale, and answers the disclosure
questions. `weights.py` writes no second-round output until every planned run has a valid reply
and one `review2/run_log.csv` row.

Test: tests/test_hmk_eternity_alone.py::test_round2_reply_validation

### V29 — The second-round comparisons follow the protocol

A model's result in an arm is the mean of its runs' log posterior odds; a holistic run's result is
its stated overall probability. An arm's pooled result is the mean over models, so each model counts
once. A model's baseline is its round-1 neutral runs, or its baseline-arm runs if it was added. The
decomposition gap is the holistic letter log weight minus the baseline's summed letter-cluster
log weights, by model, then pooled. The redaction check reports whether the redacted letter's
pooled weight favors EO, beside the baseline's weight for the clusters it keeps. The dossier
effect is the advocate arm's pooled log odds minus the baseline's. Arms whose pooled posterior
exceeds 50% are listed. `rerun.csv` compares the repeated first round with `v1/` by model and pooled.

Test: tests/test_hmk_eternity_alone.py::test_round2_comparisons_follow_the_protocol
