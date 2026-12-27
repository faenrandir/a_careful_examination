"""Count and draw the documentary record of the Book of Mormon's origin (§V.40).

    bash analysis/bom_origin_record/all.sh      # emd_toc.py, then this script

Reads static/documents/bom_origin_record/:

emd_documents.csv     every document in Vogel's Early Mormon Documents, from emd_toc.py.
early_documents.csv   hand-curated: every document EMD dates before 1831, plus the revelations of
                      1828-1829 and the Book of Mormon, with the year its earliest surviving text
                      was made and whether it describes the events.
claims.csv            hand-curated: what accounts say on seven topics, with page references.
topics.toml           hand-curated: each topic's claims and the pairs of claims that cannot both
                      be true as stated, with the reconciliation proposed for each pair.

and writes, in the same folder:

fig1_record_by_year.svg   EMD's documents by the year they were written, records and accounts.
fig2_claims.svg           when each version of each topic was first recorded.
stats.json                the numbers the page quotes.
figures.sha256            the SHA-256 of the inputs and of every output; the tests check it.

An EMD document's year is the year its surviving text was written: EMD's own date, except that
for documents EMD dates before 1831 the text_year of early_documents.csv is used (several are
interviews printed decades later). Records are civil and legal records and artifacts: the kind
given in early_documents.csv where it lists the document, otherwise the documents of EMD's
"Miscellaneous Documents" collections. The tests never import this file.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import statistics
import sys
import tomllib
from collections import Counter
from itertools import combinations
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "static" / "documents" / "bom_origin_record"
INPUTS = ["claims.csv", "early_documents.csv", "emd_documents.csv", "topics.toml"]
PUBLISHED = 1830

PAPER = "#fdfcfa"
INK = "#191919"
MUTED = "#666666"
RULE = "#e3e0da"
BORDER = "#c9c3b8"
BLUE = "#257de0"     # categorical slot 1 of the reference palette
RECORD = "#c9c3b8"   # civil records: a recessive neutral

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": BORDER,
    "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK,
    "svg.hashsalt": "bom-origin-record", "svg.fonttype": "none",
    "figure.facecolor": PAPER, "axes.facecolor": PAPER, "savefig.facecolor": PAPER,
})


def input_digest() -> str:
    h = hashlib.sha256()
    for name in INPUTS:
        h.update(name.encode() + b"\0" + (DATA / name).read_bytes() + b"\0")
    return h.hexdigest()


def read_csv(name: str) -> list[dict]:
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def emd_rows() -> list[dict]:
    early = {r["ref"]: r for r in read_csv("early_documents.csv")}
    out = []
    for r in read_csv("emd_documents.csv"):
        ref = f"EMD {r['volume']}:{r['page']}"
        record = "DOCUMENTS" in r["collection"]
        year = int(r["year"]) if r["year"] else None
        if ref in early:
            year = int(early[ref]["text_year"])
            record = early[ref]["kind"] in {"record", "artifact"}
        out.append({"ref": ref, "title": r["title"], "record": record, "year": year,
                    "collection": r["collection"].title()})
    return out


def speaker_key(s: str) -> str:
    return re.sub(r"\s*\(per .*\)$", "", s).strip()


def topic_stats(claims: list[dict], topic: dict) -> dict:
    rows = [c for c in claims if c["topic"] == topic["id"]]
    pairs = {(c["a"], c["b"]): c["proposed"] for c in topic["conflicts"]}
    pairs.update({(b, a): p for (a, b), p in list(pairs.items())})
    conflicts = []
    for x, y in combinations(rows, 2):
        key = (x["claim"], y["claim"])
        if key in pairs and x["ref"] != y["ref"]:
            conflicts.append({
                "a": f"{x['speaker']} ({x['written']})", "b": f"{y['speaker']} ({y['written']})",
                "claims": list(key), "proposed": bool(pairs[key]),
                "same_speaker": speaker_key(x["speaker"]) == speaker_key(y["speaker"]),
            })
    lags = [int(c["written"]) - topic["event_year"] for c in rows]
    return {
        "title": topic["title"], "event_year": topic["event_year"], "accounts": len(rows),
        "sources": len({c["ref"] for c in rows}), "claims": len({c["claim"] for c in rows}),
        "first_recorded": min(int(c["written"]) for c in rows),
        "median_years_after": statistics.median(lags),
        "first_hand": sum(c["access"] == "first-hand" for c in rows),
        "conflicting_pairs": len(conflicts),
        "conflict_types": len({tuple(sorted(c["claims"])) for c in conflicts}),
        "conflict_types_without_proposal": len(
            {tuple(sorted(c["claims"])) for c in conflicts if not c["proposed"]}),
        "pairs_with_proposal": sum(c["proposed"] for c in conflicts),
        "pairs_without_proposal": sum(not c["proposed"] for c in conflicts),
        "same_speaker_pairs": sum(c["same_speaker"] for c in conflicts),
        "conflicts": conflicts,
    }


def stats(emd, early, claims, topics) -> dict:
    accounts = [r for r in emd if not r["record"] and r["year"]]
    decades = Counter(10 * (r["year"] // 10) for r in accounts)
    events = [r for r in early if r["about"] == "events"]
    st = {
        "emd": {
            "documents": len(emd), "records": sum(r["record"] for r in emd),
            "accounts": sum(not r["record"] for r in emd),
            "undated": sum(r["year"] is None for r in emd),
            "dated": sum(r["year"] is not None for r in emd),
            "accounts_by_decade": {str(k): decades[k] for k in sorted(decades)},
            "accounts_written_by_1830": sum(r["year"] <= PUBLISHED for r in accounts),
            "accounts_written_1831_1839": sum(1831 <= r["year"] <= 1839 for r in accounts),
            "accounts_written_1870_or_later": sum(r["year"] >= 1870 for r in accounts),
            "median_account_year": statistics.median(r["year"] for r in accounts),
            "median_account_years_after_publication": statistics.median(r["year"] for r in accounts) - PUBLISHED,
            "accounts_by_five_years": {str(k): v for k, v in sorted(
                Counter(5 * (r["year"] // 5) for r in accounts).items())},
            "accounts_1831_1839_by_collection": dict(Counter(
                r["collection"] for r in accounts if 1831 <= r["year"] <= 1839).most_common(4)),
            "accounts_1870_or_later_by_collection": dict(Counter(
                r["collection"] for r in accounts if r["year"] >= 1870).most_common(6)),
        },
        "early": {
            "documents": len(early),
            "describe_events": len(events),
            "by_about": dict(sorted(Counter(r["about"] for r in early).items())),
            "describe_events_text_by_1830": sum(int(r["text_year"]) <= PUBLISHED for r in events),
            "describe_events_text_after_1830": sum(int(r["text_year"]) > PUBLISHED for r in events),
            "events_by_kind": dict(sorted(Counter(r["kind"] for r in events).items())),
            "events_by_stance": dict(sorted(Counter(r["stance"] for r in events).items())),
            "events_text_by_1830_by_kind": dict(sorted(Counter(
                r["kind"] for r in events if int(r["text_year"]) <= PUBLISHED).items())),
            "events_believer_narrative_by_1830": sum(
                r["stance"] == "believer" and int(r["text_year"]) <= PUBLISHED
                and r["kind"] in {"letter", "interview", "diary", "newspaper"} for r in events),
        },
        "topics": {t["id"]: topic_stats(claims, t) for t in topics},
    }
    tops = st["topics"].values()
    st["totals"] = {
        "accounts": sum(t["accounts"] for t in tops),
        "sources": len({c["ref"] for c in claims}),
        "conflicting_pairs": sum(t["conflicting_pairs"] for t in tops),
        "conflict_types": sum(t["conflict_types"] for t in tops),
        "conflict_types_without_proposal": sum(t["conflict_types_without_proposal"] for t in tops),
        "conflict_types_with_proposal": sum(t["conflict_types"] - t["conflict_types_without_proposal"] for t in tops),
        "topics": len(topics),
        "pairs_with_proposal": sum(t["pairs_with_proposal"] for t in tops),
        "pairs_without_proposal": sum(t["pairs_without_proposal"] for t in tops),
        "same_speaker_pairs": sum(t["same_speaker_pairs"] for t in tops),
        "median_years_after": statistics.median(
            int(c["written"]) - next(t["event_year"] for t in topics if t["id"] == c["topic"])
            for c in claims),
    }
    return st


def stamp_svg(path: Path, digest: str) -> None:
    text = path.read_text()
    text = re.sub(r"<!-- input-sha256: [0-9a-f]+ -->\n", "", text)
    path.write_text(text.replace("<svg ", f"<!-- input-sha256: {digest} -->\n<svg ", 1))


def save_svg(fig, name: str, digest: str) -> None:
    path = DATA / name
    fig.savefig(path, format="svg", metadata={"Date": None, "Creator": None})
    plt.close(fig)
    stamp_svg(path, digest)


def tidy(ax) -> None:
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=3)


def fig_record(emd, digest):
    lo, hi, w = 1795, 1925, 5
    bins = list(range(lo, hi, w))
    acc = Counter(w * (r["year"] // w) for r in emd if r["year"] and not r["record"])
    rec = Counter(w * (r["year"] // w) for r in emd if r["year"] and r["record"])
    fig, ax = plt.subplots(figsize=(7.2, 3.3))
    xs = [b + w / 2 for b in bins]
    ax.bar(xs, [rec[b] for b in bins], width=w - 0.6, color=RECORD, label="Civil and legal records, artifacts")
    ax.bar(xs, [acc[b] for b in bins], width=w - 0.6, bottom=[rec[b] for b in bins], color=BLUE,
           label="Accounts (letters, statements, interviews, histories, newspapers)")
    ax.axvline(PUBLISHED + 0.25, color=INK, lw=1)
    top = max(acc[b] + rec[b] for b in bins)
    ax.annotate("Book of Mormon\npublished, 1830", (PUBLISHED + 0.25, top * 0.97), xytext=(-5, 0),
                textcoords="offset points", fontsize=7.5, va="top", ha="right")
    ax.set_xlim(lo, hi)
    ax.set_ylabel("Documents per five years")
    ax.set_xlabel("Year the surviving text was written")
    ax.grid(axis="y", color=RULE, lw=0.6)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=7.5, loc="upper right")
    tidy(ax)
    fig.tight_layout()
    save_svg(fig, "fig1_record_by_year.svg", digest)


def fig_claims(claims, topics, digest):
    rows, labels, heads, events = [], [], [], []
    for t in topics:
        heads.append((len(labels), t["title"]))
        rows.append(None)
        labels.append("")
        start = len(labels)
        for code, label in t["claims"].items():
            pts = [c for c in claims if c["topic"] == t["id"] and c["claim"] == code]
            if pts:
                rows.append(pts)
                labels.append(label)
        events.append((t["event_year"], start, len(labels) - 1))
    n = len(labels)
    fig, ax = plt.subplots(figsize=(7.6, 0.22 * n + 1.0))
    for i, pts in enumerate(rows):
        if pts is None:
            continue
        y = n - 1 - i
        ax.axhline(y, color=RULE, lw=0.5, zorder=0)
        for c in pts:
            fh = c["access"] == "first-hand"
            ax.plot(int(c["written"]), y, "o", ms=6, color=BLUE, mfc=BLUE if fh else PAPER,
                    mec=BLUE, mew=1.3, zorder=3)
    for i, title in heads:
        ax.text(1820, n - 1 - i - 0.1, title, fontsize=8, ha="left", va="center", color=INK,
                fontweight="bold")
    for ev, a, b in events:
        ax.plot([ev, ev], [n - 1 - b - 0.4, n - 1 - a + 0.4], color=INK, lw=1.2, zorder=2)
    ax.set_yticks(range(n))
    ax.set_yticklabels(list(reversed(labels)), fontsize=7)
    ax.set_xlim(1819, 1922)
    ax.set_ylim(-0.7, n - 0.3)
    ax.set_xlabel("Year the account was written")
    ax.plot([], [], "o", color=BLUE, label="First-hand")
    ax.plot([], [], "o", mfc=PAPER, mec=BLUE, mew=1.3, label="Reported")
    ax.plot([], [], color=INK, lw=1.2, label="Year of the event")
    ax.legend(frameon=False, fontsize=7.5, loc="lower right", ncol=3,
              bbox_to_anchor=(1.0, 1.0), borderaxespad=0.2)
    tidy(ax)
    ax.tick_params(axis="y", length=0)
    fig.tight_layout()
    save_svg(fig, "fig2_claims.svg", digest)


KIND_LABELS = [("newspaper", "Newspaper items"), ("letter", "Letters by outsiders"),
               ("statement", "Statements in the book")]


def table_surviving(early: list[dict]) -> str:
    """The documents that describe the events and survive in a text made by the end of 1830."""
    rows = [r for r in early if r["about"] == "events" and int(r["text_year"]) <= PUBLISHED]
    groups: dict[str, list[str]] = {}
    for r in rows:
        label = next((lab for k, lab in KIND_LABELS if r["kind"] == k), "Other")
        groups.setdefault(label, []).append(r["title"].replace("|", "/"))
    order = [lab for _, lab in KIND_LABELS] + ["Other"]
    lines = ["| Kind | Documents |", "|---|---|"]
    lines += [f"| {lab} ({len(groups[lab])}) | {'; '.join(groups[lab])} |" for lab in order if lab in groups]
    return "\n".join(lines)


def table_topics(st: dict) -> str:
    lines = ["| Event | Accounts (first-hand) | Claims | Kinds of contradiction | Without a proposed reconciliation |",
             "|---|---|---|---|---|"]
    for t in st["topics"].values():
        lines.append(f"| {t['title']} | {t['accounts']} ({t['first_hand']}) | {t['claims']} | {t['conflict_types']} | "
                     f"{t['conflict_types_without_proposal']} |")
    tot = st["totals"]
    first_hand = sum(t["first_hand"] for t in st["topics"].values())
    claims = sum(t["claims"] for t in st["topics"].values())
    lines.append(f"| **All {tot['topics']}** | **{tot['accounts']} ({first_hand})** | **{claims}** | "
                 f"**{tot['conflict_types']}** | **{tot['conflict_types_without_proposal']}** |")
    return "\n".join(lines)


def main() -> int:
    digest = input_digest()
    emd = emd_rows()
    early = read_csv("early_documents.csv")
    claims = read_csv("claims.csv")
    topics = tomllib.loads((DATA / "topics.toml").read_text())["topic"]
    st = stats(emd, early, claims, topics)
    (DATA / "stats.json").write_text(json.dumps(st, indent=1, ensure_ascii=False) + "\n")
    fig_record(emd, digest)
    fig_claims(claims, topics, digest)
    (DATA / "tables").mkdir(exist_ok=True)
    (DATA / "tables" / "surviving_by_1830.md").write_text(table_surviving(early) + "\n")
    (DATA / "tables" / "topics.md").write_text(table_topics(st) + "\n")
    outs = ["fig1_record_by_year.svg", "fig2_claims.svg", "stats.json", "tables/surviving_by_1830.md", "tables/topics.md"]
    lines = [f"input {digest}"] + [
        f"{hashlib.sha256((DATA / o).read_bytes()).hexdigest()}  {o}" for o in outs]
    (DATA / "figures.sha256").write_text("\n".join(lines) + "\n")
    print(f"wrote {len(outs)} outputs; input-sha256 {digest[:12]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
