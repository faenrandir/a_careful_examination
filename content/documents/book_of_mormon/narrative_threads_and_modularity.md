+++
title = "How Tightly Is the Book of Mormon Threaded? Its Names and Themes Measured Against Genesis to 2 Kings"
path = "/book-of-mormon-narrative-threads-and-modularity/"
updated = "2026-12-27"
description = "Where each name and theme of the Book of Mormon recurs, in print order and in the order of dictation, against a shuffled baseline and against Genesis to 2 Kings, from a reproducible script."
[taxonomies]
categories = [
    "book-of-mormon",
    "apologetics-responses",
]
tags = [
    "analysis",
    "book-of-mormon",
    "book-of-mormon-historicity",
]

[extra]
type = "analysis"
featured = false
importance = 5

[extra.analysis]
id = "2026-12-27-narrative-threads-and-modularity"
created = 2026-12-27
status = "current"
key_questions = "Do the Book of Mormon's names recur across the text more, or less, than those of a long narrative of similar length, and does reading it in the order of dictation change that?"
key_results = "On every measure the Book of Mormon resembles Genesis to 2 Kings: 39.2 percent of its names span more than a quarter of the text, against 40.8 percent, and both texts have about two-thirds of the episodes a shuffled text would have (0.66 and 0.71). Read in the order of dictation, the measures barely change."
+++

**In brief.** Several questions of the New Book of Mormon Challenge say that the book's parts fit together too well for a dictated composition. Brent Metcalfe, who has studied the text's consistency, judged it "*generally* consistent, but not remarkably so" ([Metcalfe](/metcalfe-joseph-and-oliver-consulted-manuscript/)). This page measures one part of that question: how far the book's names and themes recur after they are introduced. A script finds the 176 proper names that occur in three or more verses and measures, for each, how far its mentions span and how long it falls silent, in print order and in the order of dictation, which began with Mosiah. The same measures are taken for the 672 names of Genesis to 2 Kings in the King James Version, a narrative of similar length, and for both texts with their blocks shuffled. On every measure the two texts are alike. In the Book of Mormon 39.2 percent of the names span more than a quarter of the text, against 40.8 percent in Genesis to 2 Kings; 23.3 percent fall silent for more than a quarter of the text and return, against 26.2 percent; and both are built of episodes to the same degree, with 0.66 and 0.71 of the runs a shuffled text would have. Read in the order of dictation, the Book of Mormon's measures barely change. By these measures its threading is that of an ordinary long narrative, neither unusually tight nor unusually loose. A [later comparison](/book-of-mormon-threading-compared-with-books-of-its-era/) with novels, imitation scripture, chronicles, and a dictated revelation of its era and earlier finds the same.

## 1. Question

Question 16 of the challenge says the book is internally consistent across its length; question 22 says it keeps "a consistent, coherent physical map"; and question 25 says its "editorial tangents are later tied up with flawless consistency." The site's answers to all three had relied on Brent Metcalfe's summary that the book is "*generally* consistent, but not remarkably so," and on his account of "narrative aporias—fundamental discontinuities" in it, without a measurement of their own. Answers to [question 24](/new-bom-challenge/q24/) and [question 25](/new-bom-challenge/q25/) now rest on a measurement of the book's long internal repeats and its narrators' promises ([internal repeats and forward references](/book-of-mormon-internal-repeats-and-forward-references/)).

This page asks a broader question that can be counted: once a name or theme enters the narrative, how often and how far away does it return, and is the Book of Mormon in this respect more or less tightly threaded than a long narrative of similar length? A text whose elements recur across its whole length is tightly threaded; a text built of self-contained episodes, each with its own people and places, is modular. The question is asked in print order and in the order of dictation, because the book was dictated starting with Mosiah, after the loss of the first 116 pages of manuscript, and ended with 1 Nephi to Words of Mormon.

## 2. Methods

A script reads the Book of Mormon and Genesis to 2 Kings verse by verse and finds every proper name by one rule applied to both texts. For each name mentioned in three or more verses it measures the span from first to last mention, the longest silence between mentions, whether its first mention says what it is, and the number of separate episodes in which it occurs. The same measures are taken with the texts cut into blocks of equal length and the blocks shuffled, which shows what the measures would be if the text had no order. A second set of measures covers themes and objects that are not names, from a hand-made list, and the place names that are mentioned together. A second script draws the figures.

1. `analysis/narrative_modularity/modularity.py` reads the two Project Gutenberg texts and the hand-made [`themes.toml`](/documents/narrative_modularity/themes.toml), and writes [`elements.csv`](/documents/narrative_modularity/elements.csv), [`themes.csv`](/documents/narrative_modularity/themes.csv), `mentions.json`, [`stats.json`](/documents/narrative_modularity/stats.json), the tables `tables/summary.md` and `tables/themes.md`, and `outputs.sha256`.
2. `analysis/narrative_modularity/figures.py` reads `mentions.json` and `stats.json` and writes `fig1_threads.svg`, `fig2_comparison.svg`, and `figures.sha256`.

**Texts.** The Book of Mormon is Project Gutenberg's text (#17), read with the verse parser of the [name base-rate analysis](/base-rates-for-book-of-mormon-name-coincidences/), 6,604 verses. The comparison is Genesis to 2 Kings in Project Gutenberg's King James Version (#10), 10,253 verses in twelve books. It was chosen because it is a continuous narrative of similar length, from creation to the exile, in the English idiom the Book of Mormon imitates, and because it was compiled from several sources by editors over centuries, so that it is a long narrative whose consistency nobody holds to be miraculous.

**Names.** A proper name is a word capitalized wherever it occurs in that text and never written in lower case. The rule finds people, places, peoples, and a few things such as the Bible. Names and titles of the deity are left out of both texts, because Genesis to 2 Kings names God by words the rule cannot see (LORD, God). Interjections that occur only at the start of a sentence are left out, and the land of Desolation is added by hand, because the word also occurs in lower case. The rule counts words, not persons, so the several men named Nephi, Alma, or Moroni are one element.

**Measures.** For each name with three or more verses:

* *Span*: the words from its first mention to its last, as a share of the text. A name is *local* when its span is shorter than one block of 2,000 words, and *long-range* when its span exceeds a quarter of the text.
* *Longest silence*: the most words between two consecutive mentions. A name *returns after a long silence* when that gap exceeds a quarter of the text.
* *Episodes*: the text is cut into blocks of 2,000 words at verse boundaries, and a name's runs are the maximal sequences of consecutive blocks that mention it. The blocks are put in random order 1,000 times; a text built of episodes has fewer runs than its shuffles, because its names cluster in neighbouring blocks.
* *Said what it is at its first mention*: the first verse that names it also gives, in the same sentence and within 60 characters, a word of kinship, office, people, or place, or a naming formula ("whose name was," "called").

Each measure is taken in print order and in the order of dictation (Mosiah to Moroni, then 1 Nephi to Words of Mormon), and for Genesis to 2 Kings in its own order. Differences between the Book of Mormon in print order and Genesis to 2 Kings are given with 95 percent intervals from 2,000 bootstrap resamples of the names.

**Themes.** Twenty-two themes, objects, and doctrines that are not names (the plates of brass, the twelve disciples, baptism of little children, secret combinations, and others) are found by patterns listed in `themes.toml`, each checked against every verse it matches.

**Places named together.** A name is counted as a place when at least 30 percent of its mentions follow a word such as "land," "city," "river," or "hill." For each pair of places named in the same verse, the script records where in the dictation those verses lie.

## 3. Results

### Names in the two texts

<!-- BEGIN table:summary -->

| Measure | Book of Mormon, print order | Book of Mormon, dictation order | Genesis to 2 Kings |
|---|---|---|---|
| Words | 267,257 | 267,257 | 291,737 |
| Names mentioned in 3 or more verses | 176 | 176 | 672 |
| Local (all mentions within one block) | 28 (15.9%) | 28 (15.9%) | 102 (15.2%) |
| Long-range (span over a quarter of the text) | 69 (39.2%) | 69 (39.2%) | 274 (40.8%) |
| Median span, share of the text | 0.090 | 0.094 | 0.156 |
| Median span if the blocks were shuffled | 0.649 (0.561–0.742) | 0.626 (0.527–0.740) | 0.590 (0.521–0.653) |
| Silent for over a quarter of the text, then mentioned again | 41 (23.3%) | 38 (21.6%) | 176 (26.2%) |
| Runs of blocks (episodes), all names | 797 | 831 | 2,468 |
| Runs if the blocks were shuffled | 1,210 (1,175–1,243) | 1,184 (1,150–1,217) | 3,474 (3,410–3,535) |
| Runs as a share of the shuffled runs | 0.66 | 0.70 | 0.71 |
| Said what it is at its first mention | 153 (86.9%) | 151 (85.8%) | 585 (87.1%) |

<!-- END table:summary -->

*Table 1. The measures of the Book of Mormon in print order and in dictation order, and of Genesis to 2 Kings. Shuffled values are the mean of 1,000 shuffles of the blocks, with the 95 percent interval in parentheses.*

The Book of Mormon has 267,257 words and 176 names mentioned in three or more verses; Genesis to 2 Kings has 291,737 words and 672 such names. The differences between the Book of Mormon in print order and Genesis to 2 Kings, with 95 percent intervals, are:

* local names: +0.7 percentage points (−5.4 to 6.8);
* long-range names: −1.6 points (−9.7 to 6.6);
* names that return after a silence of more than a quarter of the text: −2.9 points (−10.0 to 4.0);
* names said what they are at their first mention: −0.1 points (−5.6 to 5.2);
* median span: −0.067 of the text (−0.116 to 0.043).

Every interval includes zero. In all three readings the observed runs are fewer than in every one of the 1,000 shuffles: 797 against a shuffled mean of 1,210 in print order, 831 against 1,184 in dictation order, and 2,468 against 3,474 in Genesis to 2 Kings.

![Two panels of horizontal strips, one row for each of the thirty most-mentioned names of the Book of Mormon, from Lamanites and Nephi at the top to Ishmael and Abinadi at the bottom. A colored bar marks each stretch of the text that mentions the name; vertical lines mark the start of each book. In print order (left, blue) and dictation order (right, orange), a few names such as Nephi, Lamanites, Nephites, Jerusalem, and Zarahemla recur across most of the text, while most, such as Amulek, Lamoni, Amalickiah, and Abinadi, occur in one or two short stretches. In dictation order the small-plate books (1 Nephi to Omni) move to the end, and names such as Laban, Israel, Jews, and Zion that cluster there move with them.](/documents/narrative_modularity/fig1_threads.svg)

*Figure 1. Where the thirty most-mentioned names of the Book of Mormon occur, in print order (left) and in the order of dictation (right). Each bar marks a stretch of about 670 words that mentions the name; vertical lines mark the start of each book.*

![Left: three curves of the share of names whose span from first to last mention is at most a given share of the text. The two Book of Mormon curves lie together and slightly above the Genesis to 2 Kings curve for spans below about a fifth of the text, cross it near a quarter, and lie slightly below it over most longer spans. Right: for each of the three readings, a colored dot for the observed number of episodes as a share of the shuffled mean, at 0.66, 0.70, and 0.71, far to the left of a gray band near 1.0 that marks the shuffles.](/documents/narrative_modularity/fig2_comparison.svg)

*Figure 2. Left: the spans of all measured names in the three readings. Right: the number of episodes (runs of blocks) in each reading as a share of the mean over 1,000 shuffles of its blocks, with the shuffles' 95 percent interval in gray.*

### Print order and dictation order

The two orders differ little. The shares of local and long-range names are the same in both, since moving whole books leaves most spans in place; the names that return after a long silence are 41 in print order and 38 in dictation order, and the episodes are 0.66 and 0.70 of the shuffled mean. Eight names are first met in the earlier-dictated books without being said what they are and are introduced properly in the small plates, which were printed first and dictated last (Moses, Jews, Adam, Judah, Zenock, Solomon, Lemuelites, John). Six names go the other way: the small plates mention them first without saying what they are, and the earlier-dictated books introduce them (Nephites, Israel, Satan, Zenos, Eden, Jeremiah).

### Themes

<!-- BEGIN table:themes -->

| Theme | Verses | First in print | First in dictation | Books | Longest silence (dictation) |
|---|---|---|---|---|---|
| The plates of brass | 27 | 1 Nephi 3:3 | Mosiah 1:3 | 6 | 2.6 weeks |
| The sword of Laban | 4 | 2 Nephi 5:14 | Mosiah 1:16 | 4 | 10.3 weeks |
| The ball or director (Liahona) | 14 | 1 Nephi 16:10 | Mosiah 1:16 | 4 | 6.0 weeks |
| The interpreters | 9 | Mosiah 8:13 | Mosiah 8:13 | 3 | 4.5 weeks |
| The twenty-four gold plates | 3 | Mosiah 8:9 | Mosiah 8:9 | 3 | 4.3 weeks |
| The title of liberty | 3 | Alma 46:13 | Alma 46:13 | 1 | 2 days |
| The narrow neck or pass | 7 | Alma 22:32 | Alma 22:32 | 3 | 2.4 weeks |
| The twelve disciples or apostles | 18 | 1 Nephi 11:34 | 3 Nephi 12:1 | 4 | 1.1 weeks |
| The three disciples who would not die | 4 | 3 Nephi 28:12 | 3 Nephi 28:12 | 3 | 7 days |
| The stripling soldiers (the word "stripling") | 2 | Alma 53:22 | Alma 53:22 | 1 | 1 day |
| Secret combinations | 18 | 2 Nephi 9:9 | Alma 37:30 | 6 | 1.9 weeks |
| The great and abominable church | 13 | 1 Nephi 13:6 | 1 Nephi 13:6 | 2 | 6 days |
| The law of Moses | 33 | 1 Nephi 4:15 | Mosiah 2:3 | 10 | 2.5 weeks |
| Baptism | 112 | 1 Nephi 10:9 | Mosiah 18:10 | 10 | 7 days |
| Baptism of little children | 8 | Moroni 8:5 | Moroni 8:5 | 1 | under a day |
| The Holy Ghost | 85 | 1 Nephi 10:11 | Alma 7:10 | 9 | 2.9 weeks |
| The resurrection | 56 | 2 Nephi 2:8 | Mosiah 13:35 | 8 | 2.2 weeks |
| The atonement | 31 | 2 Nephi 2:10 | Mosiah 3:11 | 5 | 4.9 weeks |
| The fall of Adam | 14 | 2 Nephi 2:4 | Mosiah 3:19 | 6 | 2.3 weeks |
| The plan of salvation, redemption, or happiness | 26 | 2 Nephi 9:13 | Alma 12:25 | 5 | 4.3 weeks |
| The high priesthood and holy order | 18 | 2 Nephi 6:2 | Alma 4:20 | 3 | 4.1 weeks |
| Seers | 10 | 2 Nephi 3:6 | Mosiah 8:13 | 2 | 8.9 weeks |

<!-- END table:themes -->

*Table 2. The hand-listed themes, with the verses each pattern matches, the first verse in print and in the order of dictation, the number of books, and the longest silence between mentions in the order of dictation, converted to time at the average pace of the dictation.*

Two themes named in the challenge's questions enter the narrative where they are needed:

* **The twelve disciples.** In print order the twelve are introduced in Nephi's vision, where the angel shows him "the twelve disciples of the Lamb" chosen in the promised land (1 Nephi 12:8). In the order of dictation, that vision was dictated near the end, and the first mention is 3 Nephi 12:1, where Jesus refers to "these twelve whom I have chosen" before the narrative has given their number; their names follow in 3 Nephi 19:4.
* **Baptism of little children.** Every verse the pattern matches lies in Moroni 8, Mormon's letter answering "disputations among you concerning the baptism of your little children" (Moroni 8:5). Earlier passages say that little children are saved (Mosiah 3:16), but none raises their baptism.

Several objects are presupposed in the first book dictated. Mosiah 1:3 names "the plates of brass," and Mosiah 1:16 "the sword of Laban, and the ball or director, which led our fathers through the wilderness," all of which the small plates, dictated about ten weeks later, introduce at length (1 Nephi 3–4 and 16). In print order the interpreters are first named in Mosiah 8:13, in both orders.

### Places named together

Of 35 names counted as places, 57 pairs are named together in 76 verses. Of those verses, 20 (26.3 percent) lie in the war chapters, Alma 43–62, which hold 11.0 percent of the words. Of the 23 pairs named together in two or more verses, 14 (60.9 percent) have all of those verses within two weeks of each other in the dictation.

## 4. Conclusions

* **The threading is ordinary for a long narrative.** On each measure the Book of Mormon falls within the range of Genesis to 2 Kings, a long narrative whose consistency is not held to be remarkable. Its names are neither more nor less likely to recur across the text, to fall silent and return, or to be introduced properly, and it is built of episodes to the same degree. At the level these measures reach, this supports Metcalfe's summary, "generally consistent, but not remarkably so," and gives no support to the claim that the book's integration is extraordinary for its length.
* **The dictated order holds together as well as the printed order.** Reading the book as it was dictated, starting with Mosiah, changes the measures little. The small plates, dictated last and printed first, introduce some names the earlier dictation took for granted and take others for granted that the earlier dictation had introduced, so they do not read as a prologue fitted to repair the later books.
* **Elements enter where they are needed.** The twelve disciples are first counted in the dictation when Jesus speaks of them, and baptism of little children appears only in a letter answering a dispute about it. The opening of Mosiah presupposes the plates of brass, the sword of Laban, and the director; on any account of the book's origin, the lost manuscript of 1828 would have introduced them, so the presupposition does not by itself show a discontinuity.
* **The interlocking geography is concentrated in the dictation.** The verses that name two places together lie in the war chapters at more than twice those chapters' share of the text, and most pairs named together more than once were named within two weeks of dictation. Keeping such a map consistent required, for most pairs, memory over days rather than months.

## 5. Notes

### Choices that fix a result

- A name is measured when it occurs in three or more verses; local means a span under one block of 2,000 words, and long-range means a span over a quarter of the text. Other thresholds move the shares in both texts together.
- Genesis to 2 Kings is the comparison because it is a continuous narrative of similar length in the King James idiom. A comparison with a single-author narrative of the 1820s would answer a different question.
- Names and titles of the deity are excluded from both texts, Desolation is added by hand to the Book of Mormon, and a few interjections are excluded (`NOT_NAMES`, `DEITY`, and `EXTRA_NAMES` in `modularity.py`).
- The theme patterns are hand-made. Each was checked against every verse it matches, and three were narrowed after the check: the fall of Adam (which first matched "great was the fall thereof"), the interpreters (which matched Nephi's striking two stones to make fire), and the director (which matched "compass yourselves about").

### Confounds and controls

- The shuffles control for the size and frequency of each name: a shuffled text has the same names in the same blocks, in a random order.
- The test of whether a first mention says what it is undercounts introductions. In a hand check of twenty first mentions from each text that the test marked as not saying what they are, about six in the Book of Mormon (for example "one Gadianton, who was exceedingly expert" and "the garden of Eden") and about four in Genesis to 2 Kings (for example "the month Abib" and "Ashtoreth the goddess") do say it with words outside the list, and a few more in each are arguable. The undercount is of similar size in the two texts.
- The two texts differ in genre within their narrative: Genesis to 2 Kings contains genealogies and law, the Book of Mormon sermons and quoted Isaiah. Both kinds of material are kept, since both are part of what a reader meets.

### What this design cannot establish

- Recurrence is not consistency. A name can recur across the whole text with details that contradict each other, and the measures here do not check whether what is said of a name at one point agrees with what is said elsewhere. The discontinuities Metcalfe describes, such as the first edition's naming of king Benjamin where the story requires king Mosiah, are of that kind, and this analysis does not test them.
- The rule sees words, not persons. Several characters share names in both texts, and a homonym can make a name look long-range when each of its bearers is local.
- Genesis to 2 Kings is a benchmark of an ordinary long narrative, not of an oral composer in 1829. That the two texts are alike shows that the Book of Mormon's threading needs no special explanation; it does not show how either text was produced.
- Being named in the same verse is not the same as a stated geographical relation, and the concentration of place pairs in the dictation has no shuffled baseline here.

## 6. Reproducing

> **Verified** 2026-12-27 · full run, texts downloaded afresh, rerun byte-identical · 5 s

```bash
bash analysis/narrative_modularity/all.sh
```

`all.sh` runs the two scripts with `uv run` in the analysis's own environment (`analysis/narrative_modularity/pyproject.toml` and `uv.lock`), and then copies the generated tables into this page. The first script downloads the two Project Gutenberg texts into `analysis/coincidence_base_rates/cache/` if they are not there. The scripts give the same output on every run; `outputs.sha256` records the SHA-256 of the two source texts, of `themes.toml`, and of every output. The data are in [`static/documents/narrative_modularity/`](https://github.com/faenrandir/a_careful_examination/tree/main/static/documents/narrative_modularity), and the scripts in [`analysis/narrative_modularity/`](https://github.com/faenrandir/a_careful_examination/tree/main/analysis/narrative_modularity).

This page was drafted by an AI model (Claude, Anthropic) at my request on 27 December 2026, which also designed the measurements, wrote the scripts, chose the themes and their patterns, and did the hand checks. It has not yet been reviewed.
