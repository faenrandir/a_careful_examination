# Tasks

## Open

### T3 — Give the untitled 1829-letter page a title

**Status:** to do
**Refs:** D1

`content/documents/book_of_mormon/translation/comparison_of_1829_letter_to_cowdery_and_bom_readability_metrics.md`
has no `title`, so it shows as an empty line in lists and sorts first under A–Z. Add a title and
make the hygiene of required fields (§D.1) a test.

### T4 — Remove the dead loaders from base.html

**Status:** to do
**Refs:** V6

`templates/base.html` fetches `taxonomy_index.json` on every page to fill tag clouds that no page
contains, and defines an unused Browse loader. Remove both.

### T5 — Make the release script safer

**Status:** to do
**Refs:** C3

Refuse to run unless the branch is `main`. Run `zola check --skip-external-links` and `pytest`
before committing. Stage untracked files with NUL-separated names so names with spaces work, and
limit them to `content/`, `static/`, and `docs/`. Print the non-`docs/` files being committed.

### T6 — Keep the Search page out of "Recently Updated"

**Status:** to do
**Refs:** V10

`content/search.md` is an ordinary page, so it appears in the homepage "Recently Updated" list.
Exclude it.

### T7 — Build the Browse lists from Zola's taxonomy

**Status:** to do
**Refs:** O1,D5,V6

Render the Browse lists at build time from `get_taxonomy`, so they include every term with current
counts and work without JavaScript (§C.4). Blocked by §O.1.

### T8 — Decide the resource title rule

**Status:** to do
**Refs:** O3

`templates/page.html` gives a larger, centered title to pages whose categories include
`resource`, but `resource` is a tag, so no page gets it. Blocked by §O.3.

### T9 — Remove leftover front matter fields

**Status:** to do
**Refs:** D1

Remove the top-level `categories`, `[extra] doctype`, and `[extra] maintopic` fields listed in
§D.1 after checking that no template reads them.

### T15 — Document the exchange history with Jamie Huston

**Status:** in progress
**Refs:** V30,C8

2026-12-21: the log is complete (17 events, every permalink archived) and the page's summary is written. The landing page already links to it, so the maintainer's review is the remaining step.

Collect the public Reddit record and the comments on Huston's YouTube channel (§I.11), derive the
event log (§D.9), archive every permalink (§I.12), and draft /new-bom-challenge/exchange-history/.
The maintainer reviews the page before anything links to it.

### T18 — Show an archived copy beside every external link

**Status:** in progress
**Refs:** T17

2026-12-21: the post-build "(archived)" step is built (§V.33). The answer pages' links are being archived into `links.csv`; `scripts/archive_links.py --check` lists any still missing.

Scan the challenge pages into `links.csv` (§I.12) and add a post-build step that prints
"(archived)" beside each external link.

### T19 — Write the model, methods, and style guide

**Status:** in progress
**Refs:** T17

2026-12-21: the model and methods pages and `notes/new_bom_challenge/style.md` are written. The AI-assistance disclosure on the methods page should be checked against the finished work.

The theory's numbered components with their exclusions, the rating rubric and source and credit
policies, the AI-assistance disclosure, and `notes/new_bom_challenge/style.md`.

### T21 — Pilot Q1–Q5 and the landing page

**Status:** in progress
**Refs:** T20

2026-12-21: drafted; awaiting the maintainer's review of tone, length, and template.

Huston reads the first five answers first. The maintainer reviews tone, length, and template
before more is drafted.

### T22 — Draft the rest of Sections I–VII

**Status:** in progress
**Refs:** T21

2026-12-21: all fifty answers are drafted (45 strong, 5 adequate) with two resource pages (witnesses, comparisons). Quoted Reddit comments could not be confirmed live, because Reddit refuses scripted checks, so they are paraphrased instead.

One section at a time, each reviewed by the maintainer; Section V answers When, How, Where, and
Why for every item. Confirm each quoted comment is live (§C8).

### T24 — Release the challenge response

**Status:** to do
**Refs:** T23

Check every citation's claim with the link-check skill, run `pytest`, and release only with the
maintainer's approval.

### T25 — Check the strength ratings with blinded AI reviewers

**Status:** in progress
**Refs:** T24, §V.43, §V.44, §V.45, §V.46

Follow the eternity-alone protocol (§T.13): frozen prompts, three stances, pooled results, with
disagreements shown on the scorecard; the protocol is `static/documents/challenge_review/protocol.md`.

2026-12-22: protocol, packets, and runners built; the neutrality audit is done; phase 1 (critique,
90 referee and 10 fact-check runs, at no cost) is running. Then triage (phase 2) and the frozen
measurement run on the revised answers (phase 3).

2026-12-24: phase 2 triage done; phase 3 complete, 180 referee runs from three vendors on the
prompts frozen on 2026-12-22. Results are on /new-bom-challenge/review/ and in the scorecard's
panel column (§V.32). Open: triage of the phase 3 flags, if the maintainer wants one, and the
maintainer's review of the review page.

### T26 — Provenance statement and contribution estimates

**Status:** in progress
**Refs:** T22, §V.34, §V.35

Every page of the response states that it was drafted by an AI model and whether the maintainer
has reviewed it. Each answer's points are tagged by origin in `contributions.toml` (§D.11), and
the landing page shows each answer's shares.

2026-12-21: all 50 answers tagged (352 points) and the components built. Open: one evidence link
(Reddit comment j222h74, Q32) has no snapshot because Save Page Now returns HTTP 520 for its
Arctic Shift record; the maintainer reviews the tagging and marks pages reviewed.

### T27 — The documentary record, the sidecar stance, and name base rates

**Status:** in progress
**Refs:** T26, §V.39, §V.40, §V.41, §V.42

Publish the documentary record page (§D.13) and the name base-rate page (§D.14), link them from
the statement, the model page, the ledger, and the answers they bear on, and replace the model
page's promise to choose a prop-use position with the reasons it does not choose one.

2026-12-21: both pages and their scripts are written; the maintainer has not yet reviewed them or
the model page's new section.

### T33 — Bring the Helen Mar Kimball analysis under the standard

**Status:** to do
**Refs:** T31, §V.16, §V.49

Apply §V.49–§V.56 to analysis/hmk_eternity_alone. Deferred from T31 (D-hmkmap-c): its
evidence sections mix observation and interpretation.

## Done

### T1 — Fix the taxonomy index pages

**Status:** done
**Refs:** B6,V5

`/categories/` (12 terms) and `/tags/` (53 terms) list every term with its page count, using
display names for the main categories. See the commit citing §T.1.

### T2 — Fix the five broken content links

**Status:** done
**Refs:** B7,V5,C2

Fixed the 5 links in §B.7: two paths corrected, two malformed Markdown links, and one relative
image path. The renamed Word of Wisdom page keeps its old URL as an alias (§C.2).
`KNOWN_BROKEN` is empty. See the commit citing §T.2.

### T10 — Survey how scholarship classifies Mormonism relative to Christianity

**Status:** done
**Refs:** V13,V14,V15,D6,I7,C6

34 works included from 97 candidates and 36 logged queries; every quotation verified against a
retrieved copy. 53% (17 of 32 primary rows) place Mormonism inside Christianity, 73% of sources
rated high on both scales, 82% of descriptive and 25% of theological classifications. Data and
figures in `static/documents/mormonism_classification/`; article at
`/are-mormons-christian-academic-survey/`. See the commit citing §T.10.

### T11 — Weigh the evidence on whether Helen Mar Kimball's sealing was for eternity alone

**Status:** done
**Refs:** V16,V17,V18,D7,I8,C6

30 phrases of the 1881 letter and 19 other data points weighted as likelihood ratios in 13
clusters. The letter alone nets 1.23× against eternity-only; with a 10% reference-class prior the
posterior is 4.3% (2–9% over the prior's range). Data and figures in
`static/documents/hmk_eternity_alone/`; article at `/helen-mar-kimball-eternity-alone/`. See the
commit citing §T.11. Its weights were replaced by §T.13.

### T12 — Build the leaving-statements page from a registry

**Status:** done
**Refs:** V20,V21,V22,V23,D8,I9,I10,C4

The four statement sections of /how-those-who-leave-are-viewed/ now render from
`statements.toml`: 55 sources, 79 claims, 83 quotations, each with publication and first-said
dates, a status, and codes. All 114 published anchors and every earlier quotation survive. The
page adds date orders and source-type and status filters, and links CSV and JSON exports. See the
commit citing §T.12.

### T13 — Replace the author's weights with blinded AI reviewers

**Status:** done
**Refs:** T11,V24,V25,V26,D7

27 runs (Claude Fable 5.2, GPT-6.3 Astra, Gemini 4 Argon × pro, neutral, con × 3) rated 44
rows and 18 clusters from a frozen dossier. Pooled P(EO) = 2.2% from a 14.8% start; stance
explains 56% of the variance; exploratory overlap corrections give 2.5–8.6%. Procedure:
`review/protocol.md`; article at `/helen-mar-kimball-eternity-alone/`. See the commit citing §T.13.

### T14 — Test the eternity-alone result against its decomposition, text, and dossier

**Status:** done
**Refs:** T13,B11,B12,B13,V24,V25,V27,V28,V29,D7

§T.13's dossier had two errors (§B.11), so its 27 runs were repeated with the corrected dossier;
the repeat gives 1.9% (first runs 2.2%, kept in `v1/`). A neutral-only second round (42 runs, six
models) gives 5.5% at baseline, 11% for the whole letter, 13% for the redacted letter (which still
favors EO, 3.72×), and 48% for the advocate's dossier; no arm exceeds 50%. Article §6.6. See the
commit citing §T.14.

### T16 — Freeze the challenge text and lay out the registry

**Status:** done
**Refs:** T15

2026-12-21: done with one change: the registry rates whole questions, not their lettered parts. Each answer page answers the parts in turn.

Freeze the 2026-12-21 text with its SHA-256, extract the 2023-03-19 Wayback text and diff them,
and write the registry skeleton: 50 questions, about 107 parts, all rated `open`.

### T17 — Build the scorecard and question templates

**Status:** done
**Refs:** T16

Export script, components, scorecard landing page, question template, tokens, styles, and the
registry invariants with their tests, proven on three placeholder questions.

### T20 — Research dossiers for the 50 questions

**Status:** done
**Refs:** T19

2026-12-21: closed without doing it. The answers were drafted directly from the site's pages, the maintainer's comments, and scholarship, without separate dossiers.

One unpublished note per question in `notes/new_bom_challenge/`.

### T23 — Comparisons, coincidence ledger, and credits pages

**Status:** done
**Refs:** T22

2026-12-21: the credits, comparisons, and coincidence-ledger pages are written. Their three commits cite this task as §T.28, the number it had in the plan.

### T28 — Write and apply the analysis standard

**Status:** done
**Refs:** §V.49, §V.50, §V.51, §V.52, §V.53, §V.54, §V.55, §V.56

Write the standard (AGENTS.md "Analyses", `scripts/analysis_standard.py`) and apply it to the
proposed geographies and to the challenge's own analyses: challenge_measurements,
coincidence_base_rates, mesoamerican_eruptions, bom_origin_record, and challenge_review.

### T29 — Measure the narrative modularity of the Book of Mormon

**Status:** done
**Refs:** T28

Label characters, places, themes, and doctrines across the text, and measure in print and
dictation order how often each recurs after its introduction, how far apart its mentions are, and
which are introduced without preparation, against a shuffled baseline. Built under the standard;
cited from questions 16, 22, and 25 in place of the reliance on Metcalfe's summary.

### T30 — Inline links and link verification for the challenge response

**Status:** done
**Refs:** T28, §V.33, §I.12

All 761 links on the challenge and analysis pages fetched, archived and read against their
claims; 15 fixes. Verdicts in `static/documents/link_audit/`, method in `methods.md`.

### T31 — Bring the classification survey under the standard

**Status:** done
**Refs:** T28, §V.13, §V.50

The survey passes §V.49–§V.56; §V.50 allows back matter (D-backmatter-a). HMK is T33.

### T32 — Audit the links of the site essays the challenge response cites

**Status:** done
**Refs:** T30

T30 applied to the 74 linked essays (`LINK_AUDIT_SCOPE=essays`): 11 fixes, 122 dead links
repointed or unlinked.

### T34 — Compare the Book of Mormon's threading with books of its era

**Status:** done
**Refs:** T29, §V.49

`analysis/threading_comparison/`: the T29 measures on 35,000-word windows of 15 other texts
(imitation scripture, novels, chronicles, Davis's dictated revelation). Inside the range on every
measure; cited from questions 16, 22 and 25.

### T35 — Check each answer against its strongest believing reply

**Status:** done
**Refs:** T25

`static/documents/new_bom_challenge/steelman.csv` records, for all 50 answers, the strongest
Latter-day Saint reply and whether the answer engages it. Q7 and Q34 gained replies; Q44 links T37.

### T36 — Rerun the blind panel on the revised answers

**Status:** done
**Refs:** T25, T35, T37

`recheck7` reran all ten batches (Opus 5.5 and Nemotron 3.5 Super VL, 120 runs). Opus's median
fell for questions 6, 17, 19, 26, 30, 35, 38 and 50 (a placeholder). The seven were revised
(`cecbcec75`) and `recheck8` reran their five batches (60 runs): no change exceeded the variation
between rounds of unchanged answers.

### T37 — Catalogue the Book of Mormon's theology against the literature before 1830

**Status:** done
**Refs:** V58–V62, T35

`analysis/bom_theology/` and `static/documents/bom_theology/`: every doctrine from two readings,
graded by its closest verified parallel before 1830, audited and challenged by two AI referees.
Q3 and Q44 cite it.


### T38 — Link the theology catalogue's quotations and references to their pages and verses

**Status:** done
**Refs:** V63, T37

bwv549's review of 2026-12-28: label the KJV as the 1769 text it is, link KJV quotations
(D-kjvlink-a, Church edition) and Book of Mormon references to their verses, link Internet Archive
quotations to their pages, and show the closest source's quotation in the tables (D-quotes-b),
with `parallels.csv` linked before each table for the rest. `links.py` places every quotation
(1,100 exact, 56 by the 60% rule) and links all 3,394 distinct references.

### T39 — A companion catalogue page, surprise ratings, figures, and slides for the theology catalogue

**Status:** in progress
**Refs:** V64, T37, T38

bwv549's request of 2026-12-29. Move Appendices A and B to a companion page linked both ways; rate
each doctrine's surprise for a present-day reader (D-surprise-b: two models only, Claude Sonnet 5.5
in place of Opus while his credits are short, and Nemotron 3.5 Super); add figures 1, 2 and 4 of
the proposal (D-figures-c: grades by category, the claims, and the surprise map); build an HTML
slide presentation (D-deckfmt: HTML only, PDF later) with split screens of Book of Mormon text and
parallel; and search the treasure lore before 1830 for the slippery treasures (D-treasure-a).

