+++
title = "How Far Apart Were They Dictated? The Book of Mormon's Internal Repeats and Forward References"
path = "/book-of-mormon-internal-repeats-and-forward-references/"
updated = "2026-12-27"
description = "Every long word-for-word repeat within the Book of Mormon and every promise its narrators make to tell something later, with the distance between the two places in print and in the order of dictation, from a reproducible script."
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
id = "2026-12-22-internal-repeats-and-forward-references"
created = 2026-12-22
status = "current"
key_questions = "Do the Book of Mormon's long internal quotations and its narrators' promises to tell something later span long intervals of the dictation, as questions 24 and 25 of the New Book of Mormon Challenge imply?"
key_results = "Of 50 long repeats found in two places only, 33 were dictated within two weeks of each other, and only one of the 17 others is a distinctive sentence that is neither a formula, a phrase family, nor biblical. All 11 deferred promises are kept, 7 of them within a week of dictation."

+++

**In brief.** Two questions of the New Book of Mormon Challenge say that the book's parts fit together too well for a dictated composition: some passages repeat others word for word across hundreds of pages ([question 24](/new-bom-challenge/q24/)), and the narrators' promises to tell something later are kept without loose ends ([question 25](/new-bom-challenge/q25/)). Both claims depend on how far apart the two places were in the dictation, not in print, because the book was not dictated in its printed order. A script finds every word-for-word repeat of 12 or more words between places at least 100 verses apart, and catalogues every promise of the narrators to tell something later. Of 120 distinct repeats, 43 are dating formulas and 27 recur in three or more places. Of the 50 found in two places only, 33 were dictated within two weeks of each other. Of the 17 that were not, every one but Alma's quotation of Lehi's vision of God on his throne contains a narrative connector, echoes the King James Bible, or belongs to a phrase family found in three or more verses. That quotation was dictated in reverse order, Alma about 5.4 weeks before 1 Nephi. The narrators make 11 promises to tell something later that are not kept at once, and all 11 are kept. Seven are kept within a week of dictation, and the longest gap is 6.6 weeks, for the Jaredite record.

## 1. Question

**Question 24** says that parts of the book "quote other parts of the Book of Mormon, separated by dozens or even hundreds of pages, with perfect accuracy," though the evidence suggests that Smith did not consult notes or the manuscript. The best-known example is the vision of God "sitting upon his throne, surrounded with numberless concourses of angels, in the attitude of singing and praising their God," which appears in 1 Nephi 1:8 and in Alma 36:22, where Alma says he saw it "even as our father Lehi saw."

**Question 25** says that the book's "editorial tangents are later tied up with flawless consistency," with "no loose ends." Its narrators often say they will tell something "hereafter," and later do.

Reviewers of this site's answers asked for both claims to be measured: every long internal repeat and every forward reference, with the dictation interval for each ([the blind review](/new-bom-challenge/methods/)). The question here is how far apart in the dictation the repeated passages and the kept promises lie.

## 2. Methods

The Book of Mormon and the King James Bible are read from Project Gutenberg and split into verses. Every word-for-word repeat within the Book of Mormon above a minimum length is found, and those that mostly reproduce the King James Bible are set aside. A search pattern finds the verses in which a narrator may promise to tell something later, and each was read to catalogue the promises and where they are kept. Each repeat and each promise is placed in the order of dictation, which differs from the printed order, and the distance is converted to weeks at the average pace. A second script, reported on [question 37](/new-bom-challenge/q37/), scores proposed chiasms.

1. `analysis/challenge_measurements/measure.py` downloads the two texts on first use, finds the repeats and forward references, and writes [`q24_repeats.csv`](/documents/challenge_measurements/q24_repeats.csv), [`q25_forward_references.csv`](/documents/challenge_measurements/q25_forward_references.csv), [`q25_candidates.csv`](/documents/challenge_measurements/q25_candidates.csv), [`stats.json`](/documents/challenge_measurements/stats.json), the two tables of Section 3 (`tables/q24_far_repeats.md` and `tables/q25_promises.md`), and `outputs.sha256`.
2. `analysis/challenge_measurements/chiasm.py` scores the chiasms proposed for Joseph Smith's 1833 letter to Noah Saxton and checks a mechanical scorer against Edwards's control chiasms, and writes `q37_chiasm.json` and `q37_chiasm.sha256`.

**Text.** The Book of Mormon (Project Gutenberg #17, the current text, 6,604 verses and 267,423 words) and the King James Bible (Project Gutenberg #10), read with the verse parser of [the name base-rate analysis](/base-rates-for-book-of-mormon-name-coincidences/).

**Dictation order.** The evidence of the manuscript and the scribes indicates that Smith began the 1829 dictation with Mosiah, after the loss of the 116 pages, continued to the end of Moroni, and dictated 1 Nephi to Words of Mormon last, in June at the Whitmer home ([the first part of the book](/first-part-bom-upstairs-peter-whitmer-home/); John W. Welch, "The Miraculous Timing of the Translation of the Book of Mormon," in *Opening the Heavens*, 2nd ed., 2017). The distance between two places in the dictation is the number of words dictated between them in that order. It is converted to weeks at the average rate, the whole text in the twelve weeks from 7 April to the end of June 1829. Distance in print is given in pages of the 1830 edition, which printed the text on 588 pages.

**Repeats (question 24).** Words are compared in lower case, without punctuation and with British spellings made American. Every sequence of 10 words that occurs at two or more places is found, and overlapping sequences at the same two places are joined into one repeat. A repeat is reported if it has at least 12 words, if its two places are at least 100 verses apart (about nine pages), and if fewer than half of its 10-word pieces occur in the King James Bible, which removes the book's quotations of Isaiah, Malachi, and the Sermon on the Mount. Each distinct text is reported once, with every place it occurs. It is a *dating formula* if it contains "reign of the judges" or "year of the," a *formula* if its first ten words occur in three or more verses, and otherwise a *two-place repeat*. Each repeat also records whether it contains a narrative connector ("it came to pass," "and thus ended") and the share of its five-word pieces that occur in the King James Bible. Each two-place repeat dictated more than two weeks apart was then read and assigned a class, recorded in the script as `Q24_NOTES`: a distinctive sentence, a member of a phrase family (whose verses the script counts), a paraphrase, or, by the computed rule, a repeat with a connector or at least half its wording from the King James Bible.

**Forward references (question 25).** A search pattern ("hereafter," "an account ... shall be given," "we will return," "ye shall see," and similar phrases) finds candidate verses. Each was read with its context. A verse is catalogued if a narrator promises to tell something later or returns to a thread he left earlier. The others are listed with the reason they were not catalogued: most speak of the future in doctrine or prophecy, or report a character's words. For each catalogued promise, the place where it is kept was found by reading forward.

## 3. Results

### Internal repeats

The rule finds 120 distinct repeats: 43 dating formulas, 27 formulas found in three or more places, and 50 two-place repeats. The longest repeat of any kind is a dating formula of 22 words ("year of the reign of the judges over the people of Nephi, and it came to pass in the commencement of the ...," Alma 8:2, Alma 62:52, and Helaman 11:29). The longest two-place repeat is the vision of God on his throne, 21 words.

Of the 50 two-place repeats, 33 were dictated within two weeks of each other, and 8 were dictated out of printed order, because one place is in 1 Nephi to Words of Mormon. Seventeen were dictated more than two weeks apart. Of these, 8 contain a narrative connector or take at least half their wording from the King James Bible, 7 belong to phrase families found in three or more verses, 1 paraphrases a passage of Matthew, and 1, the vision of God on his throne, is a distinctive sentence. That one is an announced quotation, dictated about 5.4 weeks earlier in Alma 36 than in 1 Nephi 1. The data are in [`q24_repeats.csv`](/documents/challenge_measurements/q24_repeats.csv).

<!-- BEGIN table:q24_far_repeats -->

| Places | Words | Weeks apart in dictation | What the repeated words are |
|---|---|---|---|
| 1 Nephi 1:8; Alma 36:22 | 21 | 5.4 (Alma first) | Lehi's vision of God on his throne, which Alma says he saw "even as our father Lehi saw" |
| Jacob 6:10; Mosiah 3:27 | 17 | 11.6 (Mosiah first) | "lake of fire and brimstone"; "lake of fire and brimstone" is in 9 verses |
| 2 Nephi 9:16; Alma 12:17 | 15 | 8.4 (Alma first) | "lake of fire and brimstone"; "lake of fire and brimstone" is in 9 verses |
| Mosiah 28:17; Ether 1:33 | 15 | 6.6 | "the great tower ... the Lord confounded the language"; "great tower" is in 4 verses |
| 2 Nephi 4:4; Alma 38:1 | 13 | 6.6 (Alma first) | "ye shall prosper in the land"; "prosper in the land" is in 21 verses |
| Alma 2:12; Helaman 1:14 | 13 | 3.8 | "with swords and with cimeters and with bows"; "swords and with cimeters" is in 6 verses |
| 2 Nephi 9:16; Mosiah 3:27 | 12 | 10.3 (Mosiah first) | "lake of fire and brimstone"; "lake of fire and brimstone" is in 9 verses |
| Mosiah 24:21; Alma 36:2 | 12 | 2.4 | "in bondage, and none could deliver them" (Alma recalls his father's bondage); "none could deliver them" is in 3 verses |
| Omni 1:7; 3 Nephi 4:8 | 15 | 5.6 (3 Nephi first) | "deliver them out of the hands of their enemies" |
| 1 Nephi 14:17; 3 Nephi 30:2 | 15 | 2.1 (3 Nephi first) | "house of Israel" |
| 1 Nephi 22:20; 3 Nephi 20:23 | 14 | 3.0 (3 Nephi first) | "will not hear that prophet shall be cut off," after Acts 3:23 |
| Alma 41:11; Mormon 8:31 | 12 | 4.0 | "in the gall of bitterness and in the bonds of iniquity," after Acts 8:23 |
| Alma 8:27; Helaman 13:2 | 12 | 4.0 | "began to preach unto the people" |
| Alma 63:8; Ether 2:25 | 12 | 2.8 | "in the depths of the sea" |
| Mosiah 1:8; Alma 13:31 | 12 | 2.2 | "which are not written in this book" |
| Alma 2:4; Alma 36:9 | 12 | 2.1 | "to destroy the church of God" |
| Mosiah 3:5; 4 Nephi 1:5 | 12 | 7.3 | the blind receiving sight and the deaf hearing, after Matthew 11:5 |

<!-- END table:q24_far_repeats -->

### Forward references

The narrators make 12 promises to tell something later, and Mormon returns 3 times to a thread he has left. One promise is kept at once (Amaleki's "I will speak unto you somewhat concerning Mosiah"). The other 11 are all kept, 7 of them within a week of dictation:

<!-- BEGIN table:q25_promises -->

| Promise | Kept at | Weeks apart in dictation | Pages apart (1830) | Note |
|---|---|---|---|---|
| 1 Nephi 1:17, "I shall make an account of my proceedings" | 1 Nephi 10:1 | 0.3 | 15 | Nephi gives his own account after abridging his father's record. |
| 1 Nephi 19:5, "an account of my making these plates shall be given hereafter" | 2 Nephi 5:31 | 0.5 | 24 | The making of the small plates is told in 2 Nephi 5:28-33. |
| Mosiah 21:35, "an account of their baptism shall be given hereafter" | Mosiah 25:18 | 0.2 | 7 | Alma baptizes Limhi and his people. |
| Mosiah 28:9, "I shall give an account of their proceedings hereafter" | Alma 17:1 | 1.1 | 53 | The mission of the sons of Mosiah, Alma 17-26. |
| Mosiah 28:19, "this account shall be written hereafter" | Ether 1:1 | 6.6 | 325 | The Jaredite record is abridged by Moroni, not Mormon. |
| Alma 35:13, "an account shall be given of their wars hereafter" | Alma 43:3 | 0.4 | 18 | The return names the same year, the eighteenth of the judges. |
| Alma 51:10, "we shall see that his promise which he made was rash" | Alma 51:34 | 0.0 | 2 | Amalickiah, who swore to drink Moroni's blood (Alma 49:27), is killed. |
| Helaman 2:12, "more of this Gadianton shall be spoken hereafter" | Helaman 3:23 | 0.0 | 2 | Gadianton is named again in Helaman 3:23 and his band from Helaman 6:18. |
| Helaman 2:13, "in the end of this book ye shall see that this Gadianton did prove the overthrow" | Mormon 2:27 | 2.3 | 112 | Fulfilled in Mormon's record as a whole (4 Nephi 1:42-46, Mormon 2:27-28), not by the end of the book of Helaman. |
| 3 Nephi 10:19, "an account of his ministry shall be given hereafter" | 3 Nephi 11:1 | 0.0 | 0 |  |
| 3 Nephi 18:37, "I will show unto you hereafter that this record is true" | Moroni 2:3 | 1.7 | 84 | Moroni 2:1-3 gives the words the multitude 'heard not, but the disciples heard'. |

<!-- END table:q25_promises -->

Mormon's promise at 3 Nephi 18:37 is kept by Moroni in Moroni 2:3, 84 pages and 1.7 weeks of dictation later, with the detail that the multitude did not hear the words ("the multitude heard it not, but the disciples heard it"). The 3 returns (Alma 3:13, 22:1, and 47:1) each pick up a thread left a page or less before. The data are in [`q25_forward_references.csv`](/documents/challenge_measurements/q25_forward_references.csv), and the 46 verses the search found, with the reason for leaving out each one not catalogued, are in [`q25_candidates.csv`](/documents/challenge_measurements/q25_candidates.csv).

### Loose ends outside the forward references

In the 1830 edition, Ammon tells Limhi that "king Benjamin had a gift from God, whereby he could interpret such engravings" (Mosiah 21:28), after the text has said that Benjamin died three years into Mosiah's reign (Mosiah 6:5) and that Ammon's expedition left after those three years (Mosiah 7:1). The 1837 edition changed the name to Mosiah. In Ether 4:1, the 1830 edition says that "king Benjamin" kept the brother of Jared's record from the world; Orson Pratt changed it to Mosiah in the 1849 edition, because Mosiah is the king who translated the Jaredite plates (Mosiah 28:11–17). Daniel Sharp and Matthew Bowen, Latter-day Saint scholars, argue that both first readings may be correct: Ammon may have left before Benjamin died or without knowing of his death, and Benjamin may have held and translated the brother of Jared's record, which they distinguish from the twenty-four plates ([Sharp and Bowen 2017](https://rsc.byu.edu/vol-18-no-1-2017/scripture-note-cause-did-king-benjamin-keep-them-king-benjamin-king-mosiah)).

## 4. Conclusions

The book's long word-for-word repeats are almost all formulas: dating formulas, narrative connectors, biblical phrases, and stock phrases that recur in many places. The one long repeat of a distinctive sentence is an announced quotation that was dictated in reverse order, about five weeks apart, which a speaker can reproduce from memory or from the manuscript. Exact quotation across hundreds of printed pages is not what the dictation required, because the passages that are hundreds of pages apart in print were either formulas or dictated within weeks of each other.

The narrators' forward references are kept, as question 25 says, but most are kept within days. Of the four kept more than a week later, three concern the book's large structure (the mission of the sons of Mosiah, the Jaredite record, and the Gadianton robbers), which a composer who planned the book or had told its stories before would carry in mind. One promise is kept exactly across 84 pages and under two weeks of dictation. These measurements show that the tie-ups are of a kind that a single composer working over twelve weeks could make. They do not decide whether the composer was ancient or modern: an ancient editor's tie-ups would look the same.

The two Benjamin readings are loose ends on the plain reading of the text, and the editors who changed them read them so; on Sharp and Bowen's reading they are not.

## 5. Notes

### Choices that fix a result

- The repeat rule (12 or more words, 100 or more verses apart, 10-word pieces mostly absent from the King James Bible) is one choice among many. A shorter minimum or a looser match would find more repeats, mostly more formulas. Repeats that differ by a word are not joined, so a phrase family can appear as several pairs, as "lake of fire and brimstone" does.
- Two weeks of dictation is the line beyond which each repeat is read one by one, and one week is the line for a promise kept soon.
- The classes of the far repeats and the catalogue of forward references rest on reading, recorded in the script (`Q24_NOTES`, `FORWARD`, and `CANDIDATE_REASONS`) so that each judgment can be checked. A phrase family's verses are counted by the script from the phrase named in the table.

### Negative results and corrections

When the page's tables were first generated by the script (27 December 2026), the count of verses with "great tower" came out as 4, not the three the hand-written table had given.

### What this design cannot establish

- The dictation order and dates are estimates. The Mosiah-first order is the consensus reading of the manuscript evidence; the conversion to weeks assumes an even pace, which the dictation did not keep, and the work paused for the move to Fayette.
- The text is the current one. The 1830 text differs in wording in places, which could split or join a few repeats.
- The search pattern finds explicit promises; a promise phrased in another way could be missed, and which verse "keeps" a promise is a judgment, recorded with a note where it is not obvious.
- The measurements show how far apart the tie-ups lie in the dictation. They do not show whether the composer was ancient or modern.

## 6. Reproducing

> **Verified** 2026-12-27 · full run, texts downloaded afresh · 27 s

```bash
bash analysis/challenge_measurements/all.sh
```

`all.sh` runs the two scripts with `uv run` in the analysis's own environment (`analysis/challenge_measurements/pyproject.toml` and `uv.lock`), and then copies the generated tables into this page. The first step downloads the two Project Gutenberg texts into `analysis/coincidence_base_rates/cache/` if they are not there. The scripts use only the Python standard library and give the same output on every run; `outputs.sha256` records the SHA-256 of the two source texts and of every output. The data are in [`static/documents/challenge_measurements/`](https://github.com/faenrandir/a_careful_examination/tree/main/static/documents/challenge_measurements), and the scripts in [`analysis/challenge_measurements/`](https://github.com/faenrandir/a_careful_examination/tree/main/analysis/challenge_measurements).

This page was drafted by an AI model (Claude, Anthropic) at my request on 22 December 2026, which also designed the measurements, wrote the script, and read the forward references, and restructured it under the analysis standard on 27 December 2026. I reviewed the page on 22 December 2026.
