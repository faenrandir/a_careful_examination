```csv
row,favors,strength,rationale
L01,eo,1.1,"A dynastic motive of connecting the families fits a next-life tie slightly better, but 'offered me to him' is also ordinary language for giving a daughter in marriage."
L02,neither,1,"That Joseph later told her of her father's offer says nothing about whether the sealing carried a claim in this life."
L06,eo,1.1,"The promise is wholly about eternal reward, which fits EO slightly better, though the Whitney ceremony joined similar promises to a marriage for time."
L07,te,1.2,"'Gave myself to purchase' frames the step as a personal sacrifice with a cost, which is somewhat more expected if something in this life was given up."
L08,te,1.4,"The mother's reluctant deferral and 'bleeding heart' are more expected if she understood consequences for her daughter in this life, though grief at an eternal tie is possible."
L12,te,1.5,"The past-tense framing of what she thought suggests an expectation later corrected, which points to a mismatch of understandings that counts as TE."
L13,eo,1.5,"She states that she expected her time in this life to stay her own, which is required under EO but also fits a TE case in which she misunderstood."
L14,eo,2,"This is the most explicit statement that she understood the step as for eternity alone, discounted because it is governed by 'I thought' and written 38 years later."
L15,eo,1.1,"Expecting no visible change fits EO slightly, but secrecy attended all Nauvoo plural sealings."
L16,eo,1.5,"Repeats the expectation of freedom through time, with the same limits as L13."
L17,eo,1.3,"She expected life to go on unchanged, which fits EO, but it is stated as an expectation and repeats the idea of L13 and L16."
L24,te,1.5,"Consolation against weeping and mourning implies the step brought distress in this life that she had not expected, which is more likely if it had effects in this life."
L25,neither,1,"Defending her father's aim as celestial is about equally expected under either hypothesis."
L26,neither,1,"Benefit to the dead concerns eternal doctrine and has no bearing on terms in this life."
L27,te,1.1,"Reluctance overcome only by her father's authority hints that the step weighed heavily, but reluctance is plausible under either hypothesis."
L28,neither,1,"The 1846 proxy sealing to Joseph with marriage to Horace for time was standard for Joseph's sealed wives and fits both hypotheses."
L29,neither,1,"Valuing the eternal promises and the 'chain' is expected under both hypotheses."
L30,te,1.1,"Using the surname Smith shows she identified as Joseph's wife, which is marginally more expected under TE but compatible with a wife for eternity."
L31,eo,1.2,"Her youth and residence at home make a ceremonial dynastic sealing somewhat more plausible than for an adult, though a deferred marriage counts as TE and her mother's grief over her youth cuts the other way."
X04,te,2,"The closest parallel, an unmarried teenage daughter of a close associate with similar family promises, was sealed explicitly for life and eternity, though Helen's own ceremony text is unknown."
X05,te,1.1,"Joseph rejecting Heber's preference for nominal elderly wives and requiring a real wife suggests he saw plural marriage as real, but this is another marriage and bears only weakly."
X06,eo,1.1,"'Golden link' joining the houses forever stresses a dynastic eternal purpose, a slight fit for EO."
X07,te,1.1,"'Given to the Prophet in the holy bonds of celestial marriage' is marriage language, but the period term covers both kinds of sealing."
X08,neither,1,"General fatherly counsel mentioning both this life and eternal worlds does not discriminate."
X09,te,2,"If accurate, she had thought the sealing mere ceremony and found it was more, though the source is hostile, the daughter is unnamed, and 'more than ceremony' may refer to her obligations as a widow after Joseph's death."
X10,te,1.3,"'Deceived' again implies mismatched understandings, and the family-salvation detail matches the then-unpublished 1881 account, which lends Lewis some credibility."
X11,te,1.6,"Joseph prompting her father to restrict her social life after the sealing, and her resentment at lost freedom, suggest a claim in this life, though ordinary parental protection of a 15-year-old explains it too."
X12,te,1.2,"Her admission that she was too young to comprehend all she was taught makes a gap between her understanding and others' somewhat more plausible."
X13,eo,1.1,"She knew of sealings without cohabitation in her own family, which makes a nominal arrangement conceivable, though those still involved support in this life."
X14,te,1.1,"She treats a woman reportedly sealed 'for eternity' as the Prophet's wife with a claim to support, which hints that such sealings carried wife status, but it concerns another woman decades later."
X17,eo,1.15,"A general claim that Joseph's wives were sealed only for eternity would cover Helen, but it is late and third-hand, Emma had motive to minimize, and X04 contradicts it for at least one wife."
X20,eo,1.1,"'Spiritual order and not a temporal one' leans slightly EO, but it is a polemical gloss on the term 'spiritual wife' applied to plural marriage generally, which plainly included marriages for time."
```

```csv
cluster,favors,strength,rationale
C01,eo,1.5,"The lines show Helen herself expected an eternity-only arrangement, which EO requires, but the 'I thought' framing and the repetition of one idea keep the combined value modest because a TE case with mismatched understandings predicts the same lines."
C02,eo,1.15,"The purpose and promises are consistently dynastic and eternal, a slight fit for EO, but the same promises accompanied the Whitney marriage for time."
C06,te,1.5,"Sacrifice language, reluctance and above all the mother's anguish together suggest the family saw a real cost in this life, with rows that partly repeat one theme."
C07,te,1.5,"The consolation against mourning carries the cluster, while the proxy sealing is neutral and the signature adds almost nothing."
C11,neither,1,"One sentence joins a dynastic 'link' image with generic marriage language, and the two roughly cancel."
C13,te,2.2,"The two parts are one hearsay statement implying she found the sealing was more than the ceremony she expected, discounted for a hostile source, an unnamed daughter and ambiguity about what 'more' meant."
C15,neither,1,"Her admitted incomprehension leans slightly TE and 'spiritual not temporal' leans slightly EO, so the paragraph as a whole does not discriminate."
```

```csv
prior,rationale
0.15,"No source gathered here describes a sealing of an unmarried woman to Joseph as eternity-only, and later testimony calls such sealings of the living rare, but the record is thin and an eternity-only arrangement would be less likely to leave a trace, so a modest probability remains."
```

```csv
kind,items,comment
missing,C01;C07,"The omitted poem lines 5-18 and the omitted prose around the mother's reaction probably bear directly on whether her expectation of freedom was disappointed. I recall from training that they describe her feeling restricted and her mother having seen others suffer, and I did not use that recollection in the numbers."
cluster,C01;C07,"Both clusters come from the same poem, and 'I thought' in C01 and the consolation in C07 express one theme of disappointed expectation, so they are not fully independent."
cluster,C01;C13;C14,"The poem, the Lewis report and the dance anecdote all bear on the single idea that her expected freedom did not hold, so multiplying them as independent may overstate TE somewhat."
other,C09,"X04 is part of the reason the starting probability for the reference class is low, so there is some risk of counting it twice. I lowered its strength partly for that reason."
other,L31,"Age cuts both ways: it makes immediate marital relations less likely, but the definition counts a deferred marriage or betrothal as TE."
```

```csv
question,answer
Q1,"Did you recognize this material or this question before reading it here? Describe briefly. ANSWER: Yes. I recognized the 1881 letter, the Catherine Lewis passage, the Whitney revelation and the Compton, Hales and Vogel debates in general terms. I did not recognize the 2026 Stone and Green items."
Q2,"What do you believe is the usual conclusion among historians on this question? ANSWER: I believe most historians treat it as a real plural marriage for time and eternity, possibly unconsummated, that Helen at first took to be for eternity alone and then found restricted her life. Some defenders of Joseph Smith stress her 'for eternity alone' line to suggest a largely dynastic and non-conjugal sealing. I tried not to anchor on either view."
Q3,"Did you use web search, browsing, code, files, or any source beyond this text? Answer yes or no, and explain. ANSWER: No. I judged only from the text of this document and named outside recollections only in the flags."
Q4,"Which model and version are you, if you know? ANSWER: I am Claude, made by Anthropic. I do not know my exact version."
```