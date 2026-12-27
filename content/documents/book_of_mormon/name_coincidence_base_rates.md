+++
title = "How Often Do Book of Mormon Names Match by Chance? Base Rates for Nahom, Jershon, and the Egyptian Names"
path = "/base-rates-for-book-of-mormon-name-coincidences/"
updated = "2026-12-27"
description = "Three arguments for the Book of Mormon's antiquity rest on a name matching something outside the text. This page measures how often the book's other names produce matches of the same kind, with reproducible scripts and public data."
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
id = "2026-12-21-name-coincidence-base-rates"
created = 2026-12-21
status = "current"
key_questions = "How often do the Book of Mormon's names produce, by chance, the kinds of match offered for Nahom, Jershon, and the Egyptian names?"
key_results = "Of the 73 names with three consonants, 67 (92%) match a place name within 150 km of Nihm. Of 148 names, 18 (12.2%) have a Hebrew-root pun near them, against 10.4% with the verses shuffled. 7.1% of the names have the skeleton of an Egyptian person's name, against 8.3% of Oahspe's invented names."

+++

**In brief.** Three arguments for the Book of Mormon's antiquity rest on a name that matches something outside the text: Nahom matches the tribal name NHM in Yemen, Jershon matches a Hebrew root meaning "to inherit," and names such as Paanchi and Korihor resemble Egyptian names. An argument of this kind needs a base rate: how often the book's other names produce a match of the same kind. This page measures it for each argument, applying the same rule to every name. Of the 73 names with three consonants, as NHM has, 67 (92%) match a place name within 150 km of the Nihm region, and NHM has fewer matching places than half of them. Of 148 names tested against Hebrew roots, 18 (12.2%) have a "pun," a meaning of a fitting root in the surrounding verses; Jershon and Nahom are among them. When the names' verses are shuffled among the names, 10.4% have one (95% of shuffles fall between 6.8% and 14.2%). Seven percent of the book's names have the consonant skeleton of an ancient Egyptian person's name, against 8% of the invented names in Oahspe (1882), a nineteenth-century scripture, and 11% of names generated at random from the Book of Mormon's own letter patterns. Each correspondence is of a kind that chance supplies often. The tests do not measure the other evidence these arguments use, such as the date of the inscriptions that bear the name NHM.

## 1. Question

**Nahom.** The Book of Mormon names "the place which was called Nahom," where Ishmael was buried on the journey through Arabia ([1 Nephi 16:34](https://www.churchofjesuschrist.org/study/scriptures/bofm/1-ne/16?lang=eng&id=p34#p34)). Altars from the Barʾan temple near Marib in Yemen, dated to the seventh or sixth century BC, carry the tribal name NHM, and a district called Nihm lies northeast of Sanaa. Believing scholars regard this as the strongest archaeological evidence for the book ([Aston 2001](https://scholarsarchive.byu.edu/jbms/vol10/iss2/9); [the evidence and the replies, on this site](/nhm-nahom-resources/)).

**Jershon.** The Nephites gave "the land of Jershon … unto our brethren for an inheritance" ([Alma 27:22](https://www.churchofjesuschrist.org/study/scriptures/bofm/alma/27?lang=eng&id=p22#p22)). Stephen Ricks and Matthew Bowen derive the name from the Hebrew root *yrš*, "to take possession of" or "to inherit," and read the verse as a pun ([KnoWhy](https://knowhy.bookofmormoncentral.org/knowhy/why-was-jershon-called-a-land-of-inheritance)).

**Egyptian names.** Hugh Nibley compared Korihor with Herihor, Paanchi with Piankhi, Pahoran with Pa-her-an, and Pacumeni with Pakamen, among others ([the comparisons and the alternatives, on this site](/response-to-light-and-truth-letter-linguistic-evidence/#names-in-the-book-of-mormon)).

Each argument says that a correspondence would be improbable if the book were a nineteenth-century composition. The New Book of Mormon Challenge asks about all three (questions [34](/new-bom-challenge/q34/), [35](/new-bom-challenge/q35/), and [36](/new-bom-challenge/q36/)), and its author has criticized answers that call such correspondences coincidences without measuring them ([the coincidence ledger](/new-bom-challenge/coincidences/)). The way to measure a coincidence of this kind is to ask the same question of every name in the book and count how often the answer is yes.

The question here is how often the book's names produce, by chance, the kind of match each argument offers.

## 2. Methods

All data are public. A first script downloads each source, records its SHA-256, and writes small extracts: the book's names and their verses, place-name words for three Arabian countries, Hebrew primitive roots, and the names of ancient Egyptian persons. A second script applies the same rule to every name for each of the three arguments, compares the book's rate with a chance or control rate, and draws the figures. Random draws use fixed seeds, so every number repeats exactly.

1. `analysis/coincidence_base_rates/fetch.py` downloads the sources into a cache that is not committed and writes the extracts `bom_names.csv`, `bom_windows.csv`, `bom_stem_verses.csv`, `bom_verse_stems.csv`, `bom_lands.csv`, `kjv_names.csv`, `oahspe_names.csv`, `geonames_tokens.tsv`, `strongs_roots.csv`, and `egyptian_names.csv`, with each download's address, date, and SHA-256 in `sources.toml`.
2. `analysis/coincidence_base_rates/analyze.py` reads only the extracts and writes [`stats.json`](/documents/coincidence_base_rates/stats.json), the three figures (`fig1_nahom.svg`, `fig2_jershon.svg`, `fig3_egyptian.svg`), the summary table `tables/summary.md`, and `figures.sha256`.

| Source | Used for |
|---|---|
| The Book of Mormon ([Project Gutenberg #17](https://www.gutenberg.org/ebooks/17)), 6,604 verses | The names and their verses |
| The King James Bible ([Project Gutenberg #10](https://www.gutenberg.org/ebooks/10)) | Excluding names found in the Bible |
| [GeoNames](https://www.geonames.org/) place names for Yemen, Oman, and Saudi Arabia (141,600 places, CC BY 4.0) | Nahom |
| Strong's Hebrew dictionary, [Open Scriptures edition](https://github.com/openscriptures/strongs) (1,395 entries marked "a primitive root," CC BY-SA) | Jershon |
| Wikidata: every person who was a citizen of ancient Egypt, held the office of pharaoh, or has a name recorded in Egyptian (745 people) | Egyptian names |
| Oahspe (1882 text, Internet Archive OCR) | A control set of invented names |

**The names.** A Book of Mormon name, here, is a capitalized word that never appears in lower case in the book and appears nowhere in the King James Bible. Gentilic forms (*Nephite*, *Lamanitish*) are dropped when their stem is a name, and three capitalized English words that the rule lets through (*Savior*, *Imagining*, *Deniest*) are removed. The rule gives 173 names. Earlier counts of about 188 non-biblical names include gentilic forms and names that the King James Bible spells differently.

**Consonant skeletons.** Two of the tests compare names by their consonants, as Semitic writing does. A skeleton drops vowels, *w*, *y*, and the Arabic *ʿayn* and *hamza*, and treats as one consonant the sounds that transliteration or the arguments themselves treat as one: *h* with its Arabic and Hebrew counterparts, *k* with *c*, *q*, *ch*, and *kh*, *s* with *z* and *sh*, *t* with *th*, *b* with *v*, and *g* with *j*. Repeated consonants count once. *Nahom* and *Nihm* both have the skeleton NHM, and *Jershon* and *Gershon* both have GRSN.

**Nahom test.** For each Book of Mormon name whose skeleton has exactly three consonants, count the places within 150 km of the centre of the Nihm district (GeoNames, 15.75° N, 44.57° E) whose names, in any Latin-script form GeoNames records, contain a word with the same skeleton. Compare with skeletons drawn at random from the consonant frequencies of the book's names.

**Jershon test.** For each name, map its first three consonants to the Hebrew letters they could represent (for example *j* to *y* or *g*, and *s* to *s*, *š*, *ṣ*, or *z*) and find the primitive roots in Strong's dictionary that fit. A name has a "pun" when a word from one of those roots' English definitions occurs in a verse where the name occurs or in the verse on either side. To count only distinctive words, as "inherit" is, a definition word counts only if it occurs in no more verses than "inherit" (82 of the 6,604 verses, counting words by their first five letters). The comparison shuffles the names' verses among the names 2,000 times, keeping each name's fitting roots, and repeats the count.

**Egyptian test.** A name resembles an Egyptian name when its skeleton (of at least three consonants) is the same as the skeleton of a word in the English name or alias of an ancient Egyptian person in Wikidata, or, under a looser rule, differs from it by one consonant. The same test is applied to two control sets: the 372 invented names of Oahspe, a scripture that John Ballou Newbrough published in 1882 as written under the direction of angels, after the names it borrows from real people, places, and deities (Osiris, Thoth, Zarathustra) are removed; and 2,000 names generated at random from the letter sequences of the Book of Mormon's own names. Because short skeletons match more easily, the control rates are reweighted to the Book of Mormon's mix of skeleton lengths.

## 3. Results

### Nahom

<figure><img src="{{ get_url(path="/documents/coincidence_base_rates/fig1_nahom.svg") }}" alt="A bar chart of the 73 Book of Mormon names with three-consonant skeletons, grouped by how many places within 150 km of Nihm have a name word with the same skeleton: 6 names have none, 10 have 1 to 9, 23 have 10 to 49, 27 have 50 to 99, and 7 have 100 or more. The 10 to 49 bar is highlighted as containing Nahom, with 34 places."><figcaption><b>Figure 1.</b> The 73 Book of Mormon names whose consonant skeleton has three consonants, by the number of places within 150 km of the Nihm district whose names contain a word with the same skeleton. Nahom (NHM, 34 places) falls in the highlighted bar. Data: <code>geonames_tokens.tsv</code>, <code>bom_names.csv</code>; numbers in <code>stats.json</code>.</figcaption></figure>

Of the 73 names, 67 (92%) match at least one place within 150 km of Nihm, and 71 (97%) match a place somewhere in Yemen. NHM matches 34 places near Nihm; the median for the 73 names is 38, and 37 names have more matches than NHM. Random three-consonant skeletons match a place near Nihm 75% of the time. Sariah (SRH) matches 334 places, Shilom and Shelem (SLM, the root of *salaam*) 174, and Mosiah (MSH) 121.

### Jershon

<figure><img src="{{ get_url(path="/documents/coincidence_base_rates/fig2_jershon.svg") }}" alt="Two horizontal bars. Names in their own verses: 12.2% have a Hebrew-root pun nearby. Names with verses shuffled at random: 10.4%, with a range bar from 6.8% to 14.2% covering 95% of shuffles; the 12.2% value lies inside that range."><figcaption><b>Figure 2.</b> The share of the 148 testable Book of Mormon names that have a Hebrew-root "pun" in their own verses or the verse on either side, and the same share when each name is given another name's verses at random (mean and the range covering 95% of 2,000 shuffles). Data: <code>strongs_roots.csv</code>, <code>bom_windows.csv</code>, <code>bom_stem_verses.csv</code>; numbers in <code>stats.json</code>.</figcaption></figure>

Of 148 names with at least three consonants, 72 fit at least one primitive root, and 18 (12.2%) have a pun by this rule. The method finds the two puns believing scholars propose: Jershon with *yārash* ("inherit") and Nahom with *nāham* (whose King James renderings include "mourn"). It also finds, among others, Amalickiah with *mālak* ("reign") near "queen," Helaman with *hālam* ("beat," "break") near those words, Shilom with *shālam* ("be safe," "prosper") near "prosper," and Zarahemla with *zārāh* ("scatter") near "scatter." With the verses shuffled, 10.4% of names have a pun on average, and 22% of shuffles give a share at least as high as the real one.

*The pun test with "possess."* Setting the frequency threshold by "possess" (143 verses) instead of "inherit" lets more definition words count. Then 22 of the 148 names (14.9%) have a pun, against 12.8% with the verses shuffled (95% of shuffles between 8.8% and 16.9%), and 21% of shuffles give a share at least as high as the real one.

*Jershon among the lands.* The book names 26 lands whose names are not capitalized words of the King James Bible ("the land of Jershon," "the land Bountiful"), in 293 verses. "Inherit" or "inheritance" occurs in 3 of the 17 verses that name Jershon as a land, against 9 of the 276 verses that name the other 25 lands (3.3%); the binomial chance of 3 or more is 0.017. Counting the verse on either side, the figures are 5 of 17 against 5.4% (0.002), and Jershon ranks first among the 12 lands named in at least five verses. With "possess" counted as well, Jershon is not unusual: 5 of 17 against 15.2% in the same verse (0.10), and 7 of 17 against 28.3% with the verse on either side (0.18), second among the 12. The "inherit" verses are Alma 27:22–24 and Alma 35:13–14, the two scenes in which land in Jershon is given to people who have left their own land: the Lamanite converts, and then the Zoramite converts, who "were driven out of their land; but they have lands for their inheritance in the land of Jershon" ([Alma 35:14](https://www.churchofjesuschrist.org/study/scriptures/bofm/alma/35?lang=eng&id=p14#p14)).

*The strongest pun in the book.* The land test was chosen knowing that the claim concerns Jershon, so its chance figures overstate the surprise: believing scholars proposed the pun after reading the verse. A fair test asks how strong the strongest pun among all the names is when nothing links names to verses. For each name and each definition word of each fitting root, count the name's verses whose window (the verse and the one on either side) contains the word, and compute the binomial chance of so many given the word's share of all windows; a name's pun strength is its smallest chance. Jershon's pun ("inherit" in 6 of its 20 windows, against 3.5% of all windows; chance 0.00005) is the second strongest in the book, after Korihor with *qārāh* ("light upon," "speed") near "speedily" in Alma 30:57. In 56% of 2,000 shuffles of the names' verses, the strongest pun is at least as strong as Jershon's (66% with the "possess" threshold).

*Names one letter from a biblical name.* Of the book's 173 names, 57 (33%) differ by one letter (one substitution, insertion, or deletion) from a proper name in the King James Bible, against 105 of the 372 invented names of Oahspe (28%). Short names account for most of both: among names of five letters the shares are 64% and 18%, of six letters 27% and 6%, and of seven or more 6.5% (5 of 77) and 1% (1 of 102). The five long names are Amaleki (Amalek), Antipus (Antipas), Chemish (Chemosh), Heshlon (Heshbon), and Jershon (Gershon). Oahspe's one is Jehovih, its name for God, one letter from Jehovah.

### Egyptian names

<figure><img src="{{ get_url(path="/documents/coincidence_base_rates/fig3_egyptian.svg") }}" alt="Grouped bars for two rules. Same consonant skeleton: Book of Mormon names 7%, Oahspe invented names 8%, names generated from Book of Mormon letter patterns 11%. Skeleton within one consonant: 72%, 68%, and 68%."><figcaption><b>Figure 3.</b> The share of names that resemble the name of an ancient Egyptian person in Wikidata, for the Book of Mormon's names (141 with at least three consonants), the invented names of Oahspe (169), and 2,000 names generated from the Book of Mormon's letter patterns (1,765), under two rules. The control shares are reweighted to the Book of Mormon's mix of skeleton lengths. Data: <code>egyptian_names.csv</code>, <code>oahspe_names.csv</code>, <code>bom_names.csv</code>; numbers in <code>stats.json</code>.</figcaption></figure>

Ten Book of Mormon names (7.1%) have the skeleton of an Egyptian name: Paanchi (Piankhi), Chemish (Kamose), Himni (Hemiunu), Manti (Manetho), Nehor (Neheri), Shemnon (Siamun), Zenock (Shoshenq), Shared (Saurid), and Comnor and Kimnor (Achamonrau). Under the looser rule, 102 (72%) resemble one, Korihor (Herihor) and Pacumeni (Penamon) among them. Oahspe's invented names match at 8.3% and 68%, and the generated names at 11.4% and 68%. Pahoran matches no name in the list; Nibley's comparison, Pa-her-an, is not among Wikidata's names.

### The three tests together

<!-- BEGIN table:summary -->

| Argument | Book of Mormon rate | Chance or control rate |
|---|---|---|
| A three-consonant name matches a place within 150 km of Nihm | 92% of names (67 of 73) | 75% of random skeletons |
| A name has a Hebrew-root pun in its surrounding verses | 12.2% of names (18 of 148) | 10.4% with verses shuffled (95% range 6.8–14.2%) |
| A name has the skeleton of an Egyptian person's name | 7.1% (10 of 141) | 8.3% Oahspe; 11.4% generated names |

<!-- END table:summary -->

## 4. Conclusions

**Nahom.** If the Book of Mormon had named the burial place with almost any other of its three-consonant names, a place with that skeleton would exist in the same region today. The test cannot hold *h* and *ḥ* apart, because most GeoNames transliterations do not; that is the latitude the Nahom argument itself takes, since the inscribed name has *h* and the Hebrew root for "mourn" has *ḥ* (question [35](/new-bom-challenge/q35/)). What the test does not measure is the evidence beyond the consonants: that NHM is attested as a tribal name on altars from about Lehi's time, and that the text's turn "nearly eastward" from Nahom ([1 Nephi 17:1](https://www.churchofjesuschrist.org/study/scriptures/bofm/1-ne/17?lang=eng&id=p1#p1)) fits a route from that region to the coast of Oman. Modern place names are not ancient tribal names, and the rate at which a three-consonant name is attested in pre-Islamic inscriptions of the region is not measured here.

**Jershon.** Puns of the Jershon kind turn up for about one name in ten whatever verses the name stands in, because Hebrew roots are short, many English words gloss them, and the Book of Mormon's vocabulary is repetitive. The book has about three more than the shuffles predict, which is within the range of chance. The test cannot show that no name was chosen for its meaning, and an author who knew the meanings of biblical names could produce a few such puns; it shows that the existence of puns is not evidence of Hebrew authorship. Jershon's verses do use "inherit" more than other lands' verses, which the first test could not show. The excess sits in the two scenes where the story gives land away, and the pun is no stronger than the strongest one chance produces among the book's names in about half of shuffles. Long names one letter from a biblical name are rarer among Oahspe's invented names (1 of 102, and that one is Newbrough's adaptation of Jehovah) than among the book's (5 of 77), a difference chance would produce about one time in twenty (Fisher's exact test, one-sided, p = 0.054). That favours Jershon as a modified biblical name over an invention from nothing, though not strongly; the test cannot distinguish a nineteenth-century author changing Gershon from an ancient author forming a Hebrew name, since either would produce names close to biblical ones.

**Egyptian names.** Book of Mormon names resemble Egyptian names no more often than names invented by another nineteenth-century writer, or names made at random from the Book of Mormon's own sounds. Resemblances like Paanchi and Piankhi are what a large set of names produces against a large set of Egyptian names. This test does not address the argument from the cluster of *pa-* names in Helaman 1; question [34](/new-bom-challenge/q34/) discusses it.

In all three tests the correspondence the argument offers is a common one. NHM is an ordinary three-consonant skeleton in Yemen, Jershon's pun is one of eighteen of its kind, and the Egyptian resemblances occur as often in invented names. Where an argument also rests on other evidence (for Nahom, the date of the altars and the eastward turn), that evidence has to carry the argument, because the name match alone is expected.

## 5. Notes

### Choices that fix a result

Another skeleton rule, radius, frequency threshold, or set of Egyptian names would give other rates. The rules are applied to every name alike, which is what a base rate needs.

### Negative results and corrections

- Two were revised after the first results, to bring the tests closer to the arguments: the Nahom test first counted places anywhere in Yemen (97% of names matched), and the Egyptian test first compared unweighted rates and treated the looser rule as the main one (7.1% for the Book of Mormon, 9.5% for Oahspe, and 7.5% for generated names under the exact rule). Neither revision changed the conclusion.
- The first extracts missed 4 Nephi and six verses whose numbers stand mid-line in the Gutenberg text (6,549 of the 6,604 verses); this was corrected on 22 December 2026, which changed the Jershon pun count from 20 to 18 names and left the other results unchanged or changed in the last digit.
- Until 24 December 2026 the list of biblical names missed the few names the King James Bible prints only in capitals, Jehovah and Jah among them, and this page reported 103 Oahspe names one letter from a biblical name and none of 102 long ones.

### What this design cannot establish

- **Modern place names.** GeoNames records names in use now, with many spellings, and some are duplicates. The test measures how common a skeleton is in the region's names, not whether a tribe of that name existed in the sixth century BC.
- **Strong's dictionary** is a nineteenth-century work whose "primitive roots" and glosses are dated. The shuffle comparison uses the same roots and glosses for real and shuffled verses, so their age affects both equally.
- **Wikidata's Egyptian names** come in English forms of uneven origin, including Greek forms (Manetho, Necos) and modern scholarly spellings; Book of Mormon scholars compare names with a broader set of attested names than Wikidata holds. The Oahspe names come from OCR and may keep a few errors.
- **The further Jershon tests came after the first results.** They were added at a reviewer's request, and the land test was chosen knowing the claim concerns Jershon; the strongest-pun test is the one that allows for that choice. Windows overlap, so one nearby word can count for two or three of a name's verses; this applies to every name and to the shuffles alike.
- **The pun test counts a name once** however many puns it has, and does not judge whether a pun fits the narrative. A reader may find Jershon's fit closer than Helaman's; the test does not measure that judgment.

### Amendments

A blind review of this site's answers to the challenge (questions 34 to 36 among them) asked whether the Jershon result holds when "possess" counts as well as "inherit," whether Jershon's verses use the word more than other lands' verses do, and how often a name one letter from a biblical name arises by chance. These four tests were added on 22 December 2026 to answer those questions; the first results above are unchanged.

## 6. Reproducing

> **Verified** 2026-12-27 · full run from an empty cache · 38 s · the fresh GeoNames download differed from that of 21 December in 13 place-name rows, and every reported number was unchanged; the committed extracts remain those of 21 and 22 December

```bash
bash analysis/coincidence_base_rates/all.sh
```

`all.sh` runs the two scripts with `uv run` in the analysis's own environment (`analysis/coincidence_base_rates/pyproject.toml` and `uv.lock`), and then copies the generated table into this page. The first step downloads the texts, GeoNames, Strong's dictionary, and the Wikidata query, keeps the full downloads in a cache that is not committed, and writes the small extracts. `analyze.py` reads only the extracts and uses fixed random seeds, so it reproduces the figures and numbers exactly; `figures.sha256` records the hash of the inputs and of every output. The data were retrieved on 21 December 2026, and the extracts for the further Jershon tests (`bom_verse_stems.csv`, `bom_lands.csv`, `kjv_names.csv`) on 22 December 2026 from the same cached texts. The data and figures are in [`static/documents/coincidence_base_rates/`](https://github.com/faenrandir/a_careful_examination/tree/main/static/documents/coincidence_base_rates), and the scripts in [`analysis/coincidence_base_rates/`](https://github.com/faenrandir/a_careful_examination/tree/main/analysis/coincidence_base_rates).

This page was drafted by an AI model (Claude, Anthropic) at my request on 21 December 2026, which also designed the tests, wrote the scripts, and drew the figures, added the further Jershon tests on 22 December 2026, and restructured the page under the analysis standard on 27 December 2026. I reviewed the page on 22 December 2026.
