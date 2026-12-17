+++
title = "Was Helen Mar Kimball's Sealing to Joseph Smith \"for Eternity Alone\"? A Bayesian Weighing of the Evidence"
path = "/helen-mar-kimball-eternity-alone/"
updated = "2026-12-17"
description = "Helen Mar Kimball's 1881 autobiography and poem, and every other relevant source found, weighted as likelihood ratios by 27 blinded AI reviewer runs to estimate whether her 1843 sealing to Joseph Smith was for eternity only, with a second round of 42 runs that tests how far the estimate depends on the method and on how the evidence is presented."
[taxonomies]
categories = [
    "doctrine-teachings",
    "joseph-smith",
    "lds-history-leadership",
    "social-moral-issues",
]
tags = [
    "analysis",
    "historical-source",
    "joseph-smith",
    "polygamy",
]

[extra]
type = "analysis"
featured = false
importance = 5

+++

**In brief.** The Church's Gospel Topics essay cites Helen Mar Kimball's phrase "for eternity alone" as evidence that her sealing to Joseph Smith made no claim on her in this life. Three AI models were given every relevant source found, and each rated how strongly each source favors one answer or the other. Pooled, their ratings weigh the rest of her 1881 letter and the other sources more heavily against an eternity-only sealing than the phrase weighs for it, and they put the probability that the sealing was eternity-only at about 2%. Asked to be even-handed, the three models gave 1.3%, 11%, and 1.4%. A second round, with three more models, tested how much that number depends on the method. Rating the letter as a whole instead of piece by piece doubled the estimate. Giving the reviewers the sources as selected and described by an AI model told to argue for eternity-only, with every change checked against its source, raised the six models' combined estimate from 5.5% to 48%. The low estimate therefore depends heavily on how the evidence is selected and described. This is a probability about what the sealing was, meaning what Joseph Smith, Helen, and her parents understood it to be, not about what Helen alone believed. The poem states that at fourteen she thought it was for eternity alone, and on the curator's reading (Sections 4.3 and 7) the rest of the poem implies that this belief was mistaken.

**Summary.** Helen Mar Kimball was sealed to Joseph Smith in 1843, a few months before her fifteenth birthday. The Church's Gospel Topics essay states that she "spoke of her sealing to Joseph as being 'for eternity alone,' suggesting that the relationship did not involve sexual relations," and cites a single source: her autobiographical letter of 30 March 1881.[^essay2014] This analysis asks whether the sealing was eternity-only, meaning that none of Joseph Smith, Helen, and her parents understood it to create any marital claim in this life. It sets aside the separate question of consummation. Each phrase of the 1881 letter that bears on the question, and every other source found that bears on it, was given to blinded AI reviewers in a frozen dossier: three models (Claude Fable 5.2, GPT-6.3 Astra, and Gemini 4 Argon), each told to be even-handed or to lean moderately toward one hypothesis, three times each, for 27 runs. Each run rated every item as a likelihood ratio, rated groups of correlated items, and chose a starting probability. The calculation is Bayesian: the starting probability is updated by the likelihood ratios, as in Bayes' theorem in odds form. Pooled over all runs, the starting probability is 15.6%, the 1881 letter weighs 2.33× against eternity-only, the other evidence weighs 4.18× against, and the estimate ends at 1.9%. These runs were made after two errors in the dossier were corrected; the first 27 runs, made before the corrections, gave 2.2% and are published as superseded (Section 3.5). The strongest evidence for eternity-only is the poem's opening stanza, which contains the phrase (2.11× toward eternity-only); the strongest against are the 1842 ceremony text for Sarah Ann Whitney (2.37×) and the letter's account of her father's plural marriage and the older wives who "better understood the step" (2.09×). The assigned stance explains 62% of the variation between runs, and 3 of the 27 runs, all from one model told to lean toward eternity-only, put the probability above 50%. Under the neutral stance, the three models give 1.3%, 11%, and 1.4%. Averaging the runs' probabilities instead of their log odds gives 14.4%, mostly because of the six runs from two models told to lean toward eternity-only (Section 6.4). All but one run flagged that the letter's clusters overlap, which the registered calculation does not correct; an exploratory correction made after the runs raises the estimate to between 2.2% and 6.9%. A second round, fixed in advance, ran three more models (Grok 4.7, DeepSeek V4 Pro, and Muse Spark 1.3) beside the original three under the neutral stance only, twice in each of four arms (Section 6.6). The six models' neutral baseline is 5.5%. Asked to weigh the letter as a whole, every model rated it more favorably to eternity-only than the product of its clusters, and the estimate rises to 11%. With the passages that take back the poem's opening removed, the letter favors eternity-only (3.72×), close to what the remaining passages predict, so the ratings appear to follow the text. Given a dossier edited by an AI model arguing for eternity-only, with each edit checked against its source, the estimate rises to 48%, and three of the six models exceed 50%. No arm's pooled estimate exceeds 50%, the threshold fixed in advance for saying that the conclusion depends on an arm's choice, but the advocate's dossier comes within 3 percentage points of it. A survey of who cites the letter finds that the Church's two essays and popular apologetic sites rely on "eternity alone." The most detailed apologetic treatments (Brian Hales, Laura Harris Hales, and the FAIR wiki) do not claim an eternity-only sealing for Helen. They argue instead for an unconsummated or deferred marriage, a position this analysis counts as time-and-eternity.

## 1. Introduction

### 1.1 Question and scope

Joseph Smith's plural sealings are often divided into two kinds. The Gospel Topics essay states that "sealings for time and eternity included commitments and relationships during this life, generally including the possibility of sexual relations," while "eternity-only sealings indicated relationships in the next life alone."[^essay2014] Which kind Helen Mar Kimball's sealing was matters because the essay's inference runs from the kind to the conduct: eternity alone, therefore no sexual relations.

This analysis addresses only the first step: was the sealing eternity-only? Whether the marriage was consummated is a separate question with its own evidence, and a later analysis will address it, using the result here as one input. To keep the question narrow, evidence that bears on scope only through consummation is set aside here (Section 5.8).

### 1.2 Hypotheses

The two hypotheses are defined as the reviewers saw them.

- **Eternity-only (EO).** When the sealing was made, none of Joseph Smith, Helen, and her parents understood it to create a marital relationship or claim in this life. Any tie it created applied to the next life only.
- **Time-and-eternity (TE).** When the sealing was made, at least one of them understood it to create a marital relationship or claim in this life as well as the next, whether cohabitation or consummation was immediate or deferred. A betrothal counts as TE.

If they understood the sealing differently, that counts as TE. A betrothal, which Laura Harris Hales has described as "more similar to a betrothal than a marriage,"[^lhales2015] is a claim on the present life (it forbids other courtship), which is exactly the claim an eternity-only sealing would not make. Placing it on the time-and-eternity side is a definition, not a finding against it. Section 7 treats it separately.

The category itself needs care. The phrase "for eternity alone" appears in Helen's 1881 poem. The explicit three-way distinction among time-only, eternity-only, and time-and-eternity sealings is documented mainly from later testimony. In 1904, Joseph F. Smith told the Senate that eternity-only sealings between living people had occurred in "some few cases," none in the previous twenty years, and Angus M. Cannon testified, "I never witnessed any for eternity and not for time."[^smoot] Lucy Meserve Smith wrote in 1892 that Emma Smith had told her that Joseph's plural wives "were only sealed for eternity, they were not to live with them and have children" (as quoted by Brian Hales). Dan Vogel dates the conversation to 1845, which places the eternity-only framing in use as a defense within a year of Joseph's death.[^hv2016]

## 2. Reliance on the 1881 letter

Table 1 lists every source found that cites the 1881 letter on this question, with its position. Two patterns appear. First, the claim that Helen's sealing was "for eternity alone" rests on the 1881 letter: no source found cites any other document for it, and the Gospel Topics essay's note 27 cites the autobiography alone. Second, the claim is made by the Church's essays and by popular apologetic sites, not by the most detailed apologetic research. The FAIR wiki states that "Helen's sealing was presumably for both time and eternity, so this would eventually have become an actual marriage."[^fairwiki] Brian Hales writes that "Helen's sealing to Joseph Smith prevented her from socializing as an unmarried lady," a this-life effect.[^haleshmk] Laura Harris Hales describes a betrothal,[^lhales2015] and in 2020 she listed a "mistaken belief that the sealing was for eternity alone" as one of two readings of the poem's opening.[^lhales2020] In a 2016 exchange with Dan Vogel, Brian Hales asked "how many of the previously unmarried women ever said they were sealed to Joseph 'for eternity'?" and answered "None."[^hv2016] He did not count Helen's line, perhaps because he reads it as her belief rather than as a report of the ceremony.

**Table 1.** Sources that cite the 1881 letter or take a position on whether Helen's sealing was eternity-only. Stance codes: *relies*, cites the letter for an eternity-only sealing; *reports*, describes the reading without adopting it; *betrothal*, a deferred marriage; *time-and-eternity*, states that the sealing was for both; *this-life-effect*, states an effect of the sealing in this life; *base-rate*, a statement about eternity-only sealings generally. Every quotation was checked against a retrieved copy of the source. This survey was not shown to the reviewers.

{{ <csv_table path="static/documents/hmk_eternity_alone/reliance.csv" columns="id,author,work,year,stance,quote,url" labels="ID,Author,Work,Year,Stance,Quotation,Source" link_cols="url" /> }}

## 3. Methods

### 3.1 Weights as likelihood ratios

Each piece of evidence *E* receives a weight equal to P(*E* | EO) / P(*E* | TE), given as a number of at least 1 together with the hypothesis it favors. A weight of 1.8× toward EO means the evidence is judged 1.8 times as probable if the sealing was eternity-only. A weight of 1.0× means the evidence does not separate the hypotheses, however important it is for other reasons. A weight does not measure reliability either. Doubt about a source enters only by pulling its weight toward 1×, because the reviewers were told to rate each source as it has reached us, not as it would be if it were certainly accurate. Weights are shown on a log scale, so that 2× toward one hypothesis and 2× toward the other are the same distance from 1×. Every weight on this page is a judgment made by a reviewer (Section 3.5), pooled over reviewers. None is a measurement.

The calculation is Bayesian. Written in odds, Bayes' theorem says that the final odds are the starting odds multiplied by the evidence's likelihood ratio, so weights multiply odds rather than probabilities.[^odds] The odds of a hypothesis are its probability divided by the probability that it is false. The pooled starting probability of 15.6% is odds of 0.156 / 0.844, about 0.185, or roughly 1 to 5.4. Evidence weighing 2.33× against eternity-only divides those odds by 2.33, which gives 0.080, a probability of 7.4%. Evidence weighing a further 4.18× against divides them again, which gives 0.019, a probability of 1.9%. These are the steps from the starting probability through the 1881 letter and the other evidence to the posterior (Section 6).

[^odds]: A probability cannot be multiplied by a weight directly, because the product could exceed 100%. Odds have no upper limit, so the product is always a valid odds, which converts back to a probability as odds / (1 + odds).

### 3.2 Clusters of correlated evidence

Phrases from one document are not independent. "My time will be my own," "for eternity alone," and "through time I shall be free" state one belief three ways, and multiplying their weights would count that belief three times. The dossier therefore groups the rows into 18 clusters of correlated rows, and each reviewer gave each cluster one combined weight. A cluster's weight may not be stronger than the product of its rows' weights, and when all its rows point the same way it may not be weaker than its strongest row; replies outside those bounds were rejected (§V.25). These bounds assume that the rows of a cluster repeat or reinforce one another. Probability does not require them: read together, two rows that each favor one hypothesis can favor it less than either does alone, or more than their product. The bounds exclude those cases. A cluster with one row takes that row's weight. Only cluster weights combine with the starting probability. The clusters were defined by the curator; reviewers could flag them but not change them (Section 6.5).

### 3.3 Starting probability

The starting probability is the probability that a sealing of this kind was eternity-only before considering anything specific to Helen. The dossier gave the reviewers the facts about the reference class, Joseph Smith's sealings during his lifetime to women without living husbands: Brian Hales's statement that none of the "previously unmarried women" said she was sealed "for eternity" (X01), and the 1904 Smoot testimony that eternity-only sealings of living people were rare (X02, X03). The section also names X17, Emma Smith's reported statement that Joseph's plural wives were sealed only for eternity, and says that it is left out of the starting probability because it is rated as evidence. Each reviewer chose its own starting probability and gave a reason. The runs chose values from 10% to 30%.

### 3.4 Sources and verification

Each row records its source, locator, URL, and verification level. *transcript* means the text was checked against this site's transcript of the 1881 letter.[^hmk1881] *retrieved* means it was checked against a copy of the source retrieved for this analysis. *secondary* means it is quoted through a secondary source that was retrieved. *site-notes* means it is quoted from this site's earlier notes page, which links the original scan.[^notes] Quotations from sources still under copyright are kept short.

### 3.5 Reviewers

The weights come from 27 runs of three AI models: Claude Fable 5.2, GPT-6.3 Astra, and Gemini 4 Argon. Each model rated the evidence under three stances, three times each. The neutral stance asked the reviewer to be as even-handed as it could. The pro stance asked it to resolve ambiguous evidence toward eternity-only, and the con stance toward time-and-eternity; both forbade ignoring clear evidence or inventing any. The pro and con stances show how far a reviewer inclined toward one answer could move the result while still rating every item. Each run was a single request through the OpenRouter API at high reasoning effort, with no tools, no web search, and no system prompt; the reply was saved as returned.

Every run received the same dossier, which differs between stances only in the stance paragraph. It contains the definitions in Section 1.2, the full transcript of the 1881 letter, the rated rows with neutral facts about each source and a passage of context, the reference-class facts, the cluster list, and five passages of modern scholarly commentary that reviewers could read but not rate. It contains none of the curator's readings in Sections 4.2–4.4 and 7, none of Table 1, and no weights. Two other AI models (ChatGPT and Gemini) audited the dossier for slanted wording before any run; the changes they prompted are recorded in the protocol, and the dossier was frozen by its SHA-256 before the first run. The [protocol](/a_careful_examination/documents/hmk_eternity_alone/review/protocol.md), the [neutral prompt](/a_careful_examination/documents/hmk_eternity_alone/review/prompt_neutral.md), and every reply are published (Section 9).

Checking the second round's edited dossier (Section 6.6) found two errors in the dossier after the first 27 runs. The starting-probability section said that none of the other sources "describes any of those sealings as eternity-only," although X17 reports Emma Smith saying that Joseph's plural wives were sealed only for eternity. X17 also quoted Dan Vogel's summary of Lucy Meserve Smith's statement instead of her words. Both errors were corrected, the dossier was frozen again, and all 27 runs were repeated with it on 17 December 2026, as the protocol's record of deviations states. Every result on this page comes from the repeated runs. The first runs gave a pooled posterior of 2.2%, and the repeated runs give 1.9%, a change of −0.27 in log2 odds; X17's pooled weight rose from 1.25× to 1.38× toward eternity-only, and the pooled starting probability from 14.8% to 15.6% (`rerun.csv`). These differences combine the two corrections with run-to-run variation, which cannot be separated. The first runs and their results are published unchanged in `v1/` (Section 9). A second round of 42 runs, with three more models, tested the method itself (Section 6.6).

Each run's posterior odds are its starting odds multiplied by its cluster weights. The pooled estimate, fixed before any run, is the mean of the 27 runs' log posterior odds, converted to a probability. Every model and stance has the same three runs, so each counts equally. On the log-odds scale, odds of 1 to 10,000 lie as far below odds of 1 to 100 as those lie below even odds. Under this rule, a pro run and a con run that move by equal amounts in opposite directions cancel. A simple average of probabilities does not have this property, and Section 6.4 reports what it and the median give. The same estimate results from the geometric mean of each cluster's weight across runs, which is the pooled weight shown in the tables and figures. Each run also answered four disclosure questions: whether it recognized the material, what it believed historians usually conclude, whether it used any source beyond the text, and which model it was. No run reported a source beyond the text.

## 4. The 1881 letter

### 4.1 The document

Helen wrote the letter to her children on 30 March 1881, at age 52. It is three leaves in her own hand (Church History Library, MS 744), printed in *A Woman's View* (1997).[^hmk1881] Michelle Brady Stone describes it as "late-appearing" and "unprovenanced," and notes that it was first catalogued in 1975 and that a patriarchal blessing of 28 May 1843 "challenges the traditionally accepted dating for the sealing."[^stone2026] Jonathan Green replies that "the document is also an autograph in her own hand and can't be dismissed," and that it "was also meant for others to read," like her published defenses of plural marriage.[^green2026] Both points bear on how much weight the letter can carry, not on which hypothesis it favors (X18 and X19, which the reviewers read as commentary).

### 4.2 What the phrase says

Sections 4.2–4.4 give the curator's reading of the letter. It was not shown to the reviewers and does not enter the calculation. The reviewers' ratings of the same phrases follow in Section 4.5.

The phrase sits in the opening stanza of a poem embedded in the letter:

> I thought through this life my time will be my own<br/>
> The step I now am taking's for eternity alone,<br/>
> No one need be the wiser, through time I shall be free,<br/>
> And as the past hath been the future still will be.

Three questions about the line are kept distinct.

1. **Scope or motive.** "For eternity alone" could limit the sealing's scope to the next life, or it could state her motive (she took the step only for the eternal reward). Three contrasts between time and eternity in four lines ("through this life," "eternity alone," "through time") favor scope. The rhyme of "own" with "alone" keeps the motive reading open.
2. **Belief at 14 or judgment at 52.** "I thought" and "now am taking" place the stanza in her mind at fourteen.
3. **Whether the poem presents the belief as mistaken.** The rest of the poem takes back the stanza's expectations (Section 4.3). It takes back "through time I shall be free" directly but "eternity alone" only by implication, and the cost the poem describes could be social only, as Brian Hales argues.

### 4.3 The poem takes back its first stanza

Each expectation in the first stanza is answered later in the poem (Table 2 and Figure 3). The prose before the poem says the same: her mother foresaw "misery which was as sure to come as the sun was to rise and set; but it was all hidden from me."

**Table 2.** Expectations stated in the poem's first stanza and the lines that take them back.

| Expected (first stanza, after "I thought") | What the poem says happened |
|---|---|
| "my time will be my own"; "through time I shall be free" (L13, L16) | "like a fetter'd bird … Thou'lt dayly pine for freedom" (L23); "Bar'd out from social scenes by this thy destiny" (L22) |
| "No one need be the wiser" (L15) | "poisonous darts from sland'rous tongues were hurled" (L20) |
| "as the past hath been the future still will be" (L17) | "They saw my youthful friends grow shy and cold" (L19) |

An eternity-only sealing would leave her this life her own. A betrothal or a time-and-eternity marriage would not. The poem reports the second.

### 4.4 The "step" echo

One paragraph before the poem, Helen writes that her mother "had witnessed the sufferings of others, who were older & who better understood the step they were taking" (L09). The poem then opens, "The step I now am taking's for eternity alone" (L14). The noun is the same, and the prose has just said that the older plural wives understood "the step" better than she did. The author marks her own understanding of the step as deficient immediately before she states what she understood it to be. The same paragraph places her on "the same thorny path" as those wives (L10). No discussion of this echo was found in the sources consulted (Table 1, the Hales–Vogel and Hales–Quinn exchanges, Fluhman, and Green), but the search was not exhaustive.

### 4.5 The reviewers' weights for the letter

Table 3 gives the pooled weight of every rated phrase of the letter, with the range across the 27 runs, and Figure 1 (upper panel) shows them. Of the 31 rows, 5 lean toward eternity-only by at least 1.2× and 10 lean toward time-and-eternity by at least 1.2×. The strongest row is the "eternity alone" line itself (2.47× toward EO), followed by "through time I shall be free" (1.72×) and "my time will be my own" (1.71×). The strongest rows against it are "the same thorny path" (1.71×), the older wives who "better understood the step" (1.64×), the misery "hidden from me" (1.62×), and "Bar'd out from social scenes" (1.62×).

The clusters tell the same story at a larger scale (Table 5). The poem's first four lines weigh 2.11× toward EO (21 of 27 runs toward EO), and Helen's age 1.39× toward EO. Against these, her father's plural marriage and the older wives (2.09×), the poem's account of her life after the sealing (1.76×), and what she says she understood or foresaw (1.75×) all weigh toward TE, and every one of the 27 runs rated each of those three clusters toward TE. The letter's clusters combine to 2.33× against eternity-only.

**Table 3.** The rated phrases of the 1881 letter. Weight is the geometric mean over 27 runs of each run's likelihood ratio, with the hypothesis it favors; 1.0× marks a phrase that does not separate the hypotheses. Neutral-run range is the lowest and highest rating of the nine runs given the neutral stance. It leaves out the pro and con runs, whose spread reflects the stance they were assigned. Cluster names the group of correlated phrases whose combined weight enters the estimate (Table 5). Generated from `table.csv`.

{{ <csv_table path="static/documents/hmk_eternity_alone/table.csv" columns="id,label,quote,weight,range_neutral,cluster" labels="ID,Phrase,Quotation,Weight,Neutral-run range,Cluster" where_col="section" where_val="letter-prose,letter-poem,letter-after" /> }}

<figure><img src="{{ get_url(path="/documents/hmk_eternity_alone/fig1_weights.svg") }}" alt="Horizontal arrows from a center line for each rated piece of evidence, with a small dot for each of the 27 runs' ratings. In the 1881 letter, the 'for eternity alone' line points furthest right toward eternity-only at about 2.5 times, followed by 'my time will be my own' and 'through time I shall be free'; 'the same thorny path,' 'bar'd out from social scenes,' 'others better understood the step,' and 'misery foreseen' point furthest left; the letter's combined arrow points left at 2.33 times. Among the other evidence, the Emma Smith report points right and the Whitney ceremony text points furthest left; the combined arrow points left at 4.18 times."><figcaption><b>Figure 1.</b> The pooled weight of each rated piece of evidence, as an arrow from 1× on a log scale. Red arrows point toward eternity-only and blue arrows toward time-and-eternity; longer and darker arrows carry more weight. Grey dots are the 27 runs' ratings of the row, with the marker showing the model. Rows are sorted from most favorable to eternity-only (top) to least, separately for the 1881 letter (above the rule) and the other evidence (below). The black arrow in each panel is the pooled combined weight of that panel's clusters, not the product of the rows above it. Source data: <code>ratings.csv</code>, <code>table.csv</code>, <code>summary.csv</code>.</figcaption></figure>

<figure><img src="{{ get_url(path="/documents/hmk_eternity_alone/fig3_letter.svg") }}" alt="The text of the 1881 letter from 'Just previous to my father's starting' through the poem, with each rated phrase highlighted red if the reviewers' pooled weight favors eternity-only and blue if it favors time-and-eternity, row IDs in a column at right, and bracket arrows joining phrases: 'I thought' frames 'for eternity alone'; 'The step I now am taking' echoes 'better understood the step'; 'bar'd out' retracts 'my time will be my own'; 'fetter'd bird' retracts 'through time I shall be free'; slander retracts 'no one need be the wiser'; 'friends grow shy and cold' retracts 'as the past hath been'."><figcaption><b>Figure 3.</b> The 1881 letter with each rated phrase highlighted by its pooled weight (red toward eternity-only, blue toward time-and-eternity, darker for more weight, grey near 1×) and tagged with its row ID (Table 3). Bracket arrows at right show the curator's reading in Sections 4.3 and 4.4: they join phrases that frame, echo, or retract one another, and an arrow from A to B reads "A frames B," "A echoes B," or "A retracts B," as its line style shows. The reviewers did not see these links, and they do not enter the calculation. Text is excerpted at […]. Source data: <code>letter_1881.txt</code>, <code>table.csv</code>, <code>links.csv</code>.</figcaption></figure>

## 5. Other evidence

Table 4 lists the other rows: those the reviewers rated, the reference-class facts behind the starting probability, and the commentary they read without rating. They are discussed here by topic.

### 5.1 How rare eternity-only sealings were (X01–X03)

Eternity-only sealings between living people are attested, but rarely. The cases Brian Hales identifies in Joseph's lifetime involve women with living husbands, and Hales himself states that none of the "previously unmarried women" said she was sealed "for eternity."[^hv2016] Joseph F. Smith and Angus M. Cannon described the category as rare even in Utah.[^smoot] These rows informed each reviewer's starting probability (Section 3.3) and carry no separate weight.

### 5.2 Joseph's practice with other sealings (X04, X05)

The only surviving ceremony text from Joseph Smith's lifetime for a plural sealing is the revelation of 27 July 1842 for Sarah Ann Whitney, 17 and unmarried. It binds the couple "to be each other's companion so long as you both shall live" and "also throughout eternity."[^rev1842] Helen's ceremony may have differed. The reviewers weighted this text 2.37× toward TE, the strongest single item outside the letter, and all 27 runs rated it toward TE. Several runs flagged that Sarah Ann Whitney also belongs to the reference class behind the starting probability, so the two may overlap.

Helen's own account, printed in her son's biography of her father, says that Heber first thought of taking "two elderly ladies named Pitkin," a nominal arrangement, but was told to take Sarah Noon, a woman near his wife's age who became a wife in this life. Orson F. Whitney adds in a note that "Heber was told by Joseph that if he did not do this he would lose his Apostleship and be damned."[^whitney1888] The reviewers weighted this account 1.07× toward TE, with runs on both sides.

### 5.3 Age, home, and the dynastic link (L31, X06–X08)

Helen was fourteen, unmarried, and living with her parents, and the letter describes her as having "scarcely seen her fifteenth summer" (L31). The family remembered the sealing as a "golden link" between the houses of Kimball and Smith.[^whitney1888] The reviewers weighted her age 1.39× toward EO, with no run toward TE. The same biography says Helen "was given to the Prophet in the holy bonds of celestial marriage" and does not call the sealing eternity-only; its two phrases together weigh 1.01× toward TE, with runs divided (8 toward EO, 9 toward TE). Heber's letter to Helen weeks after the sealing speaks of "your welfare in this life" and of "eternal worlds"; J. Spencer Fluhman reads it with the poem as evidence of the marriage's otherworldly significance.[^fluhman2011] The reviewers weighted it 1.05× toward TE.

### 5.4 Catherine Lewis, 1848 (X09, X10)

Catherine Lewis, a former member writing a hostile exposé in 1848, reports overhearing "the daughter of Kimball" tell her mother: "I would never have been sealed (married) to Joseph, had I known it was any thing more than ceremony. I was young, and they deceived me, by saying the salvation of our whole family depended on it."[^lewis1848] Lewis does not name Helen, but Helen describes herself as her father's "one Ewe Lamb." The daughter also says she will never be sealed to her father or to Brigham Young, which dates the remark after Joseph's death. The FAIR wiki and Brian Hales cite this passage as page 19 with the wording "a ceremony"; the 1848 pamphlet has it on page 20, without "a."

The report is hostile and secondhand. It describes the same arc as the poem written 33 years later, and it repeats the promise of family salvation that appears in the private 1881 letter, which Stone reports was not catalogued until 1975. Hales reads "more than ceremony" as the social restriction that followed the sealing.[^haleshmk] The reviewers weighted the two parts together 1.82× toward TE, with 26 runs toward TE and 1 toward EO.

### 5.5 Helen's later writings (X11–X14, X20)

In 1882 Helen wrote that during the winter after her sealing "my father had been warned by the Prophet to keep his daughter away from there, because of the blacklegs," of the dances at the Mansion House, and that "like a wild bird I longed for the freedom that was denied me."[^exponent1882] The reviewers weighted this 1.18× toward TE (15 runs toward TE, 7 toward EO), and every run flagged that it shares its imagery, and perhaps its subject, with the poem's "fetter'd bird" (C04). In the same year she wrote that plural marriage "was taught and practiced as a spiritual order and not a temporal one" and that she "was too young or too 'foolish' to comprehend and appreciate all" that Joseph taught (as quoted by Hales).[^pm1882] The two phrases together weigh 1.03× toward TE, with runs divided (12 toward EO, 8 toward TE). In 1884 she described her father's elderly plural wives in non-conjugal terms ("he never lived with them only to support them") but did not apply that description to her own sealing, while writing in part in reply to the Reorganized Church, which denied that Joseph practiced plural marriage.[^why1884] The reviewers weighted this 1.02× toward TE, with runs divided (7 toward EO, 6 toward TE). Her 1887 letter calling Mary Elizabeth Lightner "the Prophet's wife" weighs 1.04× toward EO.[^hv2016]

### 5.6 What "for eternity" meant (X15–X17, X21)

Lucy Meserve Smith's 1892 report that Emma Smith told her that Joseph's plural wives "were only sealed for eternity, they were not to live with them and have children" is the one rated item outside the letter that favors eternity-only in every run, at 1.38×.[^hv2016] The reviewers were also told that Emma Smith publicly denied that Joseph practiced plural marriage. Todd Compton cautions that early Latter-day Saints may have used "marriage for eternity" to include "time and eternity," as members do today,[^compton1997] and Dan Vogel argues that "one cannot assume being married for 'eternity' means 'eternity only.'"[^hv2016] Brian Hales replies, about Mary Elizabeth Lightner, that she could later describe her sealing using the language of her 1846 proxy sealing "for time and eternity," but that it did not describe her initial marriage.[^hv2016] These three passages are commentary, which the reviewers read without rating.

### 5.7 Dating and provenance (X18, X19)

Stone's dating argument and Green's reply are summarized in Section 4.1. The reviewers read them as commentary without rating them.

### 5.8 Evidence set aside for the analysis of consummation

An eternity-only sealing would leave no conjugal record, so the absence of such a record is somewhat more probable under eternity-only than under time-and-eternity. The items below therefore bear on scope as well, and on balance they may raise this estimate modestly. The later analysis will treat scope and consummation together, as three cases (eternity-only, time-and-eternity unconsummated, and time-and-eternity consummated), so that these items update both.

The following are set aside and reserved for the analysis of consummation: Helen's absence from the 1892 Temple Lot depositions, at which three other wives affirmed sexual relations;[^haleshmk] the absence of known children; Angus Cannon's 1905 account of Eliza R. Snow, which D. Michael Quinn connects to Helen by inference; the FAIR wiki's statement that Helen "never describes … being alone with the Prophet even once without a chaperone";[^fairwiki] and the Utah practice of deferring consummation with young brides.

**Table 4.** The other evidence. Columns as in Table 3; rows without a weight informed the starting probability or are commentary that the reviewers read without rating. Generated from `table.csv`.

{{ <csv_table path="static/documents/hmk_eternity_alone/table.csv" columns="id,label,quote,weight,range_neutral,cluster,source,verification" labels="ID,Evidence,Quotation,Weight,Neutral-run range,Cluster,Source,Verification" where_col="section" where_val="other,prior,commentary" /> }}

## 6. Combined estimate

### 6.1 Cluster weights

Table 5 gives the 18 clusters with their pooled weights. The letter's eight clusters combine to 0.430 (2.33× against eternity-only). The other evidence combines to 0.239 (4.18× against). All evidence together is 0.103 (9.7× against).

**Table 5.** Pooled cluster weights. Weight is the geometric mean over 27 runs. Neutral-run range is the lowest and highest rating of the nine neutral runs, and all-run range is the same over all 27 runs, including those told to lean. The last two columns count the runs that rated the cluster toward each hypothesis (the rest rated it 1×). Generated from `clusters.csv`.

{{ <csv_table path="static/documents/hmk_eternity_alone/clusters.csv" columns="cluster,label,rows,weight,range_neutral,range,runs_eo,runs_te" labels="Code,Cluster,Rows,Weight,Neutral-run range,All-run range,Runs toward EO,Runs toward TE" /> }}

### 6.2 From the starting probability to the posterior

Figure 2 shows the pooled estimate moving from the starting probability through each cluster. The poem's first four lines raise it from 15.6% to 28.1%, and Helen's age and the purpose and promises of the sealing to 39.3%. Her father's plural marriage and the older wives, the poem's account of her life after the sealing, and what she says she understood or foresaw bring it to 9.2%, and the letter ends at 7.4%. Among the other evidence, the Emma Smith report raises it to 9.9%, the Whitney ceremony text lowers it to 4.6%, and the Lewis account to 2.6%. The posterior is 1.9%.

The order of the steps is chosen for display, with the clusters favoring eternity-only first in each part. Another order would pass through different intermediate values, such as the 39.3% reached after three clusters here, and would end at the same posterior. Only the starting point, the end point, and the length of each arrow carry meaning.

<figure><img src="{{ get_url(path="/documents/hmk_eternity_alone/fig2_waterfall.svg") }}" alt="Waterfall chart on a log-odds axis from 1% to 50%. The estimate starts at 15.6%, rises to about 39% with the poem's first four lines, her age, and the purpose of the sealing, falls to 7.4% by the end of the 1881 letter, and ends at 1.9% after the other evidence."><figcaption><b>Figure 2.</b> The pooled probability that the sealing was eternity-only, from the starting probability (circle, with the range of the runs' choices) through each cluster in turn to the posterior (diamond). Each arrow is one cluster's pooled weight; red raises the estimate, blue lowers it, and grey marks a weight near 1×. The order of the clusters is chosen for display, and a different order would change the intermediate values but not the posterior. The horizontal axis is the log of the odds, labelled in probabilities; the dashed line marks 50%. Source data: <code>results.csv</code>, <code>summary.csv</code>.</figcaption></figure>

### 6.3 Models and stances

Table 6 and Figure 4 give the posterior of every run. The stance a run was given moved its result more than anything else: pooled over models, the pro runs give 31%, the neutral runs 2.7%, and the con runs 0.055%. Of the variation in the runs' log posterior odds, the stance explains 62%, the model alone 19%, the combination of model and stance 18%, and repetition 2%. The models differ most in how far the stance moved them. Gemini's pro runs reach 51% to 69%, and its con runs fall below 0.01%; GPT's runs all lie between 4% and 47%. Three runs, all Gemini with the pro stance, put the probability above 50%, and that is the only model and stance whose pooled posterior exceeds 50%. Under the neutral stance, the three models give 1.3%, 11%, and 1.4%.

The stance share measures the design more than the evidence, because the stances were introduced on purpose. The model and model-by-stance shares, together 37%, measure differences in judgment between models. Repeating a run changed its result very little, so the 27 runs carry about as much independent judgment as three reviewers. Leaving out any one model gives a pooled estimate between 0.65% and 3.3%.

Under the pro stance, Claude's runs ended below their own starting probabilities: told to lean toward eternity-only, they still rated the evidence, on balance, against it. GPT's and Gemini's pro runs ended above their starting probabilities. The models also disagree about the direction of the letter. Under the neutral stance, every GPT run rated the letter's clusters together toward eternity-only (1.19× to 1.54×), and every Claude and Gemini run rated them toward time-and-eternity (1.5× to 5.8×). GPT also reasoned least (Section 8, item 7). Every neutral run of every model rated the other evidence toward time-and-eternity.

**Table 6.** Posterior probability of eternity-only by model and stance: the pooled value over the runs in each cell, with the lowest and highest run in parentheses. Generated from `cells.csv`.

{{ <csv_table path="static/documents/hmk_eternity_alone/cells.csv" columns="model,pro,neutral,con,all" labels="Model,Pro stance,Neutral stance,Con stance,All stances" /> }}

<figure><img src="{{ get_url(path="/documents/hmk_eternity_alone/fig4_runs.svg") }}" alt="Dot plot of the 27 runs' posterior probabilities on a log-odds axis from 0.001% to 90%, one row per model and stance. Claude's runs lie between about 0.01% and 8%, GPT's between 4% and 47%, and Gemini's between about 0.0005% and 69%; Gemini's pro runs are the only ones above 50%. The pooled posterior over all runs is 1.9%."><figcaption><b>Figure 4.</b> Every run's posterior, one row per model and stance. Dots are runs (red for the pro stance, grey for neutral, blue for con; the marker shows the model), and the black bar is the pooled posterior of the row's three runs. The diamond is the pooled posterior over all 27 runs. The horizontal axis is the log of the odds, labelled in probabilities; the dashed line marks 50%. Source data: <code>reviewers.csv</code>.</figcaption></figure>

### 6.4 Headline numbers and break-even points

**Table 7.** Headline numbers. Generated from `summary.csv`.

{{ <csv_table path="static/documents/hmk_eternity_alone/summary.csv" columns="meaning,value" labels="Quantity,Value" /> }}

The letter alone, combined with the pooled starting probability, gives 7.4%. To reach 50% with every other pooled weight unchanged, the poem's first four lines would need a weight of about 111× rather than 2.11×, or the starting probability would need to be about 91%.

The pooled weights can be applied to any starting probability. All the evidence together weighs 9.7× against eternity-only. Table 8 gives the result for several starting points. A reader with no initial lean, starting at 50%, ends at about 9%.

**Table 8.** The posterior from other starting probabilities, with the pooled weights unchanged. Values from `summary.csv` (Table 7).

| Starting probability | Posterior |
|---|---|
| 5% | 0.5% |
| 15.6% (pooled) | 1.9% |
| 25% | 3.3% |
| 50% | 9.3% |
| 75% | 24% |
| 91% | 50% |

Other ways of pooling all 27 runs give higher values. A simple average of the 27 runs' probabilities gives 14.4%, mostly because of the six pro runs of GPT and Gemini, which lie between 37% and 69%; without them the average is 3.7%. The median run gives 4.7%. Among the nine neutral runs, where no stance needs to cancel, the three rules give 2.7% (mean of log odds), 4.6% (average probability), and 1.8% (median). The mean of log odds was fixed before the runs. Section 3.5 describes the property that suits it to a design with opposed stances.

### 6.5 What the reviewers flagged

The reviewers raised 223 flags: 140 about clusters, 32 about missing evidence, and 51 others. All runs but one flagged that the letter's clusters are not independent of one another, most often that the poem's opening (C01), what she says she understood or foresaw (C03), and her life after the sealing (C04) form one narrative of expectation and disappointment. Every run also flagged that the 1882 account of the winter after the sealing (C14) shares the poem's bird imagery (C04). The calculation multiplies cluster weights as though clusters were independent, so these overlaps are counted more than once. Because C03, C04, C05, and C14 all lean toward TE and C01 toward EO, the overlap more likely overstates the evidence against eternity-only than for it. The protocol fixed before the runs reports flags but does not let them change the calculation.

To gauge how much the overlaps matter, three corrections were tried after the runs. They are exploratory: the groupings and the rule were chosen after the results were seen, and no reviewer rated the merged clusters. Each merged group keeps, in every run, the strongest of its clusters and drops the rest. When the merged clusters all point the same way, this is the least a combined cluster could weigh under the rule in Section 3.2, which assumes that the merged clusters repeat one another. C01 and C04 do not repeat one another: C04 takes back what C01 expected. These corrections do not model a statement and its retraction, so they bound only the repetition the reviewers flagged, not the dependence between C01 and C04 (Section 8, item 15). Dropping C14 as a repeat of C04 gives 2.2%. Merging C03, C04, and C05 and dropping C14 gives 6.3%. Merging C01 through C05 and dropping C14 gives 6.9%. The overlaps the reviewers named are therefore worth a few percentage points, and none of these corrections brings the estimate near 50%.

The missing-evidence flags asked most often for a contemporary record of the terms of Helen's own ceremony, or a statement by Joseph, Heber, or Vilate Kimball about what they understood; none is known to survive. Several Claude runs named later testimony by other previously unmarried wives, one of them the Temple Lot depositions, which this analysis reserves for the question of consummation (Section 5.8).

### 6.6 Second round

The second round tests three weaknesses of the method, using checks fixed in its [protocol](/a_careful_examination/documents/hmk_eternity_alone/review2/protocol.md) before any of its runs. First, the letter's clusters are rated after reading the whole letter and then multiplied as if independent (Section 8, item 15). Second, the ratings might rest on what the models already knew rather than on the dossier (item 5). Third, every run saw one dossier, built by one curator (item 16). All runs used the neutral stance. Three models were added to the original three: Grok 4.7, DeepSeek V4 Pro, and Muse Spark 1.3. Each model ran each arm twice, for 42 runs on 17 December 2026. Each arm differs from the neutral prompt in one stated way:

- **Baseline.** The neutral prompt of Section 3.5, unchanged. The original three models' baseline is their repeated neutral runs, so only the added models ran it.
- **Whole letter.** The same dossier, but the reviewer gives one weight for the whole letter, one for all the other evidence, a starting probability, and its overall probability, instead of rating each row and cluster.
- **Redacted letter.** The passages that hold C03, C04, and C05 (what Helen understood or foresaw, her life after the sealing, and her father's plural marriage) are cut from the letter and marked […], and their rows are dropped. Nothing is added.
- **Advocate's dossier.** The rows, facts, context, clusters, and starting-probability section as edited by an AI model (Qwen4 Max) asked to make the changes a careful advocate of the eternity-only reading would make. Each of its 18 proposed changes was checked against its source. One was rejected, because its quotation of Doctrine and Covenants 132:7 ("as also for eternity only") is not in the verse. Six were accepted unchanged, and eleven were accepted after wrong numbers, dates, or attributions were corrected and unsupported claims were struck (`changes.csv`). The hypotheses, rules, and rating instructions are unchanged.

Each model's result in an arm is the mean of its runs' log odds, and an arm's pooled result is the mean over the six models, so each model counts once. Table 9 and Figure 5 give the posteriors, and Table 10 the letter's weights.

**Table 9.** Posterior probability of eternity-only by model and second-round arm. The original three models' baseline is their neutral runs in the repeated first round. All models is the mean of the six models' log odds. Generated from `round2_models.csv`.

{{ <csv_table path="static/documents/hmk_eternity_alone/round2_models.csv" columns="model,baseline,holistic,redacted,advocate" labels="Model,Baseline,Whole letter,Redacted letter,Advocate's dossier" /> }}

<figure><img src="{{ get_url(path="/documents/hmk_eternity_alone/fig5_round2.svg") }}" alt="Dot plot on a log-odds axis from 1% to 90%, one row per model and a pooled row, with four markers per row for the four arms. Every model's whole-letter and redacted-letter markers lie to the right of its baseline, except Muse Spark's whole-letter marker. The advocate's dossier markers lie furthest right for five models, above 50% for Grok, Muse Spark, and DeepSeek, which reaches 96%. The pooled markers are 5.5% for the baseline, 11% for the whole letter, 13% for the redacted letter, and 48% for the advocate's dossier."><figcaption><b>Figure 5.</b> Each model's posterior in each second-round arm, and the pooled posterior over the six models (bottom row). Each marker is the mean log odds of the model's two runs in that arm (three runs for the original models' baseline). The horizontal axis is the log of the odds, labelled in probabilities; the dashed line marks 50%. Source data: <code>round2_models.csv</code>.</figcaption></figure>

**Whole letter.** Asked for one weight for the whole letter, the six models' pooled weight is 1.19× toward EO. The same models' baseline ratings of the letter's clusters multiply to 1.33× toward TE. The gap is 0.67 in log2, a factor of 1.6 toward eternity-only, and it points the same way in every model. For all the evidence together the gap is a factor of 1.7. Multiplying cluster weights therefore appears to count the evidence against eternity-only more heavily than the same reviewers do when they weigh the letter whole, which is the direction Section 6.5 expected. The whole-letter arm's pooled posterior is 11%, twice the baseline's 5.5%. On average, the stated overall probabilities exceed what the models' own starting probabilities and two weights give by 0.15 in log2, so the models combined their own numbers nearly consistently.

**Redacted letter.** Without the passages that take back the poem's opening, the letter's pooled weight is 3.72× toward EO, close to the 3.94× that the baseline's ratings of the kept clusters predict. The registered check is therefore passed: the redacted letter favors eternity-only, so the ratings appear to follow the text they were given rather than a judgment the models brought to it. One model departs from this. Claude rated the redacted letter 1.55× toward TE, where its baseline ratings of the same passages predict 1.06× toward EO. The poem's first four lines (C01) weigh 3.14× toward EO in the redacted arm and 2.69× in the baseline, and five of the six models rated them higher without the retraction. This suggests that in the full letter the reviewers discount the opening for the lines that take it back, while those lines also carry their own weight, so that the multiplication counts the retraction twice. It is consistent with the gap found in the whole-letter arm.

**Advocate's dossier.** The advocate's edits raise the pooled log2 odds by 3.97, a factor of about 16, from 5.5% to 48%. Every part moves: the starting probability by 0.68 in log2, the letter by 1.92, and the other evidence by 1.37. The models respond very differently. Claude moves from 1.3% to 4.9% and Gemini from 1.4% to 12%, while Grok reaches 60%, Muse Spark 83%, and DeepSeek 96%. No arm had a dossier edited by an advocate of time-and-eternity, so this measures how far curation can move the estimate toward eternity-only, not where an unbiased curation would put it.

**Robustness rule.** The protocol requires the summary to say that the conclusion depends on an arm's choice if that arm's pooled posterior exceeds 50%. No arm does; the advocate's dossier comes closest, at 47.5%. The registered headline remains the repeated first round's 1.9%. The second round shows that its direction holds in every arm under the neutral stance, but that its size depends on the panel of models, on multiplying cluster weights, and above all on how the evidence is selected and described.

**Table 10.** The letter's weight in each arm, pooled within each model. Baseline is the product of the letter's cluster weights in the baseline runs. Whole letter is the single weight given in that arm. Predicted is the product of the baseline weights of the clusters the redacted letter keeps (C01, C02, C06, C07, C08). Generated from `round2_models.csv`.

{{ <csv_table path="static/documents/hmk_eternity_alone/round2_models.csv" columns="model,letter_baseline,letter_holistic,letter_redacted,letter_predicted,c01_baseline,c01_redacted" labels="Model,Letter: baseline,Letter: whole,Letter: redacted,Letter: predicted,C01: baseline,C01: redacted" /> }}

## 7. The betrothal reading and the arguments assessed

The betrothal reading fits most of the evidence that is cited for eternity-only: Helen's age, her continued residence with her parents, the dynastic aim, and the absence of any record of conjugal life. It also fits the evidence against eternity-only: the restriction of her social life, the poem's account of lost freedom "through time," and Lewis's "more than ceremony." It does not fit the "eternity alone" line except as a mistaken belief, which is the reading the poem itself supports (Section 4.3). On the curator's reading, the betrothal reading is the best-supported apologetic position, and it is the one the detailed apologetic literature has adopted (Section 2). It does not support the Gospel Topics essay's inference, because a betrothal is a time-and-eternity sealing. Whether a betrothal was consummated is the question reserved for the later analysis.

**Table 11.** Arguments about the sealing's scope, apologetic and critical, assessed by the curator against the evidence above and the reviewers' weights.

| Argument | Assessment | Reason |
|---|---|---|
| Helen called the sealing "for eternity alone," so it was eternity-only (Gospel Topics essay, Church History Topics, popular apologetics) | Overstated | The phrase is the strongest single item for eternity-only (2.11×), but the poem presents it as her belief at fourteen and the rest of the letter outweighs it. No analysis here puts eternity-only above 50%: 1.9% pooled, 5.5% to 13% in the second round's neutral arms, and 48% on a dossier edited by an eternity-only advocate (Section 6.6). |
| The sealing was a betrothal (Laura Harris Hales) | Best supported of the apologetic readings | Fits her age, residence, and restriction without needing eternity-only. It is a time-and-eternity sealing. |
| The sealing was time-and-eternity but unconsummated (FAIR wiki, Brian Hales) | Consistent with this analysis on scope | Consummation is reserved for the later analysis. |
| Several of Joseph's wives were sealed for eternity only, so Helen may have been | Weak as applied to Helen | The cases involve women with living husbands; Hales himself finds no unmarried woman who said "for eternity." |
| "For eternity" often meant time and eternity (Compton, Vogel) | Correct but not applicable | Helen's line says "alone." |
| The 1881 letter is late and unprovenanced, so it can be set aside (after Stone) | Overstated | It is an autograph; its provenance limits the weight of the whole letter, on both sides. |
| The poem shows the marriage was sexual (some critics) | Unsupported by the poem | Its complaints are social. The poem bears on scope, not on consummation. |
| Lewis's account proves Helen was deceived about the sealing | Overstated | Hostile hearsay. The reviewers weighted it 1.82× toward TE, which is corroboration, not proof. |

## 8. Limitations

1. **The weights are judgments by AI models.** They are not measurements, and the reviewers are not historians. They saw only the dossier. No reviewer's ratings were checked against a case whose answer is known, so how well the models' likelihood ratios match the strength of the evidence is undetermined. The second round's redacted letter shows that the pooled ratings follow the text they are given (Section 6.6), which is necessary for calibration but does not establish it.
2. **The stance moves the result more than the evidence does.** The assigned stance explains 62% of the variation between runs (Section 6.3). The headline gives the three stances equal weight, as the protocol fixed in advance; a different mix of stances would give a different number. Other pooling rules give 4.7% (the median run) and 14.4% (the average probability) (Section 6.4).
3. **The curator built the dossier.** Which rows were included, the facts and context given for each, and how rows were grouped into clusters are the curator's choices. Two audits by other AI models looked for slanted wording before the runs, but they cannot remove every effect of the selection. Item 16 gives the measured size of this effect.
4. **The clusters overlap.** Every run flagged overlaps that the registered calculation does not correct. Exploratory corrections raise the estimate to between 2.2% and 6.9% (Section 6.5).
5. **The reviewers knew the debate.** All 27 runs said they recognized the material, and 14 of the 18 Claude and Gemini runs named Todd Compton, Brian Hales, or Dan Vogel. The models may also have been trained on earlier versions of this page. Each run was told to judge only from the dossier, and none reported using another source, but prior knowledge cannot be ruled out. In the second round, the pooled ratings of the redacted letter followed its text, but Claude's did not (Section 6.6).
6. **Three models are not independent reviewers.** They share much of their training data. Each vendor is represented by one model, and each model and stance by three runs. Repeats changed results very little (Section 6.3), so the estimate rests on three models' judgment. The three models added in the second round gave higher neutral estimates (6.0% to 17%) than two of the original three, and the six models' neutral baseline is 5.5%, against 2.7% for the original three (Section 6.6).
7. **The models reasoned for different lengths.** At the same "high" setting, GPT used 315 to 807 reasoning tokens per run, Claude 4,968 to 9,274, and Gemini 10,609 to 22,886.
8. **The stances are not equally strong across models.** The same stance text moved Gemini much further than GPT (Figure 4).
9. **Claude's provider changed with its stance.** In both the first and the repeated runs, OpenRouter served Claude's pro runs through Anthropic, its neutral runs through Azure, and its con runs through Google. These are the same model, but for Claude a provider effect cannot be separated from a stance effect. Claude's difference between its pro and con runs (8.8 in log2 odds) lies between GPT's (3.9) and Gemini's (16.4).
10. **The hypotheses are defined, not observed.** Whether participants in 1843 drew the distinction this analysis draws is uncertain (Section 1.2).
11. **Not every source was read.** Helen's diaries (*A Widow's Tale*), her 1882 pamphlet in full, Stone's article in full, Brian Hales's *Joseph Smith's Polygamy*, Stanley Kimball's biography of Heber, and D. Michael Quinn's full discussion were not examined directly. Rows X08, X12, X14, X17, and X20 are quoted through secondary sources, and X02, X03, and X15 through this site's earlier notes.
12. **Lewis's identification is inferred.** Her pamphlet names "the daughter of Kimball," not Helen.
13. **Sections 4.2–4.4, Section 7, and the links in Figure 3 are the curator's reading.** The reviewers did not see them. The "step" echo was checked only against the sources listed.
14. **Some evidence on scope is set aside.** The evidence reserved for the analysis of consummation (Section 5.8) bears on scope as well, and leaving it out may bias this estimate slightly toward time-and-eternity.
15. **The letter's pieces were rated together but multiplied as if separate.** Each reviewer read the whole letter before rating each phrase and cluster, so each rating already reflects the rest of the letter. The calculation then multiplies the clusters' weights as if they were independent. The poem's opening (C01) and the lines that take it back (C04) are a statement and its retraction: what C04 means depends on C01. Multiplying their weights can count the retraction twice, once in C01's rating and again in C04's, or can miss how they bear on each other. The second round measured the effect (Section 6.6): weighed whole, the letter is 1.6 times more favorable to eternity-only than the product of its clusters, and all the evidence 1.7 times, so the multiplication lowers the estimate.
16. **All the reported spread comes from one dossier.** Every run saw the same rows, facts, context, and clusters, chosen by the curator. Comparing the runs therefore cannot show how much those choices moved the result. The second round measured how far an advocate's choices can move the result: the same sources, selected and described by a model arguing for eternity-only and checked against their sources, raise the six models' estimate from 5.5% to 48% (Section 6.6). The ranges in the first round therefore understate the uncertainty considerably. No dossier was edited by an advocate of time-and-eternity.
17. **The second round is small.** It used the neutral stance only, with two runs per model and arm, and two runs of one model in one arm sometimes differed widely (Muse Spark's whole-letter runs gave 25% and 3.6%). OpenRouter served DeepSeek through four providers and Muse Spark through two.

## 9. Data and code

The data and code are published with this page in `static/documents/hmk_eternity_alone/` and `analysis/hmk_eternity_alone/` in the site's repository.

| File | Contents |
|---|---|
| [`letter_1881.txt`](/a_careful_examination/documents/hmk_eternity_alone/letter_1881.txt) | The transcript of the 1881 letter used for every letter quotation |
| [`review/protocol.md`](/a_careful_examination/documents/hmk_eternity_alone/review/protocol.md) | The review protocol, fixed before any run, with the record of the audits and amendments |
| [`review/prompt_neutral.md`](/a_careful_examination/documents/hmk_eternity_alone/review/prompt_neutral.md), [`prompt_pro.md`](/a_careful_examination/documents/hmk_eternity_alone/review/prompt_pro.md), [`prompt_con.md`](/a_careful_examination/documents/hmk_eternity_alone/review/prompt_con.md) | The dossier each run received, one per stance |
| [`review/rows.csv`](/a_careful_examination/documents/hmk_eternity_alone/review/rows.csv), [`review/items.csv`](/a_careful_examination/documents/hmk_eternity_alone/review/items.csv) | The rows, facts, context, and clusters from which the dossier is built |
| [`review/run_log.csv`](/a_careful_examination/documents/hmk_eternity_alone/review/run_log.csv) | One row per run: date, model and provider served, settings, and cost; the replies are in `review/responses/` |
| [`evidence.csv`](/a_careful_examination/documents/hmk_eternity_alone/evidence.csv) | Each row's URL and verification level |
| [`reliance.csv`](/a_careful_examination/documents/hmk_eternity_alone/reliance.csv) | The sources in Table 1 |
| [`links.csv`](/a_careful_examination/documents/hmk_eternity_alone/links.csv) | The frame, echo, and retraction links in Figure 3 |
| [`ratings.csv`](/a_careful_examination/documents/hmk_eternity_alone/ratings.csv) | Every rating of every run, with its rationale |
| [`flags.csv`](/a_careful_examination/documents/hmk_eternity_alone/flags.csv) | Every flag the reviewers raised, unedited |
| [`reviewers.csv`](/a_careful_examination/documents/hmk_eternity_alone/reviewers.csv), [`cells.csv`](/a_careful_examination/documents/hmk_eternity_alone/cells.csv) | Each run's result, and the results by model and stance |
| [`results.csv`](/a_careful_examination/documents/hmk_eternity_alone/results.csv), [`clusters.csv`](/a_careful_examination/documents/hmk_eternity_alone/clusters.csv), [`table.csv`](/a_careful_examination/documents/hmk_eternity_alone/table.csv), [`summary.csv`](/a_careful_examination/documents/hmk_eternity_alone/summary.csv) | The pooled steps, clusters, rows, and headline numbers |
| [`rerun.csv`](/a_careful_examination/documents/hmk_eternity_alone/rerun.csv) | The repeated runs compared with the first runs, by model and pooled (Section 3.5) |
| [`v1/summary.csv`](/a_careful_examination/documents/hmk_eternity_alone/v1/summary.csv) and the rest of `v1/` | The first 27 runs, superseded: their prompts, protocol, replies, and every result computed from them |
| [`review2/protocol.md`](/a_careful_examination/documents/hmk_eternity_alone/review2/protocol.md) | The second round's protocol, fixed before any of its runs (Section 6.6) |
| [`review2/prompt_holistic.md`](/a_careful_examination/documents/hmk_eternity_alone/review2/prompt_holistic.md), [`prompt_redacted.md`](/a_careful_examination/documents/hmk_eternity_alone/review2/prompt_redacted.md), [`prompt_advocate.md`](/a_careful_examination/documents/hmk_eternity_alone/review2/prompt_advocate.md) | The dossier each second-round arm received |
| [`review2/advocate/request.md`](/a_careful_examination/documents/hmk_eternity_alone/review2/advocate/request.md), [`reply.md`](/a_careful_examination/documents/hmk_eternity_alone/review2/advocate/reply.md), [`changes.csv`](/a_careful_examination/documents/hmk_eternity_alone/review2/advocate/changes.csv) | The request to the advocate model, its reply, and the decision on each proposed change, with the source each was checked against |
| [`review2/run_log.csv`](/a_careful_examination/documents/hmk_eternity_alone/review2/run_log.csv) | One row per second-round run; the replies are in `review2/responses/` |
| [`round2_runs.csv`](/a_careful_examination/documents/hmk_eternity_alone/round2_runs.csv), [`round2_models.csv`](/a_careful_examination/documents/hmk_eternity_alone/round2_models.csv), [`round2_summary.csv`](/a_careful_examination/documents/hmk_eternity_alone/round2_summary.csv) | The second round's results by run, by model, and pooled |

`python3 analysis/hmk_eternity_alone/weights.py` checks the inputs and every reply and recomputes every number on this page; `uv run analysis/hmk_eternity_alone/figures.py` redraws the figures. `build_dossier.py` regenerates the prompts, and `run_api.py` runs a reviewer. The repository's tests confirm that the prompts match the frozen hash and that the published numbers and figures were produced from the published replies.

This page complements the earlier notes on [sealing for eternity only](/a_careful_examination/sealing-for-eternity-only/), the [1881 autobiography transcript](/a_careful_examination/helen-mar-kimball-whitney-1881-autobiography/), and the [1882 Woman's Exponent column](/a_careful_examination/helen-mar-kimball-whitney-1882-womans-exponent-11-5/).

## 10. Contributions

bwv549 posed the question and chose the 1881 letter as the scaffold for the analysis. bwv549 also commissioned the earlier comparison of the scope and motive readings of "for eternity alone" (carried out with ChatGPT), designed the arrow chart, the linked-highlight figure of the letter, and the separation of data from presentation, decided to set consummation aside for a later analysis, chose to have the evidence weighted by blinded reviewers, chose the second round's arms and models, decided to correct the dossier and repeat the first round, ran the reviews, and directed and reviewed the work. Claude, an AI model made by Anthropic, did the remaining work. In a claude.ai session, it produced the table of retractions and the observation of the "step" echo. In Claude Code (Opus 5.5), it located and verified the sources, found the instances of reliance in Table 1, built the reviewer dossier and protocol, wrote the analysis code and figures, and drafted this report under bwv549's direction. It also checked each change the advocate model proposed against its source. ChatGPT and Gemini audited the dossier for neutrality. Qwen4 Max, through OpenRouter, proposed the advocate's edits to the dossier for the second round. The weights are the 27 reviewer runs of Claude Fable 5.2, GPT-6.3 Astra, and Gemini 4 Argon, repeated with the corrected dossier on 17 December 2026; the first runs, made on 15 and 16 December, are kept in `v1/`. The second round's 42 runs, made on 17 December 2026, add Grok 4.7, DeepSeek V4 Pro, and Muse Spark 1.3.

## References

[^essay2014]: The Church of Jesus Christ of Latter-day Saints. "Plural Marriage in Kirtland and Nauvoo." Gospel Topics Essays, 2014; text at notes 25–30. <https://www.churchofjesuschrist.org/study/manual/gospel-topics-essays/plural-marriage-in-kirtland-and-nauvoo?lang=eng>

[^hmk1881]: Whitney, Helen Mar Kimball. Autobiography, 30 March 1881. MS 744, Church History Library, Salt Lake City. Printed in Jeni Broberg Holzapfel and Richard Neitzel Holzapfel, eds., *A Woman's View: Helen Mar Whitney's Reminiscences of Early Church History* (Provo, UT: BYU Religious Studies Center, 1997), 482–87. Microfilm image: <https://archive.org/details/HelenMarKimballAutobiographicAccountOfJosephSmithProposal>. Transcript on this site: [Helen Mar Kimball Whitney 1881 Autobiography](/a_careful_examination/helen-mar-kimball-whitney-1881-autobiography/).

[^lhales2015]: Hales, Laura Harris. "Joseph Smith's Polygamy: Toward a Better Understanding." FAIR Conference, August 2015. <https://www.fairlatterdaysaints.org/conference/august-2015/joseph-smiths-polygamy-toward-a-better-understanding>

[^lhales2020]: Hales, Laura Harris. "Helen Mar Kimball's Polygamy Story." FAIR Conference, 7 August 2020. <https://www.fairlatterdaysaints.org/helen-mar-kimballs-polygamy-story>

[^smoot]: *Proceedings Before the Committee on Privileges and Elections of the United States Senate in the Matter of the Protests Against the Right of Hon. Reed Smoot*, vol. 1 (1904–6): Joseph F. Smith, 184–85; Angus M. Cannon, 793. <https://archive.org/details/SmootHearings>

[^hv2016]: Hales, Brian C., and Dan Vogel. Hales–Vogel exchange #3, correspondence of summer 2016. PDF pp. 8, 16, 21, 23, 30, 31. <https://mormonpolygamydocuments.org/wp-content/uploads/2016/10/Hales-Vogel-Summer-2016.pdf>

[^fairwiki]: FAIR. "Helen Mar Kimball." FAIR Answers wiki, section 2.1. <https://www.fairlatterdaysaints.org/answers/Joseph_Smith/Polygamy/Plural_wives/Helen_Mar_Kimball>

[^haleshmk]: Hales, Brian C. "Helen Mar Kimball." Joseph Smith's Polygamy (website). <https://josephsmithspolygamy.org/plural-wives-overview/helen-mar-kimball/>

[^notes]: "[Sealing for eternity only](/a_careful_examination/sealing-for-eternity-only/)." A Careful Examination (notes), 2021.

[^stone2026]: Stone, Michelle Brady. "Constructing Helen: Absences, Ambiguities, and Adjustments in the Historiography of Helen Mar Kimball." *Journal of Mormon Polygamy* 2, no. 2 (2026), abstract. <https://journalofmormonpolygamy.org/jmp/article/view/32/>

[^green2026]: Green, Jonathan. "Historiography and Helen Mar Kimball." Times & Seasons, 23 May 2026. <https://timesandseasons.org/index.php/2026/05/historiography-and-helen-mar-kimball/>

[^rev1842]: "Revelation, 27 July 1842." The Joseph Smith Papers. <https://www.josephsmithpapers.org/paper-summary/revelation-27-july-1842/1>

[^whitney1888]: Whitney, Orson F. *Life of Heber C. Kimball, an Apostle*. Salt Lake City: Kimball Family, 1888, 335–39. <https://archive.org/details/lifeofheberckimb0000orso>

[^fluhman2011]: Fluhman, J. Spencer. "'A Subject That Can Bear Investigation': Anguish, Faith, and Joseph Smith's Youngest Plural Wife." In *No Weapon Shall Prosper*, ed. Robert L. Millet, 104–19. Provo, UT: BYU Religious Studies Center, 2011; pp. 107–8. <https://rsc.byu.edu/sites/default/files/pub_content/pdf/A_Subject_that_can_Bear_Investigation.pdf>

[^lewis1848]: Lewis, Catherine. *Narrative of Some of the Proceedings of the Mormons; Giving an Account of Their Iniquities*. Lynn, MA: by the author, 1848, 20. <https://archive.org/details/CatherineLewisNarrative>

[^exponent1882]: Whitney, Helen Mar. "Scenes and Incidents in Nauvoo." *Woman's Exponent* 11, no. 12 (15 November 1882): 90; in Holzapfel and Holzapfel, *A Woman's View*, 224. <https://rsc.byu.edu/womans-view/scenes-incidents-nauvoo>

[^pm1882]: Whitney, Helen Mar. *Plural Marriage as Taught by the Prophet Joseph: A Reply to Joseph Smith, Editor of the Lamoni (Iowa) "Herald."* Salt Lake City: Juvenile Instructor Office, 1882, 37; quoted in Hales, "Helen Mar Kimball" (website).

[^why1884]: Whitney, Helen Mar. *Why We Practice Plural Marriage*. Salt Lake City: Juvenile Instructor Office, 1884, 10. <https://archive.org/details/whywepracticepl00whitgoog>

[^compton1997]: Compton, Todd. *In Sacred Loneliness: The Plural Wives of Joseph Smith*. Salt Lake City: Signature Books, 1997; chapter on Zina Diantha Huntington, as quoted in this site's notes on sealing for eternity only.
