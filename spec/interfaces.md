# Interfaces

### I.1 — scripts/build.py

`python3 scripts/build.py`, or `build()` when imported. Deletes `docs/`, runs `zola build`, copies
`static/documents` and `static/images` into `docs/`, then runs `fix_links.py`,
`generate_search_index.py`, and `generate_taxonomy_index.py`. Raises `RuntimeError` (exit 1 from
the command line) if a step fails or `docs/index.html` is missing. It never edits `content/`.

### I.2 — scripts/serve.py

`python3 scripts/serve.py` builds once, serves `docs/` at
`http://127.0.0.1:1111/a_careful_examination/`, and rebuilds when `content/`, `templates/`,
`sass/`, `static/`, `scripts/`, or `config.toml` change. Needs the `livereload` package and exits
with an install hint if it is missing.

### I.3 — scripts/release.py

`python3 scripts/release.py` publishes the site. It switches `gh` to the `faenrandir` account,
runs `git pull`, runs `update_dates.py`, builds (§I.1), stages every modified tracked file and
every untracked file, commits as `Update site: <n> files changed (<date>)`, pushes, and switches
`gh` back to `jtprince`. Uncommitted content edits are expected and are published with the
release.

### I.4 — scripts/update_dates.py

Run from the repository root. Writes each page's `updated` field (§D.1) from git history (§V.3)
and prints one line per changed file. A file with uncommitted text changes, or no history, gets
today's date.

### I.5 — URL scheme

Every URL starts with the base URL `/a_careful_examination`. A page lives at its front matter
`path`. Category pages live at `/categories/<slug>/` and topic pages at `/tags/<slug>/`. Other
fixed pages: `/`, `/about/`, `/recommended/`, `/browse/`, and `/search/` (which reads `?q=`).

### I.6 — Category page sort parameter

A category page accepts `?sort=featured` (default), `?sort=recent`, or `?sort=az`. The page script
reads it on load and rewrites it when a Sort link is clicked, so a sorted view can be shared (§V.7).

### I.7 — Survey analysis commands

`bash analysis/mormonism_classification/all.sh` runs `survey.py`, which validates the survey
inputs (§D.6), derives the academic and objectivity scores, and writes `results.csv`, `table.csv`,
`stats.json`, and `tables/flow.md`, exiting 1 and naming each bad row if validation fails; then
`figures.py`, which draws the figures from the same computation and writes `figures.sha256`; then
fills the page's Table 1. `python3 analysis/mormonism_classification/verify_quotes.py` re-fetches
the web-hosted quotations and checks them verbatim.

### I.8 — Eternity-alone analysis commands

`python3 analysis/hmk_eternity_alone/weights.py` validates the inputs and replies (§D.7), pools
the runs (§V.26), and writes the output files; it exits 1 and names each problem if validation
fails. `uv run analysis/hmk_eternity_alone/figures.py` then draws
the figures. `build_dossier.py` writes the reviewer prompts; `review.py check <reply.md>…`
validates replies (§V.25): exit 0 if all pass, 1 with a correction message, 2 to discard. `run_api.py
run|correct <model> <stance> <n>` runs an API reviewer through OpenRouter and saves its reply.
`run_api.py batch1` repeats every first-round reply not made with the current prompt. For the
second round (§T.14), `review.py check2` validates replies (§V.28), and `run_api.py advocate`, `run2|correct2 <model> <arm> <n>`, and `batch2` send the advocate's request and the
reviewer runs. `run_api.py` reads the key from `OPENROUTER_API_KEY` or `~/.config/openrouter/key`.

### I.9 — Statement export command

`python3 scripts/export_statements.py` validates `statements.toml` (§D.8, §V.20) and writes
`statements.csv` and `statements.json` beside it; it exits 1 and names each problem if validation
fails. Run it after every registry edit; the build does not run it (§V.21).

### I.10 — Statement page parameters

/how-those-who-leave-are-viewed/ accepts `?sort=theme` (default), `published-desc`,
`published-asc`, `said-desc`, or `said-asc`, plus `?type=<source_type>` and `?status=<status>`.
The page script reads them on load and rewrites them as the reader changes the view, so a view can
be shared (§V.23). Date orders list statements without their group headings; undated ones go last.

### I.11 — Exchange-history commands

Run from the repository root, in order: `analysis/new_bom_challenge/fetch_reddit.py` and
`fetch_youtube.py` fill the gitignored cache (§C8); `exchanges.py --urls | python3
scripts/archive_links.py add -` archives every permalink; `exchanges.py` writes the §D.9 files and
exits 1, naming each problem, if a Huston reply is uncoded, a quote is not verbatim or too long,
or a permalink has no archived copy. The build does not run them.

### I.12 — Link archive command

`python3 scripts/archive_links.py add URL ...` (or `add -` for lines on stdin) records a Wayback
snapshot of each URL in `static/documents/new_bom_challenge/links.csv`, reusing a verified
existing capture or requesting one from Save Page Now. Reddit refuses the Internet Archive, so a
Reddit post or comment is archived through its Arctic Shift record. Links on Internet Archive
hosts (archive.org, openlibrary.org), DOI links, and Facebook are exempt: they are not archived,
and `--check` lists them separately. `--check` lists other rows with no snapshot and exits 1 if
any exist.

### I.13 — Contributions command

`python3 scripts/contributions.py hash NAME` prints the body hash of an answer (`q01` … `q50`) or
resource page (its `slug`); `confirm NAME ...` records the current hash and today's date in
`contributions.toml`, after the page's points have been rechecked; `check` lists entries whose
page has changed since and exits 1 if any exist.

### I.14 — Eruption analysis commands

`python3 analysis/mesoamerican_eruptions/fetch.py` downloads the §D.12 extracts and rewrites
`sources.toml`. `uv run analysis/mesoamerican_eruptions/figures.py` reads only the extracts and
writes the figures, `stats.json`, and `figures.sha256` (`--no-animation`: drafts only).

### I.15 — Documentary record commands

`python3 analysis/bom_origin_record/emd_toc.py` downloads the OCR text of *Early Mormon
Documents* to the cache and rewrites `emd_documents.csv` and `emd_sources.toml`.
`uv run analysis/bom_origin_record/summarize.py` reads the §D.13 files and writes the figures,
`stats.json`, and `figures.sha256`.

### I.16 — Name base-rate commands

`python3 analysis/coincidence_base_rates/fetch.py` downloads the sources and rewrites the §D.14
extracts and `sources.toml`. `uv run analysis/coincidence_base_rates/analyze.py` reads only the
extracts, uses fixed random seeds, and writes the figures, `stats.json`, and `figures.sha256`.

### I.17 — Review commands

`python3 analysis/challenge_review/build_packets.py` writes the packets and `prompts.sha256`;
`… prompt <role> <batch>` prints one prompt, and `… recheck <round> <batch> ...` writes a recheck round's packets, frozen model and rubric, and prompt manifest under `<round>/`, which `run_review.py` then uses for that round. `run_review.py run <phase> <model> <role> <batch>`
runs one reviewer (models `opus`, `glm`, `nemotron`, and `nemosuper` for recheck rounds; roles `neutral`, `believing`, `skeptical`,
`factcheck`), `batch <phase> <model> [roles]` every missing run, `relog <phase>` rebuilds the
log, and `audit [model]` the neutrality audit. `check.py <reply> <role> <batch>` validates a
reply. `uv run analysis/challenge_review/aggregate.py <phase>` writes the results.

### I.18 — Text measurement command

`python3 analysis/challenge_measurements/measure.py` reads the cached texts (fetched by §I.16)
and rewrites the §D.16 files; `chiasm.py` beside it rewrites the question 37 files.

### I.19 — Proposed geographies commands

`bash analysis/bom_geographies/all.sh` runs `fetch.py` (downloads FAIR's model table and pages to
the git-ignored cache and rewrites `models.csv`) and `summarize.py` (rewrites the other §D.17
files), then fills the page's tables.

### I.20 — Analysis standard commands

`python3 scripts/analysis_standard.py check [name ...]` runs the §V.49–§V.56 gates over every
analysis, or the named ones, prints one line per failure with its fix, and exits 1 on any failure.
`python3 scripts/analysis_standard.py fill-tables [name ...]` copies each `tables/<name>.md` into
the page's generated block. `bash analysis/<name>/all.sh` reproduces an analysis from the
repository root, running each script with `uv run --project analysis/<name>`.
