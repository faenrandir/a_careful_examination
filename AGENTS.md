# A Careful Examination

## Goal

A low-key, as-unbiased-as-possible collection of links, notes, and essays that examine the truth
claims of The Church of Jesus Christ of Latter-day Saints, published as a static website.

## Constraints

- C1: The site is built with Zola 0.23 and served by GitHub Pages from `docs/` on the `main`
  branch, under the base URL `/a_careful_examination`. `docs/` is generated output; never edit
  it by hand.
- C2: Published URLs are permanent. A page's `path`, `/categories/<slug>/`, and `/tags/<slug>/`
  must keep resolving.
- C3: The site is released only through `scripts/release.py`, which commits and pushes as the
  `faenrandir` account. Local previews use `scripts/serve.py`.
- C4: Reading works without JavaScript. Scripts only add search, sorting, and lists.
- C5: Every color and size comes from `sass/_tokens.scss`. The site has a light theme only.
- C6: Scripts target Python 3.12 and the standard library. `scripts/serve.py` may also use
  `livereload`, and the tests use `pytest`. An analysis under the standard (below) declares any
  other package in its own `pyproject.toml` and `uv.lock`; the older figure scripts under
  `analysis/` that have no `pyproject.toml` beside them may use the packages pinned in their
  PEP 723 header. The tests never import a script that needs a package outside the standard
  library.
- C7: Code is under the MIT license. Content written by faenrandir is CC0. Copies of others'
  content remain theirs.
- C8: Others' Reddit and YouTube comments are quoted only briefly (60 words or fewer) and only
  from comments still live when checked. Raw downloads stay in the gitignored
  `analysis/new_bom_challenge/cache/` and are never committed.

## Analyses

An analysis answers one question with its own scripts, results, and page. The standard below
adapts the conventions of the receipts analyses repositories to this site. `python3
scripts/analysis_standard.py check` enforces it (§V.49–§V.56), and each rule gives its reason.

1. **A directory under `analysis/` that holds a `pyproject.toml` is an analysis.** It is its own
   uv project, with `[tool.uv] package = false`, its own `uv.lock`, and an `all.sh` that runs
   every step from the repository root with `uv run --project analysis/<name>`. Reason: each
   analysis keeps the environment it was run with, and one command reproduces it. Scripts stay
   flat in the directory; raw downloads go to its git-ignored `cache/`.
2. **Results are published in `static/documents/<name>/`,** so that a reader can download what
   the page reports. `[tool.site]` in `pyproject.toml` names the page and the results files
   whose numbers the page may quote.
3. **No number reaches the page except as the output of a committed script.** Exploration may be
   informal, but reporting may not. Scripts write the counts, and the parameters the page
   restates, to the results files; tables are written to `tables/<name>.md` and copied into the
   page's generated blocks by `fill-tables`. A number that is not a result, such as a figure
   quoted from a source, is listed with its reason in `numbers.toml`. Reason: a number typed by
   hand, by a person or a model, can drift from the data without anyone noticing.
4. **The page separates what was found from what it means.** Its sections are fixed: In brief,
   1. Question, 2. Methods, 3. Results, 4. Conclusions, 5. Notes, 6. Reproducing. Results report
   observations only; interpretation goes in Conclusions. Methods opens with a summary of three to
   six sentences without findings, then one numbered step per script naming the file it writes.
   Notes uses only these subheadings, in order: Choices that fix a result; Confounds and
   controls; Negative results and corrections; What this design cannot establish; Departures
   from prior work; Amendments. Only back matter may follow Reproducing: References,
   Contributions, and appendices ("Appendix A. ..."). Reason: a reader can check a result without
   accepting its interpretation, and an open list of headings grows a new heading whenever a
   writer prefers one; a reference list or an appendix of data reports nothing new.
5. **Reproducing opens with a stamp:** `> **Verified** YYYY-MM-DD · full run · <duration>` after
   someone runs `all.sh` end to end from an empty cache, or `> **Not verified** since YYYY-MM-DD
   · <what was not re-run>`. Reason: the stamp says whether the page's numbers have been
   regenerated from the data, not only whether the scripts exist.
6. **Figures are drawn by scripts and cited.** Every figure in the results folder is cited on the
   page, and the scripts record the SHA-256 of every output in a `*.sha256` manifest, which the
   tests check. Reason: a figure or result edited by hand no longer matches its manifest.
7. **Identity.** `[extra.analysis]` carries `id` (`YYYY-MM-DD-<slug>`, written once), `created`,
   `status`, `key_questions`, and `key_results`. The page's `updated` date changes only when a
   finding, a number, or a conclusion changes.
8. **The repository stays small.** No file over 1 MB is committed unless `.largefiles-allow` names
   it with a reason.

## The spec

`SPEC.md` is the index to this project's contract. The contract itself is plain English in
`spec/`, split by topic and edited by hand (format: `FORMAT.md`). Cite ids as `§V.14`, `§T.7`,
`§B.3`, `§C.2` in code comments, test docstrings, notes, and commit subjects. Do not use the
cavekit skills (`/spec`, `/build`, `/check`, `/backprop`) or caveman encoding here.

`docs/` is the generated site, so narrative documents go in `notes/`.

Read what the task touches:

| before changing | read |
|---|---|
| `scripts/` | `spec/invariants/build.md`, `spec/interfaces.md` |
| `content/` front matter, URLs, `templates/browse.html`, `templates/categories/` | `spec/invariants/urls.md`, `spec/data-model.md` |
| `sass/`, other `templates/` | `spec/invariants/presentation.md` |
| `analysis/`, `static/documents/mormonism_classification/`, `static/documents/hmk_eternity_alone/` | `spec/invariants/survey.md`, `spec/invariants/hmk.md`, `spec/data-model.md` |
| `static/documents/about_apostates/leaving_statements/`, `templates/components/statement*.html` | `spec/invariants/statements.md`, `spec/data-model.md` |
| `analysis/new_bom_challenge/`, `static/documents/new_bom_challenge/`, `content/bom_challenge_questions/`, `scripts/archive_links.py` | `spec/invariants/challenge.md`, `spec/data-model.md`, `spec/interfaces.md` |
| `analysis/mesoamerican_eruptions/`, `static/documents/mesoamerican_eruptions/` | `spec/invariants/eruptions.md`, `spec/data-model.md`, `spec/interfaces.md` |
| `analysis/bom_geographies/`, `static/documents/bom_geographies/` | `spec/invariants/geographies.md`, `spec/data-model.md`, `spec/interfaces.md` |
| any `analysis/<name>/` with a `pyproject.toml`, its results folder, or its page | `spec/invariants/analyses.md`, `spec/data-model.md` (§D.18), the Analyses section below |
| choosing what to work on | `spec/tasks.md` (open first), `spec/open-questions.md` |

Rules:

1. **Invariants are testable claims.** New or changed behaviour adds an invariant or cites an
   existing one, and a test cites it in its docstring, for example `"""§V.6: topic links point
   at /tags/."""`.
2. **Every bug names the invariant that catches it again.** When a test fails or a bug is found:
   find the cause; identify the invariant whose test would have caught it, and if none exists,
   write one with a test that fails on the defective code; add an entry to `spec/bugs.md` with
   status `open`; fix the code; set the status to `fixed`; put the reproduction in the commit
   message and cite `§B.<n>` and `§V.<n>` in its subject.
3. **Open questions are not yours to resolve.** Raise them and stop work on any task they block.
   After the maintainer answers, move the answer into the contract or `notes/`, delete the
   question, and add its id to the "Retired so far" sentence.
4. **Tasks are the build order.** Take the first open task that no open question blocks and keep
   its **Status** line current. A done task moves under `## Done` and shrinks to its claim, its
   numbers, and a pointer; cite `§T.<n>` in the closing commit.
5. **The maintainer owns the wording.** Propose spec changes as ordinary edits in the same commit
   as the code.
6. **The spec does not carry its own history.** Narrative goes in `notes/`, reasons in commit
   messages (`git log --grep '§T.12'`). Ids are never reused or renumbered.
7. Where a document under `notes/` and the spec disagree, the document is wrong.

`tests/test_spec_hygiene.py` enforces the format: every invariant cited by a test, every bug
naming an invariant, ids defined once, and size limits. Run the whole suite with `pytest`; it
rebuilds `docs/` once through `scripts/build.py`.
