# Tasks

## Open

### T3 — Give the untitled 1829-letter page a title

**Status:** to do
**Refs:** D1

`content/documents/book_of_mormon/translation/comparison_of_1829_letter_to_cowdery_and_bom_readability_metrics.md`
has no `title`, so it shows as an empty line in lists and sorts first under A–Z. Add a title and
make the hygiene of required fields (§D.1) a test.

### T4 — Remove the dead loaders from base.html

**Status:** to do
**Refs:** V6

`templates/base.html` fetches `taxonomy_index.json` on every page to fill tag clouds that no page
contains, and defines an unused Browse loader. Remove both.

### T5 — Make the release script safer

**Status:** to do
**Refs:** C3

Refuse to run unless the branch is `main`. Run `zola check --skip-external-links` and `pytest`
before committing. Stage untracked files with NUL-separated names so names with spaces work, and
limit them to `content/`, `static/`, and `docs/`. Print the non-`docs/` files being committed.

### T6 — Keep the Search page out of "Recently Updated"

**Status:** to do
**Refs:** V10

`content/search.md` is an ordinary page, so it appears in the homepage "Recently Updated" list.
Exclude it.

### T7 — Build the Browse lists from Zola's taxonomy

**Status:** to do
**Refs:** O1,D5,V6

Render the Browse lists at build time from `get_taxonomy`, so they include every term with current
counts and work without JavaScript (§C.4). Blocked by §O.1.

### T8 — Decide the resource title rule

**Status:** to do
**Refs:** O3

`templates/page.html` gives a larger, centered title to pages whose categories include
`resource`, but `resource` is a tag, so no page gets it. Blocked by §O.3.

### T9 — Remove leftover front matter fields

**Status:** to do
**Refs:** D1

Remove the top-level `categories`, `[extra] doctype`, and `[extra] maintopic` fields listed in
§D.1 after checking that no template reads them.

### T14 — Test the eternity-alone result against its decomposition, text, and dossier

**Status:** in progress
**Refs:** T13,B11,V24,V27,V28,V29,D7

§T.13's dossier had two errors (§B.11; X17 now quotes Lucy Meserve Smith), so its 27 runs are
repeated, `v1/` keeps the first, and the repeat is the headline. A neutral-only second round
(`review2/protocol.md`) has three arms: a whole-letter rating against the product of its clusters, a
redacted letter without C03 to C05, and a dossier edited by an eternity-only advocate. Six models
run each arm twice; the three added ones also run the neutral prompt (42 runs). Maintainer
decisions: 16 and 17 December 2026.

## Done

### T1 — Fix the taxonomy index pages

**Status:** done
**Refs:** B6,V5

`/categories/` (12 terms) and `/tags/` (53 terms) list every term with its page count, using
display names for the main categories. See the commit citing §T.1.

### T2 — Fix the five broken content links

**Status:** done
**Refs:** B7,V5,C2

Fixed the 5 links in §B.7: two paths corrected, two malformed Markdown links, and one relative
image path. The renamed Word of Wisdom page keeps its old URL as an alias (§C.2).
`KNOWN_BROKEN` is empty. See the commit citing §T.2.

### T10 — Survey how scholarship classifies Mormonism relative to Christianity

**Status:** done
**Refs:** V13,V14,V15,D6,I7,C6

34 works included from 97 candidates and 36 logged queries; every quotation verified against a
retrieved copy. 53% (17 of 32 primary rows) place Mormonism inside Christianity, 73% of sources
rated high on both scales, 82% of descriptive and 25% of theological classifications. Data and
figures in `static/documents/mormonism_classification/`; article at
`/are-mormons-christian-academic-survey/`. See the commit citing §T.10.

### T11 — Weigh the evidence on whether Helen Mar Kimball's sealing was for eternity alone

**Status:** done
**Refs:** V16,V17,V18,D7,I8,C6

30 phrases of the 1881 letter and 19 other data points weighted as likelihood ratios in 13
clusters. The letter alone nets 1.23× against eternity-only; with a 10% reference-class prior the
posterior is 4.3% (2–9% over the prior's range). Data and figures in
`static/documents/hmk_eternity_alone/`; article at `/helen-mar-kimball-eternity-alone/`. See the
commit citing §T.11. Its weights were replaced by §T.13.

### T12 — Build the leaving-statements page from a registry

**Status:** done
**Refs:** V20,V21,V22,V23,D8,I9,I10,C4

The four statement sections of /how-those-who-leave-are-viewed/ now render from
`statements.toml`: 55 sources, 79 claims, 83 quotations, each with publication and first-said
dates, a status, and codes. All 114 published anchors and every earlier quotation survive. The
page adds date orders and source-type and status filters, and links CSV and JSON exports. See the
commit citing §T.12.

### T13 — Replace the author's weights with blinded AI reviewers

**Status:** done
**Refs:** T11,V24,V25,V26,D7

27 runs (Claude Fable 5.2, GPT-6.3 Astra, Gemini 4 Argon × pro, neutral, con × 3) rated 44
rows and 18 clusters from a frozen dossier. Pooled P(EO) = 2.2% from a 14.8% start; stance
explains 56% of the variance; exploratory overlap corrections give 2.5–8.6%. Procedure:
`review/protocol.md`; article at `/helen-mar-kimball-eternity-alone/`. See the commit citing §T.13.
