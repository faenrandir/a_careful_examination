# New Book of Mormon Challenge invariants

Covers the response to Jamie Huston's challenge: the exchange log (§D.9), its commands (§I.11,
§I.12), and its page /new-bom-challenge/exchange-history/.

### V30 — The exchange log is complete, coded, archived, and shown as counted

Every `exchanges.csv` row fills `event_id`, `date`, `platform`, `event_type`, `actor`,
`permalink`, `archive_url`, and `huston_response` from the §D.9 vocabularies; event ids are
unique; a row with a response other than `none-in-archive` has a response permalink, its archive
URL, and a quote of 1 to 60 words. `exchange_summary.csv` counts equal counts taken from
`exchanges.csv`, and the built page shows each summary value and lists every event once.

Test: tests/test_new_bom_challenge.py::test_exchange_log_is_complete_and_shown
