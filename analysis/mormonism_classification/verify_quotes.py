#!/usr/bin/env python3
"""Re-fetch web-hosted full-text quotations and check that each appears verbatim on its page.

    python3 analysis/mormonism_classification/verify_quotes.py [N] [SEED]

Checks N randomly chosen LDS rows (default: all) whose verification is "full-text" and whose
source is an HTML page. Quotation parts separated by "..." are checked separately, after
normalising quotation marks, dashes, and whitespace. Spreadsheet, PDF, and OCR sources are
skipped and must be checked by hand. Standard library only (§C.6); needs network access.
"""
import csv, random, re, subprocess, sys, html, unicodedata
from html.parser import HTMLParser
from pathlib import Path
DATA=Path(__file__).resolve().parents[2]/"static"/"documents"/"mormonism_classification"/"classifications.csv"
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"
BLOCK={"p","div","br","li","h1","h2","h3","h4","td","th","tr","section","blockquote"}
class T(HTMLParser):
    def __init__(s): super().__init__(); s.o=[]; s.k=0
    def handle_starttag(s,t,a):
        if t in("script","style"): s.k+=1
        if t in BLOCK: s.o.append(" ")
    def handle_endtag(s,t):
        if t in("script","style"): s.k-=1
        if t in BLOCK: s.o.append(" ")
    def handle_data(s,d):
        if not s.k: s.o.append(d)
def norm(t):
    t=unicodedata.normalize("NFKC",t).replace("­","")
    t=re.sub(r"[“”\"]",'"',t); t=re.sub(r"[‘’']","'",t); t=re.sub(r"[–—]","-",t)
    return re.sub(r"\s+"," ",t).strip().lower()
n=int(sys.argv[1]) if len(sys.argv)>1 else 10**6
seed=int(sys.argv[2]) if len(sys.argv)>2 else 0
rows=[r for r in csv.DictReader(open(DATA, encoding="utf-8")) if r["group"]=="lds" and r["verification"]=="full-text"
      and not any(s in r["quote_url"] for s in ("abs.gov.au", "archive.org", ".pdf"))]
random.Random(seed).shuffle(rows)
ok=0
for r in rows[:n]:
    u=r["quote_url"]
    raw=subprocess.run(["curl","-s","-L","-m","40","-A",UA,u],capture_output=True).stdout.decode("utf-8","replace")
    p=T(); p.feed(raw); page=norm(html.unescape("".join(p.o)))
    parts=[norm(x) for x in re.split(r"\s*\.\.\.\s*",r["quote"]) if x.strip()]
    found=[x in page for x in parts]
    ok+=all(found)
    print(("PASS" if all(found) else "MISS"), r["source_id"], [len(x) for x in parts], found)
checked=min(n,len(rows))
print(f"{ok}/{checked} verbatim")
sys.exit(0 if ok==checked else 1)
