+++
title = "Proposed Book of Mormon Geographies: A Catalogue of the Models"
path = "/proposed-book-of-mormon-geographies/"
updated = "2026-12-26"
description = "Believing writers have proposed dozens of real-world settings for the Book of Mormon, from New York to Mesoamerica, South America, Baja California, and the Malay Peninsula. This page counts them from the catalogue kept by FAIR, with a reproducible script."
[taxonomies]
categories = [
    "book-of-mormon",
    "apologetics-responses",
]
tags = [
    "analysis",
    "book-of-mormon",
    "book-of-mormon-historicity",
]

[extra]
type = "analysis"
featured = false
importance = 4

[extra.analysis]
id = "2026-12-26-proposed-geographies"
created = 2026-12-26
status = "current"
key_questions = "How many real-world settings have believing writers proposed for the Book of Mormon, and where do they put its narrow neck of land and its hill Cumorah?"
key_results = "FAIR catalogues 75 proposed geographies, 66 of them placed on a real map. Those 66 put the narrow neck in at least 8 named places, from the Isthmus of Tehuantepec (22 models) to the Malay Peninsula (1)."

+++

**In brief.** FAIR, a believing apologetics organization, catalogues 75 proposed geographies for the Book of Mormon, dated from the 1830s to 2013. Nine are maps of the text alone. The other 66 place its lands on a real map, and they put the "narrow neck of land" in at least eight named places: the Isthmus of Tehuantepec (22 models), Panama (13), the Niagara Peninsula (6), the base of the Yucatán Peninsula (4), the Bay of Honduras (2), a river crossing in Guatemala, Baja California, and the Malay Peninsula in Southeast Asia (1 each). In 16 models the neck is somewhere else, or the catalogue does not say where. The hill Cumorah is placed in New York in 21 models, in Veracruz in 16, elsewhere in Mexico in 8, in Guatemala in 7, in South America in 3, and in Baja California in 1. John Sorenson, the leading believing geographer, reviewed seventy models in a source book published in 1990 and revised in 1992. He judged that "every single model has failed to deal successfully with certain geographical data in the scripture."

## 1. Question

The Book of Mormon's map has a land southward and a land northward joined by "a small neck of land," with seas on the east and west, a strip of wilderness, and a river. Its directions are relative, and it gives few distances ([question 23](/new-bom-challenge/q23/); [question 22](/new-bom-challenge/q22/)). The New Book of Mormon Challenge asks how Smith produced a map that can be matched to real settings. This page asks how many real settings have been proposed, and where they put the narrow neck and Cumorah.

## 2. Methods

FAIR keeps a wiki page for each proposed geography and a table of all of them by name ([the table](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon/Geography/All_models_by_name_table)). Each entry records the year proposed, the scope (hemispheric, HGT, or limited, LGT), the narrow neck, the lands northward and southward, Cumorah, the river Sidon, Nephi's landing, the proponent's church, and the type of model: external (placed on a real map) or internal (a map of the text alone). The catalogue grew out of John Sorenson's *The Geography of Book of Mormon Events: A Source Book* (FARMS, 1990; revised 1992, the edition cited here), which summarizes seventy models and dates each from its earliest known statement ([the source book, PDF](https://archive.bookofmormoncentral.org/sites/default/files/archive-files/pdf/sorenson/2020-01-24/john_l._sorenson_the_geography_of_book_of_mormon_events_a_source_book_1990.pdf), 8). One script downloads the catalogue into a table with one row per model, and a second counts the models and writes the tables below. The narrow necks and Cumorahs are grouped by the place names in FAIR's fields.

1. `analysis/bom_geographies/fetch.py` downloads FAIR's table and every page whose title begins "Book of Mormon geography:Models:" into a cache that is not committed, and writes one row per model to [`models.csv`](/documents/bom_geographies/models.csv).
2. `analysis/bom_geographies/summarize.py` reads `models.csv` and writes the counts to [`stats.json`](/documents/bom_geographies/stats.json), the three tables of Section 3 to `tables/models.md`, `tables/narrow_neck.md`, and `tables/cumorah.md`, and the SHA-256 of each file to `outputs.sha256`.

## 3. Results

**Models.** The catalogue has 75 models. Nine are internal only, and 66 are placed on a real map. Of those 66, 18 are hemispheric and 46 are limited to a smaller region. One, Ralph Olsen's (2004), lies outside the Western Hemisphere, on the Malay Peninsula, and 1 has no scope recorded.

**The narrow neck**, in the 66 models placed on a real map:

<!-- BEGIN table:narrow_neck -->

| Narrow neck | Models |
|---|---|
| Isthmus of Tehuantepec, Mexico | 22 |
| Panama | 13 |
| Niagara Peninsula, New York and Ontario | 6 |
| Base of the Yucatán Peninsula (Belize) | 4 |
| Bay of Honduras | 2 |
| A crossing of the Samalá River, Guatemala | 1 |
| Baja California | 1 |
| Malay Peninsula | 1 |
| Other, or not stated | 16 |

<!-- END table:narrow_neck -->

**Cumorah**, in the same 66 models:

<!-- BEGIN table:cumorah -->

| Cumorah | Models |
|---|---|
| New York | 21 |
| Veracruz, Mexico | 16 |
| Central Mexico | 8 |
| Guatemala | 7 |
| South America | 3 |
| Baja California | 1 |
| Other, or not stated | 10 |

<!-- END table:cumorah -->

**All the models**, as FAIR records them (each name links to its FAIR page):

<!-- BEGIN table:models -->

| Model (FAIR's name) | Year | Scope | Narrow neck | Cumorah | Proponent's church | Type |
|---|---|---|---|---|---|---|
| [General 1830s](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Hemispheric/General_1830s) | 1830 | HGT | Panama | New York | LDS | External |
| [Times and Seasons 1842](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Hemispheric/Times_and_Seasons_1842) | 1842 | HGT? | Unclear | New York | LDS | External |
| [Pratt 1866](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Hemispheric/Pratt_1866) | 1866 | HGT | Panama | New York | LDS | External |
| [Com.-Maes 1880](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Hemispheric/Com.-Maes_1880) | 1880 | HGT | Panama | New York | LDS | External |
| [Reynolds 1880](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Hemispheric/Reynolds_1880) | 1880 | HGT | Panama | New York | LDS | External |
| [Plain Facts 1887](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Hemispheric/Plain_Facts_1887) | 1887 | HGT | Panama | New York? | LDS | Minimal external |
| [Roberts 1888](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Hemispheric/Roberts_1888) | 1888 | HGT | Panama | New York | LDS | External |
| [RLDS/Wes 1900?](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography:Models:RLDS/Wes_1900%3F) | 1900 | HGT | Panama | New York | RLDS | External |
| [Ricks 1904](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Hemispheric/Ricks_1904) | 1904 | HGT | Panama | Unclear | LDS | External |
| [Hills 1917](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Hills_1917) | 1917 | LGT | Tehuantepec | Central Mexico | RLDS | External |
| [Young pre-1920?](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography:Models:Young_pre-1920%3F) | 1920 | LGT | Other | Guatemala | LDS | External |
| [Gunsolley 1922](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Gunsolley_1922) | 1922 | LGT | Panama | Central Mexico | RLDS | Minimal external |
| [Driggs 1925](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Hemispheric/Driggs_1925) | 1925 | HGT | Honduras Bay | Guatemala | LDS | External |
| [Bagley 1927](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Hemispheric/Bagley_1927) | 1927 | HGT | Belize-Yucatan base | New York | LDS | External |
| [Sjodhal 1927](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Hemispheric/Sjodhal_1927) | 1927 | HGT | Tehuantepec | New York | LDS | External |
| [Washburn 1939](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Internal/Washburn-Washburn_1939) | 1939 | N/A | N/A | N/A | LDS | Internal |
| [Jakeman 1940s](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Jakeman_1940s) | 1940 | LGT | Tehuantepec | Central Mexico | LDS | External |
| [Laytons 1940?](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography:Models:Laytons_1940%3F) | 1940 | HGT | Tehuantepec | New York | LDS | Internal and Minimal External |
| [Ferguson 1947](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Internal/Ferguson_1947) | 1947 | N/A | N/A | N/A | LDS | Internal |
| [Wilde 1947](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Hemispheric/Wilde_1947) | 1947 | HGT | Panama | New York | LDS | External |
| [Birrell 1948](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Birrell_1948) | 1948 | LGT | Other | In South America | LDS | External |
| [Simmons 1948](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Simmons_1948) | 1948 | LGT | Tehuantepec | Southern Veracruz | RLDS | External |
| [Ferguson-Hunter 1950](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Ferguson-Hunter_1950) | 1950 | LGT | Tehuantepec | Southern Veracruz | LDS | Minimal internal & external |
| [Stout 1950](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Stout_1950) | 1950 | LGT | Other | Unclear | RLDS | External |
| [Hanson 1951](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Hanson_1951) | 1951 | LGT | Tehuantepec | Southern Veracruz? | RLDS | Minimal external |
| [Pierce 1954](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Pierce_1954) | 1954 | LGT | Other | Guatemala | LDS | External |
| [Sorenson 1955](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Sorenson_1955) | 1955 | LGT | Tehuantepec | Southern Veracruz | LDS | External |
| [Dixon 1958](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Hemispheric/Dixon_1958) | 1958 | HGT | Panama | New York | LDS | External |
| [Hammond 1959](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Hammond_1959) | 1959 | LGT | Tehuantepec? | Central Mexico? | LDS | Internal and Minimal External |
| [Lowe 1960a](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Lowe_1960a) | 1960 | LGT | Honduras Bay | Guatemala | LDS | External |
| [Lowe 1960b](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Lowe_1960b) | 1960 | LGT | Other | Southern Veracruz? | LDS | External |
| [Vincent 1960?](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography:Models:Vincent_1960%3F) | 1960 | LGT | Tehuantepec | Central Mexico | LDS | External |
| [Warren 1960](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Warren_1960) | 1960 | LGT | Tehuantepec? | Central Mexico | LDS | External |
| [Warren 1961](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Warren_1961) | 1961 | LGT | Unclear | Southern Veracruz | LDS | External |
| [Ludlow 1964](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Internal/Ludlow_1964) | 1964 | N/A | N/A | N/A | LDS | Internal |
| [Norman 1966](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Norman_1966) | 1966 | LGT | Tehuantepec? | Unclear | LDS | External |
| [Christensen 1969](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Christensen_1969) | 1969 | LGT | Belize-Yucatan base | Guatemala? | LDS | External |
| [Lowe 1970s](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Lowe_1970s) | 1970 | LGT | Other | Southern Veracruz? | LDS | External |
| [Priddis 1975](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Priddis_1975) | 1975 | LGT | Other | In South America | LDS | External |
| [Steede 1975](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Steede_1975) | 1975 | LGT | Tehuantepec | Southern Veracruz? | RLDS | External |
| [Loving 1976](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Loving_1976) | 1976 | LGT | Tehuantepec | Southern Veracruz | RLDS | External |
| [Ludlow 1976](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Internal/Ludlow_1976) | 1976 | N/A | N/A | N/A | LDS | Internal |
| [DeLong 1977](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/DeLong_1977) | 1977 | LGT | Tehuantepec | Central Mexico | RLDS | External |
| [Le Poidevin 1977](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Hemispheric/Le_Poidevin_1977) | 1977 | HGT | Panama | New York | RLDS | External |
| [Robison 1977](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Robison_1977) | 1977 | LGT | Belize-Yucatan base | Guatemala | LDS | External |
| [Ellsworth 1980](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Ellsworth_1980) | 1980 | LGT | Other | Unclear | LDS | Internal & limited external |
| [Lesh 1980](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Lesh_1980) | 1980 | LGT | Tehuantepec | Southern Veracruz | RLDS | External |
| [Palmer 1981](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Palmer_1981) | 1981 | LGT | Tehuantepec | Southern Veracruz | LDS | External |
| [Holley 1983](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Hemispheric/Holley_1983) | 1983 | LGT | Niagara peninsula | New York | LDS | External |
| [Porritt 1985](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Porritt_1985) | 1985 | LGT | Tehuantepec | Southern Veracruz | LDS | External |
| [Kocherhans 1986](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Kocherhans_1986) | 1986 | LGT | Other | In South America | LDS | External |
| [Nielson 1987](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Internal/Nielson_1987) | 1987 | N/A | N/A | N/A | LDS | Internal |
| [Sahlin 1987](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Sahlin_1987) | 1987 | LGT | Unclear | Unclear | LDS | External |
| [Warren 1987](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Warren_1987) | 1987 | LGT | Tehuantepec | Southern Veracruz | LDS | External |
| [Curtis 1988](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Curtis_1988) | 1988 | LGT | Niagara Peninsula | New York | LDS | External |
| [Hauck 1988](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon/Geography/Models/Limited/Hauck_1988) | 1988 | LGT | Other | Southern Veracruz | LDS | External |
| [Hobby-Smith 1988](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Hemispheric/Hobby-Smith_1988) | 1988 | HGT | Panama | Central Mexico | LDS | External |
| [Proctor 1988](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Internal/Proctor_1988) | 1988 | N/A | N/A | N/A | LDS | Internal |
| [Qulter 1988](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Qulter_1988) | 1988 | LGT | Belize-Yucatan base | Unclear | LDS | External |
| [Allen 1989](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Allen_1989) | 1989 | LGT | Tehuantepec | Southern Veracruz | LDS | External |
| [Clark 1989](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Internal/Clark_1989) | 1989 | N/A | N/A | N/A | LDS | Internal |
| [Ainsworth 2000](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography:Models:Ainsworth_2000) | 2000 | not stated | not stated | not stated | LDS | External |
| [Olive 2001](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Limited/Olive_2001) | 2001 | LGT | not stated | not stated | LDS | not stated |
| [Goble-May 2002](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon/Geography/Models/Limited/Goble-May_2002) | 2002 | LGT | Niagara Peninsula | New York | LDS | External |
| [Pate 2002](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon/Geography/All_models_by_name_table) | 2002 | LGT | Bridge over Samalá River (Mukulic-ya) at Santa Crúz Muluá, Guatemala | Cumarkah (Utatlán) Santa Crúz del Quiché, Guatemala | LDS | External with complete internal correlation |
| [Wunderli 2002](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Hemispheric/Wunderli_2002) | 2002 | HGT | not stated | not stated | Critic | not stated |
| [Meldrum 2003](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon/Geography/All_models_by_name_table) | 2003? | LGT | Niagara Peninsula | New York | LDS | External |
| [Goble 2004](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon/Geography/All_models_by_name_table) | 2004 | LGT/HGT | Tehuantepec | New York | LDS | External |
| [Olsen 2004](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography:Models:Olsen_2004) | 2004 | Non-Western Hemisphere | Malay Peninsula | Other | LDS | External |
| [Poulsen 2004](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon/Geography/Models/Limited/Poulsen_2004) | 2004 | LGT | Tehuantepec | Tepetzintla (further North than Veracruz) | LDS | External |
| [TRUE-BOMG 2004](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon/Geography/All_models_by_name_table) | 2004 | LGT | Very narrow area of Buffalo, NY | Jaredite final battle at Rochester, NY; Nephite at NY site of plates | BOMC | Internal & External |
| [Rosenvall and Rosenvall 2009](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon/Geography/All_models_by_name_table) | 2009 | LGT | Baja California | Near El Marmol | LDS | External |
| [Sudweeks 2013](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon/Geography/All_models_by_name_table) | 2013 | LGT | Niagara Peninsula | New York | LDS | External and Internal |
| [Lauritzen n.d.](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Internal/Lauritzen_n.d.) | n.d. | N/A | N/A | N/A | LDS | Internal |
| [Tyler n.d.](https://www.fairlatterdaysaints.org/answers/Book_of_Mormon_geography/Models/Internal/Tyler_n.d.) | n.d. | N/A | N/A | N/A | LDS | Internal |

<!-- END table:models -->

## 4. Conclusions

The text's map is general enough that believing writers have fitted it to places thousands of miles apart, in upstate New York and Ontario, southern Mexico, Central America, South America, Baja California, and Southeast Asia.

The fits are loose, and their makers say so. Sorenson's survey concluded that "every single model has failed to deal successfully with certain geographical data in the scripture." Most model makers, he wrote, had failed to show "that the model maker understands such things as actual rates of travel over several types of ancient American terrain" (*Source Book*, 209). He also described "the multiplicity of discordant maps" (*Source Book*, 34).

Many proposals do not by themselves rule out that one of them is right. They do show that the text's map does not pick out one region, which is the point at issue in [question 23](/new-bom-challenge/q23/).

## 5. Notes

### Choices that fix a result

- Where a model has both its own FAIR page and a row in FAIR's table, the page is used.
- A field FAIR marks "needs work" is left empty.
- A model counts as placed on a real map unless FAIR types it internal only.
- Narrow necks and Cumorahs are grouped by place name: for example, any value naming Tehuantepec counts as the Isthmus of Tehuantepec, and the "very narrow area of Buffalo, NY" counts as the Niagara Peninsula. A value that is blank, "N/A", "Unclear", or "Other" counts as other or not stated. A different grouping would change the smaller counts but not the number of distinct regions.

### What this design cannot establish

- The catalogue is FAIR's, and it is incomplete. Its newest entry is from 2013, and proposals made since then are not in it. Some entries leave fields marked "needs work", Ainsworth (2000) among them.
- Some models are variants of others. Sorenson noted that grouping similar models into families would reduce the count (*Source Book*, 3).
- The counts measure how many settings have been proposed, not how well any of them fits.

### Departures from prior work

Sorenson summarized seventy models, nine of them purely internal (*Source Book*, 8). FAIR's catalogue adds models published after his source book, such as Olsen's and the Rosenvalls', and splits or renames some of his.

### Amendments

* 2026-12-27: the links to four models whose FAIR titles end in a question mark (Young pre-1920?, RLDS/Wes 1900?, Laytons 1940?, Vincent 1960?) stopped at the question mark and did not reach the model's page. `fetch.py` now encodes the question mark; no value in the table changed.

## 6. Reproducing

> **Verified** 2026-12-27 · full run from an empty cache · 85 s

```bash
bash analysis/bom_geographies/all.sh
```

`all.sh` runs the two scripts with `uv run` in the analysis's own environment (`analysis/bom_geographies/pyproject.toml` and `uv.lock`), and then copies the generated tables into this page. The first step downloads the catalogue from FAIR. The scripts use the Python standard library only. The data are in [`static/documents/bom_geographies/`](https://github.com/faenrandir/a_careful_examination/tree/main/static/documents/bom_geographies), and the scripts in [`analysis/bom_geographies/`](https://github.com/faenrandir/a_careful_examination/tree/main/analysis/bom_geographies).

The data were retrieved from FAIR on 26 December 2026. This page was drafted by an AI model (Claude, Anthropic) at my request on 26 December 2026, which also wrote the scripts.
