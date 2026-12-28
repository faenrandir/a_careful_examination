"""Draw the figure of the threading comparison (§T.34).

    bash analysis/threading_comparison/all.sh      # fetch_texts.py, compare.py, then this script

Reads static/documents/threading_comparison/stats.json and windows.csv, written by compare.py, and
writes to the same folder:

fig1_measures.svg     the four measures for every text on its WINDOW-word windows: a dot at the mean
                      over the windows and a line from the lowest to the highest window, with the
                      Book of Mormon in the first categorical colour and the other texts in grey,
                      grouped by kind of text.
figures.sha256        the SHA-256 of the inputs and of the figure.
"""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "static" / "documents" / "threading_comparison"
PAPER, INK, MUTED, RULE = "#fdfcfa", "#191919", "#666666", "#e3e0da"
FOCUS = "#257de0"      # categorical slot 1 of the reference palette
OTHER = "#8a8a8a"
MEASURES = [("long_range_percent", "Long-range names (%)", "{:.0f}"),
            ("long_gap_percent", "Silent for a quarter,\nthen back (%)", "{:.0f}"),
            ("typed_first_percent", "First mention says\nwhat it is (%)", "{:.0f}"),
            ("runs_to_shuffled", "Episodes, share of\nshuffled blocks", "{:.2f}")]
GROUP_ORDER = ["bom", "bible", "scripture", "chronicle", "novel"]
GROUP_LABEL = {"bom": "", "bible": "", "scripture": "Imitation scripture and pseudo-history",
               "chronicle": "Chronicles and a dictated revelation", "novel": "Novels"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "svg.hashsalt": "threading",
                     "svg.fonttype": "none", "figure.facecolor": PAPER, "axes.facecolor": PAPER,
                     "savefig.facecolor": PAPER, "text.color": INK, "axes.edgecolor": RULE,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.labelcolor": INK})


def main() -> int:
    stats = json.loads((OUT / "stats.json").read_text(encoding="utf-8"))
    size = stats["params"]["window_words"]
    rows = [r for r in csv.DictReader(open(OUT / "windows.csv", encoding="utf-8")) if int(r["size"]) == size]
    texts = stats["texts"]
    order = [k for g in GROUP_ORDER for k, t in texts.items()
             if t["group"] == g and t["window"].get("windows")]
    y = {}
    pos, prev = 0.0, None
    heads = []
    for k in order:
        g = texts[k]["group"]
        if g != prev and GROUP_LABEL[g]:
            pos += 0.9
            heads.append((pos, GROUP_LABEL[g]))
            pos += 0.8
        y[k] = pos
        pos += 1
        prev = g
    fig, axes = plt.subplots(1, 4, figsize=(8.2, 0.22 * pos + 1.2), sharey=True)
    for ax, (col, label, fmt) in zip(axes, MEASURES):
        for k in order:
            vals = [float(r[col]) for r in rows if r["text"] == k and r.get(col)]
            colr = FOCUS if k == "bom" else OTHER
            ax.plot([min(vals), max(vals)], [y[k], y[k]], color=colr, lw=1.2, alpha=0.6, solid_capstyle="round")
            ax.scatter([texts[k]["window"][col]], [y[k]], s=26 if k == "bom" else 16, color=colr,
                       edgecolor=PAPER, linewidth=1.0, zorder=3)
        bom = texts["bom"]["window"][col]
        ax.axvline(bom, color=FOCUS, lw=0.6, ls=(0, (2, 2)), zorder=1)
        ax.set_title(label, fontsize=8, loc="left", color=INK)
        ax.grid(axis="x", color=RULE, lw=0.5)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticks([y[k] for k in order])
    axes[0].set_yticklabels([texts[k]["label"] for k in order])
    for t in axes[0].get_yticklabels():
        if t.get_text() == texts["bom"]["label"]:
            t.set_color(FOCUS)
            t.set_fontweight("bold")
    for p, h in heads:
        axes[0].text(-0.02, p, h, transform=axes[0].get_yaxis_transform(), ha="right", va="center",
                     fontsize=7.5, color=MUTED, style="italic")
    axes[0].invert_yaxis()
    fig.text(0.01, 0.005, f"Dots: mean over each text's {size:,}-word windows; lines: lowest to highest window. "
             "Dashed line: the Book of Mormon.", fontsize=7, color=MUTED)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(OUT / "fig1_measures.svg", format="svg", metadata={"Date": None, "Creator": None})
    plt.close(fig)
    names = ["stats.json", "windows.csv", "fig1_measures.svg"]
    (OUT / "figures.sha256").write_text(
        "\n".join(f"{hashlib.sha256((OUT / n).read_bytes()).hexdigest()}  {n}" for n in names) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
