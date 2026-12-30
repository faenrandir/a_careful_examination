"""Build the theology catalogue's slide presentation (§T.39).

    python3 analysis/bom_theology/deck.py

Reads deck.toml (the slides, in order, written by hand) and the catalogue's data, and writes
static/documents/bom_theology/deck/index.html: one self-contained page with its own styles and
script, no external fonts, scripts or images, and the figures embedded as inline SVG.

Slide kinds in deck.toml:

title    title, subtitle, note
text     heading, body (paragraphs; a line beginning "- " is a list item)
steps    heading, items = [{title, text}], note: numbered boxes in a row
quote    quote, cite, body: a quotation, verified by hand against its source
scale    heading, body: the grade scale, from build.py's GRADE_TEXT, with the count of each grade
figure   heading, figure (a figure name from figures.py, drawn with larger type), caption
pair     doctrine (an id in catalogue.toml), heading, bom = [{ref, text}], par = [{n, text}], note:
         a split screen with the Book of Mormon on the left and the parallel source on the right.
         Each `text` is an excerpt; "…" separates parts that must occur in order in the verse
         (from Project Gutenberg's Book of Mormon) or in parallel n's verified quotation, so the
         slide cannot misquote either. The grade and the surprise label come from the catalogue.
         A doctrine with no parallel (grade N) gives `right`, text for the right side, instead of par.
end      heading, body

A pair's kicker "auto" gives its grade and surprise label. Text fields may use *italic*, **bold**, [links](url), and {placeholders} filled from stats.json
(for example {doctrines} or {by_grade[A]}). Links to the site's pages are written relative to
the deck, so the deck works under any base path.
"""

from __future__ import annotations

import csv
import html
import json
import re
import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figures  # noqa: E402
from build import GRADE_TEXT, surprise, surprise_label  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "static" / "documents" / "bom_theology"
OUT = DATA / "deck" / "index.html"
BOM = ROOT / "analysis" / "coincidence_base_rates" / "cache" / "bom.txt"
SITE = "../../../"  # from /documents/bom_theology/deck/ to the site root
GRADE_COLOR = {"A": "#0f4a96", "B": "#2370cd", "C": "#519ced", "D": "#84b9f3", "N": "#b9b9b9"}
GRADE_INK = {"A": "#ffffff", "B": "#ffffff", "C": "#191919", "D": "#191919", "N": "#191919"}


def norm(s: str) -> str:
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", s).strip()


ONE_CHAPTER = {"THE BOOK OF ENOS": "Enos", "THE BOOK OF JAROM": "Jarom", "THE BOOK OF OMNI": "Omni",
               "THE WORDS OF MORMON": "Words of Mormon"}


def bom_verses() -> dict[str, str]:
    """'1 Nephi 3:7' -> verse text, from Project Gutenberg's Book of Mormon (ebook #17)."""
    out, book, chap, ref = {}, None, None, None
    for line in BOM.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^(.+?) Chapter (\d+)\s*$", line)
        if m:
            book, chap, ref = m.group(1), m.group(2), None
            continue
        if line.strip() in ONE_CHAPTER:  # Enos, Jarom, Omni, and Words of Mormon have no chapter heading
            book, chap, ref = ONE_CHAPTER[line.strip()], "1", None
            continue
        m = re.match(r"^(\d+):(\d+) (.*)$", line)
        one = re.match(r"^(Enos|Jarom|Omni|Words of Mormon|4 Nephi) 1:(\d+) (.*)$", line)  # one-chapter books
        if one:
            ref = f"{one.group(1)} 1:{one.group(2)}"
            out[ref] = one.group(3)
        elif m and book and m.group(1) == chap:
            ref = f"{book} {chap}:{m.group(2)}"
            out[ref] = m.group(3)
        elif ref and line.strip():
            out[ref] += " " + line.strip()
        elif not line.strip():
            ref = None
    return out


def excerpt_ok(excerpt: str, source: str) -> bool:
    src, pos = norm(source).lower(), 0
    for part in re.split(r"\s*(?:…|\.\.\.)\s*", norm(excerpt).lower()):
        part = part.strip(" ,;:.")
        if not part:
            continue
        i = src.find(part, pos)
        if i < 0:
            return False
        pos = i + len(part)
    return True


def inline(s: str, stats: dict) -> str:
    s = s.format_map(stats) if "{" in s else s
    s = html.escape(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f'<a href="{site(m.group(2))}">{m.group(1)}</a>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)


def site(url: str) -> str:
    return SITE + url.lstrip("/") if url.startswith("/") else url


def body(text: str, stats: dict) -> str:
    out, items = [], []
    for para in text.strip().split("\n"):
        para = para.strip()
        if para.startswith("- "):
            items.append(f"<li>{inline(para[2:], stats)}</li>")
            continue
        if items:
            out.append("<ul>" + "".join(items) + "</ul>")
            items = []
        if para:
            out.append(f"<p>{inline(para, stats)}</p>")
    if items:
        out.append("<ul>" + "".join(items) + "</ul>")
    return "".join(out)


def svg(name: str, figs: dict[str, str]) -> str:
    text = figs[name]  # the slide variant, drawn by figures.py
    text = text[text.index("<svg"):]
    # The figures share element ids (figure_1, clip paths); prefix them so each inline SVG keeps its own.
    pre = re.sub(r"\W", "", name.split(".")[0]) + "-"
    text = re.sub(r'\bid="([^"]+)"', lambda m: f'id="{pre}{m.group(1)}"', text)
    text = re.sub(r'(href="|url\()#([^")]+)', lambda m: f"{m.group(1)}#{pre}{m.group(2)}", text)
    return re.sub(r'<svg([^>]*?) width="[^"]*" height="[^"]*"', r'<svg\1 class="fig" role="img"', text, count=1)


def grade_badge(g: str, label: str) -> str:
    tag = f'<div class="surprise s-{label}">{label} surprise today</div>' if label in ("high", "moderate") else ""
    return (f'<div class="gutter"><div class="badge" style="background:{GRADE_COLOR[g]};color:{GRADE_INK[g]}">{g}</div>'
            f'<div class="gmean">{GRADE_TEXT[g]}</div>{tag}</div>')


def pair(s: dict, cat: dict, verses: dict, links: dict, bom_links: dict, labels: dict, stats: dict) -> str:
    d = cat[s["doctrine"]]
    errs = []
    left = []
    for q in s["bom"]:
        refs = re.match(r"^(.+?) (\d+):(\d+)(?:[-–](\d+))?$", q["ref"])
        book, ch, v1, v2 = refs.group(1), refs.group(2), int(refs.group(3)), int(refs.group(4) or refs.group(3))
        text = " ".join(verses.get(f"{book} {ch}:{v}", "") for v in range(v1, v2 + 1))
        if not text or not excerpt_ok(q["text"], text):
            errs.append(f"{s['doctrine']}: excerpt not in {q['ref']}: {q['text'][:60]}")
        link = bom_links.get(q["ref"]) or bom_links.get(f"{book} {ch}:{v1}", "")
        left.append(f'<blockquote>“{html.escape(q["text"])}”</blockquote>'
                    f'<div class="cite"><a href="{link}">{html.escape(q["ref"])}</a></div>')
    right = [f'<div class="prose small">{body(s["right"], stats)}</div>'] if s.get("right") else []
    for q in s.get("par", []):
        p = d["parallel"][q["n"] - 1]
        ln = links[(d["id"], q["n"])]
        if not excerpt_ok(q["text"], p["quote"]):
            errs.append(f"{s['doctrine']}: excerpt not in parallel {q['n']}: {q['text'][:60]}")
        if p["author"] == "(King James Version)":
            who = "King James Bible" if "Apocrypha" not in p["title"] else "King James Bible, Apocrypha"
            where = ln["where"] or p["title"]
            cite = f'{who}, <a href="{ln["link"]}">{html.escape(where)}</a>'
        else:
            where = f', <a href="{ln["link"]}">{html.escape(ln["where"])}</a>' if ln["where"] else ""
            cite = (f'{html.escape(p["author"])}, <a href="{p["url"]}"><em>{html.escape(short(p["title"]))}</em></a> '
                    f'({p["year"]}){where}')
        right.append(f'<blockquote>“{html.escape(q["text"])}”</blockquote><div class="cite">{cite}</div>')
    if errs:
        raise SystemExit("\n".join(errs))
    note = f'<p class="note">{inline(s["note"], stats)}</p>' if s.get("note") else ""
    return (f'<h2>{inline(s.get("heading", d["statement"]), stats)}</h2>'
            f'<div class="split"><div class="side bom"><div class="label">Book of Mormon, 1830</div>{"".join(left)}</div>'
            f'{grade_badge(d["grade"], labels.get(d["id"], ""))}'
            f'<div class="side src"><div class="label">In print before 1830</div>{"".join(right)}</div></div>{note}')


def short(title: str) -> str:
    title = re.split(r"[:;]", title)[0].strip()
    return title if len(title) < 70 else title[:67].rsplit(" ", 1)[0] + "…"


def scale(s: dict, stats: dict) -> str:
    rows = "".join(
        f'<div class="srow"><div class="badge sm" style="background:{GRADE_COLOR[g]};color:{GRADE_INK[g]}">{g}</div>'
        f'<div class="smean">{GRADE_TEXT[g]}</div><div class="scount">{stats["by_grade"][g]}</div></div>' for g in "ABCDN")
    return f'<h2>{inline(s["heading"], stats)}</h2><div class="cols"><div class="scale">{rows}</div><div class="aside">{body(s.get("body", ""), stats)}</div></div>'


def main() -> int:
    spec = tomllib.loads((DATA / "deck.toml").read_text(encoding="utf-8"))
    cat = {d["id"]: d for d in tomllib.loads((DATA / "catalogue.toml").read_text(encoding="utf-8"))["doctrine"]}
    stats = json.loads((DATA / "stats.json").read_text(encoding="utf-8"))
    links = {(r["doctrine"], int(r["n"])): r for r in csv.DictReader(open(DATA / "links.csv", encoding="utf-8"))}
    bom_links = {r["ref"]: r["link"] for r in csv.DictReader(open(DATA / "bom_links.csv", encoding="utf-8"))}
    sur = surprise()
    labels = {i: surprise_label(d["grade"], sur[i]["f"], sur[i]["l"]) for i, d in cat.items() if i in sur}
    verses = bom_verses()
    figs = figures.deck_svgs()
    slides = []
    for n, s in enumerate(spec["slide"], 1):
        k = s["kind"]
        kick = s.get("kicker", "")
        if kick == "auto":  # a pair's grade and surprise label, from the data
            d = cat[s["doctrine"]]
            kick = f"Grade {d['grade']} · {labels.get(d['id'], 'unrated')} surprise today"
        kicker = f'<div class="kicker">{inline(kick, stats)}</div>' if kick else ""
        if k == "title":
            inner = (f'<div class="titlebox"><h1>{inline(s["title"], stats)}</h1><p class="sub">{inline(s["subtitle"], stats)}</p>'
                     f'<div class="tnote">{body(s.get("note", ""), stats)}</div></div>')
        elif k in ("text", "end"):
            inner = f'<h2>{inline(s["heading"], stats)}</h2><div class="prose">{body(s["body"], stats)}</div>'
        elif k == "steps":
            items = "".join(f'<div class="step"><div class="stepn">{i}</div><div class="stept">{inline(x["title"], stats)}</div>'
                            f'<div class="stepb">{inline(x["text"], stats)}</div></div>' for i, x in enumerate(s["items"], 1))
            inner = f'<h2>{inline(s["heading"], stats)}</h2><div class="steps">{items}</div>' + (
                f'<p class="note">{inline(s["note"], stats)}</p>' if s.get("note") else "")
        elif k == "quote":
            inner = (f'<div class="q"><blockquote class="big">“{inline(s["quote"], stats)}”</blockquote>'
                     f'<div class="cite">{inline(s["cite"], stats)}</div><div class="prose">{body(s.get("body", ""), stats)}</div></div>')
        elif k == "scale":
            inner = scale(s, stats)
        elif k == "figure":
            inner = (f'<h2>{inline(s["heading"], stats)}</h2><figure>{svg(s["figure"], figs)}'
                     f'<figcaption>{inline(s["caption"], stats)}</figcaption></figure>')
        elif k == "pair":
            inner = pair(s, cat, verses, links, bom_links, labels, stats)
        else:
            raise SystemExit(f"slide {n}: unknown kind {k}")
        slides.append(f'<section class="slide k-{k}" id="s{n}" aria-label="Slide {n}">{kicker}{inner}'
                      f'<footer><span>The theology of the Book of Mormon and the literature before 1830</span>'
                      f'<span class="num">{n} / {{total}}</span></footer></section>')
    total = len(slides)
    page = TEMPLATE.replace("{{slides}}", "\n".join(x.replace("{total}", str(total)) for x in slides))
    page = page.replace("{{title}}", html.escape(spec["title"]))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(page, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {total} slides")
    return 0


TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{title}}</title>
<style>
:root { --paper:#fdfcfa; --ink:#191919; --muted:#666666; --rule:#e3e0da; --accent:#0f4a96;
  --bom:#f5efe3; --src:#eef4fc; --warm:#b24d12;
  --serif:"Iowan Old Style","Palatino Linotype","Book Antiqua",Palatino,Georgia,"Liberation Serif",serif;
  --sans:"Segoe UI","Helvetica Neue",Helvetica,Arial,"Liberation Sans",sans-serif; }
* { box-sizing:border-box; }
html,body { margin:0; height:100%; background:#2b2a28; overflow:hidden; }
#stage { position:absolute; left:50%; top:50%; width:1600px; height:900px; transform-origin:center center; }
.slide { position:absolute; inset:0; background:var(--paper); color:var(--ink); font-family:var(--sans);
  font-size:28px; line-height:1.4; padding:70px 96px 90px; display:none; flex-direction:column; }
.slide.active { display:flex; }
a { color:var(--accent); text-decoration:none; border-bottom:1px solid #b6d5f8; }
a:hover { border-bottom-color:var(--accent); }
h1 { font-family:var(--serif); font-weight:600; font-size:68px; line-height:1.12; margin:0 0 28px; }
h2 { font-family:var(--serif); font-weight:600; font-size:44px; line-height:1.18; margin:0 0 30px; max-width:1350px; }
.kicker { font-size:19px; letter-spacing:.14em; text-transform:uppercase; color:var(--muted); margin-bottom:14px; }
footer { position:absolute; left:96px; right:96px; bottom:30px; display:flex; justify-content:space-between;
  font-size:16px; color:var(--muted); border-top:1px solid var(--rule); padding-top:12px; }
.prose { max-width:1250px; } .prose p { margin:0 0 20px; } .prose ul { margin:0 0 20px; padding-left:1.1em; }
.prose li { margin:0 0 14px; } .prose li::marker { color:var(--accent); } .prose.small { font-size:24px; }
.titlebox { margin:auto 0; max-width:1300px; border-left:6px solid var(--accent); padding-left:44px; }
.sub { font-size:32px; color:var(--muted); margin:0 0 40px; } .tnote { font-size:22px; color:var(--muted); }
.split { display:grid; grid-template-columns:1fr 190px 1fr; gap:0; flex:1; min-height:0; }
.side { padding:30px 36px; border-radius:6px; display:flex; flex-direction:column; justify-content:center; overflow:hidden; }
.side.bom { background:var(--bom); } .side.src { background:var(--src); }
.label { font-size:17px; letter-spacing:.12em; text-transform:uppercase; color:var(--muted); margin-bottom:12px; }
blockquote { font-family:var(--serif); font-size:30px; line-height:1.4; margin:0 0 10px; }
.cite { font-size:20px; color:var(--muted); margin:0 0 22px; }
.cite:last-child { margin-bottom:0; }
.gutter { display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; padding:0 12px; }
.badge { width:92px; height:92px; border-radius:50%; display:flex; align-items:center; justify-content:center;
  font-family:var(--serif); font-size:52px; font-weight:600; }
.badge.sm { width:56px; height:56px; font-size:32px; flex:none; }
.gmean { font-size:17px; color:var(--muted); margin-top:12px; line-height:1.3; }
.surprise { margin-top:16px; font-size:15px; letter-spacing:.08em; text-transform:uppercase; color:var(--warm);
  border:1.5px solid #f4b48f; border-radius:20px; padding:4px 10px; }
.surprise.s-moderate { color:var(--muted); border-color:var(--rule); }
.note { font-size:23px; color:var(--muted); margin:22px 0 0; max-width:1400px; }
figure { margin:0; flex:1; min-height:0; display:flex; flex-direction:column; align-items:center; }
.fig { height:620px; width:auto; max-width:100%; }
figcaption { font-size:20px; color:var(--muted); margin-top:10px; max-width:1300px; }
.cols { display:grid; grid-template-columns:1.25fr 1fr; gap:70px; align-items:start; }
.srow { display:grid; grid-template-columns:56px 1fr 70px; gap:22px; align-items:center; padding:14px 0; border-bottom:1px solid var(--rule); }
.smean { font-size:26px; } .scount { font-size:26px; text-align:right; font-variant-numeric:tabular-nums; color:var(--muted); }
.aside { font-size:24px; color:var(--ink); } .aside p { margin:0 0 18px; }
.steps { display:grid; grid-template-columns:repeat(auto-fit,minmax(0,1fr)); gap:22px; margin-top:10px; }
.step { background:#f4f2ee; border-top:5px solid var(--accent); border-radius:4px; padding:22px 22px 26px; }
.stepn { font-family:var(--serif); font-size:40px; color:var(--accent); line-height:1; }
.stept { font-weight:600; font-size:25px; margin:12px 0 10px; } .stepb { font-size:21px; color:#3a3a3a; line-height:1.38; }
blockquote.big { font-size:40px; } .q { max-width:1200px; }
#hint { position:fixed; right:14px; bottom:10px; font:13px var(--sans); color:#aaa; }
body.overview { overflow:auto; } body.overview #stage { position:static; transform:none !important; width:auto; height:auto;
  display:grid; grid-template-columns:repeat(auto-fill,320px); gap:16px; padding:16px; }
body.overview .slide { display:flex; position:relative; width:1600px; height:900px; transform:scale(.2); transform-origin:0 0;
  margin:0 -1280px -720px 0; cursor:pointer; outline:4px solid transparent; }
body.overview .slide.active { outline-color:var(--accent); }
@media print {
  @page { size:1600px 900px; margin:0; }
  html,body { background:none; overflow:visible; height:auto; }
  #stage { position:static; transform:none !important; width:1600px; height:auto; }
  .slide { display:flex !important; position:relative; height:900px; break-after:page; }
  #hint { display:none; }
}
</style>
</head>
<body>
<div id="stage">
{{slides}}
</div>
<div id="hint">← → to move · O for all slides</div>
<script>
(function () {
  var slides = Array.prototype.slice.call(document.querySelectorAll('.slide'));
  var stage = document.getElementById('stage'), cur = 0;
  function fit() {
    var s = Math.min(window.innerWidth / 1600, window.innerHeight / 900);
    stage.style.transform = 'translate(-50%,-50%) scale(' + s + ')';
  }
  function show(i, push) {
    cur = Math.max(0, Math.min(slides.length - 1, i));
    slides.forEach(function (el, k) { el.classList.toggle('active', k === cur); });
    if (push !== false) history.replaceState(null, '', '#' + (cur + 1));
  }
  function fromHash() { var n = parseInt(location.hash.slice(1), 10); show(isNaN(n) ? 0 : n - 1, false); }
  document.addEventListener('keydown', function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    var k = e.key;
    if (k === 'ArrowRight' || k === 'PageDown' || k === ' ' || k === 'ArrowDown') { show(cur + 1); e.preventDefault(); }
    else if (k === 'ArrowLeft' || k === 'PageUp' || k === 'ArrowUp') { show(cur - 1); e.preventDefault(); }
    else if (k === 'Home') show(0); else if (k === 'End') show(slides.length - 1);
    else if (k === 'o' || k === 'O' || k === 'Escape') { document.body.classList.toggle('overview', k !== 'Escape' && !document.body.classList.contains('overview')); }
  });
  slides.forEach(function (el, k) { el.addEventListener('click', function (e) {
    if (document.body.classList.contains('overview')) { document.body.classList.remove('overview'); show(k); e.preventDefault(); }
  }); });
  var x0 = null;
  document.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
  document.addEventListener('touchend', function (e) {
    if (x0 === null) return; var dx = e.changedTouches[0].clientX - x0; x0 = null;
    if (Math.abs(dx) > 40) show(cur + (dx < 0 ? 1 : -1));
  });
  window.addEventListener('resize', fit); window.addEventListener('hashchange', fromHash);
  fit(); fromHash();
})();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    sys.exit(main())
