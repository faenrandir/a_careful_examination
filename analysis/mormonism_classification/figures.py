"""Draw the survey figures from the same computation as survey.py (§I.7).

    bash analysis/mormonism_classification/all.sh      # survey.py, then this script

Each SVG carries the SHA-256 of the input CSVs it was drawn from (§V.15). Last, it writes
figures.sha256: the SHA-256 of the inputs and of every output, which the tests check (§V.56).
The packages are pinned by the analysis's pyproject.toml and uv.lock; the tests never import
this file.
"""

from __future__ import annotations

import hashlib
import logging
import sys
from pathlib import Path

import matplotlib

matplotlib.use("svg")
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import survey  # noqa: E402

# Diverging verdict palette (dataviz skill: blue <-> red with a gray midpoint), validated against
# the site's paper colour #fdfcfa: adjacent CVD ΔE ≥ 9.8, normal-vision ΔE ≥ 17.
VERDICT_COLOR = {
    "christian": "#1b64be",
    "christian-qualified": "#84b9f3",
    "depends": "#8a8a8a",
    "distinct-tradition": "#f29a92",
    "not-christian": "#c2302f",
}
VERDICT_LABEL = {
    "christian": "Christian",
    "christian-qualified": "Christian, qualified",
    "depends": "Depends on definition",
    "distinct-tradition": "Distinct tradition",
    "not-christian": "Not Christian",
}
ORDER = ("christian", "christian-qualified", "depends", "distinct-tradition", "not-christian")

PAPER = "#fdfcfa"
INK = "#1c1c1c"
MUTED = "#5f6368"
RULE = "#e3e0da"
AXIS = "#cbc5bb"

plt.rcParams.update(
    {
        "svg.fonttype": "none",
        "svg.hashsalt": "mormonism-classification",
        "font.family": ["Helvetica", "Arial", "DejaVu Sans", "sans-serif"],
        "font.size": 10,
        "text.color": INK,
        "axes.edgecolor": AXIS,
        "axes.labelcolor": MUTED,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.facecolor": PAPER,
        "axes.facecolor": PAPER,
        "savefig.facecolor": PAPER,
    }
)


def results_index(rows):
    return {(r["analysis"], r["subset"]): r for r in rows}


def save(fig, name: str, digest: str) -> None:
    path = survey.DATA_DIR / name
    fig.savefig(path, format="svg", bbox_inches="tight", metadata={"Date": None, "Creator": None})
    plt.close(fig)
    text = path.read_text(encoding="utf-8")
    head, sep, rest = text.partition("?>\n")
    stamp = f"<!-- input-sha256: {digest} (survey.py inputs; see static/documents/mormonism_classification) -->\n"
    path.write_text(head + sep + stamp + rest if sep else stamp + text, encoding="utf-8")


def legend(ax, **kw):
    handles = [
        plt.Rectangle((0, 0), 1, 1, facecolor=VERDICT_COLOR[v], edgecolor="none") for v in ORDER
    ]
    ax.legend(
        handles,
        [VERDICT_LABEL[v] for v in ORDER],
        frameon=False,
        fontsize=9,
        labelcolor=INK,
        **kw,
    )


def jitter(source_id: str, axis: str) -> float:
    """Deterministic jitter in [-0.28, 0.28] from the source id, so reruns are identical."""
    h = hashlib.sha256(f"{source_id}:{axis}".encode()).digest()
    return (h[0] / 255 - 0.5) * 0.56


def fig_map(rows, digest):
    fig, ax = plt.subplots(figsize=(7.2, 5.6))
    for v in ORDER:
        pts = [r for r in rows if r["verdict"] == v]
        ax.scatter(
            [r["academic"] + jitter(r["source_id"], "a") for r in pts],
            [r["objectivity"] + jitter(r["source_id"], "o") for r in pts],
            s=70,
            color=VERDICT_COLOR[v],
            edgecolors=PAPER,
            linewidths=2,
            zorder=3,
        )
    ax.axvline(survey.HIGH - 0.5, color=AXIS, lw=1, ls=(0, (4, 3)), zorder=1)
    ax.axhline(survey.HIGH - 0.5, color=AXIS, lw=1, ls=(0, (4, 3)), zorder=1)
    for x, y, label in ((5.45, 5.45, "HH"), (2.0, 5.45, "LH"), (5.45, 0.62, "HL"), (2.0, 0.62, "LL")):
        ax.text(x, y, label, color=MUTED, fontsize=9, ha="center", va="center")
    ax.set_xlim(0.5, 5.7)
    ax.set_ylim(0.4, 5.7)
    ax.set_xticks(range(1, 6))
    ax.set_yticks(range(1, 6))
    ax.set_xlabel("Academic standing (1–5)")
    ax.set_ylabel("Objectivity: independence from the answer (1–5)")
    ax.grid(color=RULE, lw=0.6, zorder=0)
    legend(ax, loc="upper left", bbox_to_anchor=(1.01, 1.0))
    ax.set_title(
        f"Each source's verdict on Mormonism, by rating (n = {len(rows)}; points jittered)",
        loc="left", fontsize=11, color=INK,
    )
    save(fig, "fig1_map.svg", digest)


def stacked(ax, labels, result_rows):
    keys = [v.replace("-", "_") for v in ORDER]
    for i, r in enumerate(result_rows):
        n = int(r["n"])
        left = 0.0
        for v, k in zip(ORDER, keys):
            share = int(r[k]) / n if n else 0
            if share:
                ax.barh(i, share, left=left, height=0.62, color=VERDICT_COLOR[v],
                        edgecolor=PAPER, linewidth=2)
            left += share
        inside = r["share_inside"]
        note = f"n = {n}" + (f" · {float(inside):.0%} inside" if inside else "")
        if r["flag"]:
            note += " · small n"
        ax.text(1.02, i, note, va="center", fontsize=9, color=MUTED)
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels, color=INK)
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=RULE, lw=0.6)
    ax.set_axisbelow(True)


def fig_quadrants(idx, digest):
    subsets = [("all", "all", "All sources")] + [
        ("quadrant", "HH", "High academic, high objectivity"),
        ("quadrant", "HL", "High academic, low objectivity"),
        ("quadrant", "LH", "Low academic, high objectivity"),
        ("quadrant", "LL", "Low academic, low objectivity"),
    ]
    fig, ax = plt.subplots(figsize=(8.4, 3.4))
    stacked(ax, [s[2] for s in subsets], [idx[(a, b)] for a, b, _ in subsets])
    legend(ax, loc="upper center", bbox_to_anchor=(0.45, -0.16), ncol=5, handlelength=1.2,
           columnspacing=1.0)
    ax.set_title("Verdicts by rating quadrant (high = 4 or 5)", loc="left", fontsize=11, color=INK)
    save(fig, "fig2_quadrants.svg", digest)


def fig_thresholds(idx, digest):
    cmap = LinearSegmentedColormap.from_list(
        "inside", ["#c2302f", "#f29a92", "#efefef", "#84b9f3", "#1b64be"]
    )
    fig, ax = plt.subplots(figsize=(6.4, 5.4))
    for a in range(1, 6):
        for o in range(1, 6):
            r = idx[("threshold", f"A>={a} O>={o}")]
            n = int(r["n"])
            x, y = a - 1, o - 1
            if n == 0:
                ax.add_patch(plt.Rectangle((x, y), 1, 1, facecolor=PAPER, edgecolor=RULE, lw=2))
                ax.text(x + 0.5, y + 0.5, "n = 0", ha="center", va="center", fontsize=8, color=MUTED)
                continue
            share = float(r["share_inside"])
            small = bool(r["flag"])
            ax.add_patch(plt.Rectangle((x, y), 1, 1, facecolor=cmap(share), edgecolor=PAPER, lw=2,
                                       alpha=0.45 if small else 1.0, hatch="//" if small else None))
            dark = (share > 0.8 or share < 0.2) and not small
            ax.text(x + 0.5, y + 0.58, f"{share:.0%}", ha="center", va="center", fontsize=10,
                    color="#ffffff" if dark else INK)
            ax.text(x + 0.5, y + 0.3, f"n = {n}", ha="center", va="center", fontsize=8,
                    color="#ffffff" if dark else MUTED)
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 5)
    ax.set_xticks([i + 0.5 for i in range(5)])
    ax.set_xticklabels([f"≥ {i}" for i in range(1, 6)])
    ax.set_yticks([i + 0.5 for i in range(5)])
    ax.set_yticklabels([f"≥ {i}" for i in range(1, 6)])
    ax.set_xlabel("Minimum academic score")
    ax.set_ylabel("Minimum objectivity score")
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title("Share placing Mormonism inside Christianity, by minimum ratings\n"
                 "(faded, hatched cells: fewer than 5 sources)", loc="left", fontsize=11, color=INK)
    save(fig, "fig3_thresholds.svg", digest)


def fig_frame_stake(idx, digest):
    subsets = [
        ("frame", "descriptive", "Frame: descriptive"),
        ("frame", "theological", "Frame: theological"),
        ("frame", "both", "Frame: both"),
        ("stake", "none", "Stake: none known"),
        ("stake", "lds", "Stake: Latter-day Saint"),
        ("stake", "traditional-christian", "Stake: traditional Christian"),
    ]
    fig, ax = plt.subplots(figsize=(8.4, 3.9))
    stacked(ax, [s[2] for s in subsets], [idx[(a, b)] for a, b, _ in subsets])
    ax.axhline(2.5, color=AXIS, lw=1)
    legend(ax, loc="upper center", bbox_to_anchor=(0.45, -0.13), ncol=5, handlelength=1.2,
           columnspacing=1.0)
    ax.set_title("Verdicts by the definition used (frame) and by the author's stake",
                 loc="left", fontsize=11, color=INK)
    save(fig, "fig4_frame_stake.svg", digest)


def fig_comparison(idx, digest):
    groups = [
        ("lds", "Latter-day Saints"),
        ("jehovahs-witnesses", "Jehovah's Witnesses"),
        ("christian-science", "Christian Science"),
        ("oneness-pentecostal", "Oneness Pentecostals"),
        ("unitarian", "Unitarians"),
    ]
    fig, ax = plt.subplots(figsize=(7.6, 3.4))
    for i, (g, label) in enumerate(groups):
        r = idx[("group", g)]
        n = int(r["n"])
        share, lo, hi = (float(r[k]) for k in ("share_inside", "ci_low", "ci_high"))
        ax.plot([lo, hi], [i, i], color=AXIS, lw=2, solid_capstyle="round", zorder=1)
        ax.scatter([share], [i], s=80, color="#1b64be", edgecolors=PAPER, linewidths=2, zorder=3)
        ax.text(1.07, i, f"{share:.0%} of n = {n}", va="center", fontsize=9, color=MUTED)
    ax.set_yticks(range(len(groups)))
    ax.set_yticklabels([g[1] for g in groups], color=INK)
    ax.invert_yaxis()
    ax.set_xlim(0, 1.04)
    ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.set_xlabel("Share of sources placing the group inside Christianity (95% Wilson interval)")
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=RULE, lw=0.6)
    ax.set_axisbelow(True)
    ax.set_title("Comparison groups, coded only from works already in the survey",
                 loc="left", fontsize=11, color=INK)
    save(fig, "fig5_comparison.svg", digest)


FIGURES = ("fig1_map", "fig2_quadrants", "fig3_thresholds", "fig4_frame_stake", "fig5_comparison")


def main() -> int:
    data = survey.load()
    errors = survey.validate(data)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    digest = survey.input_hash()
    rows = survey.joined(data)
    idx = results_index(survey.compute(data))
    fig_map(rows, digest)
    fig_quadrants(idx, digest)
    fig_thresholds(idx, digest)
    fig_frame_stake(idx, digest)
    fig_comparison(idx, digest)
    outs = [*survey.OUTPUTS, *(f"{fig}.svg" for fig in FIGURES)]
    lines = [f"input {digest}"] + [
        f"{hashlib.sha256((survey.DATA_DIR / o).read_bytes()).hexdigest()}  {o}" for o in outs]
    (survey.DATA_DIR / "figures.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote 5 figures and figures.sha256; input-sha256 {digest[:12]}…")
    return 0


if __name__ == "__main__":
    sys.exit(main())
