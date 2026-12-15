# Protocol: blinded review of the eternity-alone evidence

This protocol was frozen before any reviewer run. Changes made after that point are listed under
"Deviations" with their dates. The analysis it governs is "Was Helen Mar Kimball's Sealing to
Joseph Smith 'for Eternity Alone'?" on *A Careful Examination*.

prompts-sha256: 1f5bf9f94b88e08efa74911c44129d6f5a03d8f1525a54d9349d16dc00309714

## 1. Purpose

The first version of the analysis used one author's judgments for every likelihood ratio and for
the prior. This protocol replaces them with the judgments of independent reviewers, to show how
much the conclusion depends on who does the judging.

## 2. Design

- **Models:** Claude (Anthropic), ChatGPT (OpenAI), and Gemini (Google). Each runs in its
  vendor's own chat app, using the strongest model available to the person running it. The model
  name shown in the app is recorded for every run.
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
- neutral facts about each source;
- the cluster groupings;
- a response template.

The curator wrote the facts and the cluster descriptions. A reviewer never sees:

- the first version's weights, directions, notes, or cluster reasons;
- the article;
- the frame, echo, and retraction links;
- the survey of who cites the letter;
- any output file;
- any other reviewer's reply.

## 4. Running a review

1. Open a new chat with memory and personalization off:
   - Claude: an incognito chat at claude.ai, with web search turned off in the tools menu.
   - ChatGPT: a Temporary Chat, with memory off and web search not selected.
   - Gemini: a new chat in Google AI Studio, with "Grounding with Google Search" and every other
     tool turned off. Use AI Studio, not the Gemini app, because the app may search on its own.
2. Never run a review inside the site's repository or in a coding agent that can read it. Project
   instruction files, memory, and the published first version would leak into the review.
3. Paste the whole prompt file for the run's stance as the first message, with nothing added.
4. Copy the whole reply and save it as `responses/<model>_<stance>_r<n>.md`. Use `claude`,
   `chatgpt`, or `gemini` for the model, `pro`, `neutral`, or `con` for the stance, and 1, 2, or 3
   for the repeat.
5. Run `python3 analysis/hmk_eternity_alone/review.py check <file>`.
   - If it prints a correction message, send that message, unchanged, to the same chat. Then
     replace the file with the corrected reply and record the correction in `run_log.csv`.
   - If it says to discard the reply, or if the app shows any sign of web search, citations, or
     tool use, delete the file and run that repeat again in a new chat. Record the discarded
     attempt in `run_log.csv`.
6. Add one row to `run_log.csv` for the run. Its columns: the file stem, the date, the app, the
   model name as shown, the settings used, whether any search was seen (`no` or a description),
   the number of corrections, and notes.
7. Never show one reviewer's reply to another reviewer.

These steps can't technically stop a chat app from using the internet. The reply's disclosure
answers and the app's own indicators are the only checks. This is a limitation of the design.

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

Before the first run, `prompt_neutral.md` (without Section 9) is given to a new chat of a model
other than Claude, with the request to identify wording that favors either hypothesis. The audit's
findings and the changes made in response are recorded here, and the hash above is updated before
the first run.

Audit: not yet done.

## 8. Deviations

None yet.
