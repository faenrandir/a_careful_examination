# Protocol: second round of the blinded review of the eternity-alone evidence

This protocol was frozen before any second-round reviewer run. Changes made after that point are
listed under "Deviations" with their dates. The analysis it governs is "Was Helen Mar Kimball's
Sealing to Joseph Smith 'for Eternity Alone'? A Bayesian Weighing of the Evidence" on *A Careful
Examination*. The first round's protocol is `../review/protocol.md`; this round follows it except
where stated.

round2-prompts-sha256: 4511777aa7447fb2471ba4a444b24ca537b2d593181e528d275c52498d3a714d

The hash covers the four arms' prompts in the order baseline, holistic, redacted, advocate, each
preceded by its arm and file name (`prompt_hash2()` in `analysis/hmk_eternity_alone/build_dossier.py`).

## 1. Purpose

The first round's 27 runs gave a 2.2% probability that the sealing was eternity-only. Checking
this round's advocate edit found two errors in the first round's dossier; they were corrected, and
the first round is run again with the corrected prompts before this round (`../review/protocol.md`
§8). Three weaknesses of the first round cannot be measured from its own runs:

1. **Decomposition.** Each reviewer read the whole letter, rated its pieces, and the pieces were
   multiplied as if they were separate evidence. The product may not equal the weight a reviewer
   would give the letter as a whole.
2. **Dependence on the text.** Every reviewer recognized the material. Nothing showed that the
   ratings follow the dossier's text rather than what the models already believe about it.
3. **Dependence on the curator.** Every run saw one dossier, whose rows, facts, and clusters one
   curator chose. The effect of those choices was not measured.

A fourth weakness, a panel of three models, is reduced by adding three models from other
developers.

## 2. Design

- **Stance:** neutral only. The first round's stance paragraph for the neutral stance is kept.
- **Models:** the first round's three models and three more, each at high reasoning effort,
  through the OpenRouter API by `analysis/hmk_eternity_alone/run_api.py`:
  - Claude Fable 5.2 (`anthropic/claude-fable-5.2`);
  - GPT-6.3 Astra (`openai/gpt-6.3-astra`);
  - Gemini 4 Argon (`google/gemini-4-argon`);
  - Grok 4.7 (`x-ai/grok-4.7`);
  - DeepSeek V4 Pro (`deepseek/deepseek-v4-pro-0813`);
  - Muse Spark 1.3 (`meta/muse-spark-1.3`).
- **Arms:** four, described in Section 3. Each arm's prompt differs from the first round's
  `prompt_neutral.md` in one stated way.
- **Repeats:** two per model and arm, each in a new conversation. In the first round, repeats
  accounted for 2% of the variation in the log posterior odds, so a third repeat would add little.
- **Total:** the holistic, redacted, and advocate arms on all six models (36 runs), and the
  baseline arm on the three added models (6 runs): 42 runs. The first round's nine neutral runs
  serve as the baseline for its three models, taken from the repeated first round.

## 3. Arms

| Arm | Prompt | Change from `../review/prompt_neutral.md` | Measures |
|---|---|---|---|
| Baseline | `../review/prompt_neutral.md` | None. Run on the added models only. | The added models' baseline |
| Holistic | `prompt_holistic.md` | The reviewer gives one likelihood ratio for the whole letter, one for all the other evidence, a starting probability, and an overall probability. The rows are shown but not rated, and the cluster table is removed. | Weakness 1 |
| Redacted | `prompt_redacted.md` | The letter omits the passages that hold clusters C03, C04, and C05, each omission marked […], and the rows of those clusters are dropped. | Weakness 2 |
| Advocate | `prompt_advocate.md` | The rows, headnote facts, context, clusters, and starting-probability section are as edited by an advocate of the eternity-only reading (Section 4). | Weakness 3 |

`analysis/hmk_eternity_alone/build_dossier.py` writes every second-round prompt.

**Holistic.** The rules and rating instructions are the first round's, with the replacements listed
in `HOLISTIC_CHANGES` in `build_dossier.py`: the paragraph on clusters is replaced by one asking for
the two whole-evidence ratios, and a paragraph asks for the overall probability. The prior section's
statement that the letter's "rows are rated in Section 5" becomes "it is rated as evidence". The
letter, the rows, the other evidence, the historians' arguments, and the prior section are
otherwise unchanged.

**Redacted.** The removed passages are:

- the sentences on her father's plural marriage ("My father had but one Ewe Lamb" through "but the
  Lord required more.");
- the clause on the teaching ("I heard him teach" through "Celestial marrage-");
- the sentence on her mother's view, except the words "her child, who had scarcely seen her
  fifteenth summer", which hold row L31 (her age);
- poem lines 5 to 18 ("To my guileless heart" through "murmor at thy lot;").

The removed rows are L03, L04, L05, L09, L10, L11, L18, L19, L20, L21, L22, and L23. No text is
added. The sentence that introduces the letter reads "Passages of the letter follow. Each omission
is marked […]." In the first round's original neutral runs (`../v1/`), the letter clusters this arm
keeps (C01, C02, C06, C07, C08) favored eternity-only for each model: by 1.50 for Claude Fable 5.2, 3.92 for GPT-6.3
Astra, and 3.16 for Gemini 4 Argon (geometric means over the three runs).

## 4. The advocate's edit

1. `run_api.py advocate` sends `advocate/request.md` once to Qwen4 Max (`qwen/qwen4-max`), a model
   outside the reviewer panel, at high reasoning effort with no tools or web search. The request
   shows the first round's dossier without its stance and response sections, and asks for every
   change a careful, honest advocate of the eternity-only reading would make. It forbids changes to
   the hypotheses, rules, rating instructions, the letter's transcript, and the response format.
   The reply is saved as `advocate/reply.md`, with the exchange in `advocate/reply.json`.
2. Each proposal is checked against its sources. A proposal is rejected if its quotation cannot
   be found in the cited source or does not match it verbatim, or if it changes a part of the
   dossier the request forbids. Every other proposal is accepted, with these edits (maintainer
   decisions of 17 December 2026):
   - a wrong number, date, or attribution, or a dropped qualification, is corrected to what the
     source says;
   - a claim that no available source supports is struck;
   - a proposed row that contains an existing row extends that row, because rows may not overlap
     (§V.16 in the site's specification);
   - a rated row cited as evidence on how common eternity-only sealings were keeps the citation,
     with a statement that the row is rated elsewhere and is not counted in the starting
     probability, as the first round does for the letter.
3. `advocate/changes.csv` lists every proposal with its decision, each edit, and the sources it was
   checked against. `advocate/rows.csv` and `advocate/items.csv` are the corrected first-round
   files with the accepted changes, and they pass the first round's dossier checks (§V.16).
4. If the reply is unusable (no proposal can be accepted), the request is sent once to Kimi K3.1
   Pro (`moonshotai/kimi-k3.1-pro`) instead, and this is recorded under "Deviations".
5. The request was sent before the two corrections to the first round's dossier, so it shows the
   dossier as it was then (`../v1/`). The accepted changes were applied to the corrected dossier.
   Change 1 replaces the corrected starting-probability section, and Change 13's headnote follows
   X17's corrected text.

Of the 18 proposals, one was rejected (Change 2, whose quotation is not in D&C 132:7), six were
accepted unchanged, and eleven were accepted with edits.

## 5. Running and validation

Runs follow Sections 4 and 5 of the first round's protocol, with these changes:

- `run_api.py run2 <model> <arm> <n>` and `correct2` replace `run` and `correct`, and
  `run_api.py batch2` runs every missing reply in order. Replies are saved as
  `responses/<model>_<arm>_r<n>.md`, and `run_log.csv` here records each run.
- `review.py check2` validates a reply against its own arm's dossier (§V.28). A holistic reply
  counts only if it rates `letter` and `other` once each, with `favors` and `strength` as in the
  first round, gives a starting probability and an overall probability strictly between 0 and 1,
  each with a rationale, and answers the four disclosure questions.
- A reply that reports search or tools is discarded and run again in a new conversation.

## 6. Analyses (fixed before any run)

Each rated run's log posterior odds are computed as in the first round: the log of its starting
odds plus its clusters' signed log likelihood ratios. A holistic run's result is its stated overall
probability. The product of its starting odds and its two ratios is reported beside it.

Each model's result in an arm is the mean of its runs' log posterior odds. An arm's **pooled
result** is the mean over models, so each model counts once. A model's **baseline** is its neutral
runs in the repeated first round, or its baseline-arm runs for an added model.

All weights are signed log2 likelihood ratios, positive toward eternity-only.

1. **Decomposition gap.** For each model, the holistic arm's mean letter weight minus the
   baseline's mean summed weight of the letter clusters; then the mean over models. The same is
   reported for all the evidence (letter and other together). The coherence of the holistic
   answers is reported as the stated overall log odds minus the product of the starting odds and
   the two ratios.
2. **Redaction check.** The redacted arm's pooled letter weight, beside the baseline's pooled weight
   for the same clusters (C01, C02, C06, C07, C08). If the redacted letter's pooled weight does not
   favor eternity-only, the page says that the ratings appear to rest on knowledge beyond the
   dossier. The pooled weight of C01 (the poem's first four lines) in the redacted arm is compared
   with the baseline's.
3. **Dossier effect.** The advocate arm's pooled log odds minus the baseline's pooled log odds,
   over the six models.
4. **Robustness rule.** If any arm's pooled posterior exceeds 50%, the page's summary says that the
   conclusion depends on that arm's choice.
5. **Headline.** The repeated first round's pooled result is the headline estimate. The second
   round is reported as these checks, with each arm's pooled result and each model's result in each
   arm.

`analysis/hmk_eternity_alone/weights.py` computes these from the replies and writes
`round2_runs.csv`, `round2_models.csv`, and `round2_summary.csv` (§V.29).

## 7. Deviations

- **17 December 2026.** DeepSeek V4 Pro's first redacted-arm reply (`deepseek_redacted_r1`) gave
  all five blocks with the template's header lines but without code fences. `review.py` reads only
  fenced blocks, and its correction message told the reviewer that each block was missing or had
  the wrong header, so the reviewer sent the same text again. The message was fixed to say that a
  block whose header stands outside a fence must be put in one (§B.12), and the fixed message was
  sent as a second correction in the same conversation. The corrected reply has the same ratings
  and starting probability as the unfenced one. No prompt changed.
- **17 December 2026.** xAI ended the first request for `grok_redacted_r2` with a provider error
  and no text, at no charge, and `run_api.py` stopped without saving anything (§B.13). A response
  with no text is not a reply, so the request was sent again as a new conversation; such responses
  are now kept in the run's JSON under `provider_errors`.
