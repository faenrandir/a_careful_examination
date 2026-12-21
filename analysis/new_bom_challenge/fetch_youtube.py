#!/usr/bin/env python3
"""Download the comments on every video of Jamie Huston's YouTube channel into the cache (§T.15).

Runs the `yt-dlp` command-line program (it must be on PATH). Videos are found from the
channel's public uploads, the SEEDS below, and YouTube links in Huston's Reddit comments and
posts (run fetch_reddit.py first); unlisted videos that appear in none of these are missed.
For each video on Huston's channel it writes cache/youtube/<video id>.info.json, which holds the video's metadata and a `comments`
list. Each comment carries `id`, `parent` ("root" or the id it replies to), `author`,
`author_id`, `author_is_uploader`, `text`, and `timestamp`. YouTube shows only relative dates
("3 years ago"), so `timestamp` is approximate. Videos already cached are skipped unless
--refresh is given. Standard library only; the raw files stay out of git (§C8).

Usage: python3 analysis/new_bom_challenge/fetch_youtube.py [--refresh]
"""

import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE = HERE / "cache" / "youtube"
REDDIT = HERE / "cache" / "reddit"
CHANNEL_ID = "UC11E4Vd_p51YuZ-x_83R33w"  # Jamie Huston, @GentlyHewStone
# The channel has no videos tab and its uploads playlist lists only public videos, so unlisted
# videos are reachable only by id. Seeds are videos known from the record; more ids come from
# YouTube links in Huston's own Reddit comments and posts. Videos on other channels are dropped.
SEEDS = {"9ATGGwbll3c": "Top 10 Book of Mormon Evidences (unlisted, 2013-12-01)"}
YT_ID = re.compile(r"(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/shorts/)([\w-]{11})")


def list_videos() -> list[tuple[str, str]]:
    """Return (video id, title) for public uploads, seeds, and videos Huston linked on Reddit."""
    videos: dict[str, str] = dict(SEEDS)
    run = subprocess.run(
        ["yt-dlp", "--flat-playlist", "--print", "%(id)s\t%(title)s",
         f"https://www.youtube.com/playlist?list=UU{CHANNEL_ID[2:]}"],
        capture_output=True, text=True, check=False,
    )
    for line in run.stdout.splitlines():
        vid, _, title = line.partition("\t")
        if vid:
            videos.setdefault(vid, title)
    for name in ("huston_comments.json", "huston_posts.json"):
        path = REDDIT / name
        if path.exists():
            for row in json.loads(path.read_text(encoding="utf-8")):
                text = " ".join(str(row.get(k, "")) for k in ("body", "selftext", "url"))
                for vid in YT_ID.findall(text):
                    videos.setdefault(vid, "(linked by Huston on Reddit)")
    return sorted(videos.items())


def channel_of(video_id: str) -> str:
    """Return the channel id recorded in a cached info file, or '' if there is none."""
    path = CACHE / f"{video_id}.info.json"
    if not path.exists():
        return ""
    return json.loads(path.read_text(encoding="utf-8")).get("channel_id", "")


def fetch(video_id: str) -> int:
    """Write the video's info JSON with all comments and replies; return yt-dlp's exit code."""
    return subprocess.run(
        ["yt-dlp", "--skip-download", "--write-info-json", "--write-comments",
         "--extractor-args", "youtube:max_comments=all,all,all,all;comment_sort=new",
         "--sleep-requests", "1", "-o", str(CACHE / "%(id)s"),
         f"https://www.youtube.com/watch?v={video_id}"],
        capture_output=True, text=True, check=False,
    ).returncode


def main(argv: list[str]) -> int:
    refresh = "--refresh" in argv
    CACHE.mkdir(parents=True, exist_ok=True)
    videos = list_videos()
    (CACHE / "videos.tsv").write_text(
        "".join(f"{v}\t{t}\n" for v, t in videos), encoding="utf-8")
    print(f"{len(videos)} candidate videos", flush=True)
    if not videos:
        print("no videos found; the channel listing failed", file=sys.stderr)
        return 1
    kept, unavailable = 0, []
    for vid, title in videos:
        if not (CACHE / f"{vid}.info.json").exists() or refresh:
            code = fetch(vid)
            print(f"{vid} exit {code} | {title[:70]}", flush=True)
            if code:
                # Upcoming or offline live streams and removed videos have no comments to read.
                unavailable.append(vid)
                continue
        owner = channel_of(vid)
        if owner != CHANNEL_ID:
            (CACHE / f"{vid}.info.json").unlink(missing_ok=True)
            print(f"{vid} dropped: channel {owner or 'unknown'}", flush=True)
            continue
        kept += 1
    (CACHE / "unavailable.txt").write_text("".join(f"{v}\n" for v in unavailable), encoding="utf-8")
    print(f"kept {kept} videos on Huston's channel; unavailable: {' '.join(unavailable) or 'none'}")
    return 0 if kept else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
