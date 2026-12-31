# Bug log

### B1 — Browse topic links pointed at /categories/

**Date:** 2026-11-18 · **Status:** fixed · **Caught by:** V6

The Browse page script built every link as `/categories/<slug>/`, including topics, so every topic
link returned 404 on the live site. Rule: when one function renders more than one taxonomy, pass
the URL section in explicitly.

### B2 — Page dates came from front-matter-only commits

**Date:** 2026-11-18 · **Status:** fixed · **Caught by:** V3

`update_dates.py` counted any changed line other than `updated` as a content change. One
re-categorization commit edited the front matter of 430 pages, so 416 of 431 pages showed the same
date. Rule: compare article text, not raw diffs, and treat bulk mechanical rewrites as no change.

### B3 — update_dates.py added a blank line on every rewrite

**Date:** 2026-11-18 · **Status:** fixed · **Caught by:** V4

Reassembling the front matter appended a newline after a part that already ended in one, so each
date change also grew the front matter by a blank line. Rule: rewrite one field in place; never
rebuild the surrounding text.

### B4 — Homepage "Recently Updated" listed the oldest pages first

**Date:** 2026-11-18 · **Status:** fixed · **Caught by:** V10

The template passed `reverse=true` to Tera's `sort`, which ignores it. While every page shared one
date the mistake was invisible. Rule: reverse with the `reverse` filter, and test orderings on data
with distinct keys.

### B5 — Category sort links did nothing

**Date:** 2026-11-18 · **Status:** fixed · **Caught by:** V7

The category template branched on a `sort` variable taken from the query string, which a static
build never sees, so every visitor got one order. Rule: anything that depends on the request must
run in the browser.

### B6 — Taxonomy index pages link to /categories/categories/ and /tags/tags/

**Date:** 2026-11-18 · **Status:** fixed · **Caught by:** V5

`templates/taxonomy_list.html` replaced Zola's `terms` list with the object that `get_taxonomy`
returns, so it rendered one link built from the taxonomy's own name. Rule: in a taxonomy list
template, use the `terms` that Zola provides.

### B7 — Five content pages link to missing internal targets

**Date:** 2026-11-18 · **Status:** fixed · **Caught by:** V5

The built site links to `/influences-on-word-of-wisdom/` (from recommended),
`/health-studies-on-coffee/pubmed`, a Markdown URL wrapped in an internal path on
`critique-of-price-analysis-on-brotherton`, a missing Millennial Star PDF under
`/documents/polygamy/denials/`, and an image under
`/contemporary-evidence-that-joseph-smith-practiced-polygamy/media/`. Rule: link checks must run
on the built HTML, not only on Markdown.

### B8 — The preview lost its styles after the first rebuild

**Date:** 2026-11-18 · **Status:** fixed · **Caught by:** V2

`serve.py` served `docs/` through `docs/a_careful_examination/`, a folder of symlinks that each
rebuild's removal of `docs/` deleted, so CSS and pages returned 404 after the first edit. It also
had its own copy of the build steps. Rule: the preview builds through `build.py` and maps the base
URL onto `docs/` without writing into it.

### B9 — The build failed on any machine but the original one

**Date:** 2026-12-11 · **Status:** fixed · **Caught by:** V1, V19

`generate_search_index.py`, `generate_taxonomy_index.py`, and `migrate_taxonomies.py` named
`/home/jtprince/projects/a_careful_examination/` as the repository, so on a checkout elsewhere the
search index step could not write `docs/search_index.json` and the build stopped. Rule: scripts
locate the repository from `Path(__file__)`.

### B10 — The correction message named the clusters section

**Date:** 2026-12-17 · **Status:** fixed · **Caught by:** V25

`review.py` cited Section 9 (the clusters) instead of Section 10 (the response template). No
first-round reviewer received the message. Rule: derive the section from the prompt kind.

### B11 — The starting-probability section said no source reported eternity-only sealings

**Date:** 2026-12-17 · **Status:** fixed · **Caught by:** V24

`review/items.csv` said no other source "describes any of those sealings as eternity-only", but
X17 does. All 27 first-round runs saw it; the round was corrected and repeated, and `v1/` keeps the
first runs. Rule: a curator's summary of the sources names every row that contradicts it.

### B12 — The correction message called unfenced blocks missing

**Date:** 2026-12-17 · **Status:** fixed · **Caught by:** V25

`deepseek_redacted_r1` sent its blocks without code fences. `review.py` reads only fenced blocks
and called each block missing, so the reviewer resent the same text. Rule: name a header line that
stands outside every fence as unfenced.

### B13 — A provider error with no text crashed the batch

**Date:** 2026-12-17 · **Status:** fixed · **Caught by:** V25

xAI ended a request for `grok_redacted_r2` with an error and no text, and `run_api.py` crashed
saving it. Rule: keep such a response as a provider error and send the request again.

### B14 — Restructuring the analysis pages broke links to their sections

**Date:** 2026-12-27 · **Status:** fixed · **Caught by:** V57

Moving the base-rate and measurement pages to the analysis standard renamed their numbered
sections, so six links from the challenge answers and the contributions registry (such as
`#3-nahom`) pointed at ids that no longer existed. §V.5 ignored fragments. Rule: when a page's
headings change, check the anchors that link into it.

### B15 — Seven essay links name anchors that do not exist

**Date:** 2026-12-27 · **Status:** open · **Caught by:** V57

Links to footnote ids, a renamed section, and the Browse page's recently-updated list point at
ids the target pages do not have; `KNOWN_BROKEN_ANCHORS` lists them. They predate the challenge
response and belong to the essay link audit (§T.32).


### B16 — An unfinished analysis page was released with its placeholders

**Date:** 2026-12-31 · **Status:** fixed · **Caught by:** V52

The theology page went out on 2026-12-30 with `{A_ALL}`, `{HIGH}` and three more where numbers
belonged, and with tables and slides built from partial ratings. The number gate saw no digits to
check, and `release.py` commits the working tree without running the tests (§T.5). Rule: a
placeholder on a page fails the gate; run `pytest` before a release.
