+++
title = "Exchanges with the author of the New Book of Mormon Challenge"
path = "/new-bom-challenge/exchange-history/"
updated = "2026-12-21"
description = "A dated, sourced log of every public occasion on which my work on the Book of Mormon was put in front of Jamie Huston, and of his replies."

[extra]
type = "analysis"
featured = false
importance = 5
+++

Between December 2017 and November 2022 the public record holds 17 occasions on which I addressed Jamie Huston, answered his material, or was cited to him. Thirteen were mine: seven direct replies, four comments that tagged him, and two posts of my own answering his video. Four were by other users: three pointed him to my work, and one cited it in a thread in which he took part.

The archive holds three replies from him to these events:

* On YouTube, in 2018 or soon after (YouTube shows only approximate dates), he answered my comment on his "Top 10 Book of Mormon Evidences" video on the substance, asking what theory explains the Septuagint reading in 2 Nephi. I answered with a link to my written response to the video. The archive holds no further reply.
* On Reddit on 2022-11-21 he answered my reply on question 3 of the challenge: "Thanks for this, though as with other responses, it begs its own set of obvious follow ups." I answered his follow-up questions about five hours later. The archive holds no further reply.
* On 2022-11-15 he answered another user who had linked my 2017 reply to him: "none of the material in the post to which you linked seems relevant here."

The other fourteen events, including my first reply to him in 2017, have no reply in the archive. For comparison, the archive holds 120 Reddit comments by him, replying to 65 different users. The counts and every event are listed below.

## What this page records

Jamie Huston is the author of [The New Book of Mormon Challenge](https://docs.google.com/document/d/1sGMzRWQr5zyN0b06tXVggmJlPLUZWKVvpj0qflRaOBc/edit), which he announced on [r/mormon on 2022-11-14](https://www.reddit.com/r/mormon/comments/yvgkyd/1000_for_the_new_book_of_mormon_challenge/). He posts on Reddit as u/HustonX and on YouTube as [@GentlyHewStone](https://www.youtube.com/@GentlyHewStone). I post on Reddit as u/bwv549. This page lists every public occasion found in the record on which my work was put in front of him, and what he said in reply.

His most recent reissue of the challenge is a [Facebook post](https://www.facebook.com/jamie.huston.18/posts/10246134787841938) from December 2026, written after a remark by David A. Bednar on 2026-12-13 ([Salt Lake Tribune](https://www.sltrib.com/religion/2026/12/16/lds-apostle-david-bednar-calls/)). It links to the challenge document and says that "a number of folks in various forums made fun of it and tossed out snide non sequiturs meant to belittle the questions themselves, rather than engage them," and that "nobody has yet given substantial answers." It adds: "there is not even one logical, plausible alternative theory about the origin of the Book of Mormon that accounts for all the evidence. Go ahead and look everywhere. I have." The timeline below records which answers were put in front of him.

An **event** is one of the following:

* **I replied to him**: a comment of mine that replies to his post or comment, or a comment on one of his videos (YouTube notifies a channel's owner of comments on his videos).
* **I tagged him**: a comment of mine that names u/hustonx but does not reply to him. Reddit notifies a tagged user.
* **Another user pointed him to my work**: someone else, replying to him, commenting on his post or video, or tagging him, linked to or named my work.
* **Another user cited my work (not addressed to him)**: someone else cited my work in a thread in which he took part, without replying to him or tagging him. He may or may not have read these.
* **I responded in my own post**: a post of mine that answers his material, with no record that he was told of it.

His **response** to an event is his reply to it (on YouTube, his later reply in the same comment thread). Each reply is classed by hand as *engaged* (he addressed the substance) or *acknowledged and set aside* (he replied without addressing the substance), and quoted. *No reply in the archive* means only that the archive holds no reply. It does not show that he did not read the comment.

## Counts

{{ <exchange_summary /> }}

## Timeline

Each event links to the comment or post on Reddit or YouTube and to an archived copy.

{{ <exchange_timeline /> }}

## Huston's stated approach to replying

Huston has said how he handles the volume of replies. On 2022-11-21, thanked for being tagged, he [wrote](https://www.reddit.com/r/mormon/comments/yx3v8n/_/ixam0v0/): "Thanks for the enthusiastic responses, and for tagging me. That does make it easier to navigate. I may not have time to reply to each comment; I'll save that deeper investment for final answers that are emailed to me to apply for the reward." The same day he [wrote](https://www.reddit.com/r/mormon/comments/yyzo67/_/ixadjxs/): "Sorry, I'm a rather busy fellow, but I check in on this when I can." On 2023-04-27 he [wrote](https://www.reddit.com/r/mormon/comments/yvgkyd/_/jhwvols/) to a submitter that "It will take a while for me to reply--I'm rather swamped."

These statements explain why many comments received no reply. Readers can weigh them against the timeline.

## Limitations

* **Archive coverage.** Reddit refuses scripted access, so the Reddit record comes from the [Arctic Shift](https://arctic-shift.photon-reddit.com/) archive of Reddit. An archive can miss comments, and comments deleted before they were archived are absent.
* **Search scope.** Comments that name u/hustonx were searched only in r/mormon, r/religion, r/latterdaysaints, r/exmormon, and r/mormonscholar, within a month of his activity in each. Every thread he posted or commented in was read in full.
* **YouTube.** His channel lists only public videos, and his best-known video ("Top 10 Book of Mormon Evidences", 2013) is now unlisted. Videos were found from the public list, from links in his Reddit comments, and from that one known video. Unlisted videos he never linked would be missed. YouTube shows only relative dates ("3 years ago"), so YouTube dates are approximate. Archived copies of YouTube pages do not include comments, which load separately.
* **Reading is not replying.** The log records replies, not reading. Huston may have read comments he did not answer.
* **Facebook.** The Internet Archive could not save Huston's December 2026 Facebook post, and Facebook shows only its first two sentences to readers who are not logged in. The quotations above were checked against the full text as it appeared on 2026-12-21.
* **Private messages** (email, Reddit chat) are outside the scope of this page.

## Method and data

The log is generated, not written by hand. `analysis/new_bom_challenge/fetch_reddit.py` and `fetch_youtube.py` download the public record; `exchanges.py` finds the events and Huston's replies, which I then classed and quoted by hand in `exchange_codes.toml`; and `scripts/archive_links.py` keeps an archived copy of every permalink. Reddit refuses the Internet Archive, so each Reddit comment is archived through its Arctic Shift record. Download the [events]({{ get_url(path="/documents/new_bom_challenge/exchanges.csv") }}) and the [counts]({{ get_url(path="/documents/new_bom_challenge/exchange_summary.csv") }}) as CSV files.

{{ <challenge_provenance_page slug="exchange-history" /> }}
