+++
title = "How Thin and Contradictory Is the Record of the Book of Mormon's Origin? A Count of the Documents"
path = "/documentary-record-of-book-of-mormon-origins/"
updated = "2026-12-27"
description = "Every document in Dan Vogel's Early Mormon Documents counted by the year it was written, every document from before 1831 classified, and the competing versions of seven events in the Book of Mormon's origin, with reproducible scripts and data."
[taxonomies]
categories = [
    "book-of-mormon",
    "apologetics-responses",
]
tags = [
    "analysis",
    "book-of-mormon",
    "joseph-smith",
    "seer-stones",
    "translation",
    "witnesses",
]

[extra]
type = "analysis"
featured = false
importance = 5

[extra.analysis]
id = "2026-12-21-documentary-record-of-book-of-mormon-origins"
created = 2026-12-21
status = "current"
key_questions = "How much of the documentary record of the Book of Mormon's origin dates from the years of the events, and how far do the accounts of seven key events agree?"
key_results = "Of 93 documents dated before 1831, 32 describe the events and 18 of those survive in a text made by the end of 1830; half of the 391 accounts in Early Mormon Documents were written in 1870 or later. On seven events, 64 accounts make 32 claims with 20 kinds of contradiction, and a reconciliation has been proposed for 17 of the 20."

+++

**In brief.** Any account of how the Book of Mormon came to be, believing or naturalistic, has to fit the documents left by the people involved. This page counts those documents and compares what they say. It uses the standard collection, Dan Vogel's five-volume *Early Mormon Documents* (EMD), together with the Joseph Smith Papers for the revelations of 1828 and 1829.

* **Almost nothing survives from the years of the events.** Of 93 documents dated before 1831, 32 describe the angel, the plates, the instruments, the translation, or the witnesses, and only 18 of those survive in a text made by the end of 1830. Nine of the eighteen are newspaper items written by people who mocked the claims. No narrative account by Joseph Smith, his family, his scribes, or any other believer survives from before 1831. Smith's first account of the plates was written in 1832.
* **Most of the record is late.** Of the 391 accounts in EMD, 16 were written by the end of 1830, and half were written in 1870 or later, more than forty years after the events.
* **The accounts disagree.** On seven events that Jamie Huston's challenge relies on, 64 accounts from 34 sources make 32 distinct claims. They contain 20 kinds of contradiction, seen in 102 pairs of accounts, and in 10 of the pairs one person contradicts himself.
* **Most contradictions can be reconciled, at a price.** A reconciliation has been proposed for 17 of the 20 kinds, but each adds an assumption about which account erred, when, and why. A record this thin and this divided can be fitted by many models about equally well, which is why the [model behind my response to the challenge](/new-bom-challenge/model/) does not commit to a single account of Smith's use of the plates.

## 1. Question

Huston's challenge asks a critic to explain a long list of facts about the Book of Mormon's origin with a natural account. Many of those facts are events: an angel's visit, the retrieval of the plates, the instrument Smith used, what Charles Anthon said, what the witnesses saw. A model is tested by how well it fits the documents that report such events. If the documents are many, early, independent, and consistent, they constrain a model tightly. If they are few, late, partisan, and inconsistent, many models can be made to fit them, and a model's fit to them says less about whether it is true.

My essay on [the eyewitnesses who said the seer stone was used](/eyewitnesses-claiming-the-seer-stone-was-used/) showed this for one question: the accounts of the translation instrument form a spectrum from the Urim and Thummim found with the plates to a seer stone in a hat, and the two ends of the spectrum cannot both be true. This page measures how general that pattern is.

## 2. Methods

The analysis counts the documents on the origin of the Book of Mormon and compares what they say. A script lists every document in Dan Vogel's *Early Mormon Documents* (EMD) from the Internet Archive's text of its tables of contents. The documents dated before 1831 were then classified by hand, and for seven events on which the challenge turns, the claims of the best-known accounts and the pairs of claims that cannot both be true were recorded by hand, with page references. A second script counts the three datasets and draws the figures.

1. `analysis/bom_origin_record/emd_toc.py` downloads the OCR text of EMD's five volumes to a cache that is not committed, parses the tables of contents, and writes [`emd_documents.csv`](/documents/bom_origin_record/emd_documents.csv) and `emd_sources.toml`, which records the text's SHA-256.
2. `analysis/bom_origin_record/summarize.py` reads `emd_documents.csv` and the hand-made [`early_documents.csv`](/documents/bom_origin_record/early_documents.csv), [`claims.csv`](/documents/bom_origin_record/claims.csv), and [`topics.toml`](/documents/bom_origin_record/topics.toml), and writes [`stats.json`](/documents/bom_origin_record/stats.json), the figures `fig1_record_by_year.svg` and `fig2_claims.svg`, the tables `tables/surviving_by_1830.md` and `tables/topics.md`, and `figures.sha256`.

**The collection.** *Early Mormon Documents* (Signature Books, 1996–2003), compiled by Dan Vogel, collects the sources on the Smith family and the origin of the Book of Mormon in Vermont, New Hampshire, New York, and Pennsylvania, in full text with editorial notes, at whatever date they were written. It is the most complete collection of these sources, and the Internet Archive hosts its five volumes ([vol. 1](https://archive.org/details/volume-1_202010), [2](https://archive.org/details/volume-2_202011), [3](https://archive.org/details/volume-3_202011), [4](https://archive.org/details/volume-4_202011), [5](https://archive.org/details/volume-5_202011)). Vogel is a naturalistic historian, but EMD prints believing and hostile sources alike. Its scope leaves out some sources, chiefly the later Ohio and Utah writings of Smith's associates that do not describe the New York and Pennsylvania years; Smith's own histories are included.

**Three datasets.** A script reads EMD's tables of contents and lists its 448 documents with the dates in their titles. By hand, I then classified every document that EMD dates before 1831 (85), added the seven revelations of 1828–1829 that concern the plates or the translation and the Book of Mormon itself, and recorded for each the year its earliest surviving text was made, which differs from EMD's date when an interview was printed years later or a letter survives only in a later copy. Finally, for seven events on which the challenge's questions turn, I recorded what the best-known accounts say, with the EMD page of each statement, and listed the pairs of claims that cannot both be true as stated, together with the reconciliation that has been proposed for each pair, where one has.

**Rules.** An account is *first-hand* when its speaker took part in or saw the event; otherwise it is *reported*. An account's date is the year its surviving text was written. Records are civil and legal records and artifacts; everything else is an account. The judgments in the second and third datasets are mine and are open to inspection in the data files.

## 3. Results

### What survives from before 1831

The Book of Mormon was published in March 1830. EMD and the Joseph Smith Papers together list 93 documents dated before 1831. Most say nothing about the events: 56 are civil records, licenses, or letters on other matters, and 5 concern Smith's treasure seeking without mentioning the plates, such as the [1826 court record](https://archive.org/details/volume-4_202011/page/239/mode/1up) of his trial as a "glass looker". That leaves 32 that describe the events, and 14 of those survive only in a text made later:

* **Interviews printed years afterward.** Fayette Lapham's interview with Joseph Smith, Sr., in 1830 was printed in 1870 ([EMD 1:456](https://archive.org/details/volume-1_202010/page/456/mode/1up)); John A. Clark's conversations with Martin Harris in 1827 and 1828 were printed in 1840 ([EMD 2:260](https://archive.org/details/volume-2_202011/page/260/mode/1up)); Josiah Jones's interview with Oliver Cowdery in 1830, in 1841; Peter Bauder's with Smith, in 1834; Eli Bruce's diary, in 1861; Charles Butler's recollection of Harris is undated and was printed in 1903.
* **Letters known only from later copies.** Jesse Smith's 1829 letter survives in a letterbook copied in 1837–1843 ([EMD 1:551](https://archive.org/details/volume-1_202010/page/551/mode/1up)). Cowdery's letters of 1829, which do not describe the events, survive the same way, in a letterbook begun in 1832.
* **Revelations known only from later copies.** The Articles and Covenants of 1830 survive in copies from 1831. The [Joseph Smith Papers](https://www.josephsmithpapers.org/paper-summary/revelation-july-1828-dc-3/1) date the earliest copies of the revelations now in Doctrine and Covenants 3 and 8 to about March 1831. Sections 6, 9, and 10 survive complete only in the 1833 Book of Commandments, and the earliest text of section 17, on the three witnesses, is a copy made no earlier than November 1834, which the editors judge to have been [modified from the original](https://www.josephsmithpapers.org/paper-summary/revelation-june-1829-e-dc-17/1). The only revelation with a copy from 1829 is section 5.

The 18 documents that do survive in texts from before 1831 are these:

<!-- BEGIN table:surviving_by_1830 -->

| Kind | Documents |
|---|---|
| Newspaper items (9) | Wayne Sentinel items, 1824-1836; Palmyra Freeman, circa August 1829; Palmyra Reflector items, 1829-1831; Martin Harris interview with the Rochester Gem, circa June 1829; Rochester Gem, 15 May 1830; Wayne County (PA) Inquirer, circa May 1830; Geauga (OH) Gazette, circa 23 November 1830; Rochester Gem, 25 December 1830; Brattleboro (VT) Messenger, 20 November 1830 |
| Letters by outsiders (2) | Lucius Fenn to Birdseye Bronson, 12 February 1830; Diedrich Willers to Reverend Brethren, 18 June 1830 |
| Statements in the book (3) | Testimony of Eight Witnesses, June 1829; Book of Mormon preface, 1829; Testimony of Three Witnesses, June 1829 |
| Other (4) | Book of Mormon copyright, 11 June 1829; Book of Mormon characters, 1827-1828; Revelation, March 1829 [D&C 5]; The Book of Mormon (Palmyra, 1830) |

<!-- END table:surviving_by_1830 -->

### When the accounts were written

<figure><img src="{{ get_url(path="/documents/bom_origin_record/fig1_record_by_year.svg") }}" alt="A bar chart of the documents in Early Mormon Documents by the year their surviving text was written, in five-year bins from 1795 to 1925, split into civil and legal records and accounts. Before 1825 almost all documents are records. A vertical line marks 1830, when the Book of Mormon was published. Accounts jump to 76 in 1830 to 1834, fall to between 8 and 27 per five years from 1835 to 1869, rise again to a peak of 60 in 1880 to 1884, and decline after 1890."><figcaption><b>Figure 1.</b> The 444 dated documents in <i>Early Mormon Documents</i> by the year their surviving text was written, in five-year bins. Accounts include letters, statements, interviews, histories, and newspaper items. For documents EMD dates before 1831, the year is that of the earliest surviving text. Data: <code>emd_documents.csv</code>, <code>early_documents.csv</code>.</figcaption></figure>

Of the 391 accounts in EMD, 16 were written by the end of 1830, 91 in the 1830s, and 202 in 1870 or later; the median account was written in 1870. The two peaks have different sources. The accounts of the 1830s include the affidavits collected in 1833 by Philastus Hurlbut, an excommunicated Mormon gathering evidence against Smith (15 of the 91), newspaper reports, and the early histories of Smith and Cowdery. The accounts of the 1870s and 1880s are mostly interviews: aging witnesses such as David Whitmer (34 documents) and Martin Harris (16), and former neighbors questioned by interviewers with their own purposes, among them the Reorganized Church's William and Edmund Kelley (15) and the anti-Mormon collector Arthur Deming.

### Seven events and their competing versions

For each event, Figure 2 places every account recorded here at the year it was written, on the row of the claim it makes.

<figure><img src="{{ get_url(path="/documents/bom_origin_record/fig2_claims.svg") }}" alt="A dot plot with seven groups of rows, one per event, and one row per claim. Each account is a dot at the year it was written, filled for first-hand accounts and hollow for reported ones; a vertical line in each group marks the year of the event, 1823 to 1829. Most dots fall between 1829 and 1845, with a second cluster from 1870 to 1892. Several pairs of rows that contradict each other are each supported by first-hand accounts, for example the seer stone in a hat and the Urim and Thummim found with the plates."><figcaption><b>Figure 2.</b> When each version of seven events was first recorded. Each dot is one account at the year it was written: filled for first-hand accounts, hollow for reported ones. The vertical line in each group is the year of the event. Data: <code>claims.csv</code>, <code>topics.toml</code>.</figcaption></figure>

Each event below lists the competing claims, the reconciliation proposed for them where there is one, and what that reconciliation assumes.

**The first visit of the messenger (1823).** The earliest reports, the 1829 *Palmyra Freeman* and *Rochester Gem* (the second from Martin Harris), say Smith was visited "in a dream by the spirit of the Almighty" ([EMD 2:221](https://archive.org/details/volume-2_202011/page/221/mode/1up), [2:272](https://archive.org/details/volume-2_202011/page/272/mode/1up)). Smith's 1832 history says the angel "came and stood before me" and that he had supposed it a dream "but when I considered I knew that it was not," and it dates the visit to 1822 ([EMD 1:29](https://archive.org/details/volume-1_202010/page/29/mode/1up)). His 1839 history dates it to 1823 and gives the messenger's name as Nephi ([EMD 1:63](https://archive.org/details/volume-1_202010/page/63/mode/1up)), though his answers of 1838 had named Moroni ([EMD 1:52](https://archive.org/details/volume-1_202010/page/52/mode/1up)). His father, by Lapham's account, described a tall man in bloody ancient clothes guarding a treasure ([EMD 1:458](https://archive.org/details/volume-1_202010/page/458/mode/1up)), and Willard Chase reported a toad in the box that turned into a man ([EMD 2:67](https://archive.org/details/volume-2_202011/page/67/mode/1up)). The proposed reconciliations treat the dream as a night vision, the guardian as the angel described in treasure-seeking terms, and the 1822 date and the name Nephi as slips.

**What was required to take the plates (1823–1827).** Three reports say he was to bring his oldest brother, Alvin, who died in November 1823 (Lapham; Chase; Joseph Knight, [EMD 4:13](https://archive.org/details/volume-4_202011/page/13/mode/1up)). Henry Harris reported that he had to marry first ([EMD 2:76](https://archive.org/details/volume-2_202011/page/76/mode/1up)), and Martin Harris, through Clark, that he had to marry and wait until his first child was two ([EMD 2:264](https://archive.org/details/volume-2_202011/page/264/mode/1up)). Smith obtained the plates in September 1827 ([EMD 1:68](https://archive.org/details/volume-1_202010/page/68/mode/1up)), nine months before his first child was born. Knight's account joins the first two, saying the requirement passed to Emma after Alvin died; no reconciliation of the third with the dates is known to me.

**The instrument (1828–1829).** The 1829 newspapers describe "spectacles" placed "in a hat" ([EMD 2:221](https://archive.org/details/volume-2_202011/page/221/mode/1up), [2:273](https://archive.org/details/volume-2_202011/page/273/mode/1up)); the *Wayne County Inquirer* of May 1830 describes "a white stone" in a hat ([EMD 3:274](https://archive.org/details/volume-3_202011/page/274/mode/1up)); and the *Brattleboro Messenger* of November 1830 describes "stone spectacles … and a dark hat" ([EMD 4:213](https://archive.org/details/volume-4_202011/page/213/mode/1up)). Cowdery (1834) and Smith (1838) said he translated with the Urim and Thummim found with the plates ([EMD 2:419](https://archive.org/details/volume-2_202011/page/419/mode/1up), [1:52](https://archive.org/details/volume-1_202010/page/52/mode/1up)). Emma Smith said the interpreters were used only for the lost pages, "after that he used a small stone" ([EMD 1:532](https://archive.org/details/volume-1_202010/page/532/mode/1up)). David Whitmer said in 1875 that Smith placed "the Urim and Thummim in his hat" ([EMD 5:21](https://archive.org/details/volume-5_202011/page/21/mode/1up)) and in 1887 that he put "the seer stone into a hat" ([EMD 5:196](https://archive.org/details/volume-5_202011/page/196/mode/1up)). None of the accounts from before 1831 calls the instrument the "Urim and Thummim." The name is reported from 1832, W. W. Phelps used it in January 1833 for "a pair of Interpreters, or spectacles" ([FAIR on Phelps 1833](https://www.fairlatterdaysaints.org/answers/W.W._Phelps_(1833):_%22through_the_aid_of_a_pair_of_Interpreters,_or_spectacles%E2%80%94(known,_perhaps,_in_ancient_days_as_Teraphim,_or_Urim_and_Thummim)%22)), and the EMD accounts use it from 1834. The Church's Gospel Topics essay reconciles these by saying the two instruments were interchangeable and that Smith and his associates "often used the term 'Urim and Thummim' to refer to the single stone as well as the interpreters" ([Book of Mormon Translation](https://www.churchofjesuschrist.org/study/manual/gospel-topics-essays/book-of-mormon-translation)). That reconciliation fits, but it requires reading Smith's 1838 statement, that he obtained the Urim and Thummim with the plates and translated by means of it, as referring to a stone he had found years earlier in a well.

**Whether he looked at the plates (1828–1829).** Smith's 1832 history says the spectacles were "for to read the Book" ([EMD 1:30](https://archive.org/details/volume-1_202010/page/30/mode/1up)), and Anthon, writing in 1834 and 1841 from what Harris told him, described the translator reading the golden book through the spectacles behind a curtain ([EMD 4:379](https://archive.org/details/volume-4_202011/page/379/mode/1up), [4:384](https://archive.org/details/volume-4_202011/page/384/mode/1up)). Isaac Hale said the plates were "hid in the woods" while Smith dictated from a stone in his hat ([EMD 4:287](https://archive.org/details/volume-4_202011/page/287/mode/1up)); Emma said the plates lay on the table "wrapped in a small linen table cloth" and that there was "nothing between us" ([EMD 1:541](https://archive.org/details/volume-1_202010/page/541/mode/1up)); and Elizabeth Ann Whitmer Cowdery said Smith "never had a curtain drawn between him and his scribe" ([EMD 5:260](https://archive.org/details/volume-5_202011/page/260/mode/1up)). The proposed reconciliation places the curtain and the reading of the plates in the first months of 1828 and the stone afterward, which is the synthesis my [seer stone essay](/eyewitnesses-claiming-the-seer-stone-was-used/) reached.

**What Charles Anthon said (1828).** Smith's 1839 history and Harris's later accounts say Anthon certified the characters and the translation as correct and tore up the certificate when told of the angel ([EMD 1:70](https://archive.org/details/volume-1_202010/page/70/mode/1up), [2:298](https://archive.org/details/volume-2_202011/page/298/mode/1up), [2:320](https://archive.org/details/volume-2_202011/page/320/mode/1up), [2:353](https://archive.org/details/volume-2_202011/page/353/mode/1up)). Joseph Knight said Anthon tore up his note because Harris would not bring the original ([EMD 4:17](https://archive.org/details/volume-4_202011/page/17/mode/1up)). Anthon wrote in 1834 that he judged the paper "a trick, perhaps a hoax" and declined to give an opinion in writing ([EMD 4:379](https://archive.org/details/volume-4_202011/page/379/mode/1up)), and in 1841 that it was "a mere hoax" and that he gave his opinion in writing "without any hesitation" ([EMD 4:384](https://archive.org/details/volume-4_202011/page/384/mode/1up)). Believers explain Anthon's denials by his interest in distancing himself; no reconciliation is known to me for Anthon's two accounts of his own conduct or for the two reasons given for the torn certificate.

**How the witnesses saw the plates (1829).** The eight witnesses said they "did handle with our hands" the plates ([EMD 3:472](https://archive.org/details/volume-3_202011/page/472/mode/1up)), and Harris said in 1875 that the three had prayed to see them with their natural eyes ([EMD 2:375](https://archive.org/details/volume-2_202011/page/375/mode/1up)). Clark reported Harris saying he saw them "with the eye of faith … though at the time they were covered over with a cloth" ([EMD 2:270](https://archive.org/details/volume-2_202011/page/270/mode/1up)); Jesse Townsend in 1833, Stephen Burnett in 1838, and John H. Gilbert in 1892 reported him saying he saw them with "spiritual eyes," "only in vision or imagination," or "with a spir[i]tual eye" ([EMD 3:22](https://archive.org/details/volume-3_202011/page/22/mode/1up), [2:291](https://archive.org/details/volume-2_202011/page/291/mode/1up), [2:548](https://archive.org/details/volume-2_202011/page/548/mode/1up)). The proposed reconciliation holds that spiritual eyes are physical eyes quickened by the Spirit and that Harris spoke of the three witnesses' vision, not the eight's handling. The [witnesses page](/new-bom-challenge/witnesses/) treats this question at length.

**How the words came (1829).** Knight, Harris, Whitmer, and Emma described words that appeared and stayed until written correctly, and names spelled out letter by letter ([EMD 4:18](https://archive.org/details/volume-4_202011/page/18/mode/1up), [2:321](https://archive.org/details/volume-2_202011/page/321/mode/1up), [5:196](https://archive.org/details/volume-5_202011/page/196/mode/1up), [1:530](https://archive.org/details/volume-1_202010/page/530/mode/1up)). The April 1829 revelation to Cowdery says instead that one "must study it out in your mind" ([D&C 9](https://www.josephsmithpapers.org/paper-summary/revelation-april-1829-d-dc-9/1)). The proposed reconciliation is that the revelation concerned Cowdery's own attempt to translate, not Smith's method. All four descriptions of the appearing words were written in 1835 or later, three of them after 1869.

### The counts by event

<!-- BEGIN table:topics -->

| Event | Accounts (first-hand) | Claims | Kinds of contradiction | Without a proposed reconciliation |
|---|---|---|---|---|
| The first visit of the messenger | 14 (7) | 8 | 4 | 0 |
| What was required before he could take the plates | 6 (1) | 4 | 2 | 1 |
| The instrument used to dictate the text | 16 (10) | 7 | 5 | 0 |
| Whether he looked at the plates while dictating | 9 (6) | 4 | 2 | 0 |
| What Charles Anthon said about the characters | 7 (5) | 4 | 4 | 2 |
| How the witnesses saw the plates | 7 (4) | 3 | 2 | 0 |
| How the words came | 5 (4) | 2 | 1 | 0 |
| **All 7** | **64 (37)** | **32** | **20** | **3** |

<!-- END table:topics -->

## 4. Conclusions

No letter, diary, or narrative by Smith, his wife, his parents, his scribes, or any witness describing the events survives from before 1831. What believers said in those years is known only through hostile newspapers, outsiders' letters, and the formal statements printed in the book.

Few accounts from either peak of the record, the 1830s or the 1870s and 1880s, were written by someone without a stake in the answer.

Three features of the record follow, and they bear on any model, believing or naturalistic.

* **Contradiction is the normal condition.** Every one of the seven events has at least one pair of claims that cannot both be true as stated, and the median account was written about twelve years after its event. This is what memory research would predict for events retold over decades, and it means that a model must treat some accounts as mistaken whichever model it is.
* **Reconciliation is usually available but never free.** For 17 of the 20 kinds of contradiction a reconciliation has been proposed. Each one chooses which account erred, or posits a change over time or a change of names that no document records. A model that adopts every reconciliation fits every account, but only by adding as many assumptions as there are contradictions, and a rival model can fit the same accounts with a different set.
* **The independent witnesses are few.** The accounts closest to the events come from people who mocked the claims, and the fullest come from believers and former believers interviewed decades later by people with purposes of their own. Outsiders with no stake, such as Lucius Fenn, are rare and report only rumor.

The practical consequence is that the record cannot choose among models that differ only on matters the documents contradict. Whether Smith looked at the plates, whether the eight witnesses handled them uncovered, and what Anthon said are each attested on both sides by first-hand accounts. A model that commits on such a point is choosing which accounts to trust, and the choice is not settled by the documents. This is the reason the challenge response presents [four positions on Smith's use of the plates](/new-bom-challenge/model/#the-sidecar-positions-on-props) without choosing among them: the record fits each of them about as well as it fits any single version of the events.

## 5. Notes

### Choices that fix a result

- The classification of the pre-1831 documents and the coding of claims are my judgments, and the files record them so that they can be checked. Another reader might divide a claim differently or count a pair as reconcilable that I count as contradictory.
- Counting pairs weights an event with many accounts more heavily. The kinds of contradiction are a better measure of how divided the record is.

### Negative results and corrections

- Until 27 December 2026 the description of Figure 1 gave the accounts of 1830 to 1834 as "about 75", the range from 1835 to 1869 as 8 to 28 per five years, and the peak of 1880 to 1884 as "about 60". The counts are 76, 8 to 27, and 60.

### What this design cannot establish

- EMD is one editor's compilation. It aims at completeness for its region and period, but documents found since 2003 are missing, and its scope omits sources outside New York, Pennsylvania, and Vermont that do not concern the Smiths' early years.
- The count of 448 comes from the tables of contents read by a script from the Internet Archive's OCR. Every collection's numbering runs without gaps and every page reference is in order, which suggests the list is complete, but a title or date misread by the OCR could misplace a document by a few years.
- The seven events and the accounts recorded for them were chosen because the challenge relies on them and the accounts are well known. They are a sample, and a fuller list of accounts would raise the counts of contradicting pairs more than the counts of kinds.

### Amendments

- 27 December 2026: the page was restructured under the site's analysis standard. Its two tables are now written by `summarize.py`, and the counts quoted in the text are checked against `stats.json`.

## 6. Reproducing

> **Verified** 2026-12-27 · full run from an empty cache, EMD text unchanged · 25 s

```bash
bash analysis/bom_origin_record/all.sh
```

`all.sh` runs the two scripts with `uv run` in the analysis's own environment (`analysis/bom_origin_record/pyproject.toml` and `uv.lock`), and then copies the generated tables into this page. The first step downloads the OCR text of EMD. `early_documents.csv`, `claims.csv`, and `topics.toml` are written by hand, and every claim gives its EMD volume and page. `summarize.py` reads only the committed files, and `figures.sha256` records the hash of the inputs and of every output. The text was retrieved on 21 December 2026 and again, unchanged, on 27 December 2026. The data and figures are in [`static/documents/bom_origin_record/`](https://github.com/faenrandir/a_careful_examination/tree/main/static/documents/bom_origin_record), and the scripts in [`analysis/bom_origin_record/`](https://github.com/faenrandir/a_careful_examination/tree/main/analysis/bom_origin_record).

This page was drafted by an AI model (Claude, Anthropic) at my request on 21 December 2026, which also wrote the scripts, classified the documents, coded the claims, and drew the figures, and restructured it under the analysis standard on 27 December 2026. It read EMD's tables of contents and the pages cited, and the source notes of the Joseph Smith Papers for the revelations; it did not read every document in EMD. I reviewed the page on 22 December 2026.
