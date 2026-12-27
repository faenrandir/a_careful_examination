# Proposed geographies invariants

Covers the catalogue of proposed Book of Mormon geographies: its extract (§D.17), its command
(§I.19), and its page /proposed-book-of-mormon-geographies/.

### V47 — The geographies page restates the committed extract

The table between the `table:models` markers on the page equals the table `fetch.py` renders from
`static/documents/bom_geographies/models.csv`, and `stats.json` equals the counts `fetch.py`
computes from that file.

Test: tests/test_bom_geographies.py::test_page_and_stats_match_extract

### V48 — The geographies page quotes only counts in stats.json

Every count the page's brief and results sections give for the models, narrow necks, and
Cumorahs appears in `stats.json`.

Test: tests/test_bom_geographies.py::test_page_counts_come_from_stats
