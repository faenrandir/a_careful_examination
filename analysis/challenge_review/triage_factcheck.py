"""Write phase1/triage.csv rows for the fact-check findings and the drafter's verification.

Each row: id, question, origin, finding, verification, verdict, action. Verdicts: confirmed (the
drafter checked the source and the finding holds), partly, rejected, pending (not yet checked).
Actions: fix (wording or citation), decide (rating or substantive claim; goes to bwv549), none.
"""
import csv
import pathlib

OUT = pathlib.Path(__file__).resolve().parents[2] / "static/documents/challenge_review/phase1/triage.csv"
BOM = "Book of Mormon text (Project Gutenberg, analysis/coincidence_base_rates/cache/bom.txt)"
ROWS = [
    (14, "Linked witness chart is an empty WIP page", "content/documents/book_of_mormon/witnesses/chart.md has one empty row", "confirmed", "fix"),
    (19, "Same empty witness chart cited for dictation without notes", "as above", "confirmed", "fix"),
    (17, "Quotation 'nobody has ever even claimed ...' is from question 20, not 17", "challenge_2026-12-21.txt lines 172, 181", "confirmed", "fix"),
    (17, "Lucy Mack Smith 1853 reads 'mode of travelling', not 'travelings'", "archive.org BiographicalSketchesOfJosephSmithTheProphet (1853), djvu text", "confirmed", "fix"),
    (20, "Same Lucy Mack Smith misquotation", "as above", "confirmed", "fix"),
    (22, "Same Lucy Mack Smith misquotation", "as above", "confirmed", "fix"),
    (50, "Paul H. Dunn was a General Authority from 1964, not 1976", "checker: Church History Biographical Database; 1976 is the First Quorum date; consistent with standard references", "confirmed", "fix"),
    (5, "'choice above all other lands' is 1 Ne 2:20, Ether 2:7, 10, 15; Ether 2:12 says 'a choice land'", BOM, "confirmed", "fix"),
    (6, "Alma 3:4: the Amlicites mark themselves 'after the manner of the Lamanites'", BOM, "confirmed", "fix"),
    (6, "Alma 44:12-14: scalp taken during the parley, before Zerahemnah's defeat", BOM, "confirmed", "fix"),
    (9, "Ten Commandments run Mosiah 12:35-13:24, not 13:12-24", BOM, "confirmed", "fix"),
    (9, "'all the fruit of the vineyard' already in Jacob 5:28", BOM, "confirmed", "fix"),
    (9, "Matthew 19:30 KJV reads 'many that are first shall be last'", "KJV text (analysis/coincidence_base_rates/cache/kjv.txt)", "confirmed", "fix"),
    (9, "'Hess and others' is Wilford M. Hess alone; finds botany sound in most, not all, points", "checker: RSC chapter by Wilford M. Hess", "confirmed", "fix"),
    (16, "Words of Mormon 1:3-7 gives a reason for a second account, not an account of a lost one", BOM, "confirmed", "fix"),
    (16, "A. J. Davis's text was edited by Fishbough, not 'published as dictated'", "checker: William Davis, Visions in a Seer Stone; Fishbough, scribe's introduction (1847), xviii-xix: grammar corrected, redundancies pruned, a few sentences struck or supplied. Q16 now says so", "confirmed", "fix"),
    (31, "1 Ne 17:4: eight years is the whole wilderness period, not after Nahom", BOM, "confirmed", "fix"),
    (33, "Ether 15:2 quotation runs 'nearly two millions of his people' and 'two millions of mighty men' together", BOM, "confirmed", "fix"),
    (38, "Hel 12:13 ('if he say unto the earth: Move, and it is moved') and Hel 10:8 do not have the stated form exactly", BOM + " (current text; earliest text has the if-and)", "partly", "fix"),
    (37, "Boyd and Farrell Edwards are physicists, not statisticians", "checker: USU physics faculty; Q37 now says physicists", "confirmed", "fix"),
    (1, "Vogel's view is a pious fraud (P2), not sincere belief", "checker: Making of a Prophet summary; matches Vogel 2004 preface; settled under D-fraud-a: Q1 now names Vogel's version as the model's P2", "confirmed", "fix"),
    (1, "Kingston revelation: 'sell a copyright', not 'secure'", "checker: Deseret News transcription; Q1 now says 'sell a copyright'", "confirmed", "fix"),
    (2, "'a few hours a day at the scribe's pace' has no source", "checker; Q2 now gives Q17's arithmetic (4,200 words a day; about 4.5 hours at 15 words a minute)", "confirmed", "fix"),
    (3, "Pelagian replies match 'point by point' overstates; page notes variance", "site page line 24: 'significant variance in justification, rationale, and presentation'", "confirmed", "fix"),
    (3, "Premortal-existence page quotes no preacher on premortal existence", "site page: Alma 13:3 'points more towards the foreknowledge of God'; no preacher on premortal existence quoted", "confirmed", "fix"),
    (3, "Campbell 'first reviewer to analyze' (Cole's Reflector earlier)", "checker; Q3 now says 'an early and extended review'", "confirmed", "fix"),
    (4, "Name the Qur'an translation quoted", "checker: quran.com 4:80; Q4 now names Saheeh International", "confirmed", "fix"),
    (5, "Pride/riches/fine apparel as revival stock: cited pages do not cover it", "checker: site pages; Q5 now cites the Methodist General Rules (1743), 'the putting on of gold and costly apparel' (umc.org)", "confirmed", "fix"),
    (10, "Ellen White 'visions for seventy years' overstated; co-founder", "checker: search results; Q10 now says a founder, claims from 1844 to her death in 1915", "confirmed", "fix"),
    (12, "Taves (2016) studies three founders, not ordinary people", "checker: Princeton UP; Q12 now names the three cases", "confirmed", "fix"),
    (13, "'single pass' needs qualifying; 'many' reversals but three examples; Vogel/Hamer convergence not shown", "checker: site pages; Q13 qualifies one draft (116 pages, rereading), drops 'many', drops Hamer and cites Vogel 2004 and Davis 2016", "confirmed", "fix"),
    (14, "Emma's 1828 scribal role uncertain; Metcalfe asserts but has not shown", "checker: Church history topic; site page; Q14: Emma 'by her own account'; Metcalfe 'argues'", "confirmed", "fix"),
    (15, "Isaac Hale did not watch the stone-in-hat dictation", "checker: Howe 1834, 262-266; Q15 now says he knew Smith as a treasure seer and lived beside him in 1828", "confirmed", "fix"),
    (17, "A. J. Davis was 19-20 during the dictation (Nov 1845-Jan 1847)", "checker; Q17 now says nineteen and twenty", "confirmed", "fix"),
    (19, "Alling identified by the 1908 Wayne County Journal, not Vogel; visits undated", "checker: Vogel EMD entry; Q19 now says 'attributed to William Alling' and that the visits are undated", "confirmed", "fix"),
    (22, "JSP does not say the Articles were written before dictation ended", "checker: JSP; Q22 now says 'the month the dictation ended'", "confirmed", "fix"),
    (24, "Same Articles dating", "checker: JSP; Q24 likewise", "confirmed", "fix"),
    (23, "Early Saints first placed the narrative around the Great Lakes", "checker; Q23 now says the first placement was the Great Lakes region", "confirmed", "fix"),
    (26, "Voree witnesses (1845) attested undisturbed ground; the seven (1851) handled plates", "checker; Q26 now distinguishes the four of 1845 from the seven", "confirmed", "fix"),
    (27, "Clark's 'eye of faith' is thirdhand, 1827-28, plates covered, not the 1829 vision", "Clark, Gleanings by the Way (1842), 256-257 (archive.org gleaningsbyway00clarrich): secondhand (a Palmyra lawyer to Clark), undated, placed by Clark with the Three's testimony and echoing it ('shown unto me by the power of God and not of man'); only the closing clause mentions a cloth. Q28 now names the source", "partly", "fix"),
    (27, "'in the spirit ... in the body also' is Whitmer only", "Whitmer to Anthony Metcalf, 1887 (quoted on the witnesses page); Harris's double description is Clark's report. Q27 now attributes each", "confirmed", "fix"),
    (28, "Harris rebaptized 1842; in the church in 1844", "checker: Wikipedia; Q28 now says back in the church by the early 1840s", "confirmed", "fix"),
    (29, "Book of Abraham produced 'the same way' not supported by the Gospel Topics essay", "checker; Q29 now says only that he produced it as a translation", "confirmed", "fix"),
    (30, "Pliny quotations are Bostock and Riley (1855); Holland 1601 differs", "checker; Q30 now names Bostock and Riley as the translation quoted", "confirmed", "fix"),
    (35, "'other European maps ... NHM-related names' is Jenkins quoted by Lindsay", "checker; Q35 now attributes the words to Jenkins, granted by Lindsay", "confirmed", "fix"),
    (36, "Gershon begins with a hard g in Hebrew", "checker; standard Hebrew pronunciation. Q36 now says so and attributes the soft g to an English reading", "confirmed", "fix"),
    (40, "The KnoWhy quotes Welch directly", "checker; Q40 now attributes the words to Welch", "confirmed", "fix"),
    (41, "Romans 11 and Isaiah 5 are not in the 'New Testament influence' section", "possible-sources.md: Romans 11 under 'Patchwork', Isaiah 5 under 'Old Testament'; Q41 links the NT anchor", "confirmed", "fix"),
    (42, "Smith log home on the Palmyra side (Wayne County from 1823)", "checker; Q42 now places the log house in Palmyra", "confirmed", "fix"),
    (43, "Kowallis: writer gathered information; 'eyewitness account' overstates", "checker: BYU Studies 37:3; Q43 no longer says 'eyewitness account'", "confirmed", "fix"),
    (45, "Tar and feathering on the night of 24-25 March 1832", "checker; Q45 now says 24-25 March", "confirmed", "fix"),
    (46, "'too mean to mention' names five men", "JSP letter of 16 December 1838 (site excerpt): McLellin, John Whitmer, David Whitmer, Cowdery, Harris. Q46 now lists them and dates the letter to Liberty Jail", "confirmed", "fix"),
    (47, "Comparison page does not discuss the Qur'an or Ellen White", "the_principles_of_nature_challenge.md never mentions the Qur'an or Ellen White; Q47 places the link after all three", "confirmed", "fix"),
    (49, "Quotations are from a 2014 New Era article, not missionary teaching", "testimony page lines 196-202: the three phrases are quoted from the New Era; Preach My Gospel is cited only for the general point", "confirmed", "fix"),
    (50, "'flowing unto you' in Richards' report; Mentinah 'fraud' unsupported", "checker; Q50 now quotes Richards ('flowing unto you') and cites FAIR for no credible evidence of antiquity, not 'fraud'", "confirmed", "fix"),
]


APPLIED = ['Linked witness chart', 'Same empty witness chart', "Quotation 'nobody", 'Lucy Mack Smith 1853 reads', 'Same Lucy Mack Smith misquotation', 'Paul H. Dunn', "'choice above", 'Alma 3:4', 'Alma 44:12', 'Ten Commandments', "'all the fruit", 'Matthew 19:30', "'Hess and others'", 'Words of Mormon', '1 Ne 17:4', 'Ether 15:2', 'Hel 12:13', 'Pelagian', 'Premortal', 'Romans 11 and Isaiah 5', 'Comparison page', 'Quotations are from a 2014', 'Harris rebaptized', "Clark's 'eye of faith'", "'in the spirit ... in the body also'", "Gershon begins with a hard g", "'too mean to mention'"]
APPLIED += ["A. J. Davis's text was edited", 'Boyd and Farrell Edwards are physicists', 'Kingston revelation', "'a few hours a day", "Campbell 'first reviewer", "Name the Qur'an translation", 'Pride/riches/fine apparel', 'Ellen White', 'Taves (2016)', "'single pass' needs qualifying", "Emma's 1828 scribal role", 'Isaac Hale did not watch', 'A. J. Davis was 19-20', 'Alling identified', 'JSP does not say the Articles', 'Same Articles dating', 'Early Saints first placed', 'Voree witnesses (1845)', 'Book of Abraham produced', 'Pliny quotations', "'other European maps", 'The KnoWhy quotes Welch', 'Smith log home', 'Kowallis: writer gathered', 'Tar and feathering', "'flowing unto you'", "Vogel's view"]


def main():
    with OUT.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "question", "origin", "finding", "verification", "verdict", "action", "applied"])
        for i, (q, finding, ver, verdict, action) in enumerate(ROWS, 1):
            done = "2026-12-22" if any(finding.startswith(a) for a in APPLIED) else ""
            w.writerow([f"F{i:03d}", q, "factcheck", finding, ver, verdict, action, done])
    print(OUT, len(ROWS))


if __name__ == "__main__":
    main()
