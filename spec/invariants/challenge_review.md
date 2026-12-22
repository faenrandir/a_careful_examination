# Blind review invariants

Covers the blind AI review of the challenge response: its data (§D.15), its commands (§I.17),
and its protocol, `static/documents/challenge_review/protocol.md`.

### V43 — The referee packets are blind, and the prompts match their manifest

No packet contains the author's username, a rating section or rating label, or a page
component, and the batches hold questions 1–50 once each. Each prompt that `build_packets.py
prompt` assembles hashes to its line in `prompts.sha256`.

Test: tests/test_challenge_review.py::test_packets_are_blind_and_prompts_match_manifest

### V44 — Every counted reply passed the format check and used its phase's prompt

Each row of a phase's `run_log.csv` used the prompt recorded in that phase's frozen
`prompts.sha256`; an `ok` row's reply passes `check.py`, a `failed` row's reply is kept as
`.failed.md`; and no run on a free model cost money.

Test: tests/test_challenge_review.py::test_counted_replies_passed_the_check

### V45 — The review results were computed from the current replies

The `input` line of a phase's `figures.sha256` equals the hash of its valid referee replies and
the site's ratings as frozen for that phase in `site_ratings.csv` (name, NUL, bytes, NUL,
sorted by name, ratings file last), and every other line equals the hash of the output it
names. The ratings file is written from the challenge registry before the phase's first run,
so later revisions of the site's ratings do not change what a phase's referees are compared
with.

Test: tests/test_challenge_review.py::test_results_were_computed_from_current_replies

### V46 — The review's text measurements match their sources

In `static/documents/challenge_measurements/outputs.sha256`, the `source:` lines equal the
SHA-256 that `sources.toml` (§D.14) records for the Book of Mormon and King James downloads, and
every other line equals the hash of the output it names; `q37_chiasm.sha256` obeys the same rule.

Test: tests/test_challenge_review.py::test_text_measurements_match_sources
