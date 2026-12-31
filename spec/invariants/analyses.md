# Analysis standard invariants

Covers every analysis that follows the site's analysis standard: a directory under `analysis/`
that holds a `pyproject.toml` (§V.49), its published results folder, and the page that reports
it. `scripts/analysis_standard.py check` runs every gate below; the rules and their reasons are in
`AGENTS.md` under "Analyses".

### V49 — Each analysis is its own reproducible project

The directory has a `pyproject.toml` whose `[project].name` is the directory name with hyphens,
whose `requires-python` starts with `>=3.12`, with `[tool.uv] package = false` and a
`[tool.site]` table naming the page; a `uv.lock` that records the project as its root; and an
`all.sh` that sets `-euo pipefail` and reproduces the analysis from the repository root.

Test: tests/test_analysis_standard.py::test_standard[structure]

### V50 — The page has the fixed skeleton

The page opens with an **In brief.** paragraph and has exactly the sections 1. Question,
2. Methods, 3. Results, 4. Conclusions, 5. Notes, 6. Reproducing, which only back matter may follow:
References, Contributions, and appendices titled "Appendix" and a capital letter. Methods opens with a summary of
three to six sentences, followed by a numbered list with one step per script that names the script
and the file it writes, covering every script `all.sh` runs. Notes uses only the closed list of
subheadings, in order, and includes "What this design cannot establish". Reproducing opens with a
Verified or Not verified stamp carrying an ISO date and has a bash block that runs `all.sh`. Every
table in Results is a generated block.

Test: tests/test_analysis_standard.py::test_standard[page], test_back_matter

### V51 — The page's front matter identifies the analysis

`[extra.analysis]` has `id` (`YYYY-MM-DD-<slug>`, never edited), `created` (the id's date),
`status` (current, in-progress, partially-superseded, or superseded, with `pending` exactly when
in progress), `key_questions` (containing a question), and `key_results` (one to three
sentences, whose numbers all appear in the body).

Test: tests/test_analysis_standard.py::test_standard[front_matter]

### V52 — Every number the page reports comes from a results file

Every number in the brief, Results, Conclusions, and `key_results`, written in digits or as a
word from two up, equals a value in a results file named in `[tool.site] stats` (allowing
rounding and percentages), or is listed with a reason in the analysis's `numbers.toml`. Scripture
references, dates, years, citations, and question and section numbers are not counted. No
placeholder for a number, such as `{HIGH}`, is left on the page.

Test: tests/test_analysis_standard.py::test_standard[numbers], test_placeholders

### V53 — Generated tables match their files

Every block between `<!-- BEGIN table:<name> -->` and `<!-- END table:<name> -->` equals
`tables/<name>.md` in the results folder, which a script writes.

Test: tests/test_analysis_standard.py::test_standard[tables]

### V54 — Every figure is cited, and every cited figure exists

Every figure file in the results folder is cited on the page, and every figure the page cites
from that folder exists.

Test: tests/test_analysis_standard.py::test_standard[figures]

### V55 — No large file without a reason

No file in the analysis directory or its results folder, outside caches and environments, is
over 1 MB unless `.largefiles-allow` names it with a reason.

Test: tests/test_analysis_standard.py::test_standard[sizes]

### V56 — Results files match the manifests the scripts wrote

Every file a `*.sha256` manifest in the results folder names matches its recorded SHA-256, and
the results files, generated tables, and cited figures are each recorded in one.

Test: tests/test_analysis_standard.py::test_standard[manifests]
