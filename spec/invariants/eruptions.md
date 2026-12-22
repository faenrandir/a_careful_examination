# Mesoamerican eruption analysis invariants

Covers the analysis of the eruption record around AD 34: its extracts (§D.12), its commands
(§I.14), and its page /mesoamerican-eruptions-and-3-nephi-8/.

### V37 — The eruption extracts match their recorded sources

Every file listed in `static/documents/mesoamerican_eruptions/sources.toml` exists, its SHA-256
equals the recorded `sha256`, and every file `figures.py` reads is listed there.

Test: tests/test_mesoamerican_eruptions.py::test_extracts_match_sources

### V38 — Every eruption figure was drawn from the current extracts

The `input` line of `figures.sha256` equals the hash of the five inputs (name, NUL, bytes, NUL, in
alphabetical order), every other line equals the hash of the output it names, and each SVG
figure's stamp carries the same input hash.

Test: tests/test_mesoamerican_eruptions.py::test_figures_carry_current_input_hash
