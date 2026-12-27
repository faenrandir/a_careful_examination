"""Draw the figures of the narrative-threads analysis (§T.29).

    bash analysis/narrative_modularity/all.sh      # modularity.py, then this script

Reads static/documents/narrative_modularity/mentions.json and stats.json, written by modularity.py,
and writes to the same folder:

fig1_threads.svg      where the thirty most-mentioned names of the Book of Mormon occur, in print
                      order and in dictation order, in BINS bins along the text.
fig2_comparison.svg   the spans of all names in the two texts, and their runs against the
                      shuffled baseline.
figures.sha256        the SHA-256 of the two inputs and of each figure.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "static" / "documents" / "narrative_modularity"
TOP = 30
BINS = 400             # the text is drawn in 400 bins (about 670 words each)

PAPER, INK, MUTED, RULE = "#fdfcfa", "#191919", "#666666", "#e3e0da"
# Categorical slots 1 to 3 of the reference palette, in order.
SERIES = {"bom_print": "#257de0", "bom_dictation": "#f47230", "bible": "#00b894"}
LABELS = {"bom_print": "Book of Mormon, print order", "bom_dictation": "Book of Mormon, dictation order",
          "bible": "Genesis to 2 Kings"}
SHORT = {"1 Nephi": "1 Ne", "2 Nephi": "2 Ne", "Mosiah": "Mosiah", "Alma": "Alma", "Helaman": "Hel",
         "3 Nephi": "3 Ne", "Ether": "Ether", "Mormon": "Morm"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "svg.hashsalt": "modularity",
                     "svg.fonttype": "none", "figure.facecolor": PAPER, "axes.facecolor": PAPER,
                     "savefig.facecolor": PAPER, "text.color": INK, "axes.edgecolor": RULE,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.labelcolor": INK})


def save(fig, name: str) -> None:
    fig.savefig(OUT / name, format="svg", metadata={"Date": None, "Creator": None})
    plt.close(fig)


def tidy(ax) -> None:
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def fig_threads(m: dict) -> None:
    els = m["bom_print"]["elements"]
    top = sorted(els, key=lambda e: (-len(els[e]), e))[:TOP]
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 6.2), sharey=True)
    for ax, key in zip(axes, ("bom_print", "bom_dictation")):
        total = m[key]["total"]
        for y, e in enumerate(reversed(top)):
            occupied = sorted({int(BINS * p / total) for p in m[key]["elements"][e]})
            runs, start = [], None
            for k, b in enumerate(occupied):
                if start is None:
                    start = b
                if k + 1 == len(occupied) or occupied[k + 1] != b + 1:
                    runs.append((start / BINS, (b + 1 - start) / BINS))
                    start = None
            ax.broken_barh(runs, (y - 0.35, 0.7), facecolors=SERIES[key], linewidth=0)
        for at, book in m["book_starts"][key]:
            ax.axvline(at / total, color=RULE, lw=0.7, zorder=0)
            if book in SHORT:
                ax.text(at / total + 0.004, TOP - 0.2, SHORT[book], fontsize=6, color=MUTED, rotation=90,
                        va="bottom", ha="left")
        ax.set_xlim(0, 1)
        ax.set_ylim(-1, TOP + 2.4)
        ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
        ax.set_xticklabels(["0", "25%", "50%", "75%", "100%"])
        ax.set_xlabel("Position in the text (share of its words)")
        ax.set_title(LABELS[key], fontsize=8, loc="left", color=INK)
        ax.tick_params(axis="y", length=0)
        tidy(ax)
        ax.spines["left"].set_visible(False)
    axes[0].set_yticks(range(TOP))
    axes[0].set_yticklabels(list(reversed(top)), fontsize=6.5)
    fig.subplots_adjust(left=0.13, right=0.98, top=0.95, bottom=0.08, wspace=0.08)
    save(fig, "fig1_threads.svg")


def fig_comparison(m: dict, st: dict) -> None:
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.4, 3.0), gridspec_kw={"width_ratios": [1.5, 1]})
    for key in ("bom_print", "bom_dictation", "bible"):
        total = m[key]["total"]
        spans = sorted((max(p) - min(p)) / total for p in m[key]["elements"].values())
        n = len(spans)
        a.step(spans, [(i + 1) / n for i in range(n)], where="post", color=SERIES[key], lw=2,
               label=LABELS[key])
    a.axvline(0.25, color=MUTED, lw=0.7, ls=(0, (2, 2)))
    a.text(0.255, 0.04, "a quarter\nof the text", fontsize=6.5, color=MUTED)
    a.set_xlim(0, 1)
    a.set_ylim(0, 1.0)
    a.set_xlabel("Span from first to last mention (share of the text)")
    a.set_ylabel("Share of names with that span or less")
    a.legend(frameon=False, fontsize=6.5, loc="lower right")
    a.grid(color=RULE, lw=0.5)
    a.set_axisbelow(True)
    tidy(a)
    keys = ["bom_print", "bom_dictation", "bible"]
    for y, key in enumerate(reversed(keys)):
        s = st[key]
        mean, (lo, hi) = s["shuffled"]["runs_mean"], s["shuffled"]["runs_interval"]
        b.plot([lo / mean, hi / mean], [y, y], color=MUTED, lw=4, solid_capstyle="round", alpha=0.45)
        b.scatter([1.0], [y], s=22, color=MUTED, zorder=3)
        b.scatter([s["runs_to_shuffled"]], [y], s=40, color=SERIES[key], zorder=4,
                  edgecolors=PAPER, linewidths=1.5)
        b.text(s["runs_to_shuffled"] - 0.02, y + 0.22, f"{s['runs_to_shuffled']:.2f}", fontsize=6.5, ha="right",
               color=INK)
    b.set_yticks(range(len(keys)))
    b.set_yticklabels([LABELS[k].replace(", ", ",\n") for k in reversed(keys)], fontsize=6.5)
    b.set_xlim(0.55, 1.1)
    b.set_ylim(-0.6, len(keys) - 0.3)
    b.set_xlabel("Episodes (runs of blocks) as a share\nof the shuffled mean (gray: shuffles)")
    b.tick_params(axis="y", length=0)
    b.grid(axis="x", color=RULE, lw=0.5)
    b.set_axisbelow(True)
    tidy(b)
    b.spines["left"].set_visible(False)
    fig.subplots_adjust(left=0.08, right=0.98, top=0.95, bottom=0.2, wspace=0.55)
    save(fig, "fig2_comparison.svg")


def main() -> int:
    m = json.loads((OUT / "mentions.json").read_text(encoding="utf-8"))
    st = json.loads((OUT / "stats.json").read_text(encoding="utf-8"))
    fig_threads(m)
    fig_comparison(m, st)
    files = ["mentions.json", "stats.json", "fig1_threads.svg", "fig2_comparison.svg"]
    (OUT / "figures.sha256").write_text("".join(
        f"{hashlib.sha256((OUT / f).read_bytes()).hexdigest()}  {f}\n" for f in files), encoding="utf-8")
    print("wrote 2 figures")
    return 0


if __name__ == "__main__":
    sys.exit(main())
