#!/usr/bin/env python3
"""Download the public Reddit record of Jamie Huston's exchanges (u/HustonX) into the cache (§T.15).

Sources come from the Arctic Shift archive of Reddit (https://arctic-shift.photon-reddit.com),
because reddit.com refuses scripted requests. The script fetches:

1. every comment and post by u/HustonX;
2. the full comment tree of every thread he posted or commented in;
3. every comment that names "hustonx" (a tag or a mention) in the MENTION_SUBS where he was
   active, within a month of his activity there (wider full-text searches are refused by the archive);
4. the extra threads named in EXTRA_THREADS (the challenge series and earlier responses).

Everything lands in the gitignored cache/reddit/ folder (§C8), one JSON file per thread plus
huston_comments.json, huston_posts.json and mentions.json. Threads already cached are skipped
unless --refresh is given. Standard library only.

Usage: python3 analysis/new_bom_challenge/fetch_reddit.py [--refresh]
"""

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE = HERE / "cache" / "reddit"
THREADS = CACHE / "threads"
API = "https://arctic-shift.photon-reddit.com/api"
AUTHOR = "HustonX"
PAUSE = 3.0
# Full-text mention searches are slow and rate-limited, so they cover only the subreddits where
# Huston discussed the Book of Mormon; threads he joined elsewhere are still fetched in full.
MENTION_SUBS = ("mormon", "religion", "latterdaysaints", "exmormon", "mormonscholar")
EXTRA_THREADS = (
    "7n28j2",  # 2017-12-30 Huston's request for a live debate; bwv549 replied (drylrkc)
    "8ip30l",  # 2018-05-11 bwv549, r/mormonscholar, on Huston's "Top 10" video
    "d88sw6",  # 2019-09-23 bwv549, r/mormonscholar, updated response to the video
    "yvgkyd",  # 2022-11-14 Huston's announcement of the challenge
    "13kih6i",  # 2023-05-17 CognitiveBiaz posts Huston's evaluation of a submission
    "10un2vj",  # 2023-02-05 the series' closing post
)


def get(endpoint: str, **params) -> list[dict]:
    """GET one page from the archive, retrying when it asks us to slow down or fails."""
    url = f"{API}/{endpoint}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research script)"})
    wait = PAUSE
    for attempt in range(10):
        time.sleep(wait)
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                reset = resp.headers.get("x-ratelimit-reset")
                body = json.load(resp)
        except urllib.error.HTTPError as exc:
            text = exc.read()[:300].decode("utf-8", "replace")
            # The rate-limit message also arrives as a 422; only other client errors are fatal.
            if 400 <= exc.code < 500 and exc.code != 429 and "slow down" not in text:
                raise RuntimeError(f"{url}: {exc.code} {text}") from exc
            reset = exc.headers.get("x-ratelimit-reset")
            wait = (int(reset) if reset and reset.isdigit() else 15 * (attempt + 1)) + 3
            print(f"  retry {attempt + 1} in {wait}s: {exc.code} {text[:80]}", file=sys.stderr, flush=True)
            continue
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            print(f"  retry {attempt + 1}: {exc}", file=sys.stderr, flush=True)
            wait = 15 * (attempt + 1)
            continue
        if body.get("error"):
            # The archive answers "Timeout. Maybe slow down a bit" when the rate window is
            # spent; wait until the window resets (its header gives seconds), then retry.
            wait = (int(reset) if reset and reset.isdigit() else 30) + 3
            print(f"  retry {attempt + 1} in {wait}s: {body['error']}", file=sys.stderr, flush=True)
            continue
        return body.get("data") or []
    raise RuntimeError(f"gave up on {url}")


def active_months(rows: list[dict]) -> list[tuple[str, str]]:
    """Return (after, before) date pairs covering each month with activity, plus one month on
    either side, so mention searches stay small enough for the archive to answer."""
    months: set[tuple[int, int]] = set()
    for r in rows:
        t = time.gmtime(r["created_utc"])
        for delta in (-1, 0, 1):
            m = t.tm_year * 12 + (t.tm_mon - 1) + delta
            months.add((m // 12, m % 12 + 1))
    spans = []
    for y, m in sorted(months):
        ny, nm = (y + 1, 1) if m == 12 else (y, m + 1)
        spans.append((f"{y:04d}-{m:02d}-01", f"{ny:04d}-{nm:02d}-01"))
    return spans


def get_all(endpoint: str, **params) -> list[dict]:
    """Page through a search in ascending time order, keeping each id once."""
    rows: dict[str, dict] = {}
    after = params.pop("after", "2005-06-01")  # before Reddit existed: no lower bound
    while True:
        batch = get(endpoint, sort="asc", limit=100, after=after, **params)
        new = [r for r in batch if r["id"] not in rows]
        for r in batch:
            rows[r["id"]] = r
        if len(batch) < 100 or not new:
            break
        # Step back one second so items sharing the last timestamp are not skipped.
        after = int(batch[-1]["created_utc"]) - 1
    return sorted(rows.values(), key=lambda r: (r["created_utc"], r["id"]))


def save(path: Path, data) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def fetch_thread(link_id: str, refresh: bool) -> None:
    """Cache a thread's post and its complete comment list."""
    out = THREADS / f"{link_id}.json"
    if out.exists() and not refresh:
        cached = json.loads(out.read_text(encoding="utf-8"))
        if not cached.get("partial"):
            return
    posts = get("posts/ids", ids=link_id)
    comments = get_all("comments/search", link_id=link_id)
    post = posts[0] if posts else {"id": link_id}
    save(out, {"post": post, "comments": comments})
    print(f"{link_id}: {len(comments)} comments | {post.get('title', '')[:70]}", flush=True)


def main(argv: list[str]) -> int:
    refresh = "--refresh" in argv
    THREADS.mkdir(parents=True, exist_ok=True)

    comments = get_all("comments/search", author=AUTHOR)
    posts = get_all("posts/search", author=AUTHOR)
    save(CACHE / "huston_comments.json", comments)
    save(CACHE / "huston_posts.json", posts)
    print(f"{AUTHOR}: {len(comments)} comments, {len(posts)} posts", flush=True)

    mentions: dict[str, dict] = {}
    failed: list[dict] = []
    activity = comments + posts
    for sub in sorted({r["subreddit"] for r in activity} & set(MENTION_SUBS)):
        spans = active_months([r for r in activity if r["subreddit"] == sub])
        for after, before in spans:
            try:
                found = get_all("comments/search", subreddit=sub, body="hustonx",
                                after=after, before=before)
            except RuntimeError as exc:
                # Large subreddits can be too slow to search; record the gap and go on.
                failed.append({"subreddit": sub, "after": after, "before": before})
                print(f"  search failed, recorded as a gap: {exc}", file=sys.stderr, flush=True)
                continue
            for row in found:
                mentions[row["id"]] = row
        print(f"  r/{sub}: searched {len(spans)} months, {len(mentions)} mentions so far", flush=True)
    save(CACHE / "mentions.json", sorted(mentions.values(), key=lambda r: r["created_utc"]))
    save(CACHE / "mentions_failed.json", failed)
    print(f"mentions of hustonx: {len(mentions)}", flush=True)

    links = {c["link_id"].removeprefix("t3_") for c in comments}
    links |= {p["id"] for p in posts}
    links |= {m["link_id"].removeprefix("t3_") for m in mentions.values()}
    links |= set(EXTRA_THREADS)
    for link_id in sorted(links):
        fetch_thread(link_id, refresh)
    print(f"threads cached: {len(list(THREADS.glob('*.json')))}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
