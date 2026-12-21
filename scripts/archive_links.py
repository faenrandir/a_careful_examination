#!/usr/bin/env python3
"""Keep a Wayback Machine copy of every external link the challenge response cites (§I.12).

`static/documents/new_bom_challenge/links.csv` has one row per cited URL:

    url          the link as cited
    target       the URL actually archived. Usually the same as url. Reddit has refused the
                 Internet Archive since 2025, so a Reddit comment or post is archived through
                 its record in the Arctic Shift archive of Reddit instead.
    archive_url  the Wayback snapshot of target
    archived     date of that snapshot (YYYY-MM-DD)
    checked      date this script last looked (YYYY-MM-DD)

`add` looks up each URL. It reuses an existing snapshot whose capture returned 200, and
otherwise asks Save Page Now for one, pausing between requests and retrying, because the
Archive is often slow or briefly offline. URLs that still have no snapshot are reported and
left without an archive_url. `--check` reports every row without an archive_url and exits 1
if there are any. Standard library only.

Usage:
    python3 scripts/archive_links.py add URL[<TAB>TARGET] ...      (or lines on stdin with -)
    python3 scripts/archive_links.py --check
"""

import csv
import datetime as dt
import gzip
import io
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
LINKS = REPO_ROOT / "static" / "documents" / "new_bom_challenge" / "links.csv"
COLUMNS = ("url", "target", "archive_url", "archived", "checked")
UA = {"User-Agent": "Mozilla/5.0 (archiving citations for a static site)"}
PAUSE = 8.0
# Hosts that are not archived. The Internet Archive refuses to snapshot its own pages, a DOI is
# a persistent identifier that resolves to the publisher, and Facebook serves archivers a login
# wall. --check lists these separately and does not count them as missing.
EXEMPT = {
    "archive.org": "an Internet Archive item",
    "openlibrary.org": "an Internet Archive item",
    "doi.org": "a persistent identifier",
    "www.facebook.com": "behind a login wall",
}


def exempt(url: str) -> str:
    """The reason a URL is not archived, or an empty string."""
    return EXEMPT.get(urllib.parse.urlsplit(url).hostname or "", "")

WAYBACK = re.compile(r"https?://web\.archive\.org/web/(\d{14})")
REDDIT = re.compile(r"reddit\.com/r/[^/]+/comments/([a-z0-9]+)(?:/[^/]*/([a-z0-9]+))?", re.I)


def reddit_target(url: str) -> str:
    """Return the Arctic Shift record for a Reddit post or comment URL, or url unchanged."""
    m = REDDIT.search(url)
    if not m:
        return url
    post, comment = m.group(1), m.group(2)
    if comment:
        return f"https://arctic-shift.photon-reddit.com/api/comments/ids?ids={comment}"
    return f"https://arctic-shift.photon-reddit.com/api/posts/ids?ids={post}"


def load() -> dict[str, dict]:
    if not LINKS.exists():
        return {}
    with LINKS.open(encoding="utf-8", newline="") as f:
        return {row["url"]: row for row in csv.DictReader(f)}


def dump(rows: dict[str, dict]) -> str:
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=COLUMNS, lineterminator="\n")
    w.writeheader()
    for url in sorted(rows):
        w.writerow({k: rows[url].get(k, "") for k in COLUMNS})
    return out.getvalue()


def fetch(url: str, timeout: int = 120) -> tuple[int, str]:
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = resp.read()
            # Raw (id_) Wayback captures keep the original encoding, so a capture of a
            # gzip-encoded API response arrives compressed.
            if data[:2] == b"\x1f\x8b":
                data = gzip.decompress(data)
            return resp.status, data.decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, ""
    except (urllib.error.URLError, TimeoutError) as exc:
        return 0, str(exc)


def captured(stamp: str, target: str) -> bool:
    """True if the raw capture is non-empty and, for an Arctic Shift record, holds a record."""
    code, body = fetch(f"https://web.archive.org/web/{stamp}id_/{target}", timeout=90)
    if code != 200 or not body.strip():
        return False
    if "arctic-shift.photon-reddit.com/api/" in target:
        return '"data":[{' in body.replace(" ", "")
    return True


def from_index(target: str) -> tuple[str, str] | None:
    """Return the newest capture of target in the CDX index whose content is really there."""
    q = urllib.parse.quote(target, safe="")
    code, body = fetch(
        f"https://web.archive.org/cdx/search/cdx?url={q}&output=json&filter=statuscode:200",
        timeout=60,
    )
    if code != 200 or not body.startswith("["):
        return None
    for row in reversed(json.loads(body)[1:]):
        stamp = row[1]
        if captured(stamp, target):
            url = f"https://web.archive.org/web/{stamp}/{target}"
            return url, f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:8]}"
    return None


def snapshot(target: str) -> tuple[str, str] | None:
    """Return (archive_url, YYYY-MM-DD) for the closest good snapshot of target, if any."""
    q = urllib.parse.quote(target, safe="")
    for attempt in range(4):
        code, body = fetch(f"https://archive.org/wayback/available?url={q}", timeout=60)
        if code == 200 and body.startswith("{"):
            closest = json.loads(body).get("archived_snapshots", {}).get("closest")
            # The Archive sometimes labels a good capture 204, so accept any 2xx and then
            # confirm that the captured content is really there.
            if closest and str(closest.get("status", "")).startswith("2"):
                stamp = closest["timestamp"]
                if captured(stamp, target):
                    url = closest["url"].replace("http://", "https://", 1)
                    return url, f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:8]}"
            # The closest capture may be an empty one (for example, an Arctic Shift
            # response saved before the record was indexed), so try every good capture.
            return from_index(target)
        time.sleep(10 * (attempt + 1))
    return None


def save(target: str) -> tuple[str, str] | None:
    """Ask Save Page Now for a snapshot of target, then look it up."""
    for attempt in range(3):
        time.sleep(PAUSE * (attempt + 1))
        code, _ = fetch(f"https://web.archive.org/save/{target}", timeout=240)
        if code in (200, 302):
            for _ in range(4):
                time.sleep(PAUSE)
                found = snapshot(target)
                if found:
                    return found
        print(f"  save attempt {attempt + 1} for {target}: HTTP {code}", file=sys.stderr, flush=True)
    return None


def add(items: list[str]) -> int:
    rows = load()
    today = dt.date.today().isoformat()
    missing = []
    for item in items:
        url, _, target = item.strip().partition("\t")
        if not url:
            continue
        if exempt(url):
            print(f"skip {url} ({exempt(url)})", flush=True)
            continue
        target = target or reddit_target(url)
        row = rows.get(url, {"url": url})
        if row.get("archive_url") and row.get("target") == target:
            continue
        wayback = WAYBACK.match(url)
        if wayback:  # already an archived copy: it is its own snapshot
            stamp = wayback.group(1)
            row.update(target=url, archive_url=url.replace("http://", "https://", 1),
                       archived=f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:8]}", checked=today)
            rows[url] = row
            LINKS.write_text(dump(rows), encoding="utf-8")
            print(f"ok   {url}", flush=True)
            continue
        found = snapshot(target) or save(target)
        row.update(target=target, checked=today)
        if found:
            row["archive_url"], row["archived"] = found
        else:
            missing.append(url)
        rows[url] = row
        LINKS.parent.mkdir(parents=True, exist_ok=True)
        LINKS.write_text(dump(rows), encoding="utf-8")  # write as we go; runs are long
        print(f"{'ok  ' if found else 'MISS'} {url}", flush=True)
    for url in missing:
        print(f"no snapshot: {url}", file=sys.stderr)
    return 1 if missing else 0


def check() -> int:
    rows = load()
    for url in rows:
        if exempt(url):
            print(f"exempt ({exempt(url)}): {url}")
    missing = [url for url, row in rows.items() if not row.get("archive_url") and not exempt(url)]
    for url in missing:
        print(f"no snapshot: {url}")
    return 1 if missing else 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["--check"]:
        return check()
    if argv[:1] == ["add"]:
        items = argv[1:]
        if items == ["-"]:
            items = sys.stdin.read().splitlines()
        return add(items)
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
