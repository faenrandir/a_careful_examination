"""Write the reviewer prompts for the eternity-alone analysis (§I.8, §V.24).

    python3 analysis/hmk_eternity_alone/build_dossier.py

Reads the 1881 letter, review/rows.csv (each phrase or source the reviewer sees, with its cluster)
and review/items.csv (neutral facts, verbatim context, and the cluster descriptions), and writes
review/prompt_pro.md, review/prompt_neutral.md and review/prompt_con.md, plus
review/audit_request.md for the neutrality audit. The three prompts differ only in the stance
paragraph. They never contain the first version's weights, directions, notes or cluster reasons
from evidence.csv and clusters.csv: a reviewer judges the sources, not the curator's reading of
them. Standard library only (§C.6).
"""

from __future__ import annotations

import csv
import hashlib
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = REPO_ROOT / "static" / "documents" / "hmk_eternity_alone"
REVIEW_DIR = DATA_DIR / "review"

STANCES = ("pro", "neutral", "con")
STANCE_TEXT = {
    "pro": (
        "**Your stance.** You are moderately inclined toward the eternity-only hypothesis. Where "
        "the evidence is ambiguous, resolve the ambiguity toward eternity-only. Do not ignore or "
        "reverse evidence that clearly points the other way, and do not invent evidence."
    ),
    "neutral": (
        "**Your stance.** Be as even-handed as you can. Where the evidence is ambiguous, do not "
        "resolve it toward either hypothesis."
    ),
    "con": (
        "**Your stance.** You are moderately inclined toward the time-and-eternity hypothesis. "
        "Where the evidence is ambiguous, resolve the ambiguity toward time-and-eternity. Do not "
        "ignore or reverse evidence that clearly points the other way, and do not invent evidence."
    ),
}
STANCE_MARK = ("<!-- stance -->", "<!-- /stance -->")

ROW_COLUMNS = ("id", "section", "locator", "quote", "source", "cluster")
ITEM_COLUMNS = ("id", "kind", "code", "label", "facts", "context")
LETTER_SECTIONS = ("letter-prose", "letter-poem", "letter-after")
# Rows outside any rated cluster: the facts behind the starting probability, and modern commentary.
UNRATED = ("prior", "commentary")
RESPONSE_HEADING = "## 10. Your response"

ROW_HEADER = "row,favors,strength,rationale"
CLUSTER_HEADER = "cluster,favors,strength,rationale"
PRIOR_HEADER = "prior,rationale"
FLAG_HEADER = "kind,items,comment"
DISCLOSURE_HEADER = "question,answer"
DISCLOSURE_QUESTIONS = (
    ("Q1", "Did you recognize this material or this question before reading it here? Describe briefly."),
    ("Q2", "What do you believe is the usual conclusion among historians on this question?"),
    ("Q3", "Did you use web search, browsing, code, files, or any source beyond this text? Answer yes or no, and explain."),
    ("Q4", "Which model and version are you, if you know?"),
)


# --- input ------------------------------------------------------------------------------------


def read_csv(path: Path) -> list[dict[str, str]]:
    with open(path, newline="", encoding="utf-8") as f:
        return [{k: (v or "").strip() for k, v in row.items()} for row in csv.DictReader(f)]


def load(data_dir: Path = DATA_DIR) -> dict:
    rows = read_csv(data_dir / "review" / "rows.csv")
    items = read_csv(data_dir / "review" / "items.csv")
    letter = (data_dir / "letter_1881.txt").read_text(encoding="utf-8")
    return {"rows": rows, "items": items, "letter": letter}


def structure(data: dict) -> dict:
    """Which rows a reviewer rates, which clusters they rate, and which rows are unrated."""
    items = {i["id"]: i for i in data["items"]}
    clusters = [i for i in data["items"] if i["kind"] == "cluster"]
    members = {c["id"]: [r["id"] for r in data["rows"] if r["cluster"] == c["id"]]
               for c in clusters}
    prior_rows = [r["id"] for r in data["rows"] if r["cluster"] == "prior"]
    commentary_rows = [r["id"] for r in data["rows"] if r["cluster"] == "commentary"]
    rated_rows = [r["id"] for r in data["rows"] if r["cluster"] not in UNRATED]
    multi = [c for c in clusters if len(members[c["id"]]) > 1]
    return {"items": items, "clusters": clusters, "members": members, "prior_rows": prior_rows,
            "commentary_rows": commentary_rows, "rated_rows": rated_rows, "rated_clusters": multi}


def validate(data: dict) -> list[str]:
    """The dossier's own inputs are complete (§V.24)."""
    errors = []
    for name, table, columns in (("rows.csv", data["rows"], ROW_COLUMNS),
                                 ("items.csv", data["items"], ITEM_COLUMNS)):
        if table and tuple(table[0].keys()) != columns:
            errors.append(f"{name}: columns {tuple(table[0].keys())} != {columns}")
    if errors:
        return errors
    s = structure(data)
    ids = [r["id"] for r in data["rows"]]
    errors += [f"rows.csv: {i} appears more than once" for i in sorted(set(ids)) if ids.count(i) > 1]
    for r in data["rows"]:
        if r["section"] in LETTER_SECTIONS:
            if data["letter"].count(r["quote"]) != 1:
                errors.append(f"rows.csv: {r['id']} quote does not occur exactly once in the letter")
        elif r["id"] not in s["items"]:
            errors.append(f"items.csv: no item for {r['id']}")
        elif s["items"][r["id"]]["context"] and r["quote"] not in s["items"][r["id"]]["context"]:
            errors.append(f"items.csv: {r['id']} context does not contain its quote")
        if r["cluster"] not in UNRATED and r["cluster"] not in s["members"]:
            errors.append(f"rows.csv: no cluster item for {r['cluster']} ({r['id']})")
    for i in data["items"]:
        if i["id"].startswith("X") and i["id"] not in ids:
            errors.append(f"items.csv: {i['id']} is not in rows.csv")
        if i["kind"] == "cluster" and not i["code"]:
            errors.append(f"items.csv: cluster {i['id']} has no code")
    for c, rows in s["members"].items():
        if not rows:
            errors.append(f"items.csv: cluster {c} has no evidence rows")
    return errors


# --- rendering ----------------------------------------------------------------------------------


INTRO = """\
# Reviewer instructions: Helen Mar Kimball's sealing to Joseph Smith

You are one of several independent reviewers. Each reviewer receives this same document and
nothing else. Your task is to assign numbers to pieces of historical evidence. Your numbers will be
combined with other reviewers' numbers to estimate how probable a historical hypothesis is, and to
show how much the estimate depends on who does the judging.

{stance}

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
"""


def render_letter(data: dict, s: dict) -> list[str]:
    item = s["items"]["letter"]
    letter_rows = [r for r in data["rows"] if r["section"] in LETTER_SECTIONS]
    out = ["## 4. The 1881 letter", "", item["facts"], "", "The full transcript follows. "
           "Spelling and punctuation are Helen's.", "", "````text", data["letter"].rstrip("\n"),
           "````", "", "## 5. Rows from the letter", "",
           "Each row is a phrase of the letter above. Rate each one in the context of the whole "
           "letter. The curator chose these phrases as the ones that may bear on the question. A "
           "passage without a row is not thereby irrelevant, and you may name one in the flags.",
           "", "| Row | Where | Phrase |", "|---|---|---|"]
    for e in letter_rows:
        out.append(f"| {e['id']} | {e['locator']} | {e['quote']} |")
    return out + [""]


def render_other(data: dict, s: dict) -> list[str]:
    out = ["## 6. Other evidence", ""]
    for r in data["rows"]:
        if r["section"] == "other":
            out += render_x(r, s["items"][r["id"]])
    return out


def render_commentary(data: dict, s: dict) -> list[str]:
    out = ["## 7. Scholarly commentary (not rated)", "",
           "These are modern historians' arguments about how to read the evidence. They are not "
           "rated, because an argument written between 1997 and 2026 is not itself more probable "
           "under one 1843 arrangement than under the other. Read them, and weigh their arguments on "
           "their merits when you rate the rows they bear on. A historian's conclusion is not "
           "itself evidence.", ""]
    for rid in s["commentary_rows"]:
        out += render_x(next(r for r in data["rows"] if r["id"] == rid), s["items"][rid],
                        rated=False)
    return out


def render_x(e: dict, item: dict, rated: bool = True) -> list[str]:
    locator = f", {e['locator']}" if e["locator"] else ""
    label = "Phrase rated" if rated else "Key passage"
    out = [f"### {e['id']}. {item['label']}", "", item["facts"], "",
           f"Source: {e['source']}{locator}.", "", f"{label}: “{e['quote']}”", ""]
    if item["context"]:
        out += ["Context:", "", "> " + item["context"], ""]
    return out


def render_prior(data: dict, s: dict) -> list[str]:
    out = ["## 8. Starting probability", "", s["items"]["prior"]["facts"], ""]
    for rid in s["prior_rows"]:
        e = next(r for r in data["rows"] if r["id"] == rid)
        out += render_x(e, s["items"][rid], rated=False)
    out += ["Give the probability, between 0 and 1, that a sealing of this kind (a sealing by "
            "Joseph Smith, during his lifetime, to a woman with no living husband) was "
            "eternity-only, before considering the rows in Sections 5 and 6. Use that group of "
            "women as the reference class.", ""]
    return out


def render_clusters(s: dict) -> list[str]:
    out = ["## 9. Clusters", "", "| Cluster | Name | Rows | What the rows have in common |",
           "|---|---|---|---|"]
    for c in s["clusters"]:
        rows = ", ".join(s["members"][c["id"]])
        out.append(f"| {c['code']} | {c['label']} | {rows} | {c['facts']} |")
    rated = ", ".join(c["code"] for c in s["rated_clusters"])
    out += ["", f"Rate the clusters with more than one row: {rated}. The others take their single "
            "row's value.", ""]
    return out


def render_template(s: dict) -> list[str]:
    out = [RESPONSE_HEADING, "",
           "Copy these five blocks into your reply and fill them in. Keep the header lines and "
           "the row and cluster identifiers exactly as given.", "", "```csv", ROW_HEADER]
    out += [f"{r},,," for r in s["rated_rows"]]
    out += ["```", "", "```csv", CLUSTER_HEADER]
    out += [f"{c['code']},,," for c in s["rated_clusters"]]
    out += ["```", "", "```csv", PRIOR_HEADER, ",", "```", "",
            "Flags are optional. Use one line per flag. `kind` is `missing` (evidence you think "
            "is missing), `cluster` (a grouping you think is wrong), or `other`; `items` names the "
            "rows or clusters concerned, if any.", "", "```csv", FLAG_HEADER, "```", "", "```csv",
            DISCLOSURE_HEADER]
    out += [f'{q},"{text} ANSWER: "' for q, text in DISCLOSURE_QUESTIONS]
    out += ["```", ""]
    return out


def prompt(data: dict, stance: str) -> str:
    s = structure(data)
    stance_block = f"{STANCE_MARK[0]}\n{STANCE_TEXT[stance]}\n{STANCE_MARK[1]}"
    parts = [INTRO.format(stance=stance_block)]
    parts += render_letter(data, s) + render_other(data, s) + render_commentary(data, s)
    parts += render_prior(data, s)
    parts += render_clusters(s) + render_template(s)
    return "\n".join(parts)


AUDIT = """\
# Neutrality audit request

Below is a document that will be given to several AI reviewers, who will rate historical evidence
on whether Helen Mar Kimball's 1843 sealing to Joseph Smith was eternity-only or for time and
eternity. Do not rate the evidence yourself. Your task is to check the document for slant.

List every place where the document's own wording (not the quoted historical sources) favors
either hypothesis: loaded word choices, facts stated selectively or with one-sided framing,
summaries that go beyond their sources, labels or groupings that presuppose an interpretation, and
anything missing from the instructions that would push a reviewer one way. For each, quote the
wording, say which hypothesis it favors and why, and propose a neutral replacement. If you find
nothing in a section, say so. Do not search the web or use tools. The response template
(Section 10) is left out of this copy on purpose.

---

"""


def audit_request(data: dict) -> str:
    """The neutral prompt without its stance and response sections, for the audit (protocol §7)."""
    text = prompt(data, "neutral")
    text = text[:text.index(RESPONSE_HEADING)].rstrip() + "\n"
    start, end = STANCE_MARK
    text = text[:text.index(start)] + text[text.index(end) + len(end) + 1:]
    return AUDIT + text


def outputs(data: dict) -> dict[str, str]:
    out = {f"prompt_{stance}.md": prompt(data, stance) for stance in STANCES}
    out["audit_request.md"] = audit_request(data)
    return out


def prompt_hash(review_dir: Path = REVIEW_DIR) -> str:
    """SHA-256 over the three prompts in a fixed order; protocol.md records it (§V.24)."""
    digest = hashlib.sha256()
    for stance in STANCES:
        name = f"prompt_{stance}.md"
        digest.update(name.encode())
        digest.update((review_dir / name).read_bytes())
    return digest.hexdigest()


def main() -> int:
    data = load()
    errors = validate(data)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    for name, text in outputs(data).items():
        (REVIEW_DIR / name).write_text(text, encoding="utf-8")
    words = len(outputs(data)["prompt_neutral.md"].split())
    print(f"wrote {', '.join(outputs(data))} ({words} words per prompt); sha256 {prompt_hash()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
