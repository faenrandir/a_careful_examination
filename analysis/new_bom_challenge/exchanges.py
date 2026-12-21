#!/usr/bin/env python3
"""Derive the log of bwv549's exchanges with Jamie Huston from the cached public record (§T.15, §D.9).

Reads the gitignored cache written by fetch_reddit.py and fetch_youtube.py, the hand-made codes
in exchange_codes.toml, and the archive table links.csv (§I.12). Writes, beside the page data:

    static/documents/new_bom_challenge/exchanges.csv          one row per event
    static/documents/new_bom_challenge/exchange_summary.csv   the counts the page shows

An event is one public act that put the user's work in front of Huston:

    direct-reply       the user replies to Huston's post or comment, or comments on his video
    tag                the user names u/hustonx in a comment that is not a direct reply
    pointer            another user, replying to Huston, commenting on his post or video, or
                       naming u/hustonx, links to or names the user's work
    cited-unaddressed  another user cites the user's work in a thread where Huston took part,
                       without addressing him
    posted-elsewhere   the user responds to Huston's material in a post of their own, with no
                       record that Huston was told

Huston's response to an event is his reply to it (on YouTube, his later reply in the same
comment thread). Each such reply must be coded by hand in exchange_codes.toml as `engaged` or
`acknowledged-dismissed`, with a quote of at most 60 words that occurs verbatim in the reply.
An event with no reply is `none-in-archive`: the archive holds no reply, which does not show
that he never read it.

Usage:
    python3 analysis/new_bom_challenge/exchanges.py           write the CSVs (exit 1 on problems)
    python3 analysis/new_bom_challenge/exchanges.py --urls    print the permalinks to archive
"""

import csv
import datetime as dt
import io
import json
import re
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent
CACHE = HERE / "cache"
CODES = HERE / "exchange_codes.toml"
OUT_DIR = REPO_ROOT / "static" / "documents" / "new_bom_challenge"
LINKS = OUT_DIR / "links.csv"

HUSTON_REDDIT = "hustonx"
USER_REDDIT = "bwv549"
USER_YOUTUBE = ("bwv549", "faenrandir", "johnprince5356")
WORK_MARKERS = ("bwv549", "faenrandir", "a_careful_examination", "a careful examination")
SKIP_AUTHORS = ("automoderator", "[deleted]")
EVENT_TYPES = ("direct-reply", "tag", "pointer", "cited-unaddressed", "posted-elsewhere")
RESPONSES = ("engaged", "acknowledged-dismissed", "none-in-archive")
CODED = RESPONSES[:2]
QUOTE_MAX_WORDS = 60
COLUMNS = (
    "event_id", "date", "date_approx", "platform", "venue", "thread_title", "event_type",
    "actor", "permalink", "archive_url", "huston_response", "response_date",
    "response_permalink", "response_archive_url", "response_quote", "note",
)
LINKED_ID = re.compile(r"/comments/([a-z0-9]+)(?:/[^/\s)\]]*/([a-z0-9]+))?", re.I)


def norm(name: str) -> str:
    return re.sub(r"[\s@]", "", name or "").lower()


def day(ts: float) -> str:
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).date().isoformat()


def reddit_url(sub: str, post: str, comment: str = "") -> str:
    base = f"https://www.reddit.com/r/{sub}/comments/{post}/"
    return f"{base}_/{comment}/" if comment else base


def youtube_url(video: str, comment: str = "") -> str:
    return f"https://www.youtube.com/watch?v={video}" + (f"&lc={comment}" if comment else "")


def load_reddit() -> tuple[dict, dict, dict]:
    """Return (comments by id, posts by id, thread title by post id) from every cached file."""
    comments: dict[str, dict] = {}
    posts: dict[str, dict] = {}
    for path in sorted((CACHE / "reddit" / "threads").glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if data["post"].get("author"):
            posts[data["post"]["id"]] = data["post"]
        for c in data["comments"]:
            comments[c["id"]] = c
    for name in ("huston_comments.json", "mentions.json"):
        path = CACHE / "reddit" / name
        if path.exists():
            for c in json.loads(path.read_text(encoding="utf-8")):
                comments.setdefault(c["id"], c)
    path = CACHE / "reddit" / "huston_posts.json"
    if path.exists():
        for p in json.loads(path.read_text(encoding="utf-8")):
            posts.setdefault(p["id"], p)
    titles = {pid: p.get("title", "") for pid, p in posts.items()}
    return comments, posts, titles


def mentions_work(text: str, user_ids: set[str]) -> bool:
    low = (text or "").lower()
    if any(m in low for m in WORK_MARKERS):
        return True
    for post, comment in LINKED_ID.findall(low):
        if comment in user_ids or post in user_ids:
            return True
    return False


def reddit_events() -> tuple[list[dict], dict]:
    comments, posts, titles = load_reddit()
    huston_c = {k for k, c in comments.items() if norm(c["author"]) == HUSTON_REDDIT}
    huston_p = {k for k, p in posts.items() if norm(p["author"]) == HUSTON_REDDIT}
    user_c = {k for k, c in comments.items() if norm(c["author"]) == USER_REDDIT}
    user_p = {k for k, p in posts.items() if norm(p["author"]) == USER_REDDIT}
    user_ids = user_c | user_p
    huston_threads = {comments[k]["link_id"][3:] for k in huston_c} | huston_p
    replies_by_parent: dict[str, list[dict]] = {}
    for k in huston_c:
        replies_by_parent.setdefault(comments[k]["parent_id"], []).append(comments[k])

    def addressed(c: dict) -> bool:
        parent = c["parent_id"]
        return (parent[3:] in huston_c if parent.startswith("t1_") else parent[3:] in huston_p)

    events = []
    for k, c in comments.items():
        author = norm(c["author"])
        if author in (HUSTON_REDDIT, *SKIP_AUTHORS):
            continue
        post = c["link_id"][3:]
        body = c.get("body", "")
        tags = HUSTON_REDDIT in body.lower()
        if author == USER_REDDIT:
            kind = "direct-reply" if addressed(c) else "tag" if tags else None
        elif mentions_work(body, user_ids):
            if addressed(c) or tags:
                kind = "pointer"
            elif post in huston_threads:
                kind = "cited-unaddressed"
            else:
                kind = None
        else:
            kind = None
        if not kind:
            continue
        reply = sorted(replies_by_parent.get(f"t1_{k}", []), key=lambda r: r["created_utc"])
        events.append({
            "event_id": f"r-{k}", "date": day(c["created_utc"]), "date_approx": "no",
            "platform": "reddit", "venue": f"r/{c['subreddit']}",
            "thread_title": titles.get(post, ""), "event_type": kind, "actor": c["author"],
            "permalink": reddit_url(c["subreddit"], post, k),
            "_reply": reply[0] if reply else None,
        })
    for pid in sorted(user_p):
        p = posts[pid]
        text = f"{p.get('title', '')} {p.get('selftext', '')}".lower()
        if "huston" in text or "gently hew" in text:
            events.append({
                "event_id": f"r-{pid}", "date": day(p["created_utc"]), "date_approx": "no",
                "platform": "reddit", "venue": f"r/{p['subreddit']}",
                "thread_title": p.get("title", ""), "event_type": "posted-elsewhere",
                "actor": p["author"], "permalink": reddit_url(p["subreddit"], pid), "_reply": None,
            })
    gaps = CACHE / "reddit" / "mentions_failed.json"
    context = {
        "reddit_search_gaps": len(json.loads(gaps.read_text(encoding="utf-8"))) if gaps.exists() else 0,
        "huston_reddit_comments": len(huston_c),
        "huston_reddit_posts": len(huston_p),
        "huston_replies_to_user": sum(
            1 for k in huston_c if comments[k]["parent_id"][3:] in user_ids),
        "users_huston_replied_to": len({
            norm(comments[p[3:]]["author"]) for p in (comments[k]["parent_id"] for k in huston_c)
            if p.startswith("t1_") and p[3:] in comments}),
    }
    return events, context


def youtube_events() -> tuple[list[dict], dict]:
    events, videos, uploader_replies = [], 0, 0
    users = {norm(h) for h in USER_YOUTUBE}
    for path in sorted((CACHE / "youtube").glob("*.info.json")):
        info = json.loads(path.read_text(encoding="utf-8"))
        videos += 1
        vid, title = info["id"], info.get("title", "")
        rows = info.get("comments") or []
        # A reply's id is "<thread root id>.<reply id>", and its `parent` may name another
        # reply, so threads are grouped by the root part of the id. YouTube gives only relative
        # dates ("8 years ago"), so order within a thread is the order yt-dlp lists them in,
        # which is oldest first for replies.
        position = {r["id"]: i for i, r in enumerate(rows)}
        uploader_replies += sum(1 for r in rows if r.get("author_is_uploader"))
        for r in rows:
            if r.get("author_is_uploader"):
                continue
            author = norm(r.get("author", ""))
            is_user = any(u in author for u in users)
            if is_user:
                kind = "direct-reply"
            elif mentions_work(r.get("text", ""), set()):
                kind = "pointer"
            else:
                continue
            root = r["id"].split(".")[0]
            later = [u for u in rows
                     if u.get("author_is_uploader") and u["id"].split(".")[0] == root
                     and position[u["id"]] > position[r["id"]]]
            events.append({
                "event_id": f"y-{r['id']}", "date": day(r.get("timestamp") or 0),
                "date_approx": "yes", "platform": "youtube", "venue": "YouTube",
                "thread_title": title, "event_type": kind, "actor": r.get("author", ""),
                "permalink": youtube_url(vid, r["id"]), "_reply": later[0] if later else None,
                "_reply_video": vid,
            })
    return events, {"youtube_videos_read": videos, "huston_youtube_comments": uploader_replies}


def load_codes() -> dict:
    if not CODES.exists():
        return {"response": [], "event_note": [], "exclude": []}
    with CODES.open("rb") as f:
        data = tomllib.load(f)
    for key in ("response", "event_note", "exclude"):
        data.setdefault(key, [])
    return data


def load_links() -> dict[str, str]:
    if not LINKS.exists():
        return {}
    with LINKS.open(encoding="utf-8", newline="") as f:
        return {r["url"]: r["archive_url"] for r in csv.DictReader(f)}


def reply_fields(ev: dict) -> tuple[str, str, str, str]:
    """Return (reply id, date, permalink, text) of Huston's reply to an event."""
    r = ev["_reply"]
    if ev["platform"] == "reddit":
        link = reddit_url(r["subreddit"], r["link_id"][3:], r["id"])
        return r["id"], day(r["created_utc"]), link, r.get("body", "")
    return r["id"], day(r.get("timestamp") or 0), youtube_url(ev["_reply_video"], r["id"]), r.get("text", "")


def build() -> tuple[list[dict], dict, list[str]]:
    """Return (rows, summary, problems)."""
    events, context = reddit_events()
    y_events, y_context = youtube_events()
    events += y_events
    context |= y_context
    codes = load_codes()
    by_reply = {c["reply"]: c for c in codes["response"]}
    notes = {n["event"]: n["note"] for n in codes["event_note"]}
    excluded = {x["event"] for x in codes["exclude"]}
    links = load_links()
    problems, rows = [], []
    for ev in sorted(events, key=lambda e: (e["date"], e["event_id"])):
        if ev["event_id"] in excluded:
            continue
        row = {k: ev.get(k, "") for k in COLUMNS}
        row["note"] = notes.get(ev["event_id"], "")
        row["archive_url"] = links.get(ev["permalink"], "")
        if ev["_reply"]:
            rid, rdate, rlink, rtext = reply_fields(ev)
            code = by_reply.get(rid)
            row.update(response_date=rdate, response_permalink=rlink,
                       response_archive_url=links.get(rlink, ""))
            if not code:
                problems.append(f"{ev['event_id']}: Huston reply {rid} is not coded:\n    {rtext[:600]!r}")
            else:
                quote = code.get("quote", "")
                if code.get("class") not in CODED:
                    problems.append(f"reply {rid}: class {code.get('class')!r} not in {CODED}")
                if not quote or quote not in rtext:
                    problems.append(f"reply {rid}: quote does not occur verbatim in the reply")
                if len(quote.split()) > QUOTE_MAX_WORDS:
                    problems.append(f"reply {rid}: quote is longer than {QUOTE_MAX_WORDS} words")
                row.update(huston_response=code.get("class", ""), response_quote=quote)
                if code.get("note"):
                    row["note"] = (row["note"] + " " + code["note"]).strip()
        else:
            row["huston_response"] = "none-in-archive"
        rows.append(row)
    for row in rows:
        if not row["archive_url"]:
            problems.append(f"{row['event_id']}: no archived copy of {row['permalink']}")
        if row["response_permalink"] and not row["response_archive_url"]:
            problems.append(f"{row['event_id']}: no archived copy of {row['response_permalink']}")
    summary = {"events_total": len(rows)}
    summary |= {f"events_{t}": sum(r["event_type"] == t for r in rows) for t in EVENT_TYPES}
    summary |= {f"responses_{c}": sum(r["huston_response"] == c for r in rows) for c in RESPONSES}
    summary |= context
    return rows, summary, problems


def to_csv(rows: list[dict], columns) -> str:
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=columns, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue()


def main(argv: list[str]) -> int:
    rows, summary, problems = build()
    if "--urls" in argv:
        urls = sorted({u for r in rows for u in (r["permalink"], r["response_permalink"]) if u})
        print("\n".join(urls))
        return 0
    if problems:
        print("\n".join(problems), file=sys.stderr)
        print(f"{len(problems)} problems; nothing written", file=sys.stderr)
        return 1
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "exchanges.csv").write_text(to_csv(rows, COLUMNS), encoding="utf-8")
    summary_rows = [{"metric": k, "value": v} for k, v in summary.items()]
    (OUT_DIR / "exchange_summary.csv").write_text(to_csv(summary_rows, ("metric", "value")),
                                                  encoding="utf-8")
    print(f"{len(rows)} events written")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
