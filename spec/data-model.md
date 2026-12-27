# Data model

### D.1 — Page front matter

Each page in `content/` (not `_index.md`) starts with a TOML block between `+++` lines.

| Field | Required | Meaning |
|---|---|---|
| `title` | yes | Page title. |
| `path` | yes | Permanent URL path, for example `"/five-key-facts/"` (§C.2). |
| `updated` | yes | `YYYY-MM-DD`, written by `update_dates.py` (§I.4); never edited by hand. |
| `description` | no | Summary shown in lists and search. |
| `[taxonomies] categories` | yes | Slugs from the category vocabulary (§D.2). |
| `[taxonomies] tags` | yes | Free-form topic slugs; each becomes `/tags/<slug>/`. |
| `[extra] type` | yes | Document type shown as a label: `notes`, `resource`, `analysis`, `short-analysis`, or `response`. |
| `[extra] importance` | yes | Integer, default 5. Higher sorts earlier in "Featured" and on homepage cards; "Start Here" sorts ascending. |
| `[extra] featured` | yes | `true` lists the page under a category's "Featured" heading and first in its "Featured" sort. |
| `[extra] featuredimage` | no | Image path shown under the title. |

Pages in `content/bom_challenge_questions/` have no `[taxonomies]`, so the many pages of the
challenge response stay out of category and topic lists; its landing page carries them.

Leftover fields that templates ignore: top-level `categories` (3 pages), `[extra] doctype` (4), and
`[extra] maintopic` (3).

### D.2 — Category vocabulary

The 10 main categories are the keys of `[extra.categories]` in `config.toml`, each with a
one-sentence description. `[extra.category_names]` gives their display names, for example
`apologetics-responses = "Apologetics & Responses"`. Pages may also carry older category slugs
(for example `polygamy`), which still generate category pages but have no display name.

### D.3 — Search index

`docs/search_index.json`, written by `scripts/generate_search_index.py` after each build:
`{"pages": [{"title", "url", "snippet"}, …]}`. `templates/search.html` loads it in the browser.

### D.4 — Taxonomy index

`docs/taxonomy_index.json`, written by `scripts/generate_taxonomy_index.py` after each build:
`{"categories": [{"name", "count", "slug"}, …], "tags": [same]}`. Counts come from the built
site, so they are always current.

### D.5 — Static taxonomy lists

`static/data/categories.json` and `static/data/tags.json`, maintained by hand, each a list of
`{"name", "count", "slug"}`. The Browse page reads them. They are stale: in November 2026 they
listed 49 tags against 53 tag pages, and 110 Book of Mormon pages against 108 (§O.1).

### D.6 — Survey of classifications of Mormonism

`static/documents/mormonism_classification/` holds the survey's data, published with the site.
Inputs, curated by hand: `sources.csv` (one row per work: bibliographic fields, `stratum`, and
the facts the rubric scores: `credential`, `venue`, `stake`, `stake_level`, `aim`, optional
overrides with a reason); `classifications.csv` (one row per work and group: `verdict`, `frame`,
`basis`, verbatim `quote`, `locator`, `quote_url`, `verification`); `candidates.csv` (every work
considered, with `found_via`, `decision`, `reason`, and for an excluded work a coded
`exclusion`); `search_log.csv` (every query run). Outputs, written by
`analysis/mormonism_classification/`: `results.csv`, `table.csv`, `stats.json` (the numbers the
page quotes), `tables/flow.md`, `fig*.svg`, and `figures.sha256`. The allowed values of each coded
column are the constants in `survey.py`.

### D.7 — Blinded reviews of Helen Mar Kimball's sealing

`static/documents/hmk_eternity_alone/` holds the analysis data, published with the site. Inputs,
curated by hand: `letter_1881.txt` (the 1881 transcript); `review/rows.csv` (each phrase or datum a
reviewer sees, its verbatim `quote`, source, and cluster, or `prior` or `commentary` if unrated);
`review/items.csv` (neutral facts, source context, and the clusters' codes and descriptions);
`evidence.csv` (each row's `url`, `verification`, and, for letter rows, a short `label`);
`reliance.csv` (who cites the letter, and how); `links.csv` (phrases that frame, echo, or retract
one another). The review in `review/`: the generated `prompt_*.md`, `protocol.md`, the replies
`responses/<model>_<stance>_r<n>.md`, and `run_log.csv`. A rating is `favors` eo, te or neither
with `strength` ≥ 1 as a likelihood ratio; only cluster ratings combine with the prior. Outputs,
written by `analysis/hmk_eternity_alone/`: `results.csv`, `clusters.csv`, `table.csv`,
`reviewers.csv`, `cells.csv`, `ratings.csv`, `flags.csv`, `summary.csv`, and `fig*.svg`. The
second round (§T.14) is in `review2/`: `protocol.md`, the generated `prompt_<arm>.md` and
`redacted/letter.txt`, the advocate's `request.md`, `reply.md`, `changes.csv` (each proposal, its
decision, and the reason), `rows.csv`, and `items.csv`, the replies
`responses/<model>_<arm>_r<n>.md`, and `run_log.csv`. Its outputs are `round2_runs.csv`,
`round2_models.csv`, and `round2_summary.csv`. `v1/` keeps the first round as first run (§B.11), laid
out like the folder itself, and is never edited.

### D.8 — Statements about those who leave

`static/documents/about_apostates/leaving_statements/statements.toml`, edited by hand, is the
source of the four statement sections of /how-those-who-leave-are-viewed/. `[[group]]`: the four
sections in page order (`id`, `anchor`, `title`, `intro`). `[[source]]`: one publication (`title`,
`container`, `author`, `source_type`, `audience`, `published`, `url`, `archive_url`, `status`,
`status_note`, `link_note`). `[[claim]]`: one heading (`id` = its anchor, `group`, `summary`,
`intro`, `note`). `[[statement]]`: one quotation (`id` sNNN, `claim`, `source`, `speaker`,
`said` = date first said or written, `said_note`, `locator`, `url`, `quote`, `note`), coded by
`directness` and the lists `cause`, `portrayal`, `fate`, and `treatment`. The codes record what
a quotation says, not a rating. Vocabularies are the constants in `scripts/export_statements.py`.
Exports, generated (§I.9): `statements.csv` (one row per statement) and `statements.json`.

### D.9 — Exchanges with the challenge's author

`static/documents/new_bom_challenge/exchanges.csv`, generated by `exchanges.py` (§I.11), has one
row per event that put the user's (bwv549's) work in front of Jamie Huston: `event_id` (`r-` or
`y-` plus the Reddit or YouTube id), `date` (UTC; `date_approx` is `yes` for YouTube's relative
dates), `platform`, `venue`, `thread_title`, `event_type` (`direct-reply`, `tag`, `pointer`,
`cited-unaddressed`, `posted-elsewhere`), `actor`, `permalink`, `archive_url`, and Huston's
`huston_response` (`engaged`, `acknowledged-dismissed`, `none-in-archive`) with its date,
permalink, archive URL, and a quote of at most 60 words. A reply's class and quote come from the
hand-edited `analysis/new_bom_challenge/exchange_codes.toml` (`[[response]]` by reply id,
`[[event_note]]`, `[[exclude]]` with a reason). `exchange_summary.csv` (`metric`, `value`) holds
the counts the page shows. `links.csv` (§I.12) maps each cited URL to its Wayback copy.

### D.10 — The challenge registry

`static/documents/new_bom_challenge/challenge.toml`, hand-edited, is the single source for the
challenge's questions and their ratings. `[challenge] frozen` names the frozen text file.
`[[section]]` has `id` (I to VII), `title`, and optional `intro` (Huston's instruction for the
section). `[[question]]` has `n`, `section`, `label` (a short name), `text` (verbatim; paragraphs
joined by a blank line), `rating` (strong, adequate, partial, weak, or pending), and
`short_answer` (at most 50 words). Ratings are defined on /new-bom-challenge/methods/.

### D.11 — The contributions registry

`static/documents/new_bom_challenge/contributions.toml`, hand-edited, records how each page of the
challenge response was made. `[[class]]` lists the origin classes in priority order, each with
`id`, `label`, and `description`: site, reddit, direction, others, ai-source, ai-analysis.
`[[page]]` (a resource page) has `slug`, `file` (relative to `content/`), `body_sha256`,
`estimated`, and `reviewed`. `[[answer]]` has `q`, `body_sha256`, `estimated`, `reviewed`, and
`[[answer.point]]` entries, each with `summary`, `origin` (the first class, in order, that makes
the point), and `evidence` (a link that shows the origin: an internal path, an anchor on the
answer page, or an external URL). `body_sha256` is the hash of the page's body when its points
were last checked; `reviewed` is the date bwv549 last reviewed the page, or empty if bwv549 has
not reviewed it. Minor corrections after a review leave the date in place; a substantive change is
reviewed again, and the date is updated then. The share of an answer's points from each origin is
computed at build time and shown on the answer page and the landing page.

### D.12 — The Mesoamerican eruption extracts

`static/documents/mesoamerican_eruptions/` holds the inputs of the eruption analysis.
`fetch.py` (§I.14) writes `gvp_eruptions.csv` and `gvp_volcanoes.csv` (Smithsonian GVP Holocene records
within 106°W–82.5°W, 8°N–23°N), `evolv2k_v4.tab` (eVolv2k version 4 from PANGAEA, unchanged), and
`ne_countries.geojson` (Natural Earth 1:50m countries clipped to the same extent), and records each
file's URL, retrieval date, and SHA-256 in `sources.toml`. `candidates.csv`, hand-edited, lists the
eruptions proposed as matches for 3 Nephi 8 with `id`, `volcano`, `eruption`, `year_from`,
`year_to` (negative for BC), `vei`, `date_source`, `date_url`, `proposed_by`, and `proposed_url`.
The maintainer chose the region (all of Mesoamerica, with Sorenson's model area counted
separately) and the spans (3000 BC–AD 421 compared, 400 BC–AD 500 animated) on 2026-12-21.

### D.13 — The documentary record of the Book of Mormon's origin

`static/documents/bom_origin_record/` holds `emd_documents.csv` (one row per document in Vogel's
*Early Mormon Documents*, parsed from its tables of contents by `emd_toc.py`, with the OCR text's
hash in `emd_sources.toml`; the text itself is cached, not committed), and three hand-edited files:
`early_documents.csv` (every document dated before 1831, with the year its surviving text was
made), `claims.csv` (one row per account of an event: topic, claim code, source, speaker, stance,
year written, first-hand or reported), and `topics.toml` (per topic, its event year, claim codes,
and the claim pairs that conflict, with any reconciliation proposed). The maintainer chose on
2026-12-21 to catalogue every document to the end of 1830 and summarize later accounts by topic.

### D.14 — The name base-rate extracts

`static/documents/coincidence_base_rates/` holds the extracts `fetch.py` (§I.16) writes from
public sources: the Book of Mormon's names not in the King James Bible with their verses and
verse windows, Oahspe's invented names, GeoNames place-name words for Yemen, Oman, and Saudi Arabia
with counts near Nihm, Strong's primitive roots, ancient Egyptian persons from Wikidata, and
(added 2026-12-22 for the further Jershon tests) each verse's stems and reference, the book's
non-biblical lands with their verses, and the King James Bible's proper names. Full
downloads stay in a git-ignored cache; `sources.toml` records each download's URL, date, and
SHA-256 and each extract's SHA-256.

### D.15 — The blind review of the challenge response

`static/documents/challenge_review/` holds the hand-written instructions (`common.md`, the three
`stance_*.md`, the two reply formats, `instructions_factcheck.md`, `audit_request.md`), the
packets `build_packets.py` writes, `prompts.sha256`, `protocol.md`, and the neutrality audit.
Each phase folder holds its frozen `prompts.sha256`, the replies and their full records under
`responses/`, `run_log.csv`, `triage.csv`, and the outputs of `aggregate.py`; phase 3 also holds
`triage_overstated.csv`, `triage_understated.csv`, `triage_bias.csv`, `triage_other.csv`, and
`triage_path_to_strong.csv`, the triages of its overstatement, understatement, bias, other, and
path-to-strong flags. The maintainer
chose the referees, stances, blinding, and the measurement against Huston's criteria on
2026-12-21 (protocol §2).

### D.16 — The challenge text measurements

`static/documents/challenge_measurements/` holds the internal repeats (question 24), the
forward references and the verses searched for them (question 25), `stats.json`, and
`outputs.sha256`, written by `measure.py` (§I.18) on 2026-12-22 at the review's request (D-measure),
and `q37_chiasm.json` with `q37_chiasm.sha256`, written by `chiasm.py` (D-chiasm).

### D.17 — The proposed geographies extract

`static/documents/bom_geographies/models.csv` holds one row per proposed Book of Mormon geography
in FAIR's catalogue, with `model`, `year`, `scope`, `narrow_neck`, `land_north`, `land_south`,
`cumorah`, `sidon`, `landing`, `religion`, `type`, and `source` (the FAIR page), written by
`fetch.py` (§I.19) on 2026-12-26 at the maintainer's request. `summarize.py` writes `stats.json`
(the counts the page quotes), `tables/*.md`, and `outputs.sha256`. A field FAIR marks "needs
work" is empty.

### D.18 — An analysis under the standard

An analysis directory `analysis/<name>/` with a `pyproject.toml` holds its scripts, `uv.lock`,
`all.sh`, and optionally `numbers.toml` (`[[allow]]` entries with `text`, the phrase whose number
is not a result, and `why`). `[tool.site]` in `pyproject.toml` has `page` (the content file),
`results` (default `static/documents/<name>`), and `stats` (results files, relative to `results`,
whose values the page may quote; default `stats.json`). The results folder holds what the
scripts write, the tables as `tables/<name>.md`, and `*.sha256` manifests of lines
`<sha256>  <relative path>`. The page's `[extra.analysis]` table is described in §V.51.
`.largefiles-allow` at the root lists files over 1 MB, one per line, each followed by `# reason`.
