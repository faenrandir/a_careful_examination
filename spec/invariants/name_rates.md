# Name base-rate invariants

Covers the base rates for the Book of Mormon's name coincidences: its extracts (§D.14), its
commands (§I.16), and its page /base-rates-for-book-of-mormon-name-coincidences/.

### V41 — The name extracts match their recorded sources

Every extract listed as a `[[file]]` in `static/documents/coincidence_base_rates/sources.toml`
exists and its SHA-256 equals the recorded one, and every file `analyze.py` reads is listed there.

Test: tests/test_coincidence_base_rates.py::test_extracts_match_sources

### V42 — Every base-rate figure was drawn from the current extracts

The `input` line of `figures.sha256` equals the hash of the seven inputs (name, NUL, bytes, NUL, in
the order `analyze.py` lists them), every other line equals the hash of the output it names, and
each SVG figure's stamp carries the same input hash.

Test: tests/test_coincidence_base_rates.py::test_figures_carry_current_input_hash
