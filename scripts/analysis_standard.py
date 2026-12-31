"""Check, and help maintain, the analyses that follow the site's analysis standard (§V.49-§V.56).

    python3 scripts/analysis_standard.py check [name ...]        # every gate, or one analysis
    python3 scripts/analysis_standard.py fill-tables [name ...]  # copy generated tables into pages

An analysis is a directory under analysis/ that holds a pyproject.toml (§V.49). Its pyproject
names, under [tool.site], the page that reports it, the folder of published results (default
static/documents/<name>/), and the results files whose numbers the page may quote (default
stats.json). The rules, and the reason for each, are in AGENTS.md under "Analyses". Standard
library only.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADINGS = ["1. Question", "2. Methods", "3. Results", "4. Conclusions", "5. Notes", "6. Reproducing"]
BACK_MATTER = re.compile(r"^(?:References|Contributions|Appendix [A-Z]\b.*)$")
NOTES = ["Choices that fix a result", "Confounds and controls", "Negative results and corrections",
         "What this design cannot establish", "Departures from prior work", "Amendments"]
STATUSES = {"current", "in-progress", "partially-superseded", "superseded"}
FIGURE_EXT = {".svg", ".png", ".webp", ".jpg", ".gif"}
MAX_BYTES = 1_000_000
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
BOOKS = ("1 Nephi|2 Nephi|3 Nephi|4 Nephi|Nephi|Jacob|Enos|Jarom|Omni|Words of Mormon|Mosiah|Alma|"
         "Helaman|Mormon|Ether|Moroni|Genesis|Exodus|Leviticus|Numbers|Deuteronomy|Joshua|Judges|"
         "Ruth|1 Samuel|2 Samuel|1 Kings|2 Kings|1 Chronicles|2 Chronicles|Ezra|Nehemiah|Esther|Job|"
         "Psalms?|Proverbs|Ecclesiastes|Isaiah|Jeremiah|Lamentations|Ezekiel|Daniel|Hosea|Joel|Amos|"
         "Obadiah|Jonah|Micah|Nahum|Habakkuk|Zephaniah|Haggai|Zechariah|Malachi|Matthew|Mark|Luke|"
         "John|Acts|Romans|1 Corinthians|2 Corinthians|Galatians|Ephesians|Philippians|Colossians|"
         "Hebrews|James|1 Peter|2 Peter|Revelation|Joseph Smith–History|Doctrine and Covenants|D&C")
WORDS = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
         "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
         "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20, "thirty": 30,
         "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}


@dataclass
class Analysis:
    name: str
    dir: Path
    project: dict
    page: Path
    results: Path
    stats: list[Path]
    allow: list[dict] = field(default_factory=list)

    @property
    def site(self) -> dict:
        return self.project.get("tool", {}).get("site", {})


def analyses(names: list[str] | None = None) -> list[Analysis]:
    found = []
    for pp in sorted((ROOT / "analysis").glob("*/pyproject.toml")):
        d = pp.parent
        if names and d.name not in names:
            continue
        project = tomllib.loads(pp.read_text(encoding="utf-8"))
        site = project.get("tool", {}).get("site", {})
        results = ROOT / site.get("results", f"static/documents/{d.name}")
        allow_file = d / "numbers.toml"
        allow = tomllib.loads(allow_file.read_text(encoding="utf-8")).get("allow", []) if allow_file.exists() else []
        found.append(Analysis(d.name, d, project, ROOT / site.get("page", ""), results,
                              [results / s for s in site.get("stats", ["stats.json"])], allow))
    return found


def split_page(text: str) -> tuple[dict, str]:
    parts = text.split("+++", 2)
    return tomllib.loads(parts[1]), parts[2]


def sections(body: str, level: int = 2) -> list[tuple[str, str]]:
    """The body's headings of one level, with the text under each (up to the next such heading)."""
    marks = "#" * level
    pieces = re.split(rf"^{marks} (.+)$", body, flags=re.M)
    return [(pieces[i].strip(), pieces[i + 1]) for i in range(1, len(pieces), 2)]


def brief(body: str) -> str:
    head = body.split("\n## ", 1)[0]
    return head.split("**In brief.**", 1)[1] if "**In brief.**" in head else ""


# ---------------------------------------------------------------- §V.49 structure

def check_structure(a: Analysis) -> list[str]:
    errs = []
    proj = a.project.get("project", {})
    if proj.get("name") != a.name.replace("_", "-"):
        errs.append(f"{a.name}: pyproject [project].name must be {a.name.replace('_', '-')!r}")
    if not str(proj.get("requires-python", "")).startswith(">=3.12"):
        errs.append(f"{a.name}: pyproject requires-python must start with '>=3.12'")
    if a.project.get("tool", {}).get("uv", {}).get("package") is not False:
        errs.append(f"{a.name}: pyproject needs [tool.uv] package = false")
    if not a.site.get("page") or not a.page.exists():
        errs.append(f"{a.name}: [tool.site] page must name the page that reports the analysis")
    lock = a.dir / "uv.lock"
    if not lock.exists():
        errs.append(f"{a.name}: no uv.lock; run `uv lock --project analysis/{a.name}`")
    elif not re.search(rf'name = "{re.escape(proj.get("name", ""))}"\nversion = "[^"]*"\nsource = {{ virtual = "\." }}',
                       lock.read_text(encoding="utf-8")):
        errs.append(f"{a.name}: uv.lock does not record the project as its root; rerun `uv lock`")
    run = a.dir / "all.sh"
    if not run.exists():
        errs.append(f"{a.name}: no all.sh to reproduce the analysis")
    elif "set -euo pipefail" not in run.read_text(encoding="utf-8"):
        errs.append(f"{a.name}: all.sh must `set -euo pipefail`")
    for s in a.stats:
        if not s.exists():
            errs.append(f"{a.name}: results file {s.relative_to(ROOT)} named in [tool.site] stats is missing")
    return errs


# ---------------------------------------------------------------- §V.50 page skeleton

def skeleton_ok(heads: list[str]) -> bool:
    """The six numbered sections in order, then only back matter headings (§V.50)."""
    return heads[:len(HEADINGS)] == HEADINGS and all(BACK_MATTER.match(h) for h in heads[len(HEADINGS):])


def check_page(a: Analysis) -> list[str]:
    if not a.page.exists():
        return []
    errs = []
    fm, body = split_page(a.page.read_text(encoding="utf-8"))
    if fm.get("extra", {}).get("type") != "analysis":
        errs.append(f"{a.name}: page front matter needs [extra] type = \"analysis\"")
    if not brief(body).strip():
        errs.append(f"{a.name}: page must open with an **In brief.** paragraph")
    heads = [h for h, _ in sections(body)]
    if not skeleton_ok(heads):
        errs.append(f"{a.name}: page sections must be exactly {HEADINGS}, optionally followed by "
                    f"back matter (References, Contributions, Appendix X), found {heads}")
        return errs
    sec = dict(sections(body))
    # Methods: summary of 3-6 sentences, then one numbered step per script
    methods = sec["2. Methods"]
    summary = methods.split("\n1. ", 1)[0]
    n_sent = len(re.findall(r"[.?!](?:\s|$)", re.sub(r"\([^)]*\)|`[^`]*`|\b(?:e\.g|i\.e|cf|no|vol|p|pp|ed|al)\.", "", summary)))
    if not 3 <= n_sent <= 6:
        errs.append(f"{a.name}: Methods must open with a summary of three to six sentences (found {n_sent})")
    steps = re.findall(r"^\d+\. (.+)$", methods, flags=re.M)
    if not steps:
        errs.append(f"{a.name}: Methods needs a numbered list, one step per script")
    run = (a.dir / "all.sh").read_text(encoding="utf-8") if (a.dir / "all.sh").exists() else ""
    for script in sorted(set(re.findall(rf"analysis/{a.name}/([\w./-]+\.py)", run))):
        if not any(script in s for s in steps):
            errs.append(f"{a.name}: Methods has no step for {script}, which all.sh runs")
    for s in steps:
        if not re.search(r"\.py\b", s):
            errs.append(f"{a.name}: Methods step does not name its script: {s[:60]}")
        if not re.search(r"\.(csv|json|svg|md|webp|png|toml|tsv|sha256|txt)\b", s.split(".py", 1)[-1]):
            errs.append(f"{a.name}: Methods step does not name the file it writes: {s[:60]}")
    # Notes: closed list of headings, in order, including the limits
    notes = [h for h, _ in sections(sec["5. Notes"], 3)]
    if [n for n in NOTES if n in notes] != notes:
        errs.append(f"{a.name}: Notes headings must come from {NOTES}, in that order; found {notes}")
    if "What this design cannot establish" not in notes:
        errs.append(f"{a.name}: Notes must include 'What this design cannot establish'")
    if re.search(r"^#### ", sec["5. Notes"], flags=re.M) or re.search(r"^### ", sec["4. Conclusions"], flags=re.M):
        errs.append(f"{a.name}: Notes and Conclusions take no further subheadings")
    # Reproducing: stamp, then a bash block that runs all.sh
    rep = sec["6. Reproducing"].strip()
    first = rep.splitlines()[0] if rep else ""
    if not re.match(r"^> \*\*(Verified\*\* \d{4}-\d{2}-\d{2}|Not verified\*\* since \d{4}-\d{2}-\d{2}) · .+", first):
        errs.append(f"{a.name}: Reproducing must open with '> **Verified** YYYY-MM-DD · ...' or "
                    f"'> **Not verified** since YYYY-MM-DD · ...'")
    block = re.search(r"```bash\n(.*?)```", rep, flags=re.S)
    if not block or f"bash analysis/{a.name}/all.sh" not in block.group(1):
        errs.append(f"{a.name}: Reproducing needs a ```bash block that runs `bash analysis/{a.name}/all.sh`")
    # Results: tables only as generated blocks
    outside = re.sub(r"<!-- BEGIN table:[\w-]+ -->.*?<!-- END table:[\w-]+ -->", "", sec["3. Results"], flags=re.S)
    if re.search(r"^\|.*\|\s*$", outside, flags=re.M):
        errs.append(f"{a.name}: a table in Results is not a generated block (<!-- BEGIN table:name -->)")
    return errs


# ---------------------------------------------------------------- §V.51 front matter

def check_front_matter(a: Analysis) -> list[str]:
    if not a.page.exists():
        return []
    fm, body = split_page(a.page.read_text(encoding="utf-8"))
    meta = fm.get("extra", {}).get("analysis")
    if not isinstance(meta, dict):
        return [f"{a.name}: page front matter needs an [extra.analysis] table"]
    errs = []
    for key in ["id", "created", "status", "key_questions", "key_results"]:
        if key not in meta:
            errs.append(f"{a.name}: [extra.analysis] lacks {key}")
    if errs:
        return errs
    m = re.fullmatch(r"(\d{4}-\d{2}-\d{2})-[a-z0-9-]+", str(meta["id"]))
    if not m:
        errs.append(f"{a.name}: [extra.analysis] id must be YYYY-MM-DD-<slug>")
    elif str(meta["created"]) != m.group(1):
        errs.append(f"{a.name}: [extra.analysis] created must equal the date in its id")
    if meta["status"] not in STATUSES:
        errs.append(f"{a.name}: [extra.analysis] status must be one of {sorted(STATUSES)}")
    if (meta["status"] == "in-progress") != ("pending" in meta):
        errs.append(f"{a.name}: [extra.analysis] has `pending` exactly when status is in-progress")
    if "?" not in meta["key_questions"]:
        errs.append(f"{a.name}: [extra.analysis] key_questions must contain a question")
    n = len(re.findall(r"[.!?](?:\s|$)", meta["key_results"]))
    if not 1 <= n <= 3:
        errs.append(f"{a.name}: [extra.analysis] key_results must be one to three sentences")
    for num, _ in numbers(meta["key_results"]):
        if num not in {v for v, _ in numbers(body)}:
            errs.append(f"{a.name}: key_results number {num:g} does not appear in the page body")
    return errs


# ---------------------------------------------------------------- §V.52 numbers

def scrub(text: str) -> str:
    """Remove what is not a result: links, code, scripture references, dates, years, citations."""
    text = re.sub(r"<!-- BEGIN table:[\w-]+ -->.*?<!-- END table:[\w-]+ -->", " ", text, flags=re.S)
    text = re.sub(r"https?://[^\s()]+(?:\([^\s()]*\)[^\s()]*)*", " ", text)          # URLs, with parentheses in DOIs
    text = re.sub(r"\]\([^)]*\)", "]", text)
    text = re.sub(r"\b\d+\s*(?:–|-|to)\s*\d+\s+(?:BC|AD|BCE|CE|B\.C\.|A\.D\.)|\b(?:AD|BC)\s+\d+\s*(?:–|-|to)\s*\d+", " ", text)
    text = re.sub(r"`[^`]*`", " ", text)
    text = re.sub(rf"\b(?:{BOOKS})\s+\d+(?!\d)(?!\.\d)(?::\d+(?:[–-]\d+)?)?(?:[–-]\d+(?::\d+)?)?(?:(?:,\s*|,?\s+and\s+)\d+:\d+(?:[–-]\d+)?)*", " ", text)
    text = re.sub(rf"\b\d{{1,2}}\s*(?:–|-|to)\s*\d{{1,2}}\s+(?:{MONTHS})(?:\s+\d{{4}})?|\b\d{{1,2}}\s+(?:{MONTHS})(?:\s+\d{{4}})?|\b(?:{MONTHS})\s+\d{{1,2}}(?!\d)(?:,\s*\d{{4}})?|\b(?:{MONTHS})\s+\d{{4}}", " ", text)
    text = re.sub(r"\b\d+:\d+\b", " ", text)                          # volume:page and chapter:verse references
    text = re.sub(r"\(\s*[^()]*\*[^*()]+\*[^()]*\)", " ", text)          # citations with an italic title
    text = re.sub(r"\b(?:AD|BC|BCE|CE)\s+\d+|\b\d+\s+(?:AD|BC|BCE|CE)\b", " ", text)
    text = re.sub(r"\b1[0-9]{3}s?\b|\b20[0-9]{2}s?\b", " ", text)        # years
    text = re.sub(r"\b(?:[Qq]uestions?|Q|[Ss]ections?|[Pp]arts?|[Cc]hapters?|[Vv]ol\.|[Nn]o\.|pp?\.|#)\s*\[?\d+\]?(?:\s*(?:,|and|to|–|-)\s*\[?\d+\]?)*", " ", text)
    text = re.sub(r"§\s*[\w.]+", " ", text)
    text = re.sub(r"^\s*\d+\.\s", " ", text, flags=re.M)                  # list markers
    text = re.sub(r"^#+\s+\d+(?:\.\d+)*\.?\s", " ", text, flags=re.M)       # numbered headings
    text = re.sub(r"\b\d+(?:st|nd|rd|th)\b", " ", text)
    return text


def numbers(text: str) -> list[tuple[float, str]]:
    """Every number written in digits, or as a word from two up, with the decimals it shows."""
    out = []
    t = scrub(text)
    for m in re.finditer(r"(?<![\w.,])(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?(?![\w])", t):
        out.append((float(m.group(1).replace(",", "") + ("." + m.group(2) if m.group(2) else "")), m.group(0)))
    for m in re.finditer(r"\b(" + "|".join(WORDS) + r")(?:-(" + "|".join(list(WORDS)[:8]) + r"|one))?\b", t, flags=re.I):
        v = WORDS[m.group(1).lower()] + ({"one": 1} | WORDS).get((m.group(2) or "").lower(), 0)
        out.append((float(v), m.group(0)))
    return out


def leaves(obj) -> list[float]:
    if isinstance(obj, bool):
        return []
    if isinstance(obj, (int, float)):
        return [float(obj)]
    if isinstance(obj, dict):
        return [x for v in obj.values() for x in leaves(v)]
    if isinstance(obj, list):
        return [x for v in obj for x in leaves(v)]
    return []


def matches(value: float, shown: str, pool: set[float]) -> bool:
    decimals = len(shown.split(".")[1]) if "." in shown and not shown.endswith(".") else 0
    for v in pool:
        for c in (v, abs(v), abs(v) * 100):
            if round(c, decimals) == value:
                return True
    return False


def placeholders(text: str) -> list[str]:
    """Template names such as {A_ALL} that were never replaced by their number (§B.16)."""
    text = re.sub(r"```.*?```|`[^`\n]*`", " ", text, flags=re.S)
    return re.findall(r"\{[A-Z][A-Z0-9_]*\}", text)


def check_numbers(a: Analysis) -> list[str]:
    if not a.page.exists():
        return []
    pool: set[float] = set()
    for s in a.stats:
        if s.exists():
            pool |= set(leaves(json.loads(s.read_text(encoding="utf-8"))))
    fm, body = split_page(a.page.read_text(encoding="utf-8"))
    sec = dict(sections(body))
    texts = [("In brief", brief(body)), ("Results", sec.get("3. Results", "")),
             ("Conclusions", sec.get("4. Conclusions", "")),
             ("key_results", fm.get("extra", {}).get("analysis", {}).get("key_results", ""))]
    errs = [f"{a.name}: unfilled placeholder {p} on the page" for p in placeholders(body)]
    for where, text in texts:
        for allow in a.allow:
            text = text.replace(allow["text"], " ")
        for value, shown in numbers(text):
            if not matches(value, shown, pool):
                errs.append(f"{a.name}: {where} quotes {shown!r}, which is in no results file "
                            f"({', '.join(str(s.relative_to(ROOT)) for s in a.stats)}) and not in numbers.toml")
    for allow in a.allow:
        if not allow.get("why"):
            errs.append(f"{a.name}: numbers.toml entry {allow.get('text')!r} needs a `why`")
    return errs


# ---------------------------------------------------------------- §V.53 generated tables

def table_blocks(text: str) -> dict[str, str]:
    return {m.group(1): m.group(2).strip() for m in
            re.finditer(r"<!-- BEGIN table:([\w-]+) -->(.*?)<!-- END table:\1 -->", text, flags=re.S)}


def check_tables(a: Analysis) -> list[str]:
    if not a.page.exists():
        return []
    errs = []
    for name, block in table_blocks(a.page.read_text(encoding="utf-8")).items():
        src = a.results / "tables" / f"{name}.md"
        if not src.exists():
            errs.append(f"{a.name}: table {name} has no generated file {src.relative_to(ROOT)}")
        elif src.read_text(encoding="utf-8").strip() != block:
            errs.append(f"{a.name}: table {name} differs from {src.relative_to(ROOT)}; run "
                        f"`python3 scripts/analysis_standard.py fill-tables {a.name}`")
    return errs


def fill_tables(a: Analysis) -> None:
    text = a.page.read_text(encoding="utf-8")

    def repl(m: re.Match) -> str:
        src = a.results / "tables" / f"{m.group(1)}.md"
        return f"<!-- BEGIN table:{m.group(1)} -->\n\n{src.read_text(encoding='utf-8').strip()}\n\n<!-- END table:{m.group(1)} -->"
    a.page.write_text(re.sub(r"<!-- BEGIN table:([\w-]+) -->.*?<!-- END table:\1 -->", repl, text, flags=re.S),
                      encoding="utf-8")


# ---------------------------------------------------------------- §V.54 figures, §V.55 size, §V.56 manifests

def cited_figures(a: Analysis) -> set[Path]:
    text = a.page.read_text(encoding="utf-8") if a.page.exists() else ""
    rel = a.results.relative_to(ROOT / "static")
    return {a.results / m for m in re.findall(rf"/{re.escape(str(rel))}/([\w./-]+\.(?:svg|png|webp|jpg|gif))", text)}


def check_figures(a: Analysis) -> list[str]:
    errs = []
    cited = cited_figures(a)
    present = {p for p in a.results.rglob("*") if p.suffix in FIGURE_EXT and "packets" not in p.parts}
    for p in sorted(present - cited):
        errs.append(f"{a.name}: figure {p.relative_to(ROOT)} is not cited on the page; cite it or delete it")
    for p in sorted(cited - present):
        errs.append(f"{a.name}: the page cites {p.relative_to(ROOT)}, which does not exist")
    return errs


def large_allowed() -> set[str]:
    f = ROOT / ".largefiles-allow"
    if not f.exists():
        return set()
    return {line.split("#", 1)[0].strip() for line in f.read_text(encoding="utf-8").splitlines()
            if line.split("#", 1)[0].strip() and "#" in line}


def check_sizes(a: Analysis) -> list[str]:
    allowed = large_allowed()
    errs = []
    for base in (a.dir, a.results):
        for p in base.rglob("*"):
            if p.is_file() and not {"cache", ".venv", "__pycache__"} & set(p.relative_to(base).parts) and p.stat().st_size > MAX_BYTES:
                rel = str(p.relative_to(ROOT))
                if rel not in allowed:
                    errs.append(f"{a.name}: {rel} is over 1 MB; shrink it or list it in .largefiles-allow with a reason")
    return errs


def manifest_entries(a: Analysis) -> dict[Path, str]:
    entries = {}
    for m in a.results.rglob("*.sha256"):
        for line in m.read_text(encoding="utf-8").splitlines():
            hit = re.fullmatch(r"([0-9a-f]{64})\s+(\S+)", line.strip())
            if hit and (m.parent / hit.group(2)).is_file():
                entries[m.parent / hit.group(2)] = hit.group(1)
    return entries


def check_manifests(a: Analysis) -> list[str]:
    errs = []
    entries = manifest_entries(a)
    for p, h in entries.items():
        if hashlib.sha256(p.read_bytes()).hexdigest() != h:
            errs.append(f"{a.name}: {p.relative_to(ROOT)} no longer matches its manifest; rerun the script that writes it")
    required = set(a.stats) | cited_figures(a) | set((a.results / "tables").glob("*.md"))
    for p in sorted(required - set(entries)):
        if p.exists():
            errs.append(f"{a.name}: {p.relative_to(ROOT)} is not recorded in any *.sha256 manifest in its results folder")
    return errs


CHECKS = [check_structure, check_page, check_front_matter, check_numbers, check_tables,
          check_figures, check_sizes, check_manifests]


def write_manifest(results: Path, files: list[Path], name: str = "outputs.sha256", inputs: list[Path] | None = None) -> None:
    """Record the SHA-256 of every output (and optionally of the inputs) for §V.56; for scripts."""
    lines = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(results)}" for p in sorted(files)]
    if inputs:
        h = hashlib.sha256()
        for p in inputs:
            h.update(p.name.encode() + b"\0" + p.read_bytes() + b"\0")
        lines.insert(0, f"input {h.hexdigest()}")
    (results / name).write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in {"check", "fill-tables"}:
        print(__doc__)
        return 2
    chosen = analyses(argv[1:] or None)
    if argv[0] == "fill-tables":
        for a in chosen:
            fill_tables(a)
        return 0
    errs = [e for a in chosen for check in CHECKS for e in check(a)]
    print("\n".join(errs) if errs else f"{len(chosen)} analyses pass the standard")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
