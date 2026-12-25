"""Download the public data behind the coincidence base rates (§V.41) and write small extracts.

    python3 analysis/coincidence_base_rates/fetch.py

The full texts go to a git-ignored cache (analysis/coincidence_base_rates/cache/); only the
extracts below are committed, to static/documents/coincidence_base_rates/:

bom_names.csv         every name in the Book of Mormon that is not in the King James Bible, with
                      its number of occurrences and the verses where it occurs (Project Gutenberg
                      #17 and #10). A name is a capitalized word that never appears in lower case
                      in the Book of Mormon and appears nowhere in the KJV; a form ending in -ite,
                      -ites, or -itish is dropped when its stem is itself a name or a KJV word.
bom_windows.csv       for each name, the distinct word stems (first five letters) of the verses in
                      which it occurs and the verse on each side; and bom_stem_verses.csv, the
                      number of verses containing each stem.
oahspe_names.csv      the same extraction for Oahspe (a reprint of the 1882 text), a nineteenth-
                      century scripture with many invented names, from the Internet Archive's OCR;
                      names must occur at least three times, to exclude OCR errors, and the
                      English words and real names in EXCLUDE_OAHSPE are removed, so that the list
                      holds invented names only.
geonames_tokens.tsv   every word of every name (primary, ASCII, and Latin-script alternates) of
                      every GeoNames place in Yemen, Oman, and Saudi Arabia, lower-cased, with the
                      number of places in each country whose names contain it, and the number
                      within 150 km of the centre of the Nihm district of Yemen (GeoNames 15.7516 N,
                      44.5746 E), the tribal area proposed as Nahom.
strongs_roots.csv     the entries of Strong's Hebrew dictionary that Strong calls "a primitive
                      root": number, consonants, transliteration, and definitions.
egyptian_names.csv    every person in Wikidata who was a citizen of ancient Egypt, held the office
                      of pharaoh, or has a name recorded in Egyptian, with English label and
                      aliases.
bom_verse_stems.csv   for each Book of Mormon verse (numbered as in bom_names.csv), its reference
                      and its distinct word stems; added 22 December 2026 for the further Jershon
                      tests, with the next two files.
bom_lands.csv         every land the Book of Mormon names ("land of X", "land X", "lands of X")
                      whose name is not a capitalized word of the KJV, with the verses that name
                      it as a land.
kjv_names.csv         every capitalized word of the KJV that never appears there in lower case
                      (the Bible's proper names), including words the KJV prints only in capitals
                      (Jehovah, Jah; added 24 December 2026).

and records each download's URL, retrieval date, and SHA-256, and each extract's SHA-256, in
sources.toml. Standard library only.
"""

from __future__ import annotations

import csv
import datetime as dt
import hashlib
import io
import json
import math
import re
import sys
import unicodedata
import urllib.parse
import urllib.request
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "analysis" / "coincidence_base_rates" / "cache"
OUT = ROOT / "static" / "documents" / "coincidence_base_rates"
UA = {"User-Agent": "a-careful-examination/1.0 (research script)"}

SOURCES = {
    "bom.txt": "https://www.gutenberg.org/cache/epub/17/pg17.txt",
    "kjv.txt": "https://www.gutenberg.org/cache/epub/10/pg10.txt",
    "oahspe.txt": "https://archive.org/download/oahspe-a-new-bible-in-the-words-of-jehovih-1882-edition-john-newbrough-berserker-books/Oahspe%20-%20A%20New%20Bible%20in%20the%20Words%20of%20Jehovih%20%281882%20edition_John%20Newbrough_Berserker%20Books%29_djvu.txt",
    "strongs.js": "https://raw.githubusercontent.com/openscriptures/strongs/master/hebrew/"
                  "strongs-hebrew-dictionary.js",
    "YE.zip": "https://download.geonames.org/export/dump/YE.zip",
    "OM.zip": "https://download.geonames.org/export/dump/OM.zip",
    "SA.zip": "https://download.geonames.org/export/dump/SA.zip",
}
LICENCES = {
    "bom.txt": "public domain (Project Gutenberg)",
    "kjv.txt": "public domain (Project Gutenberg)",
    "oahspe.txt": "public domain (published 1882)",
    "strongs.js": "CC BY-SA (Open Scriptures); strongs_roots.csv is shared under the same licence",
    "YE.zip": "CC BY 4.0 (GeoNames)",
    "OM.zip": "CC BY 4.0 (GeoNames)",
    "SA.zip": "CC BY 4.0 (GeoNames)",
}
WIKIDATA = "https://query.wikidata.org/sparql"
EGYPT_QUERY = """
SELECT ?item ?label (GROUP_CONCAT(DISTINCT ?alt; separator="|") AS ?aliases) WHERE {
  { ?item wdt:P31 wd:Q5; wdt:P27 wd:Q11768 . }
  UNION { ?item wdt:P31 wd:Q5; wdt:P39 wd:Q37110 . }
  UNION { ?item wdt:P31 wd:Q5; wdt:P1559 ?n . FILTER(LANG(?n) = "egy") }
  ?item rdfs:label ?label . FILTER(LANG(?label) = "en")
  OPTIONAL { ?item skos:altLabel ?alt . FILTER(LANG(?alt) = "en") }
} GROUP BY ?item ?label ORDER BY ?item
"""


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()


def cached(name: str) -> bytes:
    path = CACHE / name
    if not path.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        path.write_bytes(get(SOURCES[name]))
    return path.read_bytes()


def gutenberg_body(text: str) -> str:
    a = text.index("*** START OF")
    b = text.index("*** END OF")
    return text[text.index("\n", a) + 1:b]


# A verse number in the Gutenberg text usually starts a line ("2:13 Neither ..."), but a few
# stand mid-line, end a line, or carry the book's name ("... them. 2:13 Neither", "4 Nephi 1:1").
MIDLINE_VERSE = re.compile(r" (?:(?:[1-4] )?[A-Z][a-z]+(?: of Mormon)? )?(\d+:\d+(?= [A-Z]|$))")
BOOK_PREFIX = re.compile(r"^(?:[1-4] )?[A-Z][a-z]+(?: of Mormon)? (?=\d+:\d+(?: [A-Z]|$))")


def bom_lines(text: str) -> list[str]:
    """The body's lines, with every verse number at the start of a line and no book prefix
    (corrected 22 December 2026: the first extracts missed 4 Nephi and six other verses)."""
    out = []
    for line in gutenberg_body(text).splitlines():
        for part in MIDLINE_VERSE.sub(lambda m: "\n" + m.group(1), line).split("\n"):
            out.append(BOOK_PREFIX.sub("", part))
    return out


def bom_verses(text: str) -> list[str]:
    verses, cur = [], None
    for line in bom_lines(text):
        m = re.match(r"^\d+:\d+(?: (.*)|$)", line)
        if m:
            if cur is not None:
                verses.append(cur)
            cur = m.group(1) or ""
        elif cur is not None and line.strip():
            cur = (cur + " " + line.strip()).lstrip()
        elif cur is not None:
            verses.append(cur)
            cur = None
    if cur is not None:
        verses.append(cur)
    return verses


WORD = re.compile(r"[A-Za-z][a-z]+")
ANYWORD = re.compile(r"[A-Za-z]+")
# Capitalized English words the name rule lets through (they occur once, at a sentence start).
EXCLUDE_BOM = {"Deniest", "Imagining", "Savior"}
# Oahspe names that are English words or real people, places, peoples, books, or deities, so that
# the control holds invented names only.
EXCLUDE_OAHSPE = {
    # English words, coinages from English, and OCR errors
    "Avaunt", "Chieftainesses", "Congress", "Crry", "Ctdar", "Deity", "Delta", "Derry", "Divinity",
    "Eta", "Faithist", "Faithists", "Fourt", "Gamma", "Goddesses", "Guost", "Hark", "Icommand",
    "Ihave", "Inlay", "Itis", "Kinc", "Kincpom", "Kincs", "Lire", "Lordess", "Lordesses", "Lorp",
    "Lorps", "Nice", "Omnipotence", "Savior", "Seconp", "Temp", "Thins", "Trinity", "Triune",
    "Triunes", "Tseeing", "Worp",
    # real places and peoples
    "Africa", "Afro", "Algonquin", "America", "American", "Arabin", "Brahmin", "Brahminism",
    "Brahmins", "Buddhists", "Budhist", "Budhists", "China", "Chine", "Chinese", "Confucians",
    "Egupt", "Eguptian", "Eguptians", "English", "Hebraic", "Hecla", "Hindoo", "Indian", "Japan",
    "Macedon", "Mohammedan", "Mohammedans", "Pacific", "Parsi", "Quakers", "Rocky", "Roma", "Troy",
    "Uropa",
    # real people, deities, books, and languages
    "Ahura", "Ahurian", "Airyana", "Ali", "Amesha", "Anra", "Anubi", "Anubis", "Apollo", "Ares",
    "Argos", "Aries", "Asha", "Ashem", "Astoreth", "Athena", "Athrava", "Atys", "Azhi", "Azhis",
    "Belus", "Brahma", "Brihat", "Buddha", "Capilya", "Ceres", "Chinvat", "Chrisna", "Columbo",
    "Confucius", "Constantine", "Cpenta", "Craosha", "Daeva", "Daveas", "Diva", "Dyaus", "Elohim",
    "Esdras", "Fravashi", "Gatha", "Gotama", "Guatama", "Haptans", "Haractu", "Haraiti", "Indra",
    "Isis", "Joshu", "Jove", "Kohen", "Krist", "Leonidas", "Lincoln", "Mather", "Mazda", "Mercury",
    "Mithra", "Mohammed", "Neptune", "Ormazd", "Ormazdian", "Osire", "Osirian", "Osirians",
    "Osiris", "Paine", "Pali", "Pelides", "Pluton", "Sakaya", "Sanscrit", "Saturn", "Semmes",
    "Sukkoth", "Thammas", "Thammus", "Thoth", "Thothma", "Ustavaiti", "Veda", "Vedans", "Vedic",
    "Venus", "Verethragna", "Visper", "Vohu", "Vulcan", "Washington", "Xerxes", "Yeshuah", "Yima",
    "Yokebed", "Zarathustra", "Zarathustrian", "Zarathustrians", "Zend", "Zeus",
}


def names_in(text_words: list[str], exclude: set[str], min_count: int = 1) -> Counter:
    lower = {w for w in text_words if w.islower()}
    caps = Counter(w for w in text_words if w[0].isupper() and w[1:].islower())
    names = Counter({w: n for w, n in caps.items()
                     if w.lower() not in lower and w.lower() not in exclude and n >= min_count})
    for w in list(names):
        for suffix in ("itish", "ites", "ite"):
            if w.endswith(suffix):
                stem = w[: -len(suffix)]
                if any(s in names or s.lower() in exclude for s in (stem, stem + "i", stem + "h")):
                    del names[w]
                break
    return names


BOOKS = {"THE FIRST BOOK OF NEPHI HIS REIGN AND MINISTRY": "1 Nephi",
         "THE SECOND BOOK OF NEPHI": "2 Nephi", "THIRD BOOK OF NEPHI": "3 Nephi",
         "FOURTH NEPHI": "4 Nephi", "THE WORDS OF MORMON": "Words of Mormon"}


def bom_refs(text: str) -> list[str]:
    """The reference of each verse bom_verses returns, in the same order."""
    refs, book = [], None
    for line in bom_lines(text):
        s = re.sub(r" \(1 Nephi\)$", "", line.strip())
        if s in BOOKS:
            book = BOOKS[s]
        elif s.startswith("THE BOOK OF ") and s.upper() == s:
            book = s[len("THE BOOK OF "):].title()
        m = re.match(r"^(\d+:\d+)(?: |$)", line)
        if m:
            refs.append(f"{book} {m.group(1)}")
    return refs


LAND = re.compile(r"\b[Ll]ands? (?:of )?([A-Z][a-z]+)")


def extract_jershon_followup(bom: str, kjv: str) -> None:
    verses = bom_verses(bom)
    refs = bom_refs(bom)
    assert len(refs) == len(verses), (len(refs), len(verses))
    body = gutenberg_body(kjv)
    kjv_caps = set(re.findall(r"\b[A-Z][a-z]+", body))
    kjv_lower = set(re.findall(r"\b[a-z]+", body))
    with open(OUT / "bom_verse_stems.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["verse", "ref", "stems"])
        for i, v in enumerate(verses):
            w.writerow([i, refs[i], " ".join(sorted({stem(x) for x in WORD.findall(v)}))])
    lands: dict[str, set[int]] = {}
    for i, v in enumerate(verses):
        for m in LAND.finditer(v):
            if m.group(1) not in kjv_caps:
                lands.setdefault(m.group(1), set()).add(i)
    with open(OUT / "bom_lands.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["land", "verses"])
        for n in sorted(lands):
            w.writerow([n, " ".join(map(str, sorted(lands[n])))])
    with open(OUT / "kjv_names.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name"])
        # The KJV prints a few names only in capitals (JEHOVAH, JAH); add them in title case.
        kjv_upper = {u.title() for u in re.findall(r"\b[A-Z]{2,}\b", body)}
        w.writerows([n] for n in sorted(kjv_caps | kjv_upper) if n.lower() not in kjv_lower)
    print(f"{len(lands)} lands", file=sys.stderr)


def stem(w: str) -> str:
    return w.lower()[:5]


def extract_bom(bom: str, kjv: str) -> None:
    verses = bom_verses(bom)
    kjv_words = {w.lower() for w in ANYWORD.findall(gutenberg_body(kjv))}
    words = [w for v in verses for w in WORD.findall(v)]
    names = names_in(words, kjv_words)
    for w in EXCLUDE_BOM:
        names.pop(w, None)
    where: dict[str, list[int]] = {n: [] for n in names}
    for i, v in enumerate(verses):
        for w in set(WORD.findall(v)):
            if w in where:
                where[w].append(i)
    stem_verses = Counter()
    vstems = [{stem(w) for w in WORD.findall(v)} for v in verses]
    for s in vstems:
        stem_verses.update(s)
    with open(OUT / "bom_names.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "occurrences", "verses"])
        for n in sorted(names):
            w.writerow([n, names[n], " ".join(map(str, where[n]))])
    with open(OUT / "bom_windows.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "stems"])
        for n in sorted(names):
            idx = {j for i in where[n] for j in (i - 1, i, i + 1) if 0 <= j < len(verses)}
            w.writerow([n, " ".join(sorted(set().union(*(vstems[j] for j in idx))))])
    with open(OUT / "bom_stem_verses.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["stem", "verses"])
        w.writerow(["__total__", len(verses)])
        for s in sorted(stem_verses):
            w.writerow([s, stem_verses[s]])
    print(f"Book of Mormon: {len(verses)} verses, {len(names)} names", file=sys.stderr)


def extract_oahspe(oahspe: str, kjv: str, bom_names: set[str]) -> None:
    kjv_words = {w.lower() for w in ANYWORD.findall(gutenberg_body(kjv))}
    words = WORD.findall(oahspe)
    names = names_in(words, kjv_words | {n.lower() for n in bom_names}, min_count=3)
    for w in EXCLUDE_OAHSPE:
        names.pop(w, None)
    with open(OUT / "oahspe_names.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "occurrences"])
        for n in sorted(names):
            w.writerow([n, names[n]])
    print(f"Oahspe: {len(names)} names", file=sys.stderr)


def latin(s: str) -> bool:
    return all(ord(c) < 0x250 or unicodedata.category(c)[0] in "PZ" for c in s)


NIHM = (15.7516, 44.5746)
NEAR_KM = 150


def km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = (math.sin((p2 - p1) / 2) ** 2
         + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2)
    return 2 * 6371 * math.asin(math.sqrt(a))


def extract_geonames() -> None:
    places: dict[str, Counter] = {}
    total = 0
    for cc in ("YE", "OM", "SA"):
        with zipfile.ZipFile(io.BytesIO(cached(f"{cc}.zip"))) as z:
            text = z.read(f"{cc}.txt").decode("utf-8")
        for line in text.splitlines():
            c = line.split("\t")
            total += 1
            names = [c[1], c[2]] + [a for a in c[3].split(",") if a and latin(a)]
            folded = {unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
                      for n in names}
            tokens = {tok for n in folded for tok in re.findall(r"[a-z`']+", n)}
            near = km(float(c[4]), float(c[5]), *NIHM) <= NEAR_KM
            for tok in tokens:
                places.setdefault(tok, Counter())[cc] += 1
                if near:
                    places[tok]["near_nihm"] += 1
    with open(OUT / "geonames_tokens.tsv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["token", "YE", "OM", "SA", "near_nihm"])
        for tok in sorted(places):
            c = places[tok]
            w.writerow([tok, c["YE"], c["OM"], c["SA"], c["near_nihm"]])
    print(f"GeoNames: {total} places, {len(places)} tokens", file=sys.stderr)


def hebrew_consonants(lemma: str) -> str:
    finals = str.maketrans("ךםןףץ", "כמנפצ")
    letters = [c for c in unicodedata.normalize("NFD", lemma) if "\u05d0" <= c <= "\u05ea"]
    return "".join(letters).translate(finals)


def extract_strongs() -> None:
    js = cached("strongs.js").decode("utf-8")
    data = json.loads(js[js.index("{"): js.rindex("}") + 1])
    with open(OUT / "strongs_roots.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["strongs", "consonants", "xlit", "strongs_def", "kjv_def"])
        n = 0
        for key in sorted(data, key=lambda k: int(k[1:])):
            e = data[key]
            if "primitive root" not in e.get("derivation", ""):
                continue
            w.writerow([key, hebrew_consonants(e["lemma"]), e.get("xlit", ""),
                        e.get("strongs_def", ""), e.get("kjv_def", "")])
            n += 1
    print(f"Strong's: {n} primitive roots", file=sys.stderr)


def extract_egyptian() -> bytes:
    url = WIKIDATA + "?" + urllib.parse.urlencode({"query": EGYPT_QUERY, "format": "json"})
    raw = get(url)
    rows = []
    for b in json.loads(raw)["results"]["bindings"]:
        rows.append([b["item"]["value"].rsplit("/", 1)[1], b["label"]["value"],
                     "|".join(sorted(set(filter(None, b.get("aliases", {})
                                                     .get("value", "").split("|")))))])
    rows.sort(key=lambda r: int(r[0][1:]))
    with open(OUT / "egyptian_names.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["wikidata", "label", "aliases"])
        w.writerows(rows)
    print(f"Wikidata: {len(rows)} Egyptian persons", file=sys.stderr)
    return raw


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    today = dt.date.today().isoformat()
    bom = cached("bom.txt").decode("utf-8")
    kjv = cached("kjv.txt").decode("utf-8")
    extract_bom(bom, kjv)
    extract_jershon_followup(bom, kjv)
    bom_names = {r["name"] for r in csv.DictReader(open(OUT / "bom_names.csv", encoding="utf-8"))}
    extract_oahspe(cached("oahspe.txt").decode("utf-8", "replace"), kjv, bom_names)
    extract_geonames()
    extract_strongs()
    wikidata = extract_egyptian()
    lines = ["# Downloads (cached, not committed) and the extracts made from them by fetch.py.", ""]
    for name, url in SOURCES.items():
        lines += ["[[download]]", f'name = "{name}"', f'url = "{url}"', f'retrieved = "{today}"',
                  f'licence = "{LICENCES[name]}"', f'sha256 = "{sha(cached(name))}"', ""]
    lines += ["[[download]]", 'name = "wikidata egyptian persons (SPARQL)"', f'url = "{WIKIDATA}"',
              f'retrieved = "{today}"', 'licence = "CC0 (Wikidata)"', f'sha256 = "{sha(wikidata)}"',
              ""]
    for name in ("bom_names.csv", "bom_windows.csv", "bom_stem_verses.csv", "oahspe_names.csv",
                 "geonames_tokens.tsv", "strongs_roots.csv", "egyptian_names.csv",
                 "bom_verse_stems.csv", "bom_lands.csv", "kjv_names.csv"):
        lines += ["[[file]]", f'name = "{name}"', f'sha256 = "{sha((OUT / name).read_bytes())}"', ""]
    (OUT / "sources.toml").write_text("\n".join(lines), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
