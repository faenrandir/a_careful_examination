+++
title = "Is the Book of Mormon Threaded More Tightly Than Other Long Books? Fifteen Texts Compared"
path = "/book-of-mormon-threading-compared-with-books-of-its-era/"
updated = "2026-12-28"
description = "The narrative threading of the Book of Mormon measured against imitation scripture, novels, chronicles, and a dictated revelation of its era and earlier, on equal-length windows, from a reproducible script."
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
id = "2026-12-28-threading-compared-with-books-of-its-era"
created = 2026-12-28
status = "current"
key_questions = "Do the names of the Book of Mormon recur across the text more, or less, than those of other long books of its era and earlier, including novels, imitation scripture, chronicles, and a dictated revelation?"
key_results = "On the three measures of threading the Book of Mormon falls inside the range of the 15 other texts: it ranks 9th and 10th of 16 on names that span the text and names that return after a long silence, and 13th of 16 on episodes, nearer the episodic end. Novels thread more tightly on average (72.4 percent of names long-range, against 64.5). Its nearest texts on all four measures are Genesis to 2 Kings, 1 Chronicles to Esther, and Josephus."
+++

**In brief.** An [earlier measurement](/book-of-mormon-narrative-threads-and-modularity/) found that the names of the Book of Mormon recur across the text about as often as those of Genesis to 2 Kings. One comparison text leaves an obvious objection: Genesis to 2 Kings is an unusual book to compare with. This page measures the same features in 15 other texts: four works of imitation scripture and pseudo-history from 1809 to 1822 (among them *The Late War* and Spalding's *Manuscript Story*), seven novels from 1814 to 1837 (Scott, Austen, Cooper, and Dickens), and three long chronicles and a dictated revelation (Josephus, 1 Chronicles to Esther, and Andrew Jackson Davis's trance-dictated *Principles of Nature*). Every text is cut the same way and measured on windows of 35,000 words, so that length does not decide the result. On the three measures of threading the Book of Mormon falls inside the range of the other texts, near the middle on two and toward the episodic end on the third. Novels thread more tightly than it does. Its nearest neighbours are the biblical chronicles and Josephus.

## 1. Question

Questions 16, 22, and 25 of the [New Book of Mormon Challenge](/new-bom-challenge/) say that the Book of Mormon's parts fit together too well for a dictated composition. The [earlier analysis](/book-of-mormon-narrative-threads-and-modularity/) tested one part of that claim, how far the book's names recur after they are introduced, against Genesis to 2 Kings, and found the two texts alike. This page asks whether that result holds against a wider set of long books: where, among books of its era and earlier, does the Book of Mormon fall in how tightly its names are threaded?

The comparison texts are chosen by kind of text, because kind matters. A novel with a small cast keeps its characters in view from beginning to end almost by necessity, while a chronicle that runs through generations introduces people who die and are not mentioned again. The Book of Mormon is itself a composite of chronicle, sermon, prophecy, and war narrative. If its threading were extraordinary, it would stand outside the range of every kind of text; if it is ordinary, it will fall inside the range and nearest the texts it most resembles in kind.

## 2. Methods

A script downloads the comparison texts, cuts each to its main text by one procedure, and measures the threading of its proper names with the measures and the name rule of the [earlier analysis](/book-of-mormon-narrative-threads-and-modularity/), imported from its script. Every text, including the Book of Mormon and the Bible, is divided into units of consecutive sentences of at least 40 words, and is measured on non-overlapping windows of 35,000 words spread evenly over it, so that a text's length does not change its measures. A text's value on each measure is the mean over its windows. A second set of windows of 100,000 words is reported for the texts long enough to have one. A second script draws the figure.

1. `analysis/threading_comparison/fetch_texts.py` downloads the comparison texts from Project Gutenberg or the Internet Archive and writes them to `cache/` (for example `cache/late_war.txt`).
2. `analysis/threading_comparison/compare.py` cleans each text, divides it into units, measures each window, and writes [`texts.csv`](/documents/threading_comparison/texts.csv), [`windows.csv`](/documents/threading_comparison/windows.csv), [`stats.json`](/documents/threading_comparison/stats.json), the tables in `tables/`, and `outputs.sha256`.
3. `analysis/threading_comparison/figures.py` reads `stats.json` and `windows.csv` and writes `fig1_measures.svg` and `figures.sha256`.

**Texts.** The comparison texts, with their sources, are listed in `texts.csv`. Project Gutenberg's plain texts are used where Gutenberg has the work. Five works are not on Gutenberg and are read from the Internet Archive's optical character recognition (OCR) of an early edition: *The Late War* (Gilbert J. Hunt, 1816), *The First Book of Napoleon* (1809), *Chronicles of Eri* (Roger O'Connor, 1822, both volumes), Solomon Spalding's *Manuscript Story* (written about 1812, in the edition of 1885), and Davis's *Principles of Nature* (1847). Davis dictated it in a trance state as 157 lectures to his scribe, William Fishbough, from 28 November 1845 to 25 January 1847; the "address to the world" that opens the book was dictated last ([the scribe's introduction, 1847](https://archive.org/details/principlesofnatu00davi)). It is the nearest available case of a long text dictated as revelation. 1 Chronicles to Esther and Genesis to 2 Kings come from the King James Version.

**Cleaning.** Each text is cut between a start line and an end line set by hand, which removes title pages, tables of contents, prefaces by editors, and the notes Scott and O'Connor appended. Notes inside the main text (O'Connor's notes after each chapter, Irving's footnotes) are removed, as are running heads, page numbers, and chapter headings, and words broken across lines in the OCR are rejoined. The share of each text's lower-case words that occur in none of the clean texts measures what OCR errors remain.

**Names.** A proper name is a word capitalized wherever it occurs and never written in lower case, the rule of the earlier analysis. Three additions are needed for the novels and are applied to every text: titles (Mr, Mrs, Miss, Sir), the names of days and months, and words for the deity are left out, and a word must occur at least once where it does not begin a sentence.

**Measures.** For each name mentioned in three or more units of a window: its span from first to last mention, whether it falls silent for more than a quarter of the window and then returns, whether its first mention says what it is (a word of kinship, office, people, or place, or a naming formula, nearby in the same sentence), and the number of separate runs of 2,000-word blocks in which it occurs, against 1,000 shuffles of the blocks. The first three are given as the percentage of the window's names; the fourth as the ratio of the observed runs to the mean of the shuffles, which is lower for a text built of self-contained episodes.

**Nearest texts.** Each measure is standardized across the texts (its mean subtracted and the result divided by its standard deviation), and the distance between two texts is the Euclidean distance over the four standardized measures.

## 3. Results

### The measures for every text

<!-- BEGIN table:texts_40k -->

| Text | Group | Year | Windows | Long-range names (%) | Silent a quarter, then back (%) | Said what it is at first mention (%) | Episodes, share of shuffled |
|---|---|---|---|---|---|---|---|
| **The Book of Mormon** | The Book of Mormon | 1830 | 7 | 64.5 | 39.2 | 80.7 | 0.75 |
| Genesis to 2 Kings (KJV) | Genesis to 2 Kings | 1611 | 8 | 60.2 | 30.7 | 85.9 | 0.78 |
| The Late War (Hunt) | Imitation scripture and pseudo-history | 1816 | 1 | 68.2 | 43.2 | 57.6 | 0.87 |
| Chronicles of Eri (O'Connor) | Imitation scripture and pseudo-history | 1822 | 4 | 50.8 | 22.6 | 70.6 | 0.72 |
| Knickerbocker's History of New York (Irving) | Imitation scripture and pseudo-history | 1809 | 3 | 61.5 | 34.4 | 37.4 | 0.80 |
| Manuscript Story (Spalding) | Imitation scripture and pseudo-history | 1812 | 1 | 48.9 | 12.8 | 44.7 | 0.61 |
| Waverley (Scott) | Novels | 1814 | 4 | 77.3 | 47.7 | 30.4 | 0.83 |
| Emma (Austen) | Novels | 1815 | 4 | 80.0 | 45.8 | 23.5 | 0.86 |
| The Heart of Mid-Lothian (Scott) | Novels | 1818 | 6 | 65.8 | 40.1 | 30.4 | 0.79 |
| Ivanhoe (Scott) | Novels | 1819 | 5 | 70.5 | 42.5 | 31.4 | 0.81 |
| The Pioneers (Cooper) | Novels | 1823 | 4 | 80.6 | 50.9 | 29.1 | 0.81 |
| The Last of the Mohicans (Cooper) | Novels | 1826 | 4 | 84.2 | 42.4 | 32.1 | 0.80 |
| The Pickwick Papers (Dickens) | Novels | 1837 | 8 | 48.4 | 26.9 | 21.8 | 0.68 |
| The Wars of the Jews (Josephus, tr. Whiston) | Chronicles and a dictated revelation | 1737 | 6 | 64.4 | 40.0 | 54.1 | 0.81 |
| 1 Chronicles to Esther (KJV) | Chronicles and a dictated revelation | 1611 | 2 | 67.0 | 43.6 | 83.3 | 0.81 |
| The Principles of Nature (A. J. Davis, dictated) | Chronicles and a dictated revelation | 1847 | 4 | 57.9 | 34.3 | 24.4 | 0.75 |

<!-- END table:texts_40k -->

*Table 1. The four measures for each text, as the mean over its windows of 35,000 words. "Long-range" names span more than a quarter of the window. The year is that of first publication (for Spalding, of writing; for Josephus, of Whiston's translation).*

*The First Book of Napoleon* has 19,925 words after cleaning, too few for one window, and only 8 names occur in three or more units of the whole text, so it is left out of the comparison. The remaining 16 texts give the ranks below.

<!-- BEGIN table:ranks -->

| Measure | Rank of the Book of Mormon (1 = highest) | Texts | Range of the other texts | Book of Mormon |
|---|---|---|---|---|
| Long-range names (%) | 9 | 16 | 48.4–84.2 | 64.5 |
| Silent a quarter, then back (%) | 10 | 16 | 12.8–50.9 | 39.2 |
| Said what it is at first mention (%) | 3 | 16 | 21.8–85.9 | 80.7 |
| Episodes, share of shuffled | 13 | 16 | 0.61–0.87 | 0.75 |

<!-- END table:ranks -->

*Table 2. The rank of the Book of Mormon among the 16 texts on each measure, and the range of the other 15.*

On every measure the Book of Mormon lies inside the range of the other texts. On the share of names that span the window (64.5 percent) and the share that fall silent and return (39.2 percent) it lies at the median of the other texts (65.8 and 40.1 percent). On episodes it is at 0.75 of the shuffled runs, against a median of 0.80 for the others, so it is somewhat more episodic than most: of the 15 other texts only Spalding's *Manuscript Story* (0.61), *The Pickwick Papers* (0.68), and *Chronicles of Eri* (0.72) are more so. On whether the first mention says what a name is, it ranks third (80.7 percent), with Genesis to 2 Kings (85.9) and 1 Chronicles to Esther (83.3).

![Four panels side by side, one for each measure, with one row for each of the sixteen texts grouped as the Book of Mormon, Genesis to 2 Kings, imitation scripture and pseudo-history, chronicles and a dictated revelation, and novels. In each row a dot marks the text's mean over its windows and a line runs from its lowest to its highest window. The Book of Mormon, in blue, lies inside the spread of the grey rows in every panel: near the middle for long-range names and for names that fall silent and return, near the high end with the biblical texts for first mentions that say what a name is, and slightly left of most rows for episodes.](/documents/threading_comparison/fig1_measures.svg)

*Figure 1. The four measures for every text. Dots mark each text's mean over its windows of 35,000 words, and lines run from its lowest to its highest window; texts with one window have no line. The dashed line marks the Book of Mormon.*

### Kinds of text

The novels thread more tightly than the Book of Mormon. Their mean share of long-range names is 72.4 percent and their mean share of names that return after a long silence is 42.3 percent, against 64.5 and 39.2 for the Book of Mormon. Only *The Pickwick Papers*, which Dickens wrote in monthly parts as it was published, falls below the Book of Mormon on both. The four works of imitation scripture and pseudo-history average 57.4 percent long-range and 28.2 percent returning; the three chronicles and the dictated revelation, 63.1 and 39.3 percent.

The measure of whether a first mention says what a name is follows the kind of text, not its threading. The texts in biblical style introduce people by formula ("the son of," "the king of," "whose name was"), and all of them score high: the Book of Mormon 80.7, Genesis to 2 Kings 85.9, 1 Chronicles to Esther 83.3, and *Chronicles of Eri* 70.6 percent. The novels introduce their characters through dialogue and description, which the formula does not catch, and score between 21.8 and 32.1 percent.

### Nearest texts

Over all four measures, the texts nearest the Book of Mormon are Genesis to 2 Kings (distance 1.11), 1 Chronicles to Esther (1.13), and *The Wars of the Jews* (1.56). Leaving out the first-mention measure, which follows the style of introduction, the nearest are *The Heart of Mid-Lothian* (0.61), Davis's dictated *Principles of Nature* (0.8), *Knickerbocker's History* (0.94), and Josephus (0.98).

### The parts of the Book of Mormon

<!-- BEGIN table:bom_windows -->

| Window | Books covered | Long-range names (%) | Silent a quarter, then back (%) | Said what it is (%) | Episodes, share of shuffled |
|---|---|---|---|---|---|
| 1 | 1 Nephi 1:1 to 2 Nephi 9:23 | 79.4 | 61.8 | 70.6 | 0.79 |
| 2 | 2 Nephi 13:23 to Mosiah 5:2 | 41.9 | 20.9 | 69.8 | 0.72 |
| 3 | Mosiah 9:5 to Alma 10:23 | 68.6 | 40.0 | 77.1 | 0.76 |
| 4 | Alma 13:2 to Alma 40:5 | 68.9 | 33.3 | 84.4 | 0.71 |
| 5 | Alma 43:21 to Helaman 5:27 | 55.3 | 31.9 | 91.5 | 0.76 |
| 6 | Helaman 7:26 to 3 Nephi 24:8 | 69.2 | 38.5 | 80.8 | 0.72 |
| 7 | 3 Nephi 28:34 to Moroni 10:34 | 62.7 | 46.3 | 88.1 | 0.83 |

<!-- END table:bom_windows -->

*Table 3. The Book of Mormon read by verse, in its seven windows of 35,000 words, with the verses each covers. Windows overlap slightly where the text does not divide evenly.*

The parts of the book differ about as much among themselves as the other texts differ from one another. The first window (1 Nephi 1 to 2 Nephi 9), which follows one family, threads like a novel: 79.4 percent of its names span it. The second (2 Nephi 13 to Mosiah 5), mostly quotation of Isaiah and sermons, has 41.9 percent, below every other text's mean. That spread across the book's own windows is about as wide as the spread of the other texts' means (48.4 to 84.2 percent). Read by verse instead of in sentence units, the whole book gives nearly the same values (63.7 percent long-range, 39.0 percent returning, 0.76 of the shuffled runs), as does Genesis to 2 Kings (57.4, 29.6, and 0.78).

### Longer windows

On windows of 100,000 words, which 13 of the texts are long enough to have, the order is much the same (`tables/texts_100k.md` in the results folder). The Book of Mormon has 48.5 percent long-range names, Genesis to 2 Kings 37.6, the novels 46.6 to 95.9, and Josephus 72.5.

## 4. Conclusions

* **The Book of Mormon's threading is ordinary among long books.** On each measure it falls inside the range of fifteen texts that include novels, imitation scripture, chronicles, and a dictated revelation, and near the middle on two of the three measures of threading. Nothing in these measures sets it apart from books that no one regards as extraordinary.
* **It threads less tightly than the period's novels.** Scott, Austen, and Cooper keep more of their names in view across a window than the Book of Mormon does. This is what the kinds of text predict: a novel follows a small cast, while the Book of Mormon, like a chronicle, moves through generations and campaigns. A claim that the book is integrated beyond the ability of its era's writers finds no support here, because the writers of its era's novels produced tighter threading by this measure.
* **It is closest to chronicles.** Its nearest texts are the biblical chronicles and Josephus, and without the measure of introductions, a Scott novel, Irving's mock history, and Davis's dictated revelation. Davis dictated *The Principles of Nature* as revelation, in sittings recorded by a scribe, as the Book of Mormon was dictated, and the two texts thread alike.
* **The book's parts behave like different kinds of text.** Its opening, which follows one family, threads like a novel, and the stretch of Isaiah and sermons that follows threads less than any other text's average. A single figure for the whole book hides that variation, which is about as wide as the variation among the other texts.

## 5. Notes

### Choices that fix a result

The window of 35,000 words, the unit of at least 40 words, and the threshold of three mentions fix the numbers. The window is the largest that admits *The Late War* and Spalding's *Manuscript Story*; the longer windows of 100,000 words give the same order for the texts long enough to have them. The units equalize how often a name can be counted in a passage: the verses of the Book of Mormon and the Bible average about 40 words, and the sentence units give the Book of Mormon nearly the same values as its verses do. The name rule's additions (titles, days and months, the deity, and the sentence-start test) were needed to keep words such as "Mr" and "Monday" out of the novels; they are applied to every text.

### Confounds and controls

Kind of text is the main confound, and the design meets it by including several of each kind and reporting them separately. OCR errors in the five scanned texts split some names into variants, which would lower their counts and so shorten their spans. The OCR error rate (the share of lower-case words found in no clean text) is at most 5.47 percent, for Spalding, whose own spelling is irregular, against at most 3.19 percent for the clean texts, which include Dickens's dialect. The scanned texts do not cluster at either end of any measure. *The Late War* and Spalding's *Manuscript Story* have one window each, so their values have no spread.

### What this design cannot establish

The measures count proper names. They say nothing about consistency of doctrine, of chronology, or of detail, which the [earlier analysis](/book-of-mormon-narrative-threads-and-modularity/) discusses, and nothing about whether a name is used consistently each time it recurs. A name rule that sees words cannot tell apart several people who share a name. The comparison texts are those available as free full texts, not a random sample of the era's books.

## 6. Reproducing

> **Verified** 2026-12-28 · full run, texts downloaded afresh, rerun byte-identical · 40 s

```bash
bash analysis/threading_comparison/all.sh
```

`all.sh` runs the three scripts with `uv run` in the analysis's own environment (`analysis/threading_comparison/pyproject.toml` and `uv.lock`), and then copies the generated tables into this page. The first script downloads the comparison texts into `analysis/threading_comparison/cache/`, which is not committed; the Book of Mormon and the Bible come from the cache of the name base-rate analysis. The scripts give the same output on every run; `outputs.sha256` and `figures.sha256` record the SHA-256 of every source text and every output.

This page was drafted by an AI model (Claude, Anthropic) at my request on 28 December 2026, which also chose the comparison texts, wrote the scripts, and set the cleaning rules. It has not yet been reviewed.
