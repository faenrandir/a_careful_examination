# Proposed geographies invariants

Covers the catalogue of proposed Book of Mormon geographies: its extract (§D.17), its command
(§I.19), and its page /proposed-book-of-mormon-geographies/.

### V47 — The geographies counts restate the committed extract

`stats.json` and the three generated tables equal what `summarize.py` computes from
`static/documents/bom_geographies/models.csv`.

Test: tests/test_bom_geographies.py::test_stats_and_tables_match_extract

### V48 — The geographies page meets the analysis standard

The page and its analysis pass every gate of §V.49–§V.56.

Test: tests/test_bom_geographies.py::test_page_meets_standard
