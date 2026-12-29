"""Fetch every cited URL and test whether each quotation beside a link occurs in its source (§T.30).

    python3 analysis/link_audit/check.py

Reads static/documents/link_audit/links.csv (from extract.py). Reddit refuses scripts, so a
Reddit comment or post is read from its record in the PullPush archive of Reddit. Fetches each distinct URL once (GET, following redirects, a generic User-Agent,
at most one request per second per host), keeps the text in a git-ignored cache, and writes to
static/documents/link_audit/:

fetch.csv     one row per distinct URL: the HTTP status, the final URL, the page title, and the
              length of the text fetched. For an Internet Archive book page the text is the
              book's full OCR text, found through the item's metadata.
quotes.csv    one row per quotation a link is the source for (extract.py says which), with
              found: True when the quotation (each part, when it has an ellipsis) occurs in the
              fetched text after case, punctuation, and spacing are normalized; near when at
              least NEAR of its three-word sequences occur, as with OCR errors or modernized
              spelling; False otherwise.

A quotation that is not found is not necessarily wrong: the page may load its text by script, or
the quotation may come from a different edition. Those rows are read by hand. Standard library
only, with pdftotext (poppler) for PDFs.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import html
import json
import re
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
from scope import OUT, SCOPE, linked_essays  # noqa: E402  (LINK_AUDIT_SCOPE)
CACHE = ROOT / "analysis" / "link_audit" / "cache"
UA = "a-careful-examination/1.0 (research script)"
WORKERS = 5
NEAR = 0.6
_last: dict[str, float] = {}
_lock = threading.Lock()


def polite(host: str, gap: float) -> None:
    while True:
        with _lock:
            now = time.time()
            if now - _last.get(host, 0) >= gap:
                _last[host] = now
                return
        time.sleep(0.2)


def get(url: str) -> tuple[int, str, bytes]:
    host = urllib.parse.urlparse(url).netloc
    polite(host, 4.0 if host.endswith(("pullpush.io", "openlibrary.org", "web.archive.org")) else 1.0)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "gzip"})
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            body = r.read()
            if r.headers.get("Content-Encoding") == "gzip":
                body = gzip.decompress(body)
            return r.status, r.geturl(), body
    except urllib.error.HTTPError as e:
        return e.code, url, b""
    except Exception as e:  # noqa: BLE001 - network errors of every kind are recorded
        return 0, f"{type(e).__name__}: {e}"[:200], b""


def text_of(body: bytes) -> tuple[str, str]:
    s = body.decode("utf-8", errors="replace")
    title = re.search(r"<title[^>]*>(.*?)</title>", s, re.S | re.I)
    s = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", s, flags=re.S | re.I)
    s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    return (html.unescape(title.group(1)).strip()[:160] if title else ""), re.sub(r"\s+", " ", s)


def pdf_text(body: bytes) -> str:
    """The text of a PDF, by pdftotext (poppler); empty if it is not installed."""
    try:
        r = subprocess.run(["pdftotext", "-q", "-", "-"], input=body, capture_output=True, timeout=120)
        return re.sub(r"\s+", " ", r.stdout.decode("utf-8", errors="replace"))
    except (OSError, subprocess.TimeoutExpired):
        return ""


def archive_text(url: str) -> str:
    """The full OCR text of an Internet Archive item, for a details/ or stream/ link."""
    m = re.search(r"archive\.org/(?:details|stream)/([^/?#]+)", url)
    if not m:
        return ""
    status, _, body = get(f"https://archive.org/metadata/{m.group(1)}")
    if status != 200:
        return ""
    files = [f["name"] for f in json.loads(body).get("files", []) if f["name"].endswith("_djvu.txt")]
    if not files:
        return ""
    status, _, body = get(f"https://archive.org/download/{m.group(1)}/{urllib.parse.quote(files[0])}")
    return body.decode("utf-8", errors="replace") if status == 200 else ""


def fetch(url: str, target: str) -> dict:
    key = hashlib.sha256(url.encode()).hexdigest()[:20]
    meta_file, text_file = CACHE / f"{key}.json", CACHE / f"{key}.txt"
    if meta_file.exists():
        return json.loads(meta_file.read_text())
    status, final, body = get(target)
    title, text = text_of(body) if body else ("", "")
    if body.startswith(b"%PDF"):
        title, text = "PDF", pdf_text(body)
    m = re.search(r"gutenberg\.org/ebooks/(\d+)", url)
    if m and status == 200:
        s2, _, b2 = get(f"https://www.gutenberg.org/cache/epub/{m.group(1)}/pg{m.group(1)}.txt")
        if s2 == 200:
            text += " " + b2.decode("utf-8", errors="replace")
    if "arctic-shift" in target or "pullpush" in target:
        try:
            data = json.loads(body)["data"]
            text = " ".join(" ".join(filter(None, (d.get("title"), d.get("selftext"), d.get("body")))) for d in data)
            title = "Reddit record via " + urllib.parse.urlparse(target).netloc
        except Exception:  # noqa: BLE001
            pass
    if "archive.org/details" in url or "archive.org/stream" in url:
        text = (text + " " + archive_text(url)).strip()
    row = {"url": url, "target": target, "status": status, "final_url": final, "title": title,
           "chars": len(text)}
    CACHE.mkdir(parents=True, exist_ok=True)
    text_file.write_text(text, encoding="utf-8")
    meta_file.write_text(json.dumps(row), encoding="utf-8")
    return row


def reddit_target(url: str) -> str:
    """The PullPush record of a Reddit comment or post, or url itself for any other link.

    PullPush is used rather than Arctic Shift, whose API answered every request in this audit
    with a redirect to itself."""
    m = re.search(r"reddit\.com/r/[^/]+/comments/([a-z0-9]+)(?:/[^/]*/([a-z0-9]+))?", url)
    if not m:
        return url
    kind, ident = ("comment", m.group(2)) if m.group(2) else ("submission", m.group(1))
    return f"https://api.pullpush.io/reddit/search/{kind}/?ids={ident}"


def norm(s: str, quote: bool = False) -> str:
    s = s.lower().replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    # editorial brackets in quotations and footnote marks in pages; the bound keeps a stray
    # bracket in OCR text from hiding everything up to the next closing bracket
    s = re.sub(r"\[[^\]]{0,60}\]", " ", s)
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9' ]", " ", s)).strip()


def quote_found(q: str, t: str) -> str:
    """found, near, or False for quotation q in normalized text t."""
    parts = [norm(p, True) for p in re.split(r"\s*(?:\.\s?\.\s?\.|…)\s*", q)]
    parts = [p for p in parts if len(p.split()) >= 2]
    if parts and all(p in t for p in parts):
        return "found"
    words = norm(q, True).split()
    grams = [" ".join(words[i:i + 3]) for i in range(len(words) - 2)]
    if grams and sum(g in t for g in grams) / len(grams) >= NEAR:
        return "near"
    return "False"


def main() -> int:
    links = list(csv.DictReader(open(OUT / "links.csv", encoding="utf-8")))
    urls = sorted({r["url"] for r in links})
    with ThreadPoolExecutor(WORKERS) as ex:
        rows = list(ex.map(lambda u: fetch(u, reddit_target(u)), urls))
    with open(OUT / "fetch.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    texts = {}
    out = []
    for r in links:
        for q in filter(None, r["quotes"].split(" ‖ ")):
            if r["url"] not in texts:
                key = hashlib.sha256(r["url"].encode()).hexdigest()[:20]
                texts[r["url"]] = norm((CACHE / f"{key}.txt").read_text(encoding="utf-8"))
            out.append({"page": r["page"], "line": r["line"], "url": r["url"], "quote": q,
                        "found": quote_found(q, texts[r["url"]])})
    with open(OUT / "quotes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["page", "line", "url", "quote", "found"], lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    ok = sum(1 for r in rows if r["status"] == 200)
    print(f"{len(rows)} URLs: {ok} returned 200; {len(out)} quotations, "
          f"{sum(o['found'] == 'found' for o in out)} found, {sum(o['found'] == 'near' for o in out)} near")
    return 0


if __name__ == "__main__":
    sys.exit(main())
