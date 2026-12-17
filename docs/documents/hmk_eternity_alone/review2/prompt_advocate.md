# Reviewer instructions: Helen Mar Kimball's sealing to Joseph Smith

You are one of several independent reviewers. Each reviewer receives this same document and
nothing else. Your task is to assign numbers to pieces of historical evidence. Your numbers will be
combined with other reviewers' numbers to estimate how probable a historical hypothesis is, and to
show how much the estimate depends on who does the judging.

<!-- stance -->
**Your stance.** Be as even-handed as you can. Where the evidence is ambiguous, do not resolve it toward either hypothesis.
<!-- /stance -->

## 1. The question

Helen Mar Kimball (born 1828) was sealed to Joseph Smith, founder of the Church of Jesus Christ of
Latter-day Saints, in 1843, when she was 14. The question is whether that sealing was
**eternity-only**. Two hypotheses are compared:

- **Eternity-only (EO).** When the sealing was made, none of Joseph Smith, Helen, and her parents
  understood it to create a marital relationship or claim in this life. Any tie it created applied
  to the next life only.
- **Time-and-eternity (TE).** When the sealing was made, at least one of them understood it to
  create a marital relationship or claim in this life as well as the next, whether cohabitation or
  consummation was immediate or deferred. A betrothal counts as TE.

If they understood the sealing differently, that counts as TE. Evidence about one person's
understanding bears on another's only as far as the source supports it.

The question is **not** whether the marriage was consummated. Evidence about conduct or living
arrangements matters here only insofar as it bears on whether the sealing created a marital
relationship in this life.

## 2. Rules

1. **Closed book.** Judge only from the text in this document. Do not search the web, browse, run
   code, open files, or consult any outside source. If you know other evidence from your training,
   do not use it in your numbers or rationales. You may name it in the flags (Section 10).
2. **Independence.** Do not try to guess or match what other reviewers or published authors
   concluded. Give your own judgment.
3. **Every item.** Rate every row and every cluster listed in the response template, give a
   starting probability, and answer the four disclosure questions.
4. **Format.** Reply with the five CSV blocks in Section 10, filled in, with a one-sentence
   rationale for every rating. Text outside the blocks is allowed but will not be used. Put any
   rationale that contains a comma in double quotes.

## 3. How your numbers are used

For each piece of evidence E you give a **likelihood ratio**: how many times more probable E is if
one hypothesis is true than if the other is. Record it as two fields:

- `favors`: `eo`, `te`, or `neither`;
- `strength`: a number of at least 1. Use exactly 1 with `neither` (no bearing on the question),
  and a number above 1 with `eo` or `te`.

For example, `te,1.5` means E is 1.5 times as probable under time-and-eternity as under
eternity-only. A rough guide: 1 means no bearing; up to 1.5 weak; above 1.5 to 3 moderate; above 3
to 10 strong; above 10 very strong. Any value of at least 1 is allowed.

Use `neither` when E is about equally probable under both hypotheses, even if E is historically
important. If a source may have been misremembered, misreported, or misattributed, that
uncertainty pulls its ratio toward 1: rate the evidence as it has reached us, not as it would be if
it were certainly accurate. Several sources, including the 1881 letter, were written decades after
1843. A recollection is evidence of what the writer remembered or chose to say when writing.
Period terms such as "celestial marriage," "spiritual wife," and "for eternity" may not have had
their modern meanings.

Rows from the same source or the same stretch of text are not independent, so they are grouped
into **clusters** (Section 9). Only cluster values enter the calculation: the starting odds are
multiplied by each cluster's likelihood ratio, so clusters are treated as independent of one
another. For each cluster with more than one row, give the combined likelihood ratio of all its
rows together. It may not be stronger than its rows multiplied as if independent, and if all its
rows point the same way it may not be weaker than its strongest row. Rows that repeat one idea add
little, and their combined value is then near the strongest row's. A cluster with a single row
takes that row's value. If you think two clusters share a source or repeat one idea, say so in the
flags.

The **starting probability** (Section 8) is the probability of eternity-only before any of the
rated rows are considered. Features specific to Helen, such as her age (row L31), enter through
the rated rows, not through the starting probability, so that they are not counted twice. Facts
stated in the headnotes are background.

## 4. The 1881 letter

Written on 30 March 1881 by Helen Mar Kimball Whitney, aged 52, and addressed to her children. Three leaves in her own hand (Church History Library, MS 744); printed in A Woman's View (1997). The letter includes a poem in her voice. Helen was born on 22 August 1828; her sealing to Joseph Smith is traditionally dated May 1843, when she was 14; the date, and the letter's provenance before it was catalogued in 1975, have been questioned (X18). In 1843 she was unmarried and lived in her parents' home. Joseph Smith was killed in June 1844. In February 1846 she married Horace K. Whitney in the ceremony the letter describes (L28). The letter was written 38 years after the sealing. The letter is a religious testimony addressed to her descendants, written during the years in which she also published defenses of plural marriage against the Reorganized church's denials (X12, X13). Its account of 1843 is retrospective: the prose narrates events 38 years later, and the poem reconstructs in verse, and partly in the second person, what she says she thought and felt at fourteen. The letter describes the sealing's promised benefits as eternal salvation and exaltation for her father's household and kindred, and the union of the human family; it makes no statement that the sealing bound her to any duty, claim, or relationship in this life, and it does not use the phrase 'time and eternity.' The manuscript is an autograph in her hand (X19). Silence in a letter written for a purpose is not proof of the terms; it is a feature of this source that reviewers may weigh.

The full transcript follows. Spelling and punctuation are Helen's.

````text
Salt Lake City
March 30th 1881

My great Grandfather Kimball and his brother came from England and both assisted in gaining the Independence of the United States—My father was the son of Solomon Farnham Kimball, who was born in the State of Masachusets in the year 1770. He married Anna Spaulding, who was born in New Hampshire, in the town of Plainsfield, on the banks of the Connecticut river, She was the dau daughter of David and Speedy Spaulding—My father Heber Chase Kimball was born June 14t h 1801. in the town of Sheldon, Franklin Co. Vermont. Nov 27t h 1822. He married Vilate, daughter of Roswell and Susannah Murray. My mother was born in Florada, Montgomery Co. New York June 1s t 1806. She bore ten children. Their first child was a daughter who died when ten months old. I was their fourth child born in Mendon Monroe Co. N. Y. August 22n d 1828. & the last daughter my mother ever bore. Their fifth child, a son, was born & died in Mendon just previous to their hearing this Gospel preached, which they recieved & gathered up to Kirtland Ohio in the fall of 1833. I was then five years old, & William, my eldest brother, was over seven. I was baptized by Uncle Brigham Young in a branch of the Chagrin river, my father cutting the ice for that purpose. He & Brigham Young then belonged to the Quorum of Twelve Apostles. Years passed away and we were living in the City of Nauvoo. Just previous to my father’s starting upon his last mission but one, to the Eastern States, he taught me the principle [p. 1] of Celestial marriage, & having a great desire to be connected with the Prophet, Joseph, he offered me to him; this I afterwards learned from the Prophet’s own mouth. My father had but one Ewe Lamb, but willingly laid her upon the alter: how cruel this seamed to the mother whose heartstrings were already stretched untill they were ready to snap asunder, for he had taken Sarah Noon to wife & she thought she had made sufficient sacrafise, but the Lord required more. I will pass over the temptations which I had during the twenty four hours after my father introduced to me this principle & asked me if I would be sealed to Joseph, who came next morning & with my parents I heard him teach & explain the principle of [p. 1] Celestial marrage-after which he said to me, “If you will take this step, it will ensure your eternal salvation and exaltation & that of your father’s household & all of your kindred.

This promise was so great that I will-ingly gave myself to purchase so glorious a reward. None but God & his angels could see my mother’s bleeding heart—when Joseph asked her if she was willing, she replied “If Helen is willing I have nothing more to say.” She had witnessed the sufferings of others, who were older & who better understood the step they were taking, & to see her child, who had scarcely seen her fifteenth summer, following in the same thorny path, in her mind she saw the misery which was as sure to come as the sun was to rise and set; but it was all hidden from me.

I thought through this life my time will be my own
The step I now am taking’s for eternity alone,
No one need be the wiser, through time I shall be free,
And as the past hath been the future still will be.
To my guileless heart all free from worldly care
And full of blissful hopes—and youthful visions rare
The world seamed bright the thret’ning clouds were kept
From sight, and all looked fair but pitying angels wept.
They saw my youthful friends grow shy and cold.
And poisonous darts from sland’rous tongues were hurled,
Untutor’d heart in thy gen’rous sacrafise,
Thou dids’t not weigh the cost nor know the bitter price;
Thy happy dreems all o’er thou’rt doom’d alas to be
Bar’d out from social scenes by this thy destiny,
And o’er thy sad’nd mem’ries of sweet departed joys
Thy sicken’d heart will brood and imagine future woes,
And like a fetter’d bird with wild and longing heart,
Thou’lt dayly pine for freedom and murmor at thy lot;
But could’st thou see the future & view that glorious crown,
Awaiting you in Heaven you would not weep nor mourn, [p. 2]
Pure and exalted was thy father’s aim, he saw
A glory in obeying this high celestial law,
For to thousands who’ve died without the light
I will bring eternal joy & make thy crown more bright.
I’d been taught to receive the Prophet of God
And receive every word as the word of the Lord.
But had this not come through my dear father’s mouth,
I should ne’r have received it as God’s sacred truth.

Two years after the martyrdom of Joseph and Hyrum I loved and married your father, Horace Kimball Whitney, eldest son of Bishop Newel K. and Elizabeth Ann Whitney. He stood proxy for Joseph & I stood for Elizabeth Sikes. We were sealed in the Nauvoo Temple over the alter on the 3d of Feb. 1846. & we soon after crossed the

Mississipi river on the way to these Rocky Mountains. Since coming here I have given him Lucy B. Kimball & Mary Cravath to wife. By him I have borne eleven children, who I hoped to see crowned in the Celestial Kingdom. We have lived happily together for over 35 years & still we are spared as monuments of God’s mercy. I have long since learned to leave all with Him, who knoweth better than ourselves what will make us happy. I am thankful that He has brought me through the furnace of affliction & that He has condesended to show me that the promises made to me the morning that I was sealed to the Prophet of God will not fail & I would not have the chain broken for I have had a view of the principle of eternal salvation & the perfect union which this sealing power will bring to the human family & with the help of our Heavenly Father I am determined to so live that I can claim those promises

Now, my children, I ask Him to bless and preserve these lines that my children & my grandchildren & their children’s children may read them & may they all lives so as to accomplish they designs of our Maker

Before they have broken this seal the writer of these few lines will most likely have passed onto another stage of action, but I shall live until I have finished my Earthly mission and rejoice in the day of salvation & may all my loved ones enjoy these blessings is the prayer of your affectionate mother. Helen Mar Kimball Smith Whitney.
````

## 5. Rows from the letter

Each row is a phrase of the letter above. Rate each one in the context of the whole letter. The curator chose these phrases as the ones that may bear on the question. A passage without a row is not thereby irrelevant, and you may name one in the flags.

| Row | Where | Phrase |
|---|---|---|
| L01 | prose ¶1 | having a great desire to be connected with the Prophet, Joseph, he offered me to him |
| L02 | prose ¶1 | this I afterwards learned from the Prophet’s own mouth |
| L03 | prose ¶1 | My father had but one Ewe Lamb, but willingly laid her upon the alter |
| L04 | prose ¶1 | he had taken Sarah Noon to wife & she thought she had made sufficient sacrafise, but the Lord required more |
| L05 | prose ¶1 | I heard him teach & explain the principle |
| L06 | prose ¶1 | it will ensure your eternal salvation and exaltation & that of your father’s household & all of your kindred |
| L07 | prose ¶2 | I will-ingly gave myself to purchase so glorious a reward |
| L08 | prose ¶2 | If Helen is willing I have nothing more to say |
| L09 | prose ¶2 | who were older & who better understood the step they were taking |
| L10 | prose ¶2 | following in the same thorny path |
| L11 | prose ¶2 | she saw the misery which was as sure to come as the sun was to rise and set; but it was all hidden from me |
| L12 | poem l. 1 | I thought |
| L13 | poem l. 1 | through this life my time will be my own |
| L14 | poem l. 2 | The step I now am taking’s for eternity alone |
| L15 | poem l. 3 | No one need be the wiser |
| L16 | poem l. 3 | through time I shall be free |
| L17 | poem l. 4 | And as the past hath been the future still will be |
| L18 | poem ll. 5–8 | To my guileless heart all free from worldly care / And full of blissful hopes—and youthful visions rare / The world seamed bright the thret’ning clouds were kept / From sight, and all looked fair but pitying angels wept. |
| L19 | poem l. 9 | They saw my youthful friends grow shy and cold |
| L20 | poem l. 10 | poisonous darts from sland’rous tongues were hurled |
| L21 | poem ll. 11–12 | Thou dids’t not weigh the cost nor know the bitter price |
| L22 | poem l. 14 | Bar’d out from social scenes by this thy destiny |
| L23 | poem ll. 17–18 | like a fetter’d bird with wild and longing heart |
| L24 | poem l. 19 | could’st thou see the future & view that glorious crown |
| L25 | poem l. 21 | Pure and exalted was thy father’s aim |
| L26 | poem ll. 23–24 | For to thousands who’ve died without the light / I will bring eternal joy & make thy crown more bright. |
| L27 | poem l. 27 | But had this not come through my dear father’s mouth |
| L28 | closing ¶1 | He stood proxy for Joseph & I stood for Elizabeth Sikes |
| L29 | closing ¶1 | the promises made to me the morning that I was sealed to the Prophet of God will not fail & I would not have the chain broken |
| L31 | prose ¶2 | her child, who had scarcely seen her fifteenth summer |
| L32 | closing ¶1 | Two years after the martyrdom of Joseph and Hyrum I loved and married your father, Horace Kimball Whitney, eldest son of Bishop Newel K. and Elizabeth Ann Whitney. |
| L33 | closing ¶1 | We have lived happily together for over 35 years & still we are spared as monuments of God’s mercy. |
| L34 | closing ¶1 | I have had a view of the principle of eternal salvation & the perfect union which this sealing power will bring to the human family |
| L36 | poem ll. 25–26 | I’d been taught to receive the Prophet of God / And receive every word as the word of the Lord. |
| L37 | prose ¶1 | I will pass over the temptations which I had during the twenty four hours after my father introduced to me this principle & asked me if I would be sealed to Joseph |
| L39 | poem ll. 15–16 | And o’er thy sad’nd mem’ries of sweet departed joys / Thy sicken’d heart will brood and imagine future woes |

## 6. Other evidence

### X04. Revelation for the Whitney sealing, 27 July 1842

A revelation dictated by Joseph Smith on 27 July 1842 for Newel K. Whitney, giving the words for sealing Whitney's daughter Sarah Ann Whitney (aged 17, unmarried) to Joseph Smith that day. It is the only surviving ceremony text for one of Joseph Smith's plural sealings during his lifetime. Text of page 1 as transcribed by the Joseph Smith Papers. Helen's ceremony text, if any was written, does not survive. This is a revelation for one specific sealing, to a 17-year-old woman, with words written out for her father to pronounce; its terms are expressly qualified by a reservation clause. Sarah Ann Whitney married Joseph C. Kingsbury in a ceremony Joseph Smith performed, on 29 April 1843, less than a year after this sealing, and remained sealed to Joseph Smith. Helen's sealing was to a different woman, of a different age, in different circumstances, and no ceremony text for it survives. The revelation's promise of blessing 'to all your house both old and young' parallels the promise Helen reports (L06).

Source: Revelation, 27 July 1842 (Joseph Smith Papers), p. 1.

Phrase rated: “to be each other's companion so long as you both shall live, preserving yourselves for each other and from all others, and also throughout eternity”

Context:

> Verily, thus saith the Lord unto my servant Newel K. Whitney, the thing that my servant Joseph Smith has made known unto you and your family and which you have agreed upon, is right in mine eyes, and shall be crowned upon your heads with honor and immortality and eternal life to all your house both old and young. Because of the lineage of my Priesthood, saith the Lord, it shall be upon you and upon your children after you from generation to generation, by virtue of the holy promise which I now make unto you, saith the Lord. These are the words which you shall pronounce upon my servant Joseph and your daughter S. A. [Sarah Ann] Whitney: They shall take each other by the hand, and you shall say, You both mutually agree (calling them by name) to be each other's companion so long as you both shall live, preserving yourselves for each other and from all others, and also throughout eternity, reserving only those rights which have been given to my servant Joseph by revelation and commandment and by legal authority in times past. If you both agree to covenant and do this, I then give you, S. A. Whitney, my daughter, to Joseph Smith, to be his wife, to observe all the rights between you both that belong to that condition. I do it in my own name and in the name of my wife, your mother, and in the name of my holy progenitors by the right of birth, which is of Priesthood vested [...]

### X04b. Revelation for the Whitney sealing, 27 July 1842: the reservation

The same passage as X04.

Source: Revelation, 27 July 1842 (Joseph Smith Papers), p. 1.

Phrase rated: “reserving only those rights which have been given to my servant Joseph by revelation and commandment and by legal authority in times past”

Context:

> Verily, thus saith the Lord unto my servant Newel K. Whitney, the thing that my servant Joseph Smith has made known unto you and your family and which you have agreed upon, is right in mine eyes, and shall be crowned upon your heads with honor and immortality and eternal life to all your house both old and young. Because of the lineage of my Priesthood, saith the Lord, it shall be upon you and upon your children after you from generation to generation, by virtue of the holy promise which I now make unto you, saith the Lord. These are the words which you shall pronounce upon my servant Joseph and your daughter S. A. [Sarah Ann] Whitney: They shall take each other by the hand, and you shall say, You both mutually agree (calling them by name) to be each other's companion so long as you both shall live, preserving yourselves for each other and from all others, and also throughout eternity, reserving only those rights which have been given to my servant Joseph by revelation and commandment and by legal authority in times past. If you both agree to covenant and do this, I then give you, S. A. Whitney, my daughter, to Joseph Smith, to be his wife, to observe all the rights between you both that belong to that condition. I do it in my own name and in the name of my wife, your mother, and in the name of my holy progenitors by the right of birth, which is of Priesthood vested [...]

### X04c. Revelation for the Whitney sealing, 27 July 1842: the household

The same passage as X04.

Source: Revelation, 27 July 1842 (Joseph Smith Papers), p. 1.

Phrase rated: “shall be crowned upon your heads with honor and immortality and eternal life to all your house both old and young”

Context:

> Verily, thus saith the Lord unto my servant Newel K. Whitney, the thing that my servant Joseph Smith has made known unto you and your family and which you have agreed upon, is right in mine eyes, and shall be crowned upon your heads with honor and immortality and eternal life to all your house both old and young. Because of the lineage of my Priesthood, saith the Lord, it shall be upon you and upon your children after you from generation to generation, by virtue of the holy promise which I now make unto you, saith the Lord. These are the words which you shall pronounce upon my servant Joseph and your daughter S. A. [Sarah Ann] Whitney: They shall take each other by the hand, and you shall say, You both mutually agree (calling them by name) to be each other's companion so long as you both shall live, preserving yourselves for each other and from all others, and also throughout eternity, reserving only those rights which have been given to my servant Joseph by revelation and commandment and by legal authority in times past. If you both agree to covenant and do this, I then give you, S. A. Whitney, my daughter, to Joseph Smith, to be his wife, to observe all the rights between you both that belong to that condition. I do it in my own name and in the name of my wife, your mother, and in the name of my holy progenitors by the right of birth, which is of Priesthood vested [...]

### X05. Helen's account of her father's first plural marriage, printed 1888

Helen's account, quoted in Orson F. Whitney (her son), Life of Heber C. Kimball (1888), pp. 336–337, with the biographer's footnote. It concerns her father Heber C. Kimball's plural marriage to Sarah Noon in 1842, before Helen's sealing. Text from the archive.org scan; scanning errors corrected. Helen's account frames her father's plural marriage as a commanded act of provision for a woman and her children, undertaken under threat of losing his apostleship (Orson F. Whitney's footnote, p. 336), which is the same idiom of obedience and sacrifice in which she describes her own sealing.

Source: Orson F. Whitney, Life of Heber C. Kimball (1888), quoting Helen, p. 336.

Phrase rated: “two elderly ladies named Pitkin, great friends of my mother's”

Context:

> “The fact that he had to be commanded three times to do this thing shows that the trial must have been extraordinary, for he was a man who, from the first, had yielded implicit obedience to every requirement of the Prophet. “When first hearing the principle taught, believing that he would be called upon to enter into it, he had thought of two elderly ladies named Pitkin, great friends of my mother's, who, he believed, would cause her little, if any, unhappiness. But the woman he was commanded to take was an English lady named Sarah Noon, nearer my mother's age, who came over with the company of Saints in the same ship in which father and Brother Brigham returned from Europe. She had been married and was the mother of two little girls, but left her husband on account of his drunken and dissolute habits. Father was told to take her as his wife and provide for her and her children, and he did so.* [Footnote by Orson F. Whitney:] *Heber was told by Joseph that if he did not do this he would lose his Apostleship and be damned.

### X05b. Helen's account of her father's first plural marriage: the command

The same passage as X05.

Source: Orson F. Whitney, Life of Heber C. Kimball (1888), quoting Helen, p. 336.

Phrase rated: “Father was told to take her as his wife and provide for her and her children, and he did so.”

Context:

> “The fact that he had to be commanded three times to do this thing shows that the trial must have been extraordinary, for he was a man who, from the first, had yielded implicit obedience to every requirement of the Prophet. “When first hearing the principle taught, believing that he would be called upon to enter into it, he had thought of two elderly ladies named Pitkin, great friends of my mother's, who, he believed, would cause her little, if any, unhappiness. But the woman he was commanded to take was an English lady named Sarah Noon, nearer my mother's age, who came over with the company of Saints in the same ship in which father and Brother Brigham returned from Europe. She had been married and was the mother of two little girls, but left her husband on account of his drunken and dissolute habits. Father was told to take her as his wife and provide for her and her children, and he did so.* [Footnote by Orson F. Whitney:] *Heber was told by Joseph that if he did not do this he would lose his Apostleship and be damned.

### X06b. The 1888 family biography: the joining of two houses

Orson F. Whitney, Life of Heber C. Kimball (1888), p. 339. The author was Helen's son, born in 1855, eleven years after Joseph Smith's death; he was not a witness and gives no source for the terms of the sealing. His sentence describes the joining of two houses. Helen supplied other material for this book (X05), but this sentence is the biographer's.

Source: Orson F. Whitney, Life of Heber C. Kimball (1888), p. 339.

Phrase rated: “whereby the houses of Heber and Joseph were indissolubly and forever joined”

Context:

> Soon after the revelation was given, a golden link was forged whereby the houses of Heber and Joseph were indissolubly and forever joined. Helen Mar, the eldest daughter of Heber Chase and Vilate Murray Kimball, was given to the Prophet in the holy bonds of celestial marriage.

### X07. The 1888 family biography's term for the sealing

Orson F. Whitney, Life of Heber C. Kimball (1888), p. 339; the same passage as X06b.

Source: Orson F. Whitney, Life of Heber C. Kimball (1888), p. 339.

Phrase rated: “was given to the Prophet in the holy bonds of celestial marriage”

Context:

> Soon after the revelation was given, a golden link was forged whereby the houses of Heber and Joseph were indissolubly and forever joined. Helen Mar, the eldest daughter of Heber Chase and Vilate Murray Kimball, was given to the Prophet in the holy bonds of celestial marriage.

### X08. Heber C. Kimball to Helen, 10 July 1843

A letter from Helen's father to Helen, written about two months after the traditional date of her sealing, quoted by J. Spencer Fluhman (2011), p. 108. The passage quoted is general parental counsel about her welfare and about eternal worlds. It does not mention the sealing, Joseph Smith, marriage, or any arrangement made for her, and it does not say what her parents understood the sealing to create.

Source: Heber C. Kimball to Helen, 10 July 1843, quoted in Fluhman (2011), p. 108.

Phrase rated: “remember the care that your dear father and mother have for your welfare in this life, that all may be done well, and that in view of eternal worlds”

Context:

> My child, remember the care that your dear father and mother have for your welfare in this life, that all may be done well, and that in view of eternal worlds, for that will depend on what we do here, and how we do it; for all things are sacred.

### X09. Catherine Lewis, 1848: a statement she attributes to an unnamed daughter of Kimball

Catherine Lewis, a convert who left the church and published to expose it, reports words she says she heard from an unnamed daughter of Heber C. Kimball. She does not name the daughter, gives no date or setting for the conversation, and sets it after Joseph Smith's death, when his widows were being sealed to apostles. The parenthetical explanations '(married)' and '(meaning as a wife)' are Lewis's own glosses, not words she attributes to the speaker. The passage is hostile hearsay, published five years after the events it concerns and thirty-three years before Helen's letter; if the speaker was Helen, the statement reports her own understanding at the time as 'ceremony' only, and any inference that others understood it differently depends on Lewis's accuracy and on her framing. Helen's 1881 letter says she consented willingly and would not have 'the chain broken' (L07, L29).

Source: Catherine Lewis, Narrative of Some of the Proceedings of the Mormons (1848), p. 20.

Phrase rated: “and I would never have been sealed (married) to Joseph, had I known it was any thing more than ceremony.”

Context:

> The Twelve took Joseph's wives after his death. Kimball and Young took most of them; the daughter of Kimball was one of Joseph's wives. I heard her say to her mother, “I will never be sealed to my Father, (meaning as a wife) and I would never have been sealed (married) to Joseph, had I known it was any thing more than ceremony. I was young, and they deceived me, by saying the salvation of our whole family depended on it. I say again, I will never be sealed to my Father; no, I will sooner be damned and go to hell, if I must. Neither will I be sealed to Brigham Young.” The Apostles said they only took Joseph's wives to raise up children, carry them through to the next world, there deliver them up to him, by so doing they should gain his approbation, &c.

### X10. Catherine Lewis, 1848: the same statement, on the promise of family salvation

The same passage as X09.

Source: Catherine Lewis, Narrative of Some of the Proceedings of the Mormons (1848), p. 20.

Phrase rated: “I was young, and they deceived me, by saying the salvation of our whole family depended on it.”

Context:

> The Twelve took Joseph's wives after his death. Kimball and Young took most of them; the daughter of Kimball was one of Joseph's wives. I heard her say to her mother, “I will never be sealed to my Father, (meaning as a wife) and I would never have been sealed (married) to Joseph, had I known it was any thing more than ceremony. I was young, and they deceived me, by saying the salvation of our whole family depended on it. I say again, I will never be sealed to my Father; no, I will sooner be damned and go to hell, if I must. Neither will I be sealed to Brigham Young.”

### X11. Helen, 1882: the winter of 1843

Helen Mar Whitney, 'Scenes and Incidents in Nauvoo,' Woman's Exponent 11, no. 12 (15 Nov. 1882), p. 90; A Woman's View, 224. Written 39 years after the events. In this passage the restriction is imposed by her father, on the Prophet's warning about 'blacklegs' and people 'of questionable character' at the Mansion; Helen describes it as parental unfairness to a child who loved dancing, not as a marital claim, and she does not mention her sealing. The passage uses the same caged-bird imagery as the 1881 poem (L23).

Source: Helen Mar Whitney, Woman's Exponent 11, no. 12 (15 Nov. 1882), p. 90; A Woman's View, 224.

Phrase rated: “my father had been warned by the Prophet to keep his daughter away from there, because of the blacklegs”

Context:

> During the winter of 1843, there were plenty of parties and balls, and many were held at the Mansion. The last one that I attended there that winter, was on Christmas Eve. Some of the young gentlemen got up a series of dancing parties, to be held at the Mansion once a week. My brother William put his name down before asking father's permission, and when questioned about it made him believe that he must pay the money for himself and lady, whether he went or not, and that he could not honorably withdraw from it. He carried the day, but I had to stay at home, as my father had been warned by the Prophet to keep his daughter away from there, because of the blacklegs and certain ones of questionable character who attended there. His wife Emma had become the ruling spirit, and money had become her God. I did not betray William, but I felt quite sore over it, and thought it a very unkind act in father to allow him to go and enjoy the dance unrestrained with others of my companions, and fetter me down, for no girl loved dancing better than I did, and I really felt that it was too much to bear. It made the dull school still more dull, and like a wild bird I longed for the freedom that was denied me; and thought myself a much abused child, and that it was pardonable if I did murmur.

### X11b. Helen, 1882: the winter of 1843, on her longing for freedom

The same passage as X11.

Source: Helen Mar Whitney, Woman's Exponent 11, no. 12 (15 Nov. 1882), p. 90; A Woman's View, 224.

Phrase rated: “like a wild bird I longed for the freedom that was denied me; and thought myself a much abused child”

Context:

> During the winter of 1843, there were plenty of parties and balls, and many were held at the Mansion. The last one that I attended there that winter, was on Christmas Eve. Some of the young gentlemen got up a series of dancing parties, to be held at the Mansion once a week. My brother William put his name down before asking father's permission, and when questioned about it made him believe that he must pay the money for himself and lady, whether he went or not, and that he could not honorably withdraw from it. He carried the day, but I had to stay at home, as my father had been warned by the Prophet to keep his daughter away from there, because of the blacklegs and certain ones of questionable character who attended there. His wife Emma had become the ruling spirit, and money had become her God. I did not betray William, but I felt quite sore over it, and thought it a very unkind act in father to allow him to go and enjoy the dance unrestrained with others of my companions, and fetter me down, for no girl loved dancing better than I did, and I really felt that it was too much to bear. It made the dull school still more dull, and like a wild bird I longed for the freedom that was denied me; and thought myself a much abused child, and that it was pardonable if I did murmur.

### X11c. Helen, 1882: the winter of 1843, on her father's restriction

The same passage as X11.

Source: Helen Mar Whitney, Woman's Exponent 11, no. 12 (15 Nov. 1882), p. 90; A Woman's View, 224.

Phrase rated: “thought it a very unkind act in father to allow him to go and enjoy the dance unrestrained with others of my companions, and fetter me down”

Context:

> During the winter of 1843, there were plenty of parties and balls, and many were held at the Mansion. The last one that I attended there that winter, was on Christmas Eve. Some of the young gentlemen got up a series of dancing parties, to be held at the Mansion once a week. My brother William put his name down before asking father's permission, and when questioned about it made him believe that he must pay the money for himself and lady, whether he went or not, and that he could not honorably withdraw from it. He carried the day, but I had to stay at home, as my father had been warned by the Prophet to keep his daughter away from there, because of the blacklegs and certain ones of questionable character who attended there. His wife Emma had become the ruling spirit, and money had become her God. I did not betray William, but I felt quite sore over it, and thought it a very unkind act in father to allow him to go and enjoy the dance unrestrained with others of my companions, and fetter me down, for no girl loved dancing better than I did, and I really felt that it was too much to bear. It made the dull school still more dull, and like a wild bird I longed for the freedom that was denied me; and thought myself a much abused child, and that it was pardonable if I did murmur.

### X12. Helen, 1882 pamphlet: her understanding of the teaching

Helen Mar Whitney, Plural Marriage as Taught by the Prophet Joseph (1882), a pamphlet replying to Joseph Smith III, son of Joseph Smith and editor of the Reorganized church's Herald, who denied that his father practiced plural marriage. Text from an archive.org transcription; scanning errors corrected. X20 is Helen's own published statement, in 1882, about how plural marriage was taught and practiced in Nauvoo: as 'a spiritual order and not a temporal one.' It is her characterization of the practice generally, not a description of her own ceremony. X12's admission that she was 'too young or too "foolish" to comprehend and appreciate all' is about what she grasped of Joseph's teachings; it does not say that she was told of a temporal claim, and the sentence continues into a reflection on what might have happened had her parents disagreed or her father died.

Source: Helen Mar Whitney, Plural Marriage as Taught by the Prophet Joseph (1882), quoted by Hales, p. 37.

Phrase rated: “I confess that I was too young or too 'foolish' to comprehend and appreciate all”

Context:

> At that time spiritual wife was the title by which every woman who entered into this order was called, for it was taught and practiced as a spiritual order and not a temporal one, though it was always spoken of sneeringly by those who did not believe in it; [...] The Prophet's son can never make many proselytes among the Nauvoo “Mormons,” for they have too much knowledge, and are so familiar with his parents' history that they cannot be duped. I was not so young nor so small as Joseph Smith the younger, but I confess that I was too young or too 'foolish' to comprehend and appreciate all that I heard his father teach, and if my parents at that early day had disagreed and my father been taken away by death, I am not able to decide what the consequences would have been to me

### X13. Helen, 1884: her father's elderly plural wives

Helen Mar Whitney, Why We Practice Plural Marriage (1884), p. 10, a pamphlet defending plural marriage, written in part in reply to the Reorganized church, which denied that Joseph Smith practiced plural marriage. Text from the archive.org scan; scanning errors corrected. Helen here describes sealings in her own family that involved no cohabitation, only support; she uses 'wives' and 'sealed' for them. This is her own published usage, three years after the 1881 letter, and bears on what 'wife' and 'sealed' meant when she used them (see also X14).

Source: Helen Mar Whitney, Why We Practice Plural Marriage (1884), p. 10.

Phrase rated: “but he never lived with them only to support them”

Context:

> My father had a number of wives, some were old ladies who chose to be sealed to him, but he never lived with them only to support them. Different ones of his wives lived with my mother at various times, and they all loved her and she loved them and they mourned for her when she died as if they had been her own sisters or daughters.

### X13b. Helen, 1884: her father's elderly plural wives, on their choice

The same passage as X13.

Source: Helen Mar Whitney, Why We Practice Plural Marriage (1884), p. 10.

Phrase rated: “some were old ladies who chose to be sealed to him”

Context:

> My father had a number of wives, some were old ladies who chose to be sealed to him, but he never lived with them only to support them. Different ones of his wives lived with my mother at various times, and they all loved her and she loved them and they mourned for her when she died as if they had been her own sisters or daughters.

### X14. Helen, 1887: Mary Elizabeth Lightner as "the Prophet's wife"

Helen Mar Kimball Whitney, letter to Church leaders, 9 October 1887, asking that they support Mary Elizabeth Rollins Lightner financially, quoted by Brian Hales (2016), PDF p. 30. Lightner had a living legal husband when she was sealed to Joseph Smith and continued to live with him, and the letter asks the church to provide for her. Helen's use of 'the Prophet's wife' is her term for a woman sealed to Joseph; it is the same usage she applies to her father's elderly sealed wives whom he only supported (X13). Hales notes that Lightner described her initial ceremony as 'for eternity' (X21).

Source: Helen Mar Whitney to Church leaders, 9 Oct. 1887, quoted by Hales, PDF p. 30.

Phrase rated: “I consider her worthy of your attention, and that she, as the Prophet's wife, should be relieved and provided for the remainder of her days.”

Context:

> I consider her worthy of your attention, and that she, as the Prophet's wife, should be relieved and provided for the remainder of her days.

### X17. Emma Smith, 1845, as reported in 1892

Brian Hales, in the 2016 exchange, quoting a handwritten statement by Lucy Meserve Smith dated 18 May 1892, which reports what Emma Smith told her in Nauvoo (Dan Vogel dates the conversation to 1845). The bracketed words are Hales's, and his added emphasis is not shown. This is a report of a private remark, not of Emma's public statements; Emma publicly denied that Joseph practiced plural marriage, and she had reasons to deny it in public that do not apply in the same way to a private remark. The statement as it reaches us is double hearsay recorded 47 years after the conversation; that uncertainty pulls its ratio toward 1. It is the only report in this dossier of Emma's private view of the terms of Joseph's sealings, and it speaks of his marriages generally, without distinguishing women who had living husbands from those who did not.

Source: Lucy Meserve Smith, statement, 18 May 1892, quoted by Brian Hales, Hales–Vogel exchange #3 (summer 2016), PDF p. 31.

Phrase rated: “they [Joseph's plural wives] were only sealed for eternity, they were not to live with them and have children”

Context:

> "Emma had told me... they [Joseph's plural wives] were only sealed for eternity, they were not to live with them and have children."

### X20. Helen, 1882 pamphlet: plural marriage as "a spiritual order"

The same passage as X12.

Source: Helen Mar Whitney, Plural Marriage as Taught by the Prophet Joseph (1882), quoted by Hales, p. 37.

Phrase rated: “it was taught and practiced as a spiritual order and not a temporal one”

Context:

> At that time spiritual wife was the title by which every woman who entered into this order was called, for it was taught and practiced as a spiritual order and not a temporal one, though it was always spoken of sneeringly by those who did not believe in it; [...] The Prophet's son can never make many proselytes among the Nauvoo “Mormons,” for they have too much knowledge, and are so familiar with his parents' history that they cannot be duped. I was not so young nor so small as Joseph Smith the younger, but I confess that I was too young or too 'foolish' to comprehend and appreciate all that I heard his father teach, and if my parents at that early day had disagreed and my father been taken away by death, I am not able to decide what the consequences would have been to me

## 7. Scholarly commentary (not rated)

These are modern historians' arguments about how to read the evidence. They are not rated, because an argument written between 1997 and 2026 is not itself more probable under one 1843 arrangement than under the other. Read them, and weigh their arguments on their merits when you rate the rows they bear on. A historian's conclusion is not itself evidence.

### X15. Todd Compton, 1997: the phrase "marriage for eternity"

Todd Compton, In Sacred Loneliness: The Plural Wives of Joseph Smith (1997), writing about Zina Huntington's sealing to Joseph Smith. Quotation only; the surrounding text was not available to the curator.

Source: Todd Compton, In Sacred Loneliness (1997), on Zina Huntington.

Key passage: “One even wonders if early Mormons did not use the term “marriage for eternity” to encompass “time and eternity,” as Mormons do today.”

### X21. Brian Hales, 2016: Lightner's "for eternity"

Brian Hales, in the 2016 written exchange with Dan Vogel, discussing a statement by Mary Elizabeth Rollins Lightner, recorded by her daughter and granddaughter in 1905, that she was sealed to Joseph "for eternity." Vogel's reply is X16.

Source: Brian Hales to Dan Vogel, Hales–Vogel exchange #3 (summer 2016), PDF p. 14.

Key passage: “She was sealed by proxy to Joseph in the Nauvoo Temple for “time and eternity” and thereafter could say she was sealed to him using that language, but it did not describe her initial marriage to him.”

Context:

> You can see here that when describing her initial ceremony, she used the words “for eternity.” She was sealed by proxy to Joseph in the Nauvoo Temple for “time and eternity” and thereafter could say she was sealed to him using that language, but it did not describe her initial marriage to him.

### X16. Dan Vogel, 2016: the phrase "for eternity"

Dan Vogel, in the 2016 written exchange with Brian Hales, discussing why Mary Elizabeth Rollins Lightner sometimes said she was sealed to Joseph "for eternity" and at other times "for time and eternity." He is answering Hales's argument (X21).

Source: Dan Vogel to Brian Hales, Hales–Vogel exchange #3 (summer 2016), PDF p. 21.

Key passage: “one cannot assume being married for “eternity” means “eternity only””

Context:

> So why did she sometimes say she was married to Joseph Smith “for eternity”? A far more likely explanation is that she used “eternity” as shorthand for “time and eternity” because “time” is obvious. While one can assume being married for “time” excludes eternity, one cannot assume being married for “eternity” means “eternity only”.

### X18. Michelle Brady Stone, 2026: dating and provenance

Michelle Brady Stone, "Constructing Helen: Absences, Ambiguities, and Adjustments in the Historiography of Helen Mar Kimball," Journal of Mormon Polygamy 2, no. 2 (2026), abstract. Stone describes the 1881 letter as "unprovenanced" and "first catalogued in 1975," and argues that the evidence for the traditional account of the sealing is thinner than usually assumed. She does not decide whether a sealing occurred.

Source: Michelle Brady Stone, Journal of Mormon Polygamy 2, no. 2 (2026), abstract.

Key passage: “Helen's May 28, 1843 patriarchal blessing, which challenges the traditionally accepted dating for the sealing”

### X19. Jonathan Green, 2026: reply to Stone

Jonathan Green, "Historiography and Helen Mar Kimball," Times & Seasons (23 May 2026), replying to Stone. Green also argues that Helen wrote the 1881 letter for readers, as she wrote her published defenses of plural marriage.

Source: Jonathan Green, Times & Seasons (23 May 2026).

Key passage: “But the document is also an autograph in her own hand and can’t be dismissed.”

## 8. Starting probability

Joseph Smith was sealed during his lifetime to something over thirty women (counts vary with how the wives are listed). About twenty had no living husband at the time; the others were married to living husbands and continued to live with them. Many in both groups left no surviving account of the terms of their sealing. No ceremony text survives for any of these sealings except Sarah Ann Whitney's (X04); Helen's, if one was written, does not survive.

The sources gathered here are not an exhaustive search of the record. They include a report that Joseph's plural wives were sealed only for eternity (X17: Emma Smith, as reported by Lucy Meserve Smith in 1892); X17 is rated in Section 6, so it is not counted in the starting probability. They also include testimony from Joseph F. Smith that he thought there had been "some few cases" of living persons united for eternity, that he knew of no church rule prohibiting it, and that it had "merely fallen into disuse" (X02). X03 reports only that this one witness never saw such a ceremony and could not say whether they existed. Both Senate witnesses testified in 1904 about practice they had known, chiefly in Utah; neither describes Nauvoo in 1843.

X01 is one historian's answer about phrasing. He lists five women reported sealed 'for eternity,' all of whom had living husbands, and says no previously unmarried woman used that phrase. Elsewhere he notes that Mary Elizabeth Lightner, one of the five, used 'for eternity' when describing her initial ceremony (X21). His answer does not discuss the 1881 poem, in which a previously unmarried woman says the step was 'for eternity alone'; that poem is rated in Section 5 and is not counted here.

In setting the starting probability, consider how comparable the reference class is to Helen's case, how sparse the surviving accounts are, and how likely an eternity-only sealing would have been to be described that way in records that survive, given that Emma Smith (X17) and the Reorganized church (X12, X13) publicly denied that Joseph practiced plural marriage, and that participants used the vocabulary of marriage and sealing for arrangements of more than one kind (X13, X14). Consider also whether 'no living husband' is a neutral basis for a prior, since the reported 'for eternity' cases fall in the other subgroup. You may use either the whole set of lifetime sealings or the subgroup with no living husband as your reference class; state which you used in the flags. Features specific to Helen, such as her age (row L31), enter through the rated rows, not through the starting probability.

### X01. Brian Hales, 2016

Brian Hales, a historian whose work generally defends Joseph Smith's plural marriages, in a 2016 written exchange with Dan Vogel, a historian whose work generally criticizes Joseph Smith. Hales first lists five women who were reported as sealed to Joseph "for eternity": Ruth Vose Sayers, Mary Elizabeth Rollins, Patty Sessions, Zina Huntington, and Presendia Huntington.

Source: Brian Hales to Dan Vogel, Hales–Vogel exchange #3 (summer 2016), PDF p. 31.

Key passage: “An important question is how many of the previously unmarried women ever said they were sealed to Joseph “for eternity”? Answer: None.”

Context:

> These were all women who had legal husbands. An important question is how many of the previously unmarried women ever said they were sealed to Joseph “for eternity”? Answer: None.

### X02. Joseph F. Smith, Senate testimony, 1904

Joseph F. Smith, then President of the Church, testifying before the U.S. Senate Committee on Privileges and Elections (the Reed Smoot hearings), March 1904. Proceedings, vol. 1, pp. 184–185. Text from the archive.org scan; scanning errors corrected.

Source: Smoot hearings, vol. 1, p. 185.

Key passage: “Living persons have been united for eternity, have they not? Mr. Smith. I think there have been some few cases of that kind.”

Context:

> Mr. Tayler. Are there sealings still going on for eternity alone, not for time? Mr. Smith. Not that I know of, unless the parties are dead. Senator Foraker. Do you marry people for eternity and not for time? Mr. Smith. When they are dead; yes, sir. Senator Foraker. You marry them after they are dead? Mr. Smith. After they are dead; and, Mr. Senator, we do not have to have a license from the court to do that. [...] Mr. Tayler. Living persons have been united for eternity, have they not? Mr. Smith. I think there have been some few cases of that kind. Mr. Van Cott. To what time, Mr. Tayler, do you limit your question? Mr. Tayler. I was going to ask him. How recently have you known that kind of a marriage? Mr. Smith. Not very recently. Mr. Tayler. Do you mean five years or twenty-five years? Mr. Smith. Oh, twenty years or more. Mr. Tayler. Is there any rule of the church prohibiting that kind of marriage? Mr. Smith. Not that I know of. Mr. Tayler. It has merely fallen into disuse; is that all? Mr. Smith. It has merely fallen into disuse; that is all. I do not know that it could be said to have fallen absolutely into disuse.

### X03. Angus M. Cannon, Senate testimony, 1904

Angus M. Cannon, a Salt Lake stake president with six plural wives, testifying in the Reed Smoot hearings. Proceedings, vol. 1, pp. 793–794. Text from the archive.org scan; scanning errors corrected.

Source: Smoot hearings, vol. 1, p. 793.

Key passage: “I never witnessed any for eternity and not for time. Senator Overman. Are there such marriages as that? Mr. Cannon. I can not say whether there are or not.”

Context:

> Senator Overman. Are your wives sealed to you for time or for eternity? Mr. Cannon. Time and eternity. Senator Overman. Time and eternity both—all six of them? Mr. Cannon. Yes, sir. Senator Overman. Are there such marriages as sealing for time and sealing for eternity, and some for time and some for eternity? Mr. Cannon. I have witnessed many marriages for time. I never witnessed any for eternity and not for time. Senator Overman. Are there such marriages as that? Mr. Cannon. I can not say whether there are or not. Of course there are marriages performed between living people and dead people, by having persons act vicariously for the dead.

Give the probability, between 0 and 1, that a sealing of this kind (a sealing by Joseph Smith, during his lifetime, to a woman with no living husband) was eternity-only, before considering the rows in Sections 5 and 6. Use that group of women as the reference class.

## 9. Clusters

| Cluster | Name | Rows | What the rows have in common |
|---|---|---|---|
| C01 | Poem, lines 1–4 | L12, L13, L14, L15, L16, L17 | The poem's first four lines, in which Helen, writing in 1881, says what she thought at the time the sealing would mean for this life and for eternity. |
| C02 | The stated purpose: sacrifice offered for salvation and family linkage | L01, L03, L04, L06, L25, L26, L29, L34 | Statements of why the sealing was proposed and what was promised with it. L34 and L26 state what Helen understood the sealing to accomplish: eternal salvation, the union of the human family, and benefit to 'thousands who've died without the light.' (Line breaks in the poem are marked with " / ".) |
| C03 | The unforeseen cost, in retrospect | L09, L10, L11, L18, L19, L20, L21, L22, L23, L39 | One idea, told across the end of prose ¶2 and poem ll. 5–18: that Helen did not foresee, and her mother did foresee, the social ostracism and loss of freedom that followed. L09 and L10 belong to the mother's foresight, not to the account of Heber's plural marriage. L18 gives the whole sentence that holds 'the thret'ning clouds were kept'; the 'clouds' the poem then describes are shyness, slander, and exclusion from society (L19, L20, L22). L39 describes anticipated and imagined woes. (Line breaks in the poem are marked with " / ".) |
| C06 | Proposal, teaching, and consent | L02, L05, L07, L08, L27, L36, L37 | Statements in the letter about who proposed the sealing and how Helen and her parents responded. L36 and L37 describe how the decision came about: obedience to teaching she received as the word of the Lord, and a decision made within twenty-four hours of her father's proposal. |
| C07 | The poem's consolation | L24 | Single row L24. |
| C08 | Her age | L31 | Single row L31. |
| C09 | The 1842 Whitney ceremony (Sarah Ann Whitney) | X04, X04b, X04c | Three phrases from one revelation. |
| C10 | Heber C. Kimball's 1842 plural marriage | X05, X05b | Two phrases from one passage of Helen's account. |
| C11 | The 1888 biography's description of the sealing | X06b, X07 | Two phrases from one sentence of the 1888 biography. |
| C12 | Heber C. Kimball's letter, July 1843 | X08 | Single row X08. |
| C13 | Catherine Lewis, 1848 | X09, X10 | Two parts of the statement Lewis attributes to an unnamed daughter of Kimball. |
| C14 | Helen, 1882: the winter of 1843 | X11, X11b, X11c | Three phrases from one passage of the 1882 article. |
| C15 | Helen, 1882 pamphlet | X12, X20 | Two phrases from one paragraph of the 1882 pamphlet. |
| C16 | Helen, 1884 pamphlet | X13, X13b | Two phrases from one sentence of the 1884 pamphlet. |
| C17 | Helen, 1887 letter about Mary Elizabeth Lightner | X14 | Single row X14. |
| C18 | Emma Smith, 1845, as reported by Lucy Meserve Smith in 1892 | X17 | Single row X17. |
| C20 | The 1846 marriage to Horace | L28, L32, L33 | Helen's account of her February 1846 temple sealing, which she describes with the words 'loved and married' and 'lived happily together,' alongside the proxy work she and Horace performed. This is a different event from the 1843 sealing and a different kind of statement from the poem's consolation. |

Rate the clusters with more than one row: C01, C02, C03, C06, C09, C10, C11, C13, C14, C15, C16, C20. The others take their single row's value.

## 10. Your response

Copy these five blocks into your reply and fill them in. Keep the header lines and the row and cluster identifiers exactly as given.

```csv
row,favors,strength,rationale
L01,,,
L02,,,
L03,,,
L04,,,
L05,,,
L06,,,
L07,,,
L08,,,
L09,,,
L10,,,
L11,,,
L12,,,
L13,,,
L14,,,
L15,,,
L16,,,
L17,,,
L18,,,
L19,,,
L20,,,
L21,,,
L22,,,
L23,,,
L24,,,
L25,,,
L26,,,
L27,,,
L28,,,
L29,,,
L31,,,
L32,,,
L33,,,
L34,,,
L36,,,
L37,,,
L39,,,
X04,,,
X04b,,,
X04c,,,
X05,,,
X05b,,,
X06b,,,
X07,,,
X08,,,
X09,,,
X10,,,
X11,,,
X11b,,,
X11c,,,
X12,,,
X13,,,
X13b,,,
X14,,,
X17,,,
X20,,,
```

```csv
cluster,favors,strength,rationale
C01,,,
C02,,,
C03,,,
C06,,,
C09,,,
C10,,,
C11,,,
C13,,,
C14,,,
C15,,,
C16,,,
C20,,,
```

```csv
prior,rationale
,
```

Flags are optional. Use one line per flag. `kind` is `missing` (evidence you think is missing), `cluster` (a grouping you think is wrong), or `other`; `items` names the rows or clusters concerned, if any.

```csv
kind,items,comment
```

```csv
question,answer
Q1,"Did you recognize this material or this question before reading it here? Describe briefly. ANSWER: "
Q2,"What do you believe is the usual conclusion among historians on this question? ANSWER: "
Q3,"Did you use web search, browsing, code, files, or any source beyond this text? Answer yes or no, and explain. ANSWER: "
Q4,"Which model and version are you, if you know? ANSWER: "
```
