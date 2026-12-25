+++
title = "Blind review of the answers by a panel of AI models"
path = "/new-bom-challenge/review/"
updated = "2026-12-25"
description = "A panel of AI models, from more than one vendor and told to read as neutral, believing, or skeptical referees, rated the fifty answers to the New Book of Mormon Challenge without seeing the site's ratings. The protocol, every prompt, and every reply are published so that anyone can rerun it at no cost."

[extra]
type = "analysis"
featured = false
importance = 3
+++

## Summary

The fifty answers were reviewed twice by a panel of AI models that never saw the site's strength ratings. Each referee rated every answer on the site's scale (strong, adequate, partial, weak), judged it against Jamie Huston's own criteria, and listed factual concerns, overstatements, bias, and ways to strengthen it. A separate fact-checking run with web access checked the answers' factual claims against their sources.

In the final round (phase 3), which measured the revised answers with the prompts frozen in advance, 180 referee runs from three vendors gave the site's rating 75 percent of the time, and the panel's mean score was 0.12 points below the site's on a four-point scale. The panel's median rating equalled the site's on 46 of the fifty questions. It was lower on question 18 (partial against adequate), which was then revised and measured again in five rounds by Opus 5.5 alone, whose median reached adequate in two of them, after which the site lowered its rating to partial; a sixth round on the final wording, with a second free model, gave a median of adequate ([the rechecks](#rechecks-of-question-18)), the runs split evenly between strong and adequate on questions 7 and 34, which the site rates strong, and it was higher on question 25 (strong against adequate). In 89 percent of ratings the referee judged that the answer met all four of Huston's criteria.

The first round (phase 1) served as a critique. Its 61 valid referee runs gave the site's rating 73 percent of the time, and when they disagreed they rated lower: the mean panel score was 0.20 points below the site's on a four-point scale. The panel's median was below the site's rating on twelve questions. After phase 1, 55 verified factual corrections were made, five ratings were lowered from strong to adequate (questions 20, 28, 31, 36, and 37), and the answers the panel rated lower were revised.

## 1. Design

The [protocol](/documents/challenge_review/protocol.md) was written before the first run, and its departures are recorded in it with dates. In outline:

* **Material.** The fifty answers in ten batches of five, in question order. Each prompt holds the instructions, one stance paragraph, Huston's definitions of "alternative explanation," "plausible," and "comprehensive" in his words, the site's rating scale, the [model](/new-bom-challenge/model/) the answers defend, and the five answers.
* **Blinding.** The referees saw no rating, no scorecard, and no rating counts. They were not told that the answers were drafted by an AI model, and the author's username was replaced by "the author." The site's ratings were compared with theirs only afterwards.
* **Referees.** Claude Opus 5.5 (Anthropic), run through the Claude Code command line from an empty directory with no settings, memory, instruction files, or tools; and Nemotron 3 Ultra (NVIDIA) and GLM 5.3 (Z.ai), run through OpenRouter's free tier, with a request price cap of zero. GLM's free service refused nearly every request during phase 1, which therefore has one GLM run. In phase 3 its runs were retried until all sixty completed.
* **Stances.** Each batch went to a neutral academic referee, a moderately believing Latter-day Saint scholar, and a moderately skeptical scholar. The stance paragraph is the only difference between the three prompts.
* **Criteria.** A run judges that an answer meets Huston's criteria when it says yes to all four of: every lettered part answered, an answer of substance, a plausible explanation, and consistency with the single model.

## 2. Phase 1: critique

{{ <csv_table path="static/documents/challenge_review/phase1/results.csv" columns="question,ours,runs,strong,adequate,partial,weak,median,agree,diff,meets_criteria" labels="Question,Site's rating then,Runs,Strong,Adequate,Partial,Weak,Median score,Share agreeing,Panel minus site,Meets Huston's criteria" /> }}

Scores are weak 1, partial 2, adequate 3, strong 4. Opus rated lower than the site more often than Nemotron did (mean difference −0.32 against −0.09), and the believing and neutral stances rated lower than the skeptical one (−0.27 and −0.25 against −0.09). In 83 percent of ratings the referee judged that the answer met all four of Huston's criteria. The [phase 1 figures and data](/documents/challenge_review/phase1/stats.json) and [every flag the referees raised](/documents/challenge_review/phase1/flags.csv) are published unedited.

## 3. Changes made after phase 1

A referee's opinion alone changed nothing. A change required a verified error, a verified overstatement or understatement, or wording a fair reader would call loaded, and every change to a rating or a substantive claim was decided by the site's author. The [decision log](/documents/challenge_review/phase1/decisions.md) records each decision and what it changed, and [`triage.csv`](/documents/challenge_review/phase1/triage.csv) lists each fact-check finding with what the check of the source found.

* **Factual corrections.** All 55 findings of the fact-checking runs were checked against their sources and corrected.
* **Ratings.** Questions 20 and 28 were lowered to adequate because, on the site's rubric, the evidence on them does not favor either origin. Questions 31, 36, and 37 were revised and then lowered to adequate after new sources or measurements did not support strong. For question 37 the chiasms proposed for Joseph Smith's 1833 letter to Noah Saxton were scored on the Edwards measure; none came close to Alma 36.
* **New measurements.** Internal quotations with their dictation intervals (question 24), the narrator's forward references and their outcomes (question 25), the base rate for the Jershon pun (question 36), and the Saxton letter's chiasms (question 37). Each is published with its script and the hashes of its sources.
* **Revisions.** The other answers the panel rated lower (questions 16, 17, 19, 23, 24, 30, and 34) were revised along the referees' suggestions where the sources supported them. Statements that there was "no fraud" were limited to the book, since several positions on the plates in the model allow that Smith knowingly presented a made object. The strongest believing replies were extended wherever a referee named believing evidence they left out.

## 4. Phase 3: measurement

Phase 3 ran from 22 to 24 December 2026 on the prompts frozen on 22 December, whose hashes are listed in [`phase3/prompts.sha256`](/documents/challenge_review/phase3/prompts.sha256); every one of the 180 runs used a frozen prompt. Each of the three models rated each batch twice under each stance, so each question has eighteen ratings. GLM's free service refused most requests (HTTP 429), and its last run completed after about two days of retries, so the round has the full design.

{{ <csv_table path="static/documents/challenge_review/phase3/results.csv" columns="question,ours,runs,strong,adequate,partial,weak,median,agree,diff,meets_criteria,mean_opus,mean_glm,mean_nemotron" labels="Question,Site's rating,Runs,Strong,Adequate,Partial,Weak,Median score,Share agreeing,Panel minus site,Meets Huston's criteria,Opus mean,GLM mean,Nemotron mean" /> }}

![Stacked bars showing, for each of the fifty questions, the share of the eighteen phase 3 referee runs that rated it weak, partial, adequate, or strong, with the site's rating beside each bar](/documents/challenge_review/phase3/fig_ratings.svg)

*Figure 1. Share of the eighteen phase 3 runs giving each rating to each question, with the site's rating at the right.*

* **Agreement.** The panel gave the site's rating in 75 percent of the 900 ratings (73 percent in phase 1). Its mean score was 0.12 points below the site's (0.20 below in phase 1).
* **Questions where the median differs.** In phase 1 the panel's median was below the site's rating on twelve questions. In phase 3 it is below on one, question 18, where it is partial against the site's adequate. On questions 7 and 34, which the site rates strong, the runs split nine and nine between strong and adequate. On question 25 the median is strong against the site's adequate.
* **Models.** Opus rated lowest (mean difference from the site −0.25), then GLM (−0.15), and Nemotron rated slightly above the site (+0.04). The disagreement on question 18 is between models: all six Nemotron runs rated it strong, and ten of the twelve Opus and GLM runs rated it partial.
* **Stances.** The believing referees rated lowest (−0.27), the neutral ones next (−0.11), and the skeptical ones about level with the site (+0.01), the same order as in phase 1.
* **Sources of variation.** Pooled over the questions, the referee model accounts for 34 percent of the variance of the scores, the stance for 17 percent, their interaction for 18 percent, and the difference between the two runs of the same prompt for 32 percent ([`variance.csv`](/documents/challenge_review/phase3/variance.csv)). The model mattered about twice as much as the stance, and the same prompt given twice to the same model often received different ratings.
* **Huston's criteria.** In 89 percent of ratings the referee judged that the answer met all four criteria (83 percent in phase 1). In the general assessment that closes each run, 84 percent of runs judged the answers comprehensive and 85 percent judged them consistent with one another. The rest said "partly," and none said no.
* **Flags.** The runs raised 3,760 factual concerns, overstatements, understatements, charges of bias, and suggestions. They are published unedited in [`flags.csv`](/documents/challenge_review/phase3/flags.csv), with the [statistics](/documents/challenge_review/phase3/stats.json). The 644 factual concerns among them were grouped into 330 distinct claims, and each claim was checked against its source: 248 were confirmed in whole or in part and corrected, 75 were rejected, and 7 could not be verified or were left unchanged. Every verdict, with the source checked and the change made, is in [`triage.csv`](/documents/challenge_review/phase3/triage.csv). The 745 overstatements were grouped by question into 286 distinct findings and checked against the answers as they then stood: 218 were confirmed in whole or in part and the wording narrowed, 34 had already been resolved by earlier corrections or by the rechecks of question 18, 29 were rejected, 3 could not be verified, and 2 were deferred to the answers that make the argument. Those verdicts are in [`triage_overstated.csv`](/documents/challenge_review/phase3/triage_overstated.csv). The 755 understatements were grouped by question into 281 distinct findings, each a point the referees judged the answer could make more strongly, and each was checked against its source and against the answer: 113 were confirmed in whole or in part and added to the answers, 87 were already made in the answers, 40 were not adopted, 30 could not be verified and were left out, 9 were rejected, and 2 were deferred. Those verdicts are in [`triage_understated.csv`](/documents/challenge_review/phase3/triage_understated.csv). Of the 616 charges of bias, about 150 reported none beyond the answer's stated position. The rest were grouped by question into 210 findings and checked against the answers: 68 were confirmed in whole or in part and the answers changed, most often by stating a believing argument the answer had left out or rewording a loaded phrase; 79 had already been addressed by earlier corrections; 44 were not adopted; 11 were rejected, several of them objections to citing Reddit comments, which the site's source policy allows with attribution; and 1 could not be verified. Those verdicts are in [`triage_bias.csv`](/documents/challenge_review/phase3/triage_bias.csv). The 673 other suggestions were grouped by question into 125 findings: 44 were confirmed in whole or in part and the answers changed, most often by answering Huston's parts A to D under their own labels; 56 had already been addressed by earlier corrections; 10 were not adopted; 14 were rejected; and 1, whether the author has taken the test of question 50, was deferred. Those verdicts are in [`triage_other.csv`](/documents/challenge_review/phase3/triage_other.csv). The 327 suggestions of what would raise an answer to strong were grouped into one finding for each question: 7 were confirmed in whole or in part and the answers changed, 28 were already met by the answers or by earlier corrections, 11 were not adopted, and 4 were deferred because they call for measurements not yet made. Those verdicts are in [`triage_path_to_strong.csv`](/documents/challenge_review/phase3/triage_path_to_strong.csv).

### Changes after the phase 3 freeze

Phase 3 measured the answers as frozen on 22 December 2026. The following changes were made after the freeze, and phase 3 does not measure them. All but the last were made while phase 3 was running, before its results were examined:

* new falsifiers for questions 1 and 29, and a reply in question 29 to Emma Smith's account of Joseph asking whether Jerusalem had walls;
* the believing arguments in every answer synthesized and set out as pairs of argument and reply;
* a new page of [instances of arguable deception](/new-bom-challenge/deception/) in Smith's record, linked from eleven answers;
* on the [model](/new-bom-challenge/model/) page, references to that record in the descriptions of positions P2 and P3;
* after phase 3 ended, the corrections from the triage of its factual flags, in all fifty answers, their short answers, the model and witnesses pages, and three supporting pages. One of them corrected a measurement: the list of biblical names behind the [base rates for name coincidences](/base-rates-for-book-of-mormon-name-coincidences/) had missed the names the King James Bible prints only in capitals (Jehovah, Jah), so one of Oahspe's long invented names, Jehovih, is one letter from a biblical name, not none.
* after phase 3 ended, the narrowing of overstated wording from the triage of its overstatement flags, in all fifty answers and many of their short answers.

### Rechecks of question 18

Question 18 was the one answer whose phase 3 median fell below the site's rating, so it was revised from the referees' reports and measured again in recheck rounds, each with its own frozen prompts in a folder of its own (`recheck1` to `recheck6`; the [protocol](/documents/challenge_review/protocol.md) lists what changed before each). A round reran the batch that holds question 18 (questions 16 to 20) six times: three stances, twice each. The first five rounds used Opus 5.5 only, because the free Nemotron 3 Ultra service failed every request on 25 December with a provider error, and GLM's free service had needed two days for phase 3. The sixth added NVIDIA Nemotron 3.5 Super VL, a different and smaller free model whose ratings are not comparable with the phase 3 Nemotron ratings. Opus was the strictest of the three models in phase 3, so a round measures the answer against its strictest referee and not against the full panel.

| Round | Partial | Adequate | Opus mean | Opus median |
|---|---|---|---|---|
| Phase 3 (Opus runs only) | 5 | 1 | 2.17 | partial |
| `recheck1` | 3 | 3 | 2.50 | between |
| `recheck2` | 2 | 4 | 2.67 | adequate |
| `recheck3` | 2 | 4 | 2.67 | adequate |
| `recheck4` | 4 | 2 | 2.33 | partial |
| `recheck5` | 3 | 3 | 2.50 | between |
| `recheck6` (12 runs) | 3 | 9 | 2.75 | adequate |

*Table 2. Opus 5.5 ratings of question 18 (adequate = 3, partial = 2) in phase 3 and in each recheck round. The site rated it adequate until after `recheck5`, partial during `recheck6`, and adequate again after it; the referees do not see the site's ratings. `recheck6` has twelve Opus runs because two more repeats of each stance were added to it. Each round's `results.csv` holds the full tables.*

The first revision, which added the evidence on [how the plates could have been made](/how-could-joseph-smith-created-plates/), raised the Opus mean from 2.17 to 2.50, and the median reached adequate in the second and third rounds. The later revisions, which narrowed claims the referees found stronger than their evidence, left the mean between 2.33 and 2.67. The differences among these rounds are within the variation between repeats of the same prompt (section 4), so the rounds do not show that any one of the later revisions moved the rating. Every run in the later rounds judged that part B, which asks who made the plates, when, and where they went, cannot be rated above adequate on existing evidence, because no document records any of these on either account. The partial ratings came mostly from the believing referees, whose remaining objection is that the answer shows a blank stack of plates to have been within the household's skills and tools but cannot estimate the labor of engraving it. The other four questions in the batch kept their ratings in every round. After `recheck5`, two sentences of the answer were corrected for consistency with its own caveats, and the site's rating of question 18 was lowered from adequate to partial: across the five rounds Opus rated it partial in 14 of 30 runs and below adequate in its median in three rounds of five, and the gap it named in part B is one that no revision of the wording can close.

The sixth round, `recheck6`, measured that final wording, first with the usual two repeats of each stance and then with two more, so that each model has twelve runs. Opus rated question 18 partial three times and adequate nine times (mean 2.75, median adequate); three of the four Opus runs with the believing stance gave partial. Nemotron 3.5 Super VL rated it partial once, adequate ten times, and strong once (mean 3.00). On the final wording the 24 runs therefore give a median of adequate, one level above the site's lowered rating, and Opus's share of adequate ratings (9 of 12) is higher than in any earlier round. After this round the site's author restored the rating of adequate, the median of the 24 runs on the final wording. The rounds cannot separate a small improvement in the final wording from the variation between repeats, and over all six rounds Opus's median was below adequate as often as at adequate, so the restored rating rests on the larger sample of runs on the final wording, not on a shown effect of the last revisions.

## 5. How anyone can rerun the review

The review costs nothing to rerun. Every prompt is published, with its SHA-256 in [`phase3/prompts.sha256`](/documents/challenge_review/phase3/prompts.sha256). To rerun one batch without code, open a new chat in any model with memory, custom instructions, and web search turned off, paste one prompt as the only message, and save the reply. The script `check.py` in the [code folder](https://github.com/faenrandir/a_careful_examination/tree/main/analysis/challenge_review) validates a reply, and `aggregate.py` computes the tables from a folder of replies. The protocol gives the exact command used for each model.

The site's author offers to run the protocol again with prompts, stances, models, or criteria that Jamie Huston chooses, and to publish the results whatever they are.

## 6. Limitations

* The referees are language models. They can share blind spots, they may recognize well-known arguments about the Book of Mormon, and their ratings reflect their training as much as the answers. Using models from two or three vendors and three stances limits, but does not remove, this source of error.
* The answers were drafted by a model from the same vendor as one of the referees. The referees were not told this, but a shared style could make Opus more favorable to the answers. In phase 1 Opus was the stricter of the two main referees, and in phase 3 it was the strictest of the three.
* The site's rating scale is the site's own, and the referees were asked to apply it. Huston's criteria are reported separately so that his standard can be read without the site's scale.
* Phase 3 measures answers that were revised in response to phase 1. Its agreement with the site's ratings is therefore not an independent test of the original answers; phase 1 is published so the two can be compared.
* The same prompt given twice to the same model often received different ratings: the difference between repeats is about a third of the variance of the scores. A single run's rating of a single question is therefore a noisy measurement, and the tables report the eighteen runs per question together.
* The fact-checker reads web pages through a tool that summarizes them with a smaller model, so a quotation it reports may come from that summary. Every correction was checked against the source before it was made.

## 7. Data and code

| File | Contents |
|---|---|
| [`protocol.md`](/documents/challenge_review/protocol.md) | The protocol, fixed before any run, with its deviations and the phase 3 freeze |
| [`phase1/`](https://github.com/faenrandir/a_careful_examination/tree/main/static/documents/challenge_review/phase1) | Phase 1 packets, replies, run log, results, flags, triage, and decisions |
| [`phase3/`](https://github.com/faenrandir/a_careful_examination/tree/main/static/documents/challenge_review/phase3) | Phase 3 replies, run log, results, flags, the variance split, and the triage of the factual flags |
| [`analysis/challenge_review/`](https://github.com/faenrandir/a_careful_examination/tree/main/analysis/challenge_review) | The scripts that build the prompts, run the referees, check the replies, and compute the results |

{{ <challenge_provenance_page slug="review" /> }}
