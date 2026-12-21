# Style guide for the New Book of Mormon Challenge answers

This note records the conventions the fifty answers follow, so that later edits stay consistent.
The rating vocabulary and the credit and archiving policies are defined on the methods page
(`content/bom_challenge_questions/methods.md`); the theory is on the model page
(`content/bom_challenge_questions/model.md`). Where this note and the spec disagree, the spec is
right.

## The answer template

Every page `content/bom_challenge_questions/qNN.md` has, in order:

1. Front matter: `title`, `path = "/new-bom-challenge/qNN/"`, `updated`, a one-sentence
   `description` that states the answer, and `[extra] type = "analysis"`.
2. `{{ <challenge_header q="N" /> }}`, which shows the question verbatim and its rating.
3. `## The premise`: what the question assumes, which part of it is accurate, and the model's
   position. Say whether the positions on props (P1 to P4) differ on this question; if they do,
   give each one's reading.
4. `## The question's parts`: one bold lead-in per part, in Huston's order and with his letters
   where he uses them, each answered directly in its first sentence.
5. `## The strongest believing reply`: the best case a believing scholar makes, stated fairly,
   then the reply to it.
6. `## Rating {#rating}`: the rating word in bold, the reasons in one or two sentences, and the
   evidence that would change it.
7. `## Sources`, in this order: **This site**, **My comment(s)**, **Scholarship**, **Others on
   r/mormon**.

The short answer in `challenge.toml` is 50 words or fewer (`setq`-style edits must keep it so).

## Sources

Use sources in this order of preference:

1. The site's own pages, which already credit whoever first made an observation.
2. The maintainer's own Reddit comments (u/bwv549), which may be reused freely.
3. Scholarship, believing scholars first where they concede a point.
4. Other r/mormon comments, only where they add something substantial.

Link a claim to its source inline, where the claim is made, not only in the Sources list. This
applies especially to a point credited to a person ("u/name noted", "my comment", "those I listed
in 2022"). One comprehensive link is enough; choose it in the order above.

Verify every quotation against its source before publishing: scripture from
churchofjesuschrist.org, documents from the Joseph Smith Papers, books from archive.org. A claim
that cannot be checked is attributed to the source that makes it ("as quoted by ...").

Other users' Reddit comments are paraphrased. They are quoted only when the comment has been
confirmed live, which Reddit's refusal of scripted requests usually prevents.

## Wording

- The model is a sincere believer who composed the book orally. Do not call Smith a fraud or a
  con man; where a question assumes that, say that the model does not.
- For the prop-use positions, write "a believer willing to help things along" rather than
  "pious fraud."
- Match verbs to evidence: "may" (possible), "appears to" (observed), "suggests" (inference),
  "indicates" (firm inference), "shows" (directly measured).
- No ridicule, sarcasm, or rhetorical questions. Huston objected to the tone of earlier responses.
- Measure where a count would settle a point (for example, counts from the Book of Mormon text),
  and record appeals to chance in the coincidence ledger.
- Do not link to a question page that is still pending; the internal-link test fails on it.
