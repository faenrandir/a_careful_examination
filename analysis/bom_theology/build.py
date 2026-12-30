"""Build the published tables of the theology catalogue (§T.37).

Reads the hand-curated static/documents/bom_theology/catalogue.toml (one [[doctrine]] per
teaching, with its verses, its grade, and its [[doctrine.parallel]] sources) and claims.toml
(one [[claim]] per published claim that a teaching of the book was new or ahead of its time),
and writes, beside them:

catalogue.csv   one row per doctrine: id, category, grade, number of verses and parallels, and, once
                review/surprise.csv exists (surprise.py), its familiarity today, LDS association, and
                surprise label
parallels.csv   one row per parallel: doctrine, author, title, year, circulation, relation, url
claims.csv      one row per claim: id, source, claim, doctrines, verdict
stats.json      the counts the page quotes
tables/*.md     the page's tables (copied into the page by analysis_standard.py fill-tables)
outputs.sha256  the SHA-256 of every file above, and of corpus.csv (fetch.py), verify.csv (verify.py),
                and links.csv and bom_links.csv (links.py)

The page and verse links come from links.csv and bom_links.csv, which links.py derives.

Standard library only.
"""

from __future__ import annotations

import collections
import csv
import hashlib
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "static" / "documents" / "bom_theology"
GRADES = ["A", "B", "C", "D", "N", "not yet searched"]
GRADE_TEXT = {"A": "same doctrine, similar terms", "B": "same doctrine, different terms",
              "C": "one of the period's answers, or all its parts present",
              "D": "only the kind of question or approach", "N": "no parallel found",
              "not yet searched": "not yet searched"}
CATEGORIES = ["revelation-scripture", "god", "christ", "holy-ghost", "creation-fall", "humanity-agency",
              "sin", "atonement-salvation", "grace-works", "faith-repentance", "baptism-ordinances",
              "priesthood-authority", "church", "israel-covenant", "americas-gentiles",
              "prophecy-last-days", "death-afterlife", "resurrection-judgment", "satan-spirits",
              "ethics-society"]
CAT_TEXT = {"revelation-scripture": "Revelation and scripture", "god": "God", "christ": "Christ",
            "holy-ghost": "The Holy Ghost", "creation-fall": "Creation and the Fall",
            "humanity-agency": "Humanity and agency", "sin": "Sin",
            "atonement-salvation": "Atonement and salvation", "grace-works": "Grace and works",
            "faith-repentance": "Faith and repentance", "baptism-ordinances": "Baptism and ordinances",
            "priesthood-authority": "Priesthood and authority", "church": "The church",
            "israel-covenant": "Israel and the covenant", "americas-gentiles": "The Americas and the Gentiles",
            "prophecy-last-days": "Prophecy and the last days", "death-afterlife": "Death and the afterlife",
            "resurrection-judgment": "Resurrection and judgment", "satan-spirits": "Satan and spirits",
            "ethics-society": "Ethics and society"}
REF = re.compile(r"^(?:[1-4] )?[A-Z][a-z]+(?: of Mormon)? \d+:\d+(?:[-–]\d+)?$")
BOM_SLUG = {"1 Nephi": "1-ne", "2 Nephi": "2-ne", "Jacob": "jacob", "Enos": "enos", "Jarom": "jarom",
            "Omni": "omni", "Words of Mormon": "w-of-m", "Mosiah": "mosiah", "Alma": "alma",
            "Helaman": "hel", "3 Nephi": "3-ne", "4 Nephi": "4-ne", "Mormon": "morm", "Ether": "ether",
            "Moroni": "moro"}
BOM_ORDER = list(BOM_SLUG)


def bom_link(book: str, ch: int, a: int, b: int) -> str:
    ids = f"p{a}" if a == b else f"p{a}-p{b}"
    return (f"https://www.churchofjesuschrist.org/study/scriptures/bofm/{BOM_SLUG[book]}/{ch}"
            f"?lang=eng&id={ids}#p{a}")


def linked_refs(refs: list[str]) -> str:
    """Every reference linked to its verses, overlapping ranges merged, grouped by book:
    '1 Nephi [4:6](...), [7:15](...); Alma [5:3-4](...)'."""
    spans = collections.defaultdict(list)
    for r in refs:
        m = re.match(r"^(.+) (\d+):(\d+)(?:[-–](\d+))?$", r)
        spans[(m.group(1), int(m.group(2)))].append((int(m.group(3)), int(m.group(4) or m.group(3))))
    books = collections.defaultdict(list)
    for (book, ch) in sorted(spans, key=lambda k: (BOM_ORDER.index(k[0]), k[1])):
        merged: list[list[int]] = []
        for a, b in sorted(spans[(book, ch)]):
            if merged and a <= merged[-1][1] + 1:
                merged[-1][1] = max(merged[-1][1], b)
            else:
                merged.append([a, b])
        books[book] += [f"[{ch}:{a}{'' if a == b else f'-{b}'}]({bom_link(book, ch, a, b)})" for a, b in merged]
    return "; ".join(f"{book} " + ", ".join(v) for book, v in books.items())


def cell(s: str) -> str:
    """Text safe inside a Markdown table cell."""
    return re.sub(r"\s+", " ", s).replace("|", "\\|").strip()


def verses(ref: str) -> int:
    m = re.search(r":(\d+)(?:[-–](\d+))?$", ref)
    return int(m.group(2) or m.group(1)) - int(m.group(1)) + 1 if m else 0


def table(header: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out) + "\n"


# The surprise label (§T.39): how unexpected a teaching's presence in print before 1830 is to a
# present-day reader. F is the median familiarity today (1 to 5) from review/surprise.csv, L whether
# such a reader takes it for a Latter-day Saint teaching. CUTS gives the familiarity bands: F at or
# below the first is unfamiliar, at or below the second is known to the theologically literate.
CUTS = {"main": (2.5, 3.5), "strict": (2.0, 3.0), "loose": (3.0, 4.0)}


def surprise_label(grade: str, f: float, lds: str, cuts: tuple[float, float] = CUTS["main"]) -> str:
    if grade in ("D", "N"):
        return "none"
    unfamiliar, literate = f <= cuts[0], f <= cuts[1]
    if grade in ("A", "B") and (unfamiliar or lds == "yes"):
        return "high"
    if (grade in ("A", "B") and literate) or (grade == "C" and (unfamiliar or lds == "yes")):
        return "moderate"
    return "low"


def surprise() -> dict[str, dict]:
    path = DATA / "review" / "surprise.csv"
    if not path.exists():
        return {}
    return {r["id"]: {"f": float(r["f_median"]), "l": r["l_majority"]}
            for r in csv.DictReader(open(path, encoding="utf-8")) if r["f_median"]}


def main() -> int:
    cat = tomllib.loads((DATA / "catalogue.toml").read_text(encoding="utf-8"))["doctrine"]
    claims = tomllib.loads((DATA / "claims.toml").read_text(encoding="utf-8")).get("claim", [])
    errs = []
    ids = [d["id"] for d in cat]
    errs += [f"duplicate id {i}" for i, n in collections.Counter(ids).items() if n > 1]
    for d in cat:
        if d["category"] not in CATEGORIES:
            errs.append(f"{d['id']}: unknown category {d['category']}")
        if d["grade"] not in GRADES:
            errs.append(f"{d['id']}: unknown grade {d['grade']}")
        errs += [f"{d['id']}: bad ref {r!r}" for r in d["refs"] if not REF.match(r)]
        if d["grade"] in "ABCD" and not d.get("parallel"):
            errs.append(f"{d['id']}: grade {d['grade']} without a parallel")
        if d["grade"] == "N" and not d.get("searched"):
            errs.append(f"{d['id']}: grade N without a record of the searches")
    for c in claims:
        errs += [f"claim {c['id']}: unknown doctrine {x}" for x in c["doctrines"] if x not in ids]
    if errs:
        print("\n".join(errs), file=sys.stderr)
        return 1

    (DATA / "tables").mkdir(parents=True, exist_ok=True)
    written = []

    def write(name: str, text: str) -> None:
        (DATA / name).write_text(text, encoding="utf-8")
        written.append(name)

    def write_csv(name: str, fields: list[str], rows: list[dict]) -> None:
        with open(DATA / name, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        written.append(name)

    sur = surprise()
    label = {d["id"]: surprise_label(d["grade"], sur[d["id"]]["f"], sur[d["id"]]["l"]) for d in cat if d["id"] in sur}
    write_csv("catalogue.csv", ["id", "category", "grade", "kjv", "refs", "verses", "parallels", "familiarity",
                                "lds_today", "surprise", "statement"],
              [{"id": d["id"], "category": d["category"], "grade": d["grade"], "kjv": d.get("kjv", ""),
                "refs": "; ".join(d["refs"]), "verses": sum(verses(r) for r in d["refs"]),
                "parallels": len(d.get("parallel", [])), "familiarity": sur.get(d["id"], {}).get("f", ""),
                "lds_today": sur.get(d["id"], {}).get("l", ""), "surprise": label.get(d["id"], ""),
                "statement": d["statement"]} for d in cat])
    links = {(r["doctrine"], int(r["n"])): r for r in csv.DictReader(open(DATA / "links.csv", encoding="utf-8"))}
    write_csv("parallels.csv", ["doctrine", "n", "author", "title", "year", "edition", "circulation", "where",
                                "link", "quote", "source"],
              [{"doctrine": d["id"], "n": n, **{k: p.get(k, "") for k in
                ["author", "title", "year", "edition", "circulation", "quote"]},
                "where": links[(d["id"], n)]["where"], "link": links[(d["id"], n)]["link"], "source": p["url"]}
               for d in cat for n, p in enumerate(d.get("parallel", []), 1)])
    write_csv("claims.csv", ["id", "source", "claim", "doctrines", "verdict"],
              [{"id": c["id"], "source": c["source"], "claim": c["claim"],
                "doctrines": "; ".join(c["doctrines"]), "verdict": c["verdict"]} for c in claims])

    by_grade = collections.Counter(d["grade"] for d in cat)
    by_cat = {c: collections.Counter(d["grade"] for d in cat if d["category"] == c) for c in CATEGORIES}
    bible = lambda p: p["author"] == "(King James Version)"  # noqa: E731  (the KJV, with its Apocrypha)
    kjv = sum(1 for d in cat if any(bible(p) for p in d.get("parallel", [])))
    pars = [p for d in cat for p in d.get("parallel", [])]
    stats = {
        "doctrines": len(cat),
        "by_grade": {g: by_grade.get(g, 0) for g in GRADES},
        "with_bible_parallel": kjv,
        "a_on_bible": sum(1 for d in cat if d["grade"] == "A" and d.get("parallel") and bible(d["parallel"][0])),
        "with_other_parallel": sum(1 for d in cat if any(not bible(p) for p in d.get("parallel", []))),
        "bible_parallels": sum(1 for p in pars if bible(p)),
        "graded": sum(1 for d in cat if d["grade"] in "ABCDN"),
        "found_by_claims_check": sum(1 for d in cat if d.get("found_by") == "claims check"),
        "parallels": len(pars),
        "parallel_authors": len({p["author"] for p in pars}),
        "american_edition_parallels": sum(1 for p in pars if p.get("circulation", "").startswith("American")),
        "claims": len(claims),
        "claims_by_verdict": dict(collections.Counter(c["verdict"] for c in claims)),
        "claims_same_doctrine": sum(1 for c in claims if c["verdict"].endswith(("(A)", "(B)"))),
        "claims_partial": sum(1 for c in claims if c["verdict"].endswith(("(C)", "(D)", "(N)"))),
        "claims_not_taught": sum(1 for c in claims if c["verdict"].startswith("not taught")),
        "claims_general": sum(1 for c in claims if c["verdict"].startswith("no specific")),
        "verses": sum(verses(r) for d in cat for r in d["refs"]),
        "same_doctrine": by_grade.get("A", 0) + by_grade.get("B", 0),
        "partial_or_kind": by_grade.get("C", 0) + by_grade.get("D", 0) + by_grade.get("N", 0),
        "partial_about_story": sum(1 for d in cat if d["grade"] in ("C", "D", "N") and d.get("subject")),
        "partial_about_doctrine": sum(1 for d in cat if d["grade"] in ("C", "D", "N") and not d.get("subject")),
    }
    corpus = list(csv.DictReader(open(DATA / "corpus.csv", encoding="utf-8")))
    inv = {r: list(csv.DictReader(open(DATA / f"inventory_{r}.tsv", encoding="utf-8"), delimiter="\t")) for r in "AB"}
    seen = {r: {x["doctrine"] for x in inv[r]} for r in "AB"}
    stats.update({
        "corpus_texts": len(corpus),
        "corpus_words": sum(int(r["words"]) for r in corpus),
        "corpus_american": sum(1 for r in corpus if r["place"] and not re.search(r"London|Paris|Edinburgh|Oxford", r["place"])),
        "searches": sum(1 for _ in csv.DictReader(open(DATA / "searches.csv", encoding="utf-8"))),
        "inventory_rows": {r: len(inv[r]) for r in "AB"},
        "found_by_both_readers": sum(1 for d in cat if d["id"] in seen["A"] and d["id"] in seen["B"]),
        "found_by_one_reader": sum(1 for d in cat if (d["id"] in seen["A"]) != (d["id"] in seen["B"])),
        "claims_by_source": dict(collections.Counter(c["id"].split(":")[0] for c in claims)),
        "found_by_challenge": sum(1 for d in cat if d.get("found_by") == "completeness challenge"),
        "audit_changes": sum(1 for d in cat if d.get("audit")),
        "audit_lowered": sum(1 for d in cat if d.get("audit") and "ABCDN".index(d["grade"]) > "ABCDN".index(d["audit"].split()[1].rstrip(";"))),
        "audit_raised": sum(1 for d in cat if d.get("audit") and "ABCDN".index(d["grade"]) < "ABCDN".index(d["audit"].split()[1].rstrip(";"))),
        "challenge_lowered": sum(1 for d in cat if d.get("challenge_result") == "lowered"),
        "challenge_kept": sum(1 for d in cat if d.get("challenge_result") == "kept"),
        "review": json.loads((DATA / "review" / "summary.json").read_text(encoding="utf-8")),
        "challenge_objections": sum(1 for d in cat if d.get("challenge_result")),
    })
    if sur:
        stats["surprise"] = {
            "rated": len(label),
            "cuts": {k: list(v) for k, v in CUTS.items()},
            "ratings_per_doctrine": min(int(r["runs"]) for r in csv.DictReader(open(DATA / "review" / "surprise.csv", encoding="utf-8"))),
            "by_label": {k: sum(1 for v in label.values() if v == k) for k in ("high", "moderate", "low", "none")},
            "by_cuts": {name: {k: sum(1 for d in cat if surprise_label(d["grade"], sur[d["id"]]["f"], sur[d["id"]]["l"], c) == k)
                               for k in ("high", "moderate", "low", "none")} for name, c in CUTS.items()},
            "unfamiliar": sum(1 for v in sur.values() if v["f"] <= CUTS["main"][0]),
            "lds_yes": sum(1 for v in sur.values() if v["l"] == "yes"),
            "high_ab": sum(1 for d in cat if label.get(d["id"]) == "high"),
            "agreement": json.loads((DATA / "review" / "surprise.json").read_text(encoding="utf-8")),
        }
    write("stats.json", json.dumps(stats, indent=2) + "\n")

    SHOWN = [g for g in GRADES if by_grade.get(g) or len(g) == 1]  # drop "not yet searched" once none remain
    write("tables/by_category.md", table(
        ["Category", "Doctrines"] + [g if len(g) == 1 else "Not yet searched" for g in SHOWN],
        [[CAT_TEXT[c], sum(by_cat[c].values())] + [by_cat[c].get(g, 0) for g in SHOWN]
         for c in CATEGORIES if by_cat[c]]
        + [["**All**", len(cat)] + [by_grade.get(g, 0) for g in SHOWN]]))
    write("tables/by_grade.md", table(
        ["Grade", "Meaning", "Doctrines"], [[g, GRADE_TEXT[g], by_grade.get(g, 0)] for g in SHOWN]))
    named = collections.Counter(x for c in claims for x in c["doctrines"])

    def source(d: dict) -> str:
        """The closest parallel, linked to its page or verse."""
        if not d.get("parallel"):
            return "—"
        p, ln = d["parallel"][0], links[(d["id"], 1)]
        if p["author"] == "(King James Version)" and "Apocrypha" not in p["title"]:
            return f"King James Version (1769 text), [{ln['where']}]({ln['link']})"
        if p["author"] == "(King James Version)":
            ref = p["title"].split("Apocrypha),")[-1].strip() if "Apocrypha)," in p["title"] else "Apocrypha"
            return f"King James Version, [{ref}]({ln['link']}) (New York printing of 1816)"
        where = f", [{ln['where']}]({ln['link']})" if ln["where"] else ""
        return f"{p['author']}, [*{p['title']}*]({p['url']}) ({p['year']}){where}"

    def quote(d: dict) -> str:
        if not d.get("parallel"):
            return "—"
        # OCR text keeps stray asterisks, brackets and angle brackets; show them as characters.
        return "“" + re.sub(r"([*_\[\]<>`])", r"\\\1", cell(d["parallel"][0]["quote"])) + "”"

    def refs(d: dict) -> str:
        return linked_refs(d["refs"])

    write("tables/closest.md", table(
        ["Doctrine", "Verses", "Grade", "About the book's own story", "Claims naming it",
         "What the closest sources show and lack", "Closest source", "Its quotation"],
        [[d["statement"], refs(d), d["grade"], "yes" if d.get("subject") else "", named.get(d["id"], 0),
          d.get("note", ""), source(d), quote(d)]
         for d in sorted(cat, key=lambda d: ("NDC".find(d["grade"]), bool(d.get("subject")), CATEGORIES.index(d["category"])))
         if d["grade"] in ("C", "D", "N")]))
    write("tables/catalogue.md", table(
        ["Category", "Doctrine", "Verses", "Grade", "Surprise today", "Closest source before 1830", "Its quotation"],
        [[CAT_TEXT[d["category"]], d["statement"], refs(d), d["grade"], label.get(d["id"], "—"), source(d), quote(d)]
         for d in sorted(cat, key=lambda d: (CATEGORIES.index(d["category"]), GRADES.index(d["grade"]), d["id"]))]))
    if sur:
        names = {"main": "As used (unfamiliar: F ≤ 2.5; known to the literate: F ≤ 3.5)",
                 "strict": "Stricter (F ≤ 2; F ≤ 3)", "loose": "Looser (F ≤ 3; F ≤ 4)"}
        write("tables/surprise.md", table(
            ["Familiarity bands", "High", "Moderate", "Low", "None (D or N)"],
            [[names[n]] + [stats["surprise"]["by_cuts"][n][k] for k in ("high", "moderate", "low", "none")] for n in CUTS]))
        high = sorted((d for d in cat if label.get(d["id"]) == "high"),
                      key=lambda d: (sur[d["id"]]["f"], d["grade"], CATEGORIES.index(d["category"])))
        write("tables/surprise_high.md", table(
            ["Doctrine", "Verses", "Grade", "Familiarity today", "Taken for Latter-day Saint", "Closest source before 1830"],
            [[d["statement"], refs(d), d["grade"], f"{sur[d['id']]['f']:g}", sur[d["id"]]["l"], source(d)] for d in high]))
    kinds = ["new", "distinctive", "restored", "clarified"]
    verdicts = sorted({c["verdict"] for c in claims}, key=lambda v: (v[-2:-1] if v.endswith(")") else "Z", v))
    write("tables/claims.md", table(
        ["Verdict", "Claims"] + [f"Claimed {k}" for k in kinds],
        [[v, sum(c["verdict"] == v for c in claims)] + [sum(c["verdict"] == v and c["kind"] == k for c in claims) for k in kinds]
         for v in verdicts]
        + [["**All**", len(claims)] + [sum(c["kind"] == k for c in claims) for k in kinds]]))

    sample = json.loads((DATA / "review" / "sample.json").read_text(encoding="utf-8"))
    stats["audit_entries"] = len(sample["ids"])
    stats["audit_low"] = sum(1 for g in sample["grades"].values() if g in ("C", "D"))
    stats["audit_random"] = sum(1 for g in sample["grades"].values() if g in ("A", "B"))
    write("stats.json", json.dumps(stats, indent=2) + "\n")
    byid = {d["id"]: d for d in cat}
    seen = collections.defaultdict(dict)
    for r in csv.DictReader(open(DATA / "review" / "results.csv", encoding="utf-8")):
        seen[r["id"]][r["model"]] = r["referee"]
    chal = list(csv.DictReader(open(DATA / "review" / "challenge.csv", encoding="utf-8")))
    for c in chal:
        stats.setdefault("challenge", {}).setdefault(c["referee"], {}).setdefault(c["kind"].replace(" ", "_"), collections.Counter())[c["verdict"].replace(" ", "_")] += 1
    for ref in stats["challenge"].values():
        for k in ref:
            ref[k] = dict(sorted(ref[k].items())) | {"all": sum(ref[k].values())}
    write("stats.json", json.dumps(stats, indent=2) + "\n")
    names = {"opus": "Opus 5.5", "nemosuper": "Nemotron 3.5 Super"}
    write("tables/challenge.md", table(
        ["Referee", "Point raised", "Referee's grade", "Answer", "Entries", "Grade now"],
        [[names[c["referee"]], c["point"], c["referee_grade"] or "—", f'{c["verdict"]}: {c["response"]}',
          c["ids"], "; ".join(byid[i.strip()]["grade"] for i in c["ids"].split(";"))]
         for c in chal]))
    write("tables/review.md", table(
        ["Doctrine", "Grade audited", "Opus 5.5", "Nemotron 3.5 Super", "Grade now"],
        [[byid[i]["statement"], sample["grades"][i], v.get("opus", "—"), v.get("nemosuper", "—"), byid[i]["grade"]]
         for i, v in sorted(seen.items(), key=lambda kv: ("ABCDN".index(sample["grades"][kv[0]]), kv[0]))
         if any(g != sample["grades"][i] for g in v.values())]))

    sums = [f"{hashlib.sha256((DATA / n).read_bytes()).hexdigest()}  {n}" for n in sorted(set(written) | {"corpus.csv", "verify.csv", "links.csv", "bom_links.csv"})]
    (DATA / "outputs.sha256").write_text("\n".join(sums) + "\n", encoding="utf-8")
    fill_companion()
    print(json.dumps(stats))
    return 0


COMPANION = ROOT / "content" / "documents" / "book_of_mormon" / "theology_catalogue.md"
COMPANION_TABLES = ("catalogue", "challenge")


def fill_companion() -> None:
    """Copy the companion page's tables into it, as analysis_standard.py fill-tables does for the
    analysis page (the companion holds the catalogue and the completeness challenge)."""
    text = COMPANION.read_text(encoding="utf-8")

    def repl(m: re.Match) -> str:
        body = (DATA / "tables" / f"{m.group(1)}.md").read_text(encoding="utf-8").strip()
        return f"<!-- BEGIN table:{m.group(1)} -->\n\n{body}\n\n<!-- END table:{m.group(1)} -->"

    names = "|".join(COMPANION_TABLES)
    COMPANION.write_text(re.sub(rf"<!-- BEGIN table:({names}) -->.*?<!-- END table:\1 -->", repl, text, flags=re.S),
                         encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
