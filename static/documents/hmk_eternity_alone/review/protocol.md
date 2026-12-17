# Protocol: blinded review of the eternity-alone evidence

This protocol was frozen before any reviewer run. Changes made after that point are listed under
"Deviations" with their dates. The analysis it governs is "Was Helen Mar Kimball's Sealing to
Joseph Smith 'for Eternity Alone'?" on *A Careful Examination*.

prompts-sha256: d43bc076b65f4b3ce6c66292420b32dd4e268693bcc3a4c7a06ec04a47474651

## 1. Purpose

The first version of the analysis used one author's judgments for every likelihood ratio and for
the prior. This protocol replaces them with the judgments of independent reviewers, to show how
much the conclusion depends on who does the judging.

## 2. Design

- **Models:** one named model per vendor, used for all nine of that vendor's runs, at high
  reasoning effort, through the OpenRouter API by `analysis/hmk_eternity_alone/run_api.py`:
  - Claude (Anthropic): Claude Fable 5.2 (`anthropic/claude-fable-5.2`);
  - ChatGPT (OpenAI): GPT-6.3 Astra (`openai/gpt-6.3-astra`);
  - Gemini (Google): Gemini 4 Argon (`google/gemini-4-argon`).

  The model and provider returned by the API are recorded for every run.
- **Stances:** pro (moderately inclined toward eternity-only), neutral, and con (moderately
  inclined toward time-and-eternity). The stance paragraphs are the only difference between
  `prompt_pro.md`, `prompt_neutral.md`, and `prompt_con.md`.
- **Repeats:** each model runs each stance three times, each time in a new chat.
- **Total:** 3 models × 3 stances × 3 repeats = 27 runs.

## 3. What a reviewer sees

A reviewer sees exactly one of the three prompt files and nothing else. Each prompt contains:

- the full 1881 letter;
- the rated phrases;
- verbatim context for the other evidence, from the public-domain sources, with short quotations
  from modern ones;
- modern historians' arguments, shown for reading but not rated;
- the sources on how common eternity-only sealings were, for the starting probability;
- neutral facts about each source;
- the cluster groupings;
- a response template.

The rows and their clusters are in `rows.csv`; the facts, context, and cluster descriptions are in
`items.csv`. Both are inputs to `build_dossier.py`.

The curator wrote the facts and the cluster descriptions. A reviewer never sees:

- the first version's weights, directions, notes, or cluster reasons;
- the article;
- the frame, echo, and retraction links;
- the survey of who cites the letter;
- any output file;
- any other reviewer's reply.

## 4. Running a review

1. Run `python3 analysis/hmk_eternity_alone/run_api.py run <model> <stance> <n>`, with `claude`,
   `chatgpt`, or `gemini` for the model, `pro`, `neutral`, or `con` for the stance, and 1, 2, or 3
   for the repeat. Each run is a new conversation with no memory, system prompt, tools, or web
   search.
2. Never run a review in a coding agent or chat that can read the site's repository. Project
   instruction files, memory, and the published first version would leak into the review.
3. The prompt file's text for the run's stance is the only message. Nothing is added.
4. The script saves the reply as `responses/<model>_<stance>_r<n>.md` and the full exchange
   (requests, raw responses, served model, provider, token use, cost) beside it as `.json`.
5. The script then runs `review.py check` on the reply (§V.25).
   - If it prints a correction message, `run_api.py correct <model> <stance> <n>` sends that
     message, unchanged, in the same conversation and replaces the reply.
   - If it says to discard the reply, or if the reply shows any sign of web search, citations, or
     tool use, delete the `.md` and `.json` files and run that repeat again. The discarded
     attempt's row stays in `run_log.csv`.
6. The script writes one row per run in `run_log.csv`: the file stem, the date, the route, the
   served model and provider, the settings, whether any search was seen, the number of
   corrections, and the cost and reasoning tokens.
7. Never show one reviewer's reply to another reviewer.

The requests carry no tools and no web-search option, so a reviewer cannot search. The reply's
disclosure answers still record whether the model recognized the material from its training.

## 5. Validation

A reply counts only if `review.py check` accepts it (§V.25 in the site's specification):

- every rated row and every cluster with more than one row is rated exactly once;
- `favors` is `eo`, `te`, or `neither`, and `strength` is at least 1, with exactly 1 for `neither`;
- the starting probability lies strictly between 0 and 1;
- all four disclosure questions are answered.

A cluster's value must also fit its rows. On a log scale, it may not exceed the sum of its rows'
logs in either direction. When all of its rows point the same way, it may not be weaker than its
strongest row. A cluster with one row takes that row's value.

## 6. Aggregation (fixed before any run)

For each run:

- the prior odds are p / (1 − p), where p is the run's starting probability;
- the run's posterior odds are the prior odds multiplied by the likelihood ratio of every cluster
  (eo strength s gives s, te strength s gives 1/s, and `neither` gives 1);
- the run's posterior probability follows from its posterior odds.

The **headline estimate** is the mean of the 27 runs' log posterior odds, converted to a
probability. Every model × stance cell has the same three repeats, so cells count equally. The same
number results from taking the geometric mean of each cluster's likelihood ratio and of the prior
odds across runs.

Reported alongside the headline:

- every run's posterior;
- the mean and range of each cell;
- the means by model and by stance;
- the minimum and maximum over runs;
- how many runs and how many cells exceed 50%;
- the pooled weight of each row and cluster, with its range across runs;
- the split of variability in the log posterior odds into model, stance, model × stance, and
  repeat parts (sums of squares for a balanced two-way layout with three repeats);
- every flag the reviewers raise, unedited.

Flags do not change the calculation.

## 7. Neutrality audit

Before the first run, `prompt_neutral.md`, without its stance paragraph and response template, is
given to a new chat of a model other than Claude, with the request to identify wording that favors
either hypothesis. The audit's findings and the changes made in response are recorded here, and the
hash above is updated before the first run.

**Audit, 15 December 2026.** The audited text is `audits/audit_request_v1.md`. It was given to
ChatGPT and to Gemini (web app), and their full replies are `audits/audit_chatgpt.md` and
`audits/audit_gemini.md`. Both judged the draft to lean modestly toward time-and-eternity in its
framing. The site's maintainer decided the structural changes; the curator (Claude) made the
wording changes. Changes made:

1. **Hypotheses.** EO and TE are defined in parallel terms. The draft's EO definition included a
   behavioural test ("free to court and to marry another man"), which pre-judged evidence about
   restrictions on Helen's social life. A betrothal remains under TE.
2. **Clusters.** X06 and X07, two phrases of one sentence, now share a cluster; the draft counted
   them separately. C01 now holds all of the poem's lines 1–4, including "I thought" (formerly in
   the cluster about what she foresaw) and "No one need be the wiser." The draft's catch-all
   cluster of fifteen rows is split by source and topic, and the two 1842 events are separated.
   There are now 18 clusters.
3. **Modern commentary.** Compton, Vogel, Stone, and Green (X15, X16, X18, X19) are shown in a
   section that is read but not rated, because a modern argument is not itself more probable under
   one 1843 arrangement than the other.
4. **Added rows.** L31 rates Helen's age ("scarcely seen her fifteenth summer"), which the
   instructions referred to but no row rated. X20 rates "a spiritual order and not a temporal one"
   from the 1882 pamphlet. L29 now runs through "I would not have the chain broken."
5. **Rated phrases.** X02 includes the question it answers. X03 includes "I can not say whether
   there are or not." X04 includes "and also throughout eternity."
6. **Headnotes.** Lewis's statement is labelled as attributed to an unnamed daughter of Kimball.
   The 1882 winter is placed after the *traditional* date of the sealing. The X12 label no longer
   drops "or too 'foolish'." X13 no longer notes that Helen's published writings never call the
   sealing eternity-only. X17 no longer reports Vogel's view that Emma Smith's statement was false.
   Hales and Vogel are described in parallel terms. The letter's headnote notes that the sealing
   date has been questioned and that the letter was written 38 years later.
7. **Starting probability.** The section says "no surviving source found for this review," notes
   that many of the women left no account of their sealing's terms, defines the reference class,
   and asks the reviewer to consider comparability and the completeness of the record.
8. **Instructions.** A rationale is required for every rating. Doubtful transmission pulls a ratio
   toward 1. `neither` means about equally probable under both. The strength bands no longer
   overlap. Clusters are stated to be treated as independent, with dependence between clusters to
   be flagged. Repeated statements of one idea combine to about the strongest row's value.
   Recollections and period terminology are flagged. Evidence about conduct counts only as it
   bears on a claim in this life.

Not changed, with reasons:

- The missing Section 9 (ChatGPT). The audit copy left the template out on purpose; the audit
  request now says so.
- Asking for P(EO) and P(TE) separately (Gemini). The two are equivalent, and the anchoring concern
  is addressed in the section's content (change 7).
- Keeping outside evidence out of the flags (ChatGPT). Flags are how missing evidence is found,
  and they do not enter the calculation.
- Lowering the floor on a cluster's value (ChatGPT). Rows that repeat one idea combine to about the
  strongest row, not less; the instruction now says so (change 8).
- Adding Hales or Bushman as voices for eternity-only (Gemini). Hales argues against an
  eternity-only sealing for Helen (X01), and no source for Bushman's view is in the dossier.
- Adding claims that some of Joseph Smith's sealings were dynastic and non-conjugal to the
  starting-probability section (Gemini). No source in the dossier supports them.
- The descriptions of Lewis as "a convert who left the church," of Stone's "challenges" (her own
  wording), of Green's argument (already attributed), and of Lightner's living husband. Each is a
  sourced fact or an attributed quotation.

**Re-audit, 15 December 2026.** The revised text, `audits/audit_request_v2.md`, was given to a new
ChatGPT chat with the file attached; its reply is `audits/audit_chatgpt_r2.md`. It found a mild
lean in both directions: toward TE in the starting-probability section and several cluster labels,
and toward EO in C01, C03, and the letter's headnote. The maintainer decided changes 9 and 10; the
curator made the rest. Changes made:

9. **Divergent understandings.** The hypotheses are now defined over Joseph Smith, Helen, and her
   parents at the time of the sealing: EO requires that none of them understood a claim in this
   life, and a sealing they understood differently counts as TE, as in the published analysis
   (§T.11). Evidence about one person's understanding bears on another's only as the source
   supports it.
10. **Commentary.** X21 adds Hales's argument that Lightner's "for eternity" described her first
   sealing, which Vogel's X16 answers, so that both readings of the term are shown. X16's
   headnote wrongly said it concerned Patty Sessions; it concerns Lightner. Reviewers are told to
   weigh the arguments on their merits and that a historian's conclusion is not evidence.
11. **Starting probability.** The section says the sources gathered are not an exhaustive search,
   that the group includes widows as well as women never married, and that X01 concerns only the
   latter. It attributes the "for eternity" observation to Hales, says why the 1881 letter is left
   out, and asks how likely an eternity-only sealing would have been to leave a surviving record.
12. **Cluster labels.** C02 and C06 say "sealing" instead of "match"; C06 says the family
   "responded" instead of "consented"; C01 and C03 say what Helen *says* she thought or
   understood; C05 is renamed from "Plural marriage in her family"; C09, C13, C17, and C18 name
   Sarah Ann Whitney, the unnamed daughter, Lightner, and Lucy Meserve Smith.
13. **Headnotes.** The letter's headnote says the poem is in her voice rather than her own, and that
   the letter's provenance before 1975 has been questioned. X07 drops its gloss of "celestial
   marriage." X10 drops its link to L06 and the letter's cataloguing. X11 conditions its timing on
   the traditional date. X12's label and X13's description of the Reorganized church's position
   are reworded. Section 5 says the curator chose the rows and that unlisted passages may be
   flagged.

Not changed, with reasons:

- Making betrothal TE only if it created a present-life commitment, and the floor on a cluster's
  value. Both were decided in the first round (changes 1 and 8).
- Lewis's affiliation, Emma Smith's public denial, Hales's and Vogel's descriptions, Lightner's
  living husband, and the "only surviving ceremony text" of X04. Each is a sourced fact, and the
  first round kept them for the reasons given above.
- Splitting or removing short rows such as L12 ("I thought") and L18. Rows are rated in the
  context of the whole letter, and only cluster values enter the calculation.
- A source-quality checklist, a stated inferential bridge in each rationale, a range for the
  starting probability, and a separate "uncertain" rating. These lengthen the instructions or
  change the preregistered response format, and the existing rules on recollection, transmission,
  and `neither` cover the cases raised.
- Giving every commentary item the same structure. The excerpts are limited to what the curator
  could read (X15 is a quotation only; X18 is an abstract).

**Amendment before any run, 15 December 2026.** After the freeze commit and before any run, two
steps were changed. A free ChatGPT chat refused the audit text when it was pasted, so every prompt
is now attached to a fixed one-line message, for all three models alike, instead of pasted (§4,
step 3). Each vendor's runs now use one named model chosen in advance, with automatic model
pickers off, so that the repeat term measures sampling alone (§2). The prompt files and their hash
are unchanged.

**Second amendment before any run, 15 December 2026.** The free Gemini app offers only an
automatic model choice and free ChatGPT offers none, so neither can meet the first amendment's
one-model rule. Claude now runs as Claude Fable 5.2 at claude.ai, GPT as GPT-6.3 Astra through
the OpenRouter API, and Gemini as a model chosen in AI Studio's menu, all at high reasoning effort
(§2, §4). The routes differ: the apps add their own system prompts, and the API run adds none. The
prompt files and their hash are unchanged.

**Third amendment, 16 December 2026.** Made after the nine GPT runs and before any Claude or Gemini
run. Claude (Fable 5.2) and Gemini (Gemini 4 Argon) now run through the OpenRouter API by the same
script as GPT, so all three models receive the same single message, with no app system prompt, at
the same reasoning effort (§2, §4). This removes the difference in route that the second amendment
noted. The GPT runs are unaffected. The prompt files and their hash are unchanged.

## 8. Deviations

The registered calculation is unchanged.

- **17 December 2026.** After the 27 runs, two errors in the dossier were corrected, and every run
  was repeated with the corrected prompts.
  1. The starting-probability section said that none of the other sources gathered "describes any
     of those sealings as eternity-only", but X17 reports Emma Smith saying that Joseph Smith's plural
     wives were sealed only for eternity. The section now names X17 and says it is left out there
     because it is rated in Section 6. The error was found while checking the second round's
     advocate edit (`../review2/protocol.md`).
  2. X17 quoted Dan Vogel's one-line summary of Lucy Meserve Smith's 1892 statement. It now quotes
     her words as Brian Hales prints them in the same exchange (PDF p. 31).

  The prompts' SHA-256 was 0135f733c92b3bde9fde9485d7d0808ea2d01a1739f89c0964071963e3fd9501. The
  value above was recorded before any repeated run. `run_api.py batch1` repeated each run whose
  saved request was not the current prompt. The first runs, their prompts, and their results are
  kept in `../v1/`. The neutrality audit (Section 7) reviewed the first prompts.

  The repeated runs are compared with the first runs by model and pooled: the pooled log posterior
  odds, the mean starting log odds, and X17's weight. Each difference measures the two corrections
  together, plus run-to-run variation; the two corrections' effects cannot be separated.

Analyses added after the runs, reported beside the headline but not registered:

- **16 December 2026.** An exploratory check of the cluster overlaps the reviewers flagged: C14
  dropped as a repeat of C04, and two groups of letter clusters merged into their strongest
  (`EXPLORATORY` in `weights.py`).
- **16 December 2026.** Sensitivity checks: the mean and median of the runs' posterior
  probabilities, over all runs and over the neutral runs; the pooled estimate without each model;
  and the pooled weights applied to starting probabilities of 5%, 25%, 50%, and 75%
  (`sensitivity` and `SENSITIVITY_PRIORS` in `weights.py`).
