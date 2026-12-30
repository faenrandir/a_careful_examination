# Protocol: blind AI review of the response to the New Book of Mormon Challenge

This protocol governs the review of the fifty answers at /new-bom-challenge/ on *A Careful
Examination*. It was written before any review run. Changes made after a run are listed under
"Deviations" with their dates. Phase 3 is frozen with the SHA-256 of its prompts before its
first run.

## 1. Purpose

The answers' strength ratings were proposed by the AI model that drafted the answers and
approved by the site's author. This review asks independent AI referees, who never see those
ratings, to rate the answers themselves, to check their facts, and to report overstatement,
understatement, and bias. It is also a method that Jamie Huston, or anyone, can rerun at no cost
to judge the response by his own criteria.

## 2. Design

* **Material.** The fifty answers in ten batches of five, in question order (batch 1 is
  questions 1–5). Each referee prompt holds: the instructions; one stance paragraph; the
  challenge's definitions of "alternative explanation," "plausible," and "comprehensive," and its
  note on coincidence, verbatim from the frozen copy of 2026-12-21; the submission's rating
  scale; the submission's model, verbatim; and the five answers.
* **Referees.** One model per vendor, at high reasoning effort where offered, at no cost:
  * Claude Opus 5.5 (`claude-opus-5-5`, Anthropic), through the Claude Code command line on the
    site author's subscription;
  * GLM 5.3 (`z-ai/glm-5.3:free`, Z.ai), through OpenRouter's free tier;
  * Nemotron 3 Ultra (`nvidia/nemotron-3-ultra-550b-a55b:free`, NVIDIA), through OpenRouter's
    free tier.
* **Stances.** Neutral; a moderately believing Latter-day Saint scholar; a moderately skeptical
  scholar. The stance paragraph is the only difference between the three referee prompts of a
  batch (`stance_*.md`).
* **Fact-checker.** Claude Opus 5.5 with web search and web fetch only, one run per batch, with
  every link kept (`instructions_factcheck.md`).
* **Phases.** Phase 1 (critique): 10 batches × 3 referees × 3 stances, one run each (90 runs),
  plus 10 fact-check runs. Phase 2: the site's author and the drafting model triage the
  findings (§6). Phase 3 (measurement): the revised answers, with prompts frozen, 10 × 3 × 3 × 2
  repeats (180 runs).

## 3. What a referee sees and never sees

A referee sees one assembled prompt (`build_packets.py prompt <stance> <batch>` prints it) and
nothing else. The answers in it are the published answers with these removed: each answer's
rating section, the provenance block (which names the drafting model and the contribution
estimates), all page components, and the scorecard; the site author's username is replaced by
"the author"; internal link targets are dropped and their text kept. A referee never sees:

* any strength rating, the scorecard, or the rating counts;
* the statement page, the methods page beyond its rating scale, or the credits page;
* that the answers were drafted by an AI model;
* any other referee's reply, or the fact-checker's.

## 4. Running a review

`python3 analysis/challenge_review/run_review.py run <phase> <model> <role> <batch>`.

* **Opus** runs `claude -p` in a new, empty temporary directory, with `--setting-sources ""`
  (no settings, project or user instruction files, memory, hooks, or plugins),
  `--strict-mcp-config` (no connectors), `--tools ""` (the fact-checker: `WebFetch,WebSearch`),
  and a one-line system prompt ("Follow the instructions in the user's message."). The prompt is
  the only message. A test on 2026-12-22 found that such a run receives, besides the prompt, the
  Claude Code system-prompt preamble, the account's e-mail address, and a line naming the
  temporary directory; nothing in them names the site, its author, or the challenge. The
  fact-checker's WebFetch tool summarizes each fetched page with a smaller model (Claude Haiku
  5.5) before Opus reads it, so a quotation the fact-checker reports may come from that summary.
* **GLM and Nemotron** are called through OpenRouter's chat completions endpoint with the prompt
  as the only message, no system prompt, and no tools. The script refuses any model id that does
  not end in `:free`, caps the price of every request at zero, and stops if a reply reports any
  cost.
* Each reply is saved as `<phase>/responses/<model>_<role>_bNN.md`, its full record (requests,
  raw responses, served model and provider, token use) beside it as `.json`, and a row in
  `<phase>/run_log.csv`.
* `check.py` validates each reply (§5). A reply that fails gets one correction message, sent
  unchanged in the same conversation. If it still fails, the run is logged as failed, its reply
  is kept as `.failed.md`, and the run is repeated once in a new conversation.

## 5. Validation

A referee reply counts if it has exactly one block for each question of its batch and a general
block; every field is present; `rating` is one of strong, adequate, partial, or weak;
`confidence` is a number from 0 to 1; and the yes/partly/no fields take those values. A
fact-check reply counts if it has a block for each question with at least one verdict, and every
verdict is supported, partly supported, contradicted, or could not check.

## 6. Triage (phase 2)

Every finding in a valid reply (a factual concern, an over- or understatement, a bias, a path to
"strong," or a recommendation) is entered in `triage.csv` with the runs that raised it. The
drafting model checks each against the sources before any change, and records what it found
and the action proposed. A referee's opinion alone changes nothing: a change requires a verified
error, a verified overstatement or understatement, or wording that a fair reader would call
loaded. Any change to a rating or to a substantive claim is decided by the site's author. Phase
1's replies and results are published unchanged.

## 7. Aggregation (fixed before any run)

Ratings are scored weak 1, partial 2, adequate 3, strong 4. The site's ratings are those in
force when the phase ran, frozen in `<phase>/site_ratings.csv` before its first run, so a rating
revised after a phase does not change that phase's comparison. For each question:

* the distribution of the panel's ratings, its median, and its mean score;
* the share of runs that give the site's rating;
* the direction of disagreement: the panel's mean score minus the site's score;
* the same by referee model and by stance.

For the challenge's criteria, a run judges that a question **meets the challenge's criteria**
when it answers yes to all four of `parts_answered`, `substance`, `plausible`, and
`consistent_with_model`. Reported: the share of runs that do so, per question and overall; and,
from the general blocks, the shares of yes, partly, and no for `comprehensive` and
`consistent`. Phase 3 also reports, for each question, the mean score by stance, and the split of
the variance of scores into model, stance, model × stance, and residual parts (two-way layout
with two repeats; only models with both repeats in all three stances enter a question's split,
written to `phase3/variance.csv`). Every flag and the disclosure answers are published unedited.

## 8. Neutrality audit

Before the first run, the neutral prompt for batch 1, without its stance paragraph and reply
format, was given to a model other than Claude with a request to find wording that pushes the
referees either way (`audits/audit_request_v1.md`). GLM 5.3 was planned; its free pool was
overloaded, so Nemotron 3 Ultra was used (`audits/audit_nemotron.md`, 2026-12-22, at zero cost).
Its 26 points were handled as follows.

Adopted (in `common.md` and the heading of the model section):

* the challenge "asks for what it calls" a comprehensive and plausible explanation, and its
  definitions are given (point 1);
* the scale's two routes to the top rating, and that evenly balanced evidence caps a rating at
  "adequate," are stated; a referee is told to judge whether a premise said to be false is false;
  "believing reading" is defined (points 5, 11, 12, 18, 22);
* referees are told that the model's description, each answer's "strongest believing reply,"
  and the sources described as "this site" are the submission's own, that no independent
  believing response is included, and to judge them with their own knowledge (points 2, 4, 6,
  13–16, 24–26);
* the challenge's criteria are reported separately from the rating, so that a referee who
  disagrees with them can still rate on the evidence (points 3, 23).

Not adopted, with the reason:

* notes that would qualify Huston's definitions of plausible and comprehensive, or his note on
  coincidence, and a list of "standard scholarly criteria" to apply beside them (points 3, 8–10,
  19): the measurement is by his criteria as he wrote them, and such notes would push referees
  toward the submission;
* putting the submission's model and scale before the challenge's terms (point 7): the challenge
  defines the task, and the order follows the task;
* an independent believing response or a primary-source appendix (points 17, 21): none exists
  that answers these fifty questions, and writing one would be the drafting model's own
  construction; referees are told to use their own knowledge instead;
* disclosing the stance paragraphs to the referees (point 20): each referee is assigned one
  stance by design, and the analysis compares stances.

## 9. How anyone can rerun this

Every prompt is in this folder or printed by `build_packets.py prompt <stance> <batch>`, and
`prompts.sha256` lists the hash of each. To rerun without code: open a new chat in any model,
with memory, custom instructions, and web search turned off, paste one prompt as the only
message, and save the reply. `check.py <reply> <stance> <batch>` validates it. To rerun on
Claude Code exactly as here, run from an empty directory:

    claude -p --model claude-opus-5-5 --effort high --setting-sources "" --strict-mcp-config \
      --tools "" --system-prompt "Follow the instructions in the user's message." < prompt.md

The site's author offers to run the phase-3 protocol in this way with prompts, stances, or
criteria that Jamie Huston chooses, and to publish the results whatever they are.

## Deviations

* 2026-12-22: the neutrality audit used Nemotron 3 Ultra instead of GLM 5.3 (§8).
* 2026-12-22: phase 1 ran with two vendors. GLM 5.3's free pool refused nearly every request
  for several hours (HTTP 429, upstream shared pool), and the free non-NVIDIA alternatives tried
  (Intellect 4, GLM latest) were refused or rejected the request. Phase 1 is therefore Opus 5.5
  and Nemotron 3 Ultra, 30 referee runs each. The one GLM run that completed (neutral, batch 01)
  is kept and reported by model, and counts in the per-question tables. The third vendor for
  phase 3 is settled before phase 3 is frozen.
* 2026-12-22: phase 3 runs with Opus 5.5 and Nemotron 3 Ultra, 60 referee runs each (10 batches
  × 3 stances × 2 repeats), chosen by the site's author (D-vendor). GLM 5.3 is retried in the
  background on the same frozen prompts; any GLM runs that complete are reported by model and
  count in the per-question tables. A probe on 2026-12-22 found the free pools of GLM 5.3,
  Gemma 4 31B, and Intellect 4 refusing 8 of 9 requests.
* 2026-12-24: the GLM 5.3 retries completed all 60 of its phase 3 runs, on the frozen prompts, after
  about two days of refusals (HTTP 429). Phase 3 therefore has the planned 180 referee runs from
  three vendors, and GLM counts in every table like the other two models.

## Phase 3 freeze

Frozen on 2026-12-22, after the phase 2 revisions, before the first phase 3 run. The prompts are
listed in `phase3/prompts.sha256` (SHA-256 of that file: `53129b3981737faf126be94c4448adc64b471e9f05a782696925fbdb9788d463`). The packets used in phase 1
are kept in `phase1/packets/`. A second repeat of a run is named with the suffix `_r2`.


## Recheck rounds

After phase 3, an answer that the panel rated below the site is revised and rated again rather than defended. A recheck round reruns the referee prompts for the batch that contains the revised answer. `build_packets.py recheck <round> <batch>` builds that batch from the live answers, freezes the live model page and rubric in `<round>/frozen/`, and lists the prompts in `<round>/prompts.sha256`. The instructions, stances, reply format, and the challenge's terms are those of phase 3. A round runs on Opus 5.5 and Nemotron 3 Ultra, three stances with two repeats each (12 runs), without GLM 5.3, whose free tier took two days to complete phase 3. Results are reported by model beside the same models' phase 3 results, and the review page states how many rounds each answer needed.

* `recheck1`, 2026-12-25: batch 4, for question 18 after the evidence on how the plates could have been made was added. The batch's other answers (questions 16, 17, 19, and 20) are rated again as well, in the form the phase 3 triage left them. It ran on Opus 5.5 only: every Nemotron 3 Ultra request failed for over an hour with a provider error (HTTP 404, "Function … Not found for account"), and the answer was revised again from the Opus reports before Nemotron recovered.
* `recheck2`, 2026-12-25: batch 4 again, after question 18 was revised from the `recheck1` reports (the closer regional parallels for part A, sources for each part B claim, the limits of the Kinderhook comparison, and an account of where a made object would have gone). Nemotron 3 Ultra still failed with the same provider error, so it too ran on Opus 5.5 only.
* `recheck3`, 2026-12-25: batch 4 again, after the `recheck2` reports led to narrower wording in question 18 (the premise is false only in part, a blank stack rather than an engraved one is shown to be within the household's means, and the blank stack must have existed by the autumn of 1827).
* `recheck4`, 2026-12-25: batch 4 again, after the `recheck3` reports found internal inconsistencies in question 18 (a reply that called the Palmyra brass plates uninscribed and listed Cowdery's blacksmithing as at hand, and a closing sentence that grouped Spaulding's unpublished romance with printed sources), and noted that tinplate is silver where the witnesses described "the appearance of gold." Five of its six runs first failed when the subscription's usage limit was reached and were run again after it reset.
* `recheck5`, 2026-12-25: batch 4 again, after the `recheck4` reports found claims still stronger than their evidence in question 18: that every element was in print in Smith's region (shown for the Apocrypha, Webb, and *View of the Hebrews*, not for the shorthand manual, Montfaucon, or Adair), that a blank stack was within the household's "means" (the cost of the metal is not recorded), and that Webb's Enoch legend was printed from 1797 (it is cited from the 1818 edition). Nemotron 3 Ultra was still unavailable.
* `recheck6`, 2026-12-25: batch 4 again, measuring the final wording of question 18 (two sentences in part A and in a reply were made consistent with the answer's caveats about which sources were in print in Smith's region). The site's rating of question 18 was lowered from adequate to partial before this round; the referees do not see the site's ratings. Because the Nemotron 3 Ultra route was still down, the second model in this round is NVIDIA Nemotron 3.5 Super VL (`nvidia/nemotron-3.5-super-vl:free`, model key `nemosuper`), a different and smaller model, whose ratings are therefore not comparable with the phase 3 Nemotron ratings. Result: Opus rated question 18 partial twice and adequate four times; Nemotron 3.5 Super VL rated it partial once, adequate four times, and strong once. Two more repeats of each stance (repeats 3 and 4) were then run for both models on the same frozen prompts, at the author's request: Opus rated question 18 partial once and adequate five times, and Nemotron 3.5 Super VL adequate six times. Over the round's 24 runs, Opus gave 3 partial and 9 adequate, and Nemotron 3.5 Super VL 1 partial, 10 adequate, and 1 strong. After this round the author restored the site's rating of question 18 to adequate, the median of the 24 runs (D-rerate-a).
* `recheck7`, 2026-12-28: all ten batches, after the strongest-reply audit (questions 7 and 34) and the theology catalogue (questions 3 and 44); every answer had changed since phase 3. Opus 5.5 and Nemotron 3.5 Super VL (`nemosuper`), three stances with two repeats each, 120 runs. Runs stopped by the subscription's usage limit were run again after it reset.
* `recheck8`, 2026-12-28: batches 2, 4, 6, 7, and 8, after the revision of questions 6, 17, 19, 26, 30, 35, and 38 from the `recheck7` flags (commit `cecbcec75`). Opus 5.5 and Nemotron 3.5 Super VL, three stances with two repeats each, 60 runs.
