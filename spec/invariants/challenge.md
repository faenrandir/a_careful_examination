# New Book of Mormon Challenge invariants

Covers the response to Jamie Huston's challenge: the exchange log (§D.9), its commands (§I.11,
§I.12), and its page /new-bom-challenge/exchange-history/; the registry (§D.10), the scorecard at
/new-bom-challenge/, and the answer pages /new-bom-challenge/qNN/.

### V30 — The exchange log is complete, coded, archived, and shown as counted

Every `exchanges.csv` row fills `event_id`, `date`, `platform`, `event_type`, `actor`,
`permalink`, `archive_url`, and `huston_response` from the §D.9 vocabularies; event ids are
unique; a row with a response other than `none-in-archive` has a response permalink, its archive
URL, and a quote of 1 to 60 words. `exchange_summary.csv` counts equal counts taken from
`exchanges.csv`, and the built page shows each summary value and lists every event once.

Test: tests/test_new_bom_challenge.py::test_exchange_log_is_complete_and_shown

### V31 — The registry holds the fifty questions verbatim, each rated

`challenge.toml` has questions 1 to 50 in order, each in a listed section, with a rating from
strong, adequate, partial, weak, or pending. Each question's `text`, paragraph by paragraph,
occurs verbatim in the frozen challenge text. A question rated other than pending has a short
answer of 1 to 50 words and a source page `content/bom_challenge_questions/qNN.md`; a pending
question has neither.

Test: tests/test_new_bom_challenge.py::test_registry_is_complete_and_verbatim

### V32 — The scorecard and answer pages show the registry's ratings

The built /new-bom-challenge/ lists each question once, with the registry's rating, and shows
rating counts equal to the registry's. Each built answer page shows its question's rating and
a heading with id `rating`.

Test: tests/test_new_bom_challenge.py::test_scorecard_and_pages_match_registry

### V33 — Every archived external link shows its archived copy once

On each built page under /new-bom-challenge/, every external link in the article whose URL has
an `archive_url` in `links.csv` is followed by exactly one "(archived)" link to that snapshot,
added by `scripts/add_archive_links.py` after `zola build`. Links without a snapshot are left
unchanged, and running the step twice changes nothing.

Test: tests/test_new_bom_challenge.py::test_archived_links_are_shown_once
