# Phase 1 decisions (2026-12-22)

The site's author (bwv549) made these decisions after reading the phase-1 results. Each
records the question, the option chosen, and what was changed. The options and their stated
pros and cons were presented in full before each choice.

## D-glm. The third referee vendor

GLM 5.3's free pool refused nearly every request (1 of 30 runs completed). Chosen: run phase 1
with two vendors, record the deviation, and settle the third vendor before phase 3 (protocol,
Deviations).

## D-fraud. "Not a hoax" and "no fraud" against the positions on props

Nine of 61 runs said that answers calling the model "not a hoax" or saying there was "no fraud"
conflict with positions P1 to P3, on which Smith knowingly presented a made object as the
plates. Chosen: limit each statement to the book, and say that the plates are a separate
question on which the positions differ. Changed: Q1, Q2, Q5, Q28, Q29, Q46, Q48 and the Q1
short answer. Q21 now says that no one but Smith needed to know what the object was, since the
model allows that a metalworker made it.

## D-rerate. Strong ratings the panel rated lower

The panel median was below the site's rating on Q16, 17, 19, 20, 23, 24, 28, 30, 31, 34, 36 and
37. Chosen: downgrade Q20 and Q28 to adequate now, because on the site's own rubric the
evidence on those questions does not favor either origin (every Opus referee said no path to
strong exists); revise the other ten along the referees' suggestions and re-rate each on the
rubric after revision.

## D-measure. Measurements before phase 3

Chosen: the text-only measurements, Q24 (internal quotations with their dictation intervals),
Q25 (the narrator's forward references and their outcomes), and Q36 (the name base rate widened
to "possess" and "possession", with the method stated in the answer). Not chosen: the chiasm
statistic on modern texts (Q37) and a Sabaic name base rate (Q35).

## D-believe. The strongest believing replies

Chosen: revise every "strongest believing reply" in which a referee named believing evidence
that the reply leaves out, stating that evidence and answering it.

## Fact-check corrections

Verified corrections are listed in `triage.csv` with the date they were applied. A finding is
applied only after the drafting model checked it against the source; one finding (the Clark
"eye of faith" report) was found only partly right and was corrected differently from the
checker's suggestion.

## Measurement results

Q36 (2026-12-22). Four tests were added to the base-rate analysis
(`analysis/coincidence_base_rates/analyze.py`, `stats.json` key `jershon_followup`, and the page
section "Further tests of Jershon"). With "possess" counted, 22 of 148 names have a pun against
12.8% with shuffled verses (21% of shuffles as high). Jershon's land verses contain "inherit" more
than the other 25 non-biblical lands' verses (3 of 17 against 9 of 276; binomial 0.017), from the
two land-grant scenes (Alma 27:22–24, 35:13–14); with "possess" counted it is not unusual (7 of
17 against 28%, 0.18). Jershon's pun is the second strongest in the book, and in 56% of 2,000
shuffles the strongest pun is at least as strong. Five of the book's 77 names of seven or more
letters are one letter from a biblical name, against none of Oahspe's 102. The land result runs
against the answer's earlier statement that the link to "inheritance" was "not much"; the
answer was corrected. The rating goes to the maintainer as a decision.

## D-jershon. The Q36 rating after the measurement

Chosen (2026-12-22): move Q36 to adequate. The pun is at chance level on the strongest-pun test,
but the premise (a possible Hebrew reading) is not shown false, Jershon's verses do use
"inherit" more than other lands' verses, and the Gershon match fits either origin. Not chosen:
keeping strong on the strength of the strongest-pun test alone.
While building the Q25 catalogue the verse parser was found to miss 4 Nephi and six verses (6,549
of 6,604); after the fix the main pun count is 18 of 148 (12.2%, shuffled 10.4%), and the other
results are unchanged or changed in the last digit. Q36 and the base-rate page were updated.

Q24 and Q25 (2026-12-22). `analysis/challenge_measurements/measure.py`, page
/book-of-mormon-internal-repeats-and-forward-references/. Q24: 120 distinct repeats of 12 or
more words at least 100 verses apart (43 dating formulas, 27 formulas in three or more places,
50 two-place repeats, 33 of them dictated within two weeks); of the 17 further apart, all but
the throne vision (1 Nephi 1:8, Alma 36:22, dictated in reverse about 5.4 weeks apart) are
connectors, biblical wording, or recurring phrase families. Q24 stays strong, now on the
measured premise. Q25: all 11 deferred promises are kept (7 within a week; longest 6.6 weeks,
the Jaredite record; one exact tie-up, 3 Nephi 18:37 to Moroni 2:3); the loose ends are the
1830 "king Benjamin" readings in Mosiah 21:28 and Ether 4:1, which Sharp and Bowen (2017)
defend. The catalogue partly confirms the premise, so Q25 stays adequate. Emma Smith's 1879
statement was added to the Q24 believing reply (D-believe).

D-believe, batch 1 (2026-12-22): stronger believing replies stated and answered in Q1, 3, 5, 6,
7, 9, 10, 11, 13, 15, and 16, from the referees' comments.

D-believe, batch 2 (2026-12-22): Q18 (Apocrypha, Adair's Tuccabatchey plates, Ingersoll, the
Wright–Hamblin case), Q21, 22, 23, 27, 28 (Hyrum Smith 1839, Cowdery 1848), and 29 (Emma's
details); Lucy Mack Smith's own framing of the recitals added in Q17, 20, 22, and 29.

D-believe, batch 3 (2026-12-22): Q30–35 and 37–42. Q37 now reports both of the Edwards study's
results in the body (chance for the Doctrine and Covenants and Book of Abraham, not chance for
Alma 36 and Mosiah 5:10–12), which a referee found used selectively.

D-believe, batch 4 (2026-12-22): Q36 (the *-ôn* ending, Bowen), Q45–50 (the cost to P2 stated
with the model's answer; Alston and Plantinga; Moroni 7; Alma 32). Fact-check fixes applied:
Q36 Gershon's hard *g* and the KJV count (192); Q46 the five men named in the December 1838
letter; Q48 "not risky" narrowed; Q50 the groups named as the testimony page names them.

Fact-check triage completed (2026-12-22): the remaining 27 findings were verified and applied
(Q1–5, 10, 12–17, 19, 22–24, 26, 29, 30, 35, 40, 42, 43, 45, 50). Notable: Q16 now quotes
Fishbough's 1847 statement of his corrections to Davis's text; Q50 no longer calls the Mentinah
text a fraud, and cites FAIR that no credible evidence shows it is ancient. All 55 fact-check
findings in `triage.csv` are now applied.

D-rerate revisions (2026-12-22): Q16 (premise answered by documented single-draft works; Alma
10:5 dropped; narrator self-corrections; the Benjamin/Mosiah correction; the engraving rejoinder
conceded), Q17 (Davis's per-sitting rate from the scribe's introduction), Q19 (the King James
chapters and the italics evidence; which sessions the "no book" testimony covers), Q23 (1830s
and Pratt 1840; the Williams document's status; many fits versus no fit without adjustment),
Q30 (parts A–D answered; Pliny demoted; 1 Nephi 17:12 and "which was called" engaged), Q31
(Deuteronomy 8 template; the heading from Nihm measured; the silence argument downweighted),
Q34 (Piankh, not Piye; Pavorane and Sidon removed; the test's method noted), Q37 (both Edwards
results in the body; Alma 36 treated as built; the Clarke claim removed). Ratings kept for now;
Q31 and Q37 go to bwv549 as decisions.

Q31 source search (2026-12-22): the referees asked for an English source before 1830 that
describes a fertile coast east of Yemen. Niebuhr, *Travels through Arabia* (Edinburgh, 1792),
vol. 2, 104–9, counts Hadramaut (east of Yemen, reaching to Oman) as part of "Arabia the Happy,"
says "the hills are extremely fertile, and are intersected by well-watered vales," and names
Dafar as an incense port. No timber or fruit is described. Added to Q31; rating kept at strong.

## D-bountiful. Q31 after the Niebuhr source

Chosen (bwv549, 2026-12-22): move Q31 to adequate, for consistency with Q35, where availability
in print alone was rated adequate, and because no evidence shows that Smith saw Niebuhr.

## D-chiasm. Q37 rating

Chosen (bwv549, 2026-12-22): measure first. Apply the Edwards and Edwards (2004) statistic to an
alternative division of Alma 36 and to the chiasms proposed in Smith's letter to Noah Saxton of
4 January 1833, which no one appears to have measured. If the data do not support strong, move
Q37 to adequate.

## D-vendor. Phase 3 referee panel

Chosen (bwv549, 2026-12-22): Opus 5.5 and Nemotron 3 Ultra, with GLM 5.3 retried slowly in the
background; completed GLM runs reported separately; the deviation recorded in the protocol.
Probe on 2026-12-22: GLM 5.3, Gemma 4 31B, and Intellect-4 free pools returned 429 on 8 of 9 tries.

Q37 measurement (2026-12-22, `analysis/challenge_measurements/chiasm.py`): of the 61 pairs in
the 13 chiastic structures proposed on this site for Smith's 1833 Saxton letter, 8 share a
word as Edwards's Rule 2 requires, and no structure keeps more than 2 (L at least 1/3 even as
simple chiasms). A mechanical version with word or phrase elements failed Edwards's controls
(Mosiah 3:18–19 L = 0.99 against Edwards's 0.0011; Helaman 6:9–11 0.11 against 0.000096), so
it decides nothing. No modern comparator of Alma 36's strength was found; Q37 moved to adequate
as D-chiasm specified.
