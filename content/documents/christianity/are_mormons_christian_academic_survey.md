+++
title = "Are Mormons Christian? A Survey of How Scholarship Classifies Mormonism"
path = "/are-mormons-christian-academic-survey/"
updated = "2026-12-27"
description = "A documented survey of 34 sources that classify Mormonism relative to Christianity, each quoted verbatim and rated for academic standing and objectivity, with the answer reported for each combination of ratings."
[taxonomies]
categories = [
    "doctrine-teachings",
    "research-primary-sources",
]
tags = [
    "analysis",
    "scholarship",
    "survey",
    "definitions",
]

[extra]
type = "analysis"
featured = false
importance = 5

[extra.analysis]
id = "2026-12-02-mormonism-classification"
created = 2026-12-02
status = "current"
key_questions = "How do published sources classify Mormonism relative to Christianity, and does the answer change with the academic standing and the objectivity of the source?"
key_results = "Of 32 sources in the primary analysis, 17 (53%) place Mormonism inside Christianity: 73% of sources rated high on both scales and 14% of those rated low on both. Sources that classify descriptively place it inside in 82% of cases, against 25% of sources that classify theologically."

+++

*Attribution: bwv549 conceived this study and set out its essential design: the question, a table of verbatim classifications from academic sources, ratings of each source's academic standing and objectivity, and an answer reported for each combination of ratings. Claude (Opus 5.5), an AI model made by Anthropic, refined that design, carried out the literature search, verified and coded the quotations, scored the sources, wrote the analysis code and figures, and drafted this report, working under bwv549's direction. The data and code are published with this page (Section 6, Reproducing) so that every quotation, code, and score can be checked.*

**In brief.** The question "Are Mormons Christian?" is often answered with a phrase such as "a non-trinitarian branch of restorationist Christianity." This survey tests that impression against 34 published sources that classify Mormonism, or the Church of Jesus Christ of Latter-day Saints (LDS Church), relative to Christianity. Each classification is quoted verbatim from a copy of the source retrieved for this survey, and each source is scored for academic standing and for objectivity by a published rubric applied to facts about the author and venue. Of the 32 sources in the primary analysis, 17 (53%; 95% interval 36–69%) place Mormonism inside Christianity, 13 place it outside, and 2 state that the answer depends on the definition. The share inside rises to 73% (11 of 15) among sources rated high on both scales and falls to 14% (1 of 7) among sources rated low on both. The definition in use separates the verdicts more sharply than either rating: 82% of sources that classify descriptively (by history, self-identification, or social classification) place Mormonism inside Christianity, against 25% of sources that classify theologically (by the historic creeds). The exact phrase "non-trinitarian restorationist" does not occur in any surveyed quotation; "restorationist" occurs in five, all of which place Mormonism inside Christianity. The data, scripts, and figures are published with this page so that every number can be checked and the survey extended.

## 1. Question

Whether Mormons are Christian is a definitional question as much as an empirical one. A historian or sociologist usually means that a group descends from the Christian tradition and identifies itself with Jesus Christ. A theologian often means that a group affirms the doctrines of the ecumenical creeds, especially the Trinity. A church body may mean that it recognizes the group's baptism. Jan Shipps, who studied the Latter-day Saints for more than thirty years as a Methodist, reported that she could not answer the question until she knew "both the substance of the question and its context."[^shipps1993]

A survey of scholarship therefore cannot settle which definition is correct. It can measure how scholars use the category, and whether that usage changes with the scholar's training, independence, and frame of reference. That is the aim here. The survey asks three things: (1) how sources that classify Mormonism relative to Christianity are distributed across verdicts; (2) whether the distribution changes with the academic standing and the objectivity of the source; and (3) whether the remembered phrase "a non-trinitarian branch of restorationist Christianity" reflects scholarly usage.

## 2. Methods

The survey collects published works that classify Mormonism relative to Christianity, quotes each classification verbatim from a retrieved copy of the source, and codes its verdict, its frame (descriptive or theological), and its basis. Each source receives an academic score and an objectivity score, both computed by a fixed rubric from recorded facts about the author and the venue. The verdicts are then tabulated over all sources, by the two ratings, by frame, stake, and stratum, and in several sensitivity analyses, with 95% Wilson intervals for each share. Two scripts produce every table, number, and figure from the four hand-curated input files.

1. `analysis/mormonism_classification/survey.py` reads [`sources.csv`](/documents/mormonism_classification/sources.csv), [`classifications.csv`](/documents/mormonism_classification/classifications.csv), [`candidates.csv`](/documents/mormonism_classification/candidates.csv), and [`search_log.csv`](/documents/mormonism_classification/search_log.csv), checks every row against the codebook, computes both scores and every analysis, and writes [`results.csv`](/documents/mormonism_classification/results.csv), [`table.csv`](/documents/mormonism_classification/table.csv), [`stats.json`](/documents/mormonism_classification/stats.json), and `tables/flow.md`.
2. `analysis/mormonism_classification/figures.py` draws the five figures (`fig1_map.svg` to `fig5_comparison.svg`) from the same computation and writes `figures.sha256`.

### 2.1 Unit of analysis

The unit of analysis is one published work. Each work contributes one classification of the LDS Church or of Mormonism generally. Statements only about the Community of Christ (formerly the Reorganized Church) are excluded. Where an included work also classifies Jehovah's Witnesses, Christian Science, Oneness Pentecostals, or Unitarians, those classifications are coded as comparison groups (Section 3.7).

Each work belongs to one stratum: reference works (encyclopedias and dictionaries), survey texts (general accounts of religion), scholarly studies (articles, chapters, and monographs), classification schemes (statistical and social-science taxonomies), and a popular stratum. The popular stratum was defined in advance as the first 20 web-search results for the query "are Mormons Christian," so that the low-rated cells of the analysis would contain data.

### 2.2 Search, inclusion, and stopping rule

Every query is recorded in `search_log.csv` and every candidate work in `candidates.csv`, with the query or reference list that produced it and the decision taken. Searches used the OpenAlex works index, a web search engine, the Internet Archive, encyclopedia.com, the World Christian Database, publisher pages, and open journal archives (BYU Studies, First Things, the BYU Religious Studies Center). Wikipedia was used only to locate sources.

A work was included when it had an identifiable author or editorial body and made an explicit statement, or a taxonomic placement, that classifies Mormonism relative to Christianity. Official LDS Church publications, anonymous or pseudonymous pages, sermons, and non-English works were excluded. A snowball round drew candidates from the reference lists of included works, and the search stopped when that round added fewer than 10% new includable works. The round produced 12 candidates and none was includable: 11 had no reachable text, and one (Baird, 1844) filed Mormons among "unevangelical denominations" alongside Roman Catholics and Jews, which does not place them relative to Christianity.

Table 1 gives the flow of candidates.

**Table 1.** Flow of candidate works through the survey. Generated by `survey.py` from `candidates.csv` and `search_log.csv`; each excluded candidate carries one coded reason, and a candidate whose text could not be reached is counted as unreachable even when another reason also applies.

<!-- BEGIN table:flow -->

| Step | Count |
|---|---|
| Queries run | 36 |
| Candidate works screened | 97 |
| Excluded: full text not reachable (paywall or refused automated access) | 34 |
| Excluded: no classification relative to Christianity | 15 |
| Excluded: duplicate, or a second work by an included author | 6 |
| Excluded: official LDS Church publication | 4 |
| Excluded: anonymous or pseudonymous author | 2 |
| Excluded: not in English | 1 |
| Excluded: Wikipedia | 1 |
| Included | 34 |

<!-- END table:flow -->

### 2.3 Verification of quotations

Every quotation was copied from a copy of the source fetched during the survey, never from memory. Each row records a locator (page, section, or table) and one of four verification levels: `full-text`, `preview` (a publisher's summary or abstract), `snippet`, or `secondary` (seen only as quoted by another source). Secondary rows are excluded from the primary analysis and added back in a sensitivity analysis. After coding, all 28 quotations hosted as web pages or PDFs were re-fetched and matched verbatim, after normalizing quotation marks, dashes, and whitespace. The Schaff quotation was matched against the Internet Archive OCR text, and the Australian Bureau of Statistics row against the published spreadsheet. The script `verify_quotes.py` repeats the web check.

### 2.4 Coding of verdicts, frames, and bases

Each classification receives one of five verdicts:

- **Christian**: classed as Christian without qualification, or placed inside Christianity by a taxonomy.
- **Christian, qualified**: classed as Christian with a qualifier that marks it as outside the mainstream, such as "heterodox", "a form of Christianity" related to traditional Christianity as early Christianity was to Judaism, or "more than Christianity" and "less than Christianity".
- **Distinct tradition**: a new religion or religious tradition that grew out of Christianity but stands apart from it, including "the fourth Abrahamic religion."
- **Not Christian**: explicitly outside Christianity.
- **Depends on definition**: explicitly declines a single answer.

The first two verdicts are collapsed as *inside* and the next two as *outside*. The words "new religion" or "new religious movement" alone were not treated as a verdict, because many Christian movements are also new religious movements. Each classification also receives a **frame**: *descriptive* (historical, sociological, or self-identification), *theological* (doctrinal or creedal), or *both*. It also receives a **basis**: *explicit* (a sentence that classifies) or *placement* (where a taxonomy or reference work files the group).

### 2.5 Academic and objectivity ratings

Both scores are computed by `survey.py` from facts recorded for each source, so that a reader can audit or change the rubric. Table 2 gives the rules. An override with a written reason is allowed, but no override was used.

**Table 2.** Rubric for the two ratings. The academic score is the credential base plus the venue adjustment, limited to the range 1–5.

| Academic: credential | Base | Academic: venue | Adjustment | Objectivity: condition | Score |
|---|---|---|---|---|---|
| Relevant doctorate and academic post, or edited scholarly reference work or research organization | 4 | Peer-reviewed journal, university or scholarly press, scholarly reference work | +1 | No known stake in the answer | 5 |
| Relevant doctorate without academic post, or other doctorate | 3 | Trade press, confessional press, research organization | 0 | Personal affiliation, descriptive aim, non-confessional venue | 4 |
| Master's degree | 2 | Ministry, church, or popular web outlet | −1 | Institutional affiliation, or a confessional venue, with a descriptive aim | 3 |
| No graduate training, or none found | 1 | | | Any affiliation with a normative aim (arguing for an answer) | 2 |
| | | | | Apologetics or counter-cult organization | 1 |

Objectivity is measured as independence from the answer, not as agreement with any verdict. The direction of a source's stake is recorded separately as *none*, *LDS*, or *traditional Christian*, because a single objectivity score does not distinguish a Latter-day Saint scholar, who is expected to lean toward "inside", from an evangelical or Catholic theologian, who is expected to lean toward "outside". The rubric reproduces three anchor cases: an untrained apologist on a ministry website scores 1 and 1, a theologian with a doctorate who teaches at a seminary and argues a position in a confessional press scores 4 and 2, and a professor of religion writing descriptively for a university press scores 5 and 5. A test in the repository checks these anchors.

### 2.6 Analyses

A score of 4 or 5 counts as high. The analyses are: (1) the verdict distribution over all primary rows; (2) the distribution in each of the four quadrants of the two ratings; (3) the share inside for every combination of minimum academic score (1–5) and minimum objectivity score (1–5); (4) a share weighted by academic × objectivity / 25; (5) breakdowns by frame, stake, stratum, basis, and decade; (6) sensitivity analyses: one work per author, exclusion of each stake direction, and inclusion of secondary rows; (7) the comparison groups; and (8) a count of quotations containing the words "restorationist" and "non-trinitarian". Proportions carry 95% Wilson score intervals, and subsets with fewer than 5 sources are flagged.

## 3. Results

### 3.1 About half of all sources place Mormonism inside Christianity

Of the 32 primary sources, 13 class Mormonism as Christian, 4 as Christian with a qualifier, 7 as a distinct tradition, and 6 as not Christian. Two state that the answer depends on the definition. The share inside Christianity is 53% (95% interval 36–69%). Figure 1 places each source by its two ratings.

<figure><img src="{{ get_url(path="/documents/mormonism_classification/fig1_map.svg") }}" alt="Scatter plot of 32 sources by academic score and objectivity score, colored by verdict. High-high sources are mostly blue (Christian); low-low sources are mostly red (not Christian or distinct tradition)."><figcaption><b>Figure 1.</b> Each source's verdict, placed by its academic score (horizontal) and objectivity score (vertical), both on the 1–5 rubric of Table 2. Points are offset by a fixed amount derived from each source's identifier so that ties remain visible. Dashed lines separate high (4–5) from low (1–3) scores. Source data: <code>table.csv</code>.</figcaption></figure>

### 3.2 The share inside Christianity rises with both ratings

Table 3 and Figure 2 give the answer for each quadrant. Sources rated high on both scales place Mormonism inside Christianity in 11 of 15 cases (73%; 48–89%). Sources rated low on both do so in 1 of 7 cases (14%; 3–51%). The two mixed quadrants lie between these values, and the low-academic, high-objectivity quadrant holds only 2 sources.

**Table 3.** Verdict counts by quadrant (H = score 4–5, L = score 1–3; academic first). "Share inside" is the inside count divided by n, with its 95% Wilson interval. Generated from `results.csv`.

{{ <csv_table path="static/documents/mormonism_classification/results.csv" columns="subset,n,christian,christian_qualified,distinct_tradition,not_christian,depends,share_inside,ci_low,ci_high,flag" labels="Quadrant,n,Christian,Christian (qualified),Distinct tradition,Not Christian,Depends,Share inside,Interval low,Interval high,Flag" where_col="analysis" where_val="all,quadrant" /> }}

<figure><img src="{{ get_url(path="/documents/mormonism_classification/fig2_quadrants.svg") }}" alt="Stacked horizontal bars of verdict shares for all sources and for each rating quadrant."><figcaption><b>Figure 2.</b> Verdict shares for all sources and for each rating quadrant (high = 4 or 5). Labels give n and the share inside Christianity. Source data: <code>results.csv</code>.</figcaption></figure>

Figure 3 extends the quadrants to every pair of minimum scores. Requiring an objectivity score of 3 or more raises the share inside to 70–73% at every academic threshold, and the result is stable across academic thresholds from 1 to 5. The single cell that departs from this pattern, academic 5 and objectivity 5, holds 2 sources (Stark[^stark1984] and Handley[^handley2006]), both coded as a distinct tradition.

<figure><img src="{{ get_url(path="/documents/mormonism_classification/fig3_thresholds.svg") }}" alt="Five-by-five heatmap of the share of sources placing Mormonism inside Christianity, by minimum academic and minimum objectivity score."><figcaption><b>Figure 3.</b> Share of sources placing Mormonism inside Christianity among sources meeting both a minimum academic score (columns) and a minimum objectivity score (rows). Blue cells exceed 50%, red cells fall below it, and faded, hatched cells contain fewer than 5 sources. Source data: rows <code>threshold</code> in <code>results.csv</code>.</figcaption></figure>

### 3.3 The definition in use separates the verdicts more sharply than the ratings

Sources that classify descriptively place Mormonism inside Christianity in 14 of 17 cases (82%; 59–94%). Sources that classify theologically do so in 3 of 12 cases (25%; 9–53%), and two of those three are Latter-day Saints defending their own church.[^jackson2011][^porter2008] The 57-point difference between frames exceeds the difference produced by either rating alone. Sources with an academic score of 4 or 5 place Mormonism inside in 15 of 23 cases (65%) against 2 of 9 (22%) for the rest, a difference of 43 points. Sources with an objectivity score of 4 or 5 do so in 12 of 17 cases (71%) against 5 of 15 (33%), a difference of 37 points. Only the two extreme quadrants together (73% against 14%, 59 points) match the frame difference.

By the direction of the author's stake, sources by Latter-day Saints place Mormonism inside in 8 of 9 cases, sources by traditional Christians in 4 of 16 cases, and sources with no known stake in 5 of 7 cases (Figure 4 and Table 4).

<figure><img src="{{ get_url(path="/documents/mormonism_classification/fig4_frame_stake.svg") }}" alt="Stacked horizontal bars of verdict shares by frame (descriptive, theological, both) and by stake (none, Latter-day Saint, traditional Christian)."><figcaption><b>Figure 4.</b> Verdict shares by the frame of the classification (upper three bars) and by the direction of the author's stake (lower three bars). Labels give n and the share inside Christianity. Source data: rows <code>frame</code> and <code>stake</code> in <code>results.csv</code>.</figcaption></figure>

**Table 4.** Verdict counts by frame, stake, and stratum. Generated from `results.csv`.

{{ <csv_table path="static/documents/mormonism_classification/results.csv" columns="analysis,subset,n,christian,christian_qualified,distinct_tradition,not_christian,depends,share_inside,ci_low,ci_high,flag" labels="Breakdown,Subset,n,Christian,Christian (qualified),Distinct tradition,Not Christian,Depends,Share inside,Interval low,Interval high,Flag" where_col="analysis" where_val="frame,stake,stratum,basis" /> }}

### 3.4 Among sources with no stake, classification schemes and individual scholars differ

The 7 sources with no known stake divide by kind. Five place the LDS Church inside Christianity. Three are statistical classification schemes: the Pew Research Center counts Latter-day Saints within its Christian total,[^pew2025] the Australian Bureau of Statistics files them under its Christianity broad group,[^abs2024] and the 2020 U.S. Religion Census counts them among "354 Christian denominations".[^usrc2023] Two are general reference entries for students, one of which calls Latter-day Saints "members of the Christian sect".[^worldmark] These sources classify by the group's self-identification and descent. The two specialists with no known stake, the sociologist Rodney Stark and the literary historian William Handley, both describe Mormonism as distinct from Christianity in the way early Christianity was distinct from Judaism. Stark wrote that "the Mormons are a new religion."[^stark1984]

### 3.5 The result depends on which stakeholders are counted

Table 5 gives the sensitivity analyses. Restricting to one work per author leaves the share inside at 53%. Weighting each source by its two ratings raises it to 65%. Excluding Latter-day Saint authors lowers it to 39% (9 of 23), and excluding traditional Christian authors raises it to 81% (13 of 16).

**Table 5.** Sensitivity of the overall share inside Christianity. The weighted row holds weighted counts and has no interval. Generated from `results.csv`.

{{ <csv_table path="static/documents/mormonism_classification/results.csv" columns="analysis,subset,n,inside,outside,depends,share_inside,ci_low,ci_high" labels="Analysis,Subset,n,Inside,Outside,Depends,Share inside,Interval low,Interval high" where_col="analysis" where_val="all,weighted,one-per-author,exclude-stake,with-secondary" /> }}

### 3.6 "Restorationist" occurs in scholarly sources, but the full phrase does not

No surveyed quotation describes Mormonism as "non-trinitarian" and "restorationist" together. Five quotations use "restorationist" or "Restorationist tradition," and all five place Mormonism inside Christianity: for example, "the largest of the churches in the Restorationist tradition".[^riess2000] A rejected Trinity appears only as one of the modifiers that a Latter-day Saint author concedes critics may add: "unorthodox, heretical, non-Nicene, different".[^porter2008] The phrase as remembered matches the lead of the English Wikipedia article on the LDS Church, which states that "the church's theology is restorationist and nontrinitarian" and that "it is a Christian denomination" (revision 1389338269, 3 December 2026), without a citation for that sentence.

### 3.7 Comparison groups are placed inside Christianity at least as often as the LDS Church

Six works in the primary analysis also classify one or more comparison groups (Figure 5). The numbers are small and come mainly from classification schemes. Within each work the classification of the comparison group agrees with the classification of the LDS Church in every case but one. The Australian scheme files the Latter-day Saints, Jehovah's Witnesses, Christian Science, and the United Pentecostal Church under Christianity, but files Unitarian Universalism under "other spiritual beliefs". The one work that places the LDS Church outside Christianity and also codes Jehovah's Witnesses, McDermott (2005), places both outside.[^mcdermott2005] Oneness Pentecostals, who also reject the doctrine of the Trinity, are placed inside Christianity by both works that classify them. Appendix B lists the comparison-group quotations.

<figure><img src="{{ get_url(path="/documents/mormonism_classification/fig5_comparison.svg") }}" alt="Dot plot with interval lines: share of sources placing each group inside Christianity, for Latter-day Saints, Jehovah's Witnesses, Christian Science, Oneness Pentecostals, and Unitarians."><figcaption><b>Figure 5.</b> Share of sources placing each group inside Christianity, with 95% Wilson intervals. Comparison groups are coded only from works already included for the LDS Church, so n is small for each. Source data: rows <code>group</code> in <code>results.csv</code>.</figcaption></figure>

## 4. Conclusions

The survey indicates that the answer to "Are Mormons Christian?" in scholarly usage depends first on the definition and second on who is answering. Under the descriptive definition used by historians, sociologists, statistical agencies, and general reference works, Mormonism is placed inside Christianity in most cases, often with a qualifier: a "form of corporate Christianity,"[^shipps1993] a movement that moved "in a sharply heterodox direction relative to the Protestant heritage from which it had emerged,"[^mauss1998] or one of the churches "in the Restorationist tradition."[^riess2000] Under the theological definition, which tests a group against the historic creeds, most sources place it outside, as "an alternative religion rooted in Christianity"[^olson2015] or as "not Christianity by definition or description."[^mohler2007]

The impression that academic references describe Mormonism as Christian but not orthodox is therefore partly supported. It matches the sources rated high on both scales, 14 of 15 of which classify descriptively; they place Mormonism inside Christianity in 11 of 15 cases and qualify that placement in 3. It omits a substantial minority position among independent scholars, represented here by Stark and Handley, which treats Mormonism as a new religious tradition standing to Christianity as Christianity stood to Judaism. Shipps proposed that analogy, yet she still called the result "a form of corporate Christianity". The analogy is therefore used on both sides of the boundary, and the verdict depends on which half of it an author emphasizes. The specific wording "non-trinitarian ... restorationist" was not found in any scholarly source surveyed.

Put another way, for the question as usually asked in public, the survey supports a qualified answer. By the descriptive standards of religious studies and social science, Mormonism is generally classed as a Christian tradition, distinctive enough that some independent scholars call it a new religion. By the creedal standards of Catholic, Orthodox, and evangelical theology, it is generally classed outside Christianity. Neither verdict is a finding about the other definition.

The overall share inside Christianity is set largely by the balance of the two stakeholder groups in the sample (Section 3.5), and that balance reflects what was reachable rather than any population of scholars. The contrast between classification schemes and individual specialists among sources with no stake (Section 3.4) rests on two specialists, so it is consistent with the available data but not established. The remembered phrase appears to be a Wikipedia synthesis of two descriptive terms: the concepts are attested separately in the scholarly sources, but not the combined formula (Section 3.6). The comparison groups (Section 3.7) indicate consistency within the classification schemes that code them rather than a scholarly consensus, and the placement of Oneness Pentecostals inside Christianity indicates that a rejected Trinity alone does not move a group out of Christianity in these schemes.

## 5. Notes

### Choices that fix a result

A score of 4 or 5 counts as high, and the quadrants and the contrasts in Section 3.3 depend on that threshold; Figure 3 shows the shares at every other threshold. An author whose affiliation is unknown is coded as having no stake. The words "new religion" or "new religious movement" alone are not treated as a verdict (Section 2.4). The popular stratum was defined in advance as the first 20 results of one web search, so that the low-rated cells would contain data.

### Confounds and controls

Frame and objectivity are confounded by construction. A normative aim lowers the objectivity score (Table 2), and theological classifications are usually normative, so theological sources are concentrated in the low-objectivity quadrants. The survey cannot decide whether a source places Mormonism outside Christianity because of its frame or because of its stake.

### Negative results and corrections

The snowball round added no includable work (Section 2.2). The difference in the share inside between sources of high and low objectivity was first reported as 38 points, computed from the rounded shares; computed from the counts it is 37 points.

### What this design cannot establish

1. **The sample is limited by access.** Thirty-four of 63 exclusions were works whose text could not be retrieved, including most monographs and handbooks from university presses: Shipps (1985), Davies (2003), Bushman (2008), Stark (2005), and the Oxford Handbook of Mormonism (2015), among others. Open-access venues are over-represented, and several of them belong to institutions with a stake in the answer: BYU Studies and the BYU Religious Studies Center (LDS), and First Things and Christianity Today (traditional Christian). The overall 53% is therefore a property of this sample, not an estimate for a defined population of scholars, and Section 3.5 shows that it moves by 30 or more percentage points with the balance of stakeholders.

2. **Independent scholars are few.** Only 7 sources have no known stake, and only 2 of them are individual scholars. The contrast in Section 3.4 rests on those 2 sources.

3. **One coder.** All coding and rating was done by one coder applying the codebook. No second rater checked agreement, so the reliability of the verdict and frame codes is undetermined. The rubric reduces rater judgment for the two scores but does not remove it, because facts such as "normative aim" are themselves coded.

4. **Author facts were not each re-verified.** Credentials, posts, and religious affiliations come from author notes in the sources and from standard biographical knowledge. An unknown affiliation is coded as no stake, which may overstate the objectivity of some sources.

5. **The popular stratum depends on one search engine on one date** (2 December 2026), and 15 of its first 20 results were excluded. It populates the low-rated cells rather than representing popular opinion.

6. **English only.** Non-English scholarship was not searched.

7. **A vote does not settle a definition.** The survey measures how sources use the category "Christian". It does not determine which definition of the category is correct.

### Amendments

27 December 2026: the page was reorganized under the site's analysis standard. The limitations moved to these notes, and interpretive sentences moved from the results to the conclusions. Table 1 is now generated from a coded reason for each excluded candidate, which reproduces its counts. The objectivity difference was corrected from 38 to 37 points. No other finding changed.

## 6. Reproducing

> **Verified** 2026-12-27 · full run · 2 s

```bash
bash analysis/mormonism_classification/all.sh
```

`all.sh` runs the two scripts with `uv run` in the analysis's own environment (`analysis/mormonism_classification/pyproject.toml` and `uv.lock`) and then copies Table 1 into this page. All files are published beside this page under `/documents/mormonism_classification/` (for example, [`sources.csv`](/documents/mormonism_classification/sources.csv)) and are kept in `static/documents/mormonism_classification/` in the [repository](https://github.com/faenrandir/a_careful_examination). The hand-curated inputs are `sources.csv`, `classifications.csv`, `candidates.csv`, and `search_log.csv`. The generated outputs are `results.csv`, `table.csv`, `stats.json`, `tables/flow.md`, the five figures, and `figures.sha256`. The analysis is in `analysis/mormonism_classification/`. `survey.py` uses the Python standard library only, and each figure records the SHA-256 hash of the inputs it was drawn from. `python3 analysis/mormonism_classification/verify_quotes.py`, which `all.sh` does not run, re-fetches the web-hosted quotations and checks them verbatim.

The repository's tests check that every row is complete, that the outputs regenerate byte for byte from the inputs, and that every figure was drawn from the current inputs. A reader who disagrees with a code or a score can change the input row, or the rubric in `survey.py`, and regenerate every table and figure on this page.

## Appendix A. Classifications of the LDS Church

Sorted by academic score, then objectivity score. Rows marked `secondary` are excluded from the primary analysis.

{{ <csv_table path="static/documents/mormonism_classification/table.csv" columns="citation,quote,academic,objectivity,stake,verdict,frame,verification,quote_url" labels="Source,Quotation,Academic,Objectivity,Stake,Verdict,Frame,Verification,Source link" where_col="group" where_val="lds" link_cols="quote_url" /> }}

## Appendix B. Classifications of the comparison groups

{{ <csv_table path="static/documents/mormonism_classification/table.csv" columns="group,citation,quote,verdict,verification,quote_url" labels="Group,Source,Quotation,Verdict,Verification,Source link" where_col="group" where_val="jehovahs-witnesses,christian-science,oneness-pentecostal,unitarian" link_cols="quote_url" /> }}

## References

[^shipps1993]: Shipps, Jan. "'Is Mormonism Christian?' Reflections on a Complicated Question." *BYU Studies* 33, no. 3 (1993). <https://byustudies.byu.edu/article/is-mormonism-christian-reflections-on-a-complicated-question/>

[^stark1984]: Stark, Rodney. "The Rise of a New World Faith." *Review of Religious Research* 26, no. 1 (1984): 18–27; reprinted in *Latter-day Saint Social Life* (BYU Religious Studies Center, 1998). <https://rsc.byu.edu/latter-day-saint-social-life/rise-new-world-faith>

[^handley2006]: Handley, William R. "Mormons." In *American History Through Literature 1870–1920*. Charles Scribner's Sons, 2006. <https://www.encyclopedia.com/philosophy-and-religion/christianity/protestant-denominations/mormons>

[^jackson2011]: Jackson, Kent P. "Are Christians Christians?" In *No Weapon Shall Prosper*, ed. Robert L. Millet, 43–59. BYU Religious Studies Center, 2011. <https://rsc.byu.edu/no-weapon-shall-prosper/are-christians-christians>

[^porter2008]: Porter, Bruce D., and Gerald R. McDermott. "Is Mormonism Christian?" *First Things*, October 2008. <https://firstthings.com/is-mormonism-christian/>

[^pew2025]: Pew Research Center. "Religious Landscape Study: Religious Identity." 2025. <https://www.pewresearch.org/religion/2025/02/26/religious-landscape-study-religious-identity/>

[^abs2024]: Australian Bureau of Statistics. *Australian Standard Classification of Religious Groups*, 2024. <https://www.abs.gov.au/statistics/classifications/australian-standard-classification-religious-groups/latest-release>

[^usrc2023]: Association of Statisticians of American Religious Bodies. *2020 U.S. Religion Census: Preface and Introduction*. 2023. <https://www.usreligioncensus.org/sites/default/files/2023-03/2020_USRC_Preface_and_Introduction.pdf>

[^worldmark]: "Mormons." In *Worldmark Encyclopedia of Cultures and Daily Life*, 2nd ed. Gale, 2009. <https://www.encyclopedia.com/philosophy-and-religion/christianity/protestant-denominations/mormons>

[^riess2000]: Riess, Jana Kathryn. "Church of Jesus Christ of Latter-day Saints." In *Contemporary American Religion*, ed. Wade Clark Roof. Macmillan Reference, 2000. <https://www.encyclopedia.com/religion/legal-and-political-magazines/church-jesus-christ-latter-day-saints>

[^mcdermott2005]: McDermott, Gerald R. "Testing Stark's Thesis: Is Mormonism the First New World Religion since Islam?" *BYU Studies* 44, no. 4 (2005). <https://byustudies.byu.edu/article/testing-starks-thesis-is-mormonism-the-first-new-world-religion-since-islam/>

[^mauss1998]: Mauss, Armand L. "Mormonism." In *Encyclopedia of Religion and Society*, ed. William H. Swatos Jr. AltaMira Press, 1998. <https://hirr.hartfordinternational.edu/?p=4451>

[^olson2015]: Olson, Roger E. "Is Mormonism Christian?" Patheos, June 2015. <https://www.patheos.com/blogs/rogereolson/?p=2794>

[^mohler2007]: Mohler, R. Albert, Jr. "Mormonism Is Not Christianity." Beliefnet, June 2007. <https://www.beliefnet.com/columnists/blogalogue/2007/06/mormonism-is-not-christianity.html>
