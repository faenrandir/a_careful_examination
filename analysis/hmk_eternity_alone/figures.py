# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib>=3.9"]
#
# [tool.uv]
# exclude-newer = "2026-11-01T00:00:00Z"
# ///
"""Draw the eternity-alone figures from the same computation as weights.py (§I.8).

    uv run analysis/hmk_eternity_alone/figures.py

fig1_weights.svg   each evidence row as an arrow from 1× (log2 scale), red toward eternity-only and
                   blue toward time-and-eternity, the 1881 letter above the rule and other evidence
                   below, with each section's combined weight.
fig2_waterfall.svg the estimate moving from the prior through each cluster to the posterior.
fig3_letter.svg    the letter's prose and poem with each weighted phrase highlighted in its
                   cluster's color, and arrows joining the phrases that frame, echo, or retract
                   one another (links.csv).

Each SVG carries the SHA-256 of the inputs it was drawn from (§V.18). The packages are pinned by
the header above (§C.6); the tests never import this file.
"""

from __future__ import annotations

import logging
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("svg")
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Rectangle  # noqa: E402
from matplotlib.path import Path as MplPath  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import weights  # noqa: E402

PAPER = "#fdfcfa"
INK = "#1c1c1c"
MUTED = "#5f6368"
RULE = "#e3e0da"
AXIS = "#cbc5bb"

# Direction: two one-hue ordinal ramps (dataviz skill, validated --ordinal on light): light to dark
# as the weight grows. Red toward eternity-only, blue toward time-and-eternity.
EO_RAMP = ("#f29a92", "#e0544e", "#c2302f")
TE_RAMP = ("#84b9f3", "#338ced", "#1b64be")

# Cluster identity in fig3: categorical slots 2, 3, 4, 5, 7 of the dataviz reference palette, in
# clusters.csv order, skipping blue and red so identity never reads as direction. Validated light:
# adjacent CVD ΔE ≥ 11.8, normal-vision ΔE ≥ 20.5; low contrast is relieved by row-ID labels.
CLUSTER_SLOTS = ("#f47230", "#00b894", "#f2a600", "#ee7fac", "#6a4ce2")
NEUTRAL_FILL = "#d9d5cd"

plt.rcParams.update(
    {
        "svg.fonttype": "none",
        "svg.hashsalt": "hmk-eternity-alone",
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


def save(fig, name: str, digest: str) -> None:
    path = weights.DATA_DIR / name
    fig.savefig(path, format="svg", bbox_inches="tight", metadata={"Date": None, "Creator": None})
    plt.close(fig)
    text = path.read_text(encoding="utf-8")
    head, sep, rest = text.partition("?>\n")
    stamp = f"<!-- input-sha256: {digest} (weights.py inputs; see static/documents/hmk_eternity_alone) -->\n"
    path.write_text(head + sep + stamp + rest if sep else stamp + text, encoding="utf-8")


def ramp_color(favors: str, weight: float) -> str:
    ramp = EO_RAMP if favors == "eo" else TE_RAMP
    return ramp[0] if weight < 1.15 else ramp[1] if weight < 1.35 else ramp[2]


def times(w: float) -> str:
    return f"{w:.2f}".rstrip("0").rstrip(".") + "×"


TICKS = (0.5, 2 / 3, 0.8, 1, 1.25, 1.5, 2)


def weight_axis(ax, lo: float, hi: float) -> None:
    ax.set_xlim(lo, hi)
    ticks = [t for t in TICKS if lo <= math.log2(t) <= hi]
    ax.set_xticks([math.log2(t) for t in ticks])
    ax.set_xticklabels([times(1 / t) if t < 1 else times(t) for t in ticks], fontsize=8.5)
    ax.axvline(0, color=MUTED, lw=1, zorder=1)
    ax.tick_params(axis="x", length=0)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)


def arrow(ax, x: float, y: float, color: str, lw: float = 2.2, scale: float = 9) -> None:
    ax.add_patch(FancyArrowPatch((0, y), (x, y), arrowstyle="-|>", mutation_scale=scale,
                                 lw=lw, color=color, shrinkA=0, shrinkB=0, zorder=3,
                                 capstyle="round", joinstyle="round"))


# --- fig1: arrows per row -------------------------------------------------------------------------


def fig_weights(data, digest):
    ev = data["evidence.csv"]
    letter = [e for e in ev if e["section"] in weights.LETTER_SECTIONS]
    other = [e for e in ev if e["section"] == "other"]
    s = {r["key"]: float(r["value"]) for r in weights.summary(data)}

    def ranked(rows):
        moving = [e for e in rows if e["favors"] != "neither"]
        return sorted(moving, key=lambda e: (-weights.signed_log2(e["favors"], float(e["weight"])), e["id"]))

    blocks = [("The 1881 letter", letter, s["letter_lr"]), ("Other evidence", other, s["other_lr"])]
    n = sum(len(ranked(rows)) + 3 for _, rows, _ in blocks) + 1
    fig, ax = plt.subplots(figsize=(8.2, 0.24 * n + 0.6))
    weight_axis(ax, -1.25, 1.25)
    ax.set_ylim(n, -1.2)
    y = 0
    ticks, labels = [], []
    for b, (title, rows, net) in enumerate(blocks):
        if b:
            ax.axhline(y - 0.5, color=INK, lw=0.8, zorder=2)
        ax.text(-1.25, y + 0.1, title, fontsize=10, fontweight="bold", va="center", ha="left")
        y += 1
        for e in ranked(rows):
            w = float(e["weight"])
            x = weights.signed_log2(e["favors"], w)
            arrow(ax, x, y, ramp_color(e["favors"], w))
            ax.text(x + (0.03 if x > 0 else -0.03), y, times(w), fontsize=8, color=MUTED,
                    va="center", ha="left" if x > 0 else "right")
            ticks.append(y)
            labels.append(f"{e['id']}  {e['label']}")
            y += 1
        flat = [e["id"] for e in rows if e["favors"] == "neither" and e["cluster"] != "prior"]
        prior = [e["id"] for e in rows if e["cluster"] == "prior"]
        note = f"1× (no bearing): {', '.join(flat)}"
        if prior:
            note += f"   ·   inform the prior: {', '.join(prior)}"
        ax.text(-1.25, y, note, fontsize=7.5, color=MUTED, va="center", ha="left", zorder=4,
                bbox={"facecolor": PAPER, "edgecolor": "none", "pad": 1.5})
        y += 1
        xnet = math.log2(net)
        arrow(ax, xnet, y, INK, lw=3.2, scale=12)
        direction = "not eternity-only" if net < 1 else "eternity-only"
        ax.text(-0.04 if xnet > 0 else 0.04, y,
                f"{times(max(net, 1 / net))} toward {direction}", fontsize=8.5, color=INK,
                va="center", ha="right" if xnet > 0 else "left", fontweight="bold")
        ticks.append(y)
        labels.append(f"Combined: {title.lower()} (clusters)")
        y += 1.5
    ax.set_yticks(ticks)
    ax.set_yticklabels(labels, fontsize=8.5, color=INK)
    ax.tick_params(axis="y", length=0)
    ax.text(0.02, -1.0, "eternity-only →", color=EO_RAMP[2], fontsize=9, ha="left", va="center",
            transform=ax.transData)
    ax.text(-0.02, -1.0, "← time-and-eternity", color=TE_RAMP[2], fontsize=9, ha="right",
            va="center", transform=ax.transData)
    ax.set_xlabel("Weight of the evidence (likelihood ratio, log scale)", fontsize=9)
    save(fig, "fig1_weights.svg", digest)


# --- fig2: prior to posterior --------------------------------------------------------------------------


def prob_axis(ax, lo: float, hi: float) -> None:
    ax.set_xlim(lo, hi)
    ps = [0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5]
    xs = [math.log2(weights.odds(p)) for p in ps]
    keep = [(x, p) for x, p in zip(xs, ps) if lo <= x <= hi]
    ax.set_xticks([x for x, _ in keep])
    ax.set_xticklabels([f"{100 * p:g}%" for _, p in keep], fontsize=8.5)
    ax.tick_params(axis="x", length=0)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)
    ax.grid(axis="x", color=RULE, lw=0.8, zorder=0)


def fig_waterfall(data, digest):
    steps = weights.compute(data)
    s = {r["key"]: float(r["value"]) for r in weights.summary(data)}
    n = len(steps)
    fig, ax = plt.subplots(figsize=(8.2, 0.34 * n + 0.9))
    lo, hi = math.log2(weights.odds(0.005)), math.log2(weights.odds(0.5)) + 0.3
    prob_axis(ax, lo, hi)
    ax.set_ylim(n + 0.2, -0.8)
    ax.axvline(0, color=MUTED, lw=1, ls=(0, (3, 3)), zorder=1)
    ax.text(0.05, -0.55, "50%", fontsize=8, color=MUTED, ha="left")
    prev = None
    labels = []
    divider = None
    for i, st in enumerate(steps):
        x = float(st["log2_odds"])
        if st["kind"] == "prior":
            ax.plot([x], [i], marker="o", ms=8, color=INK, zorder=4)
            p_lo = math.log2(weights.odds(s["prior_low"]))
            p_hi = math.log2(weights.odds(s["prior_high"]))
            ax.plot([p_lo, p_hi], [i, i], color=INK, lw=1, zorder=3)
            labels.append("Start: reference-class prior")
            ax.text(p_hi + 0.1, i, f"{100 * float(st['probability']):.0f}% (range {100 * s['prior_low']:.0f}–{100 * s['prior_high']:.0f}%)",
                    fontsize=8, color=MUTED, va="center")
        elif st["kind"] == "cluster":
            if st["section"] == "other" and divider is None:
                divider = i - 0.5
            w = float(st["weight"])
            arrow_from = prev
            ax.add_patch(FancyArrowPatch((arrow_from, i), (x, i), arrowstyle="-|>",
                                         mutation_scale=9, lw=2.2,
                                         color=ramp_color(st["favors"], w), shrinkA=0, shrinkB=0,
                                         zorder=3))
            ax.plot([prev, prev], [i - 1, i], color=AXIS, lw=0.8, zorder=2)
            right = max(prev, x)
            ax.text(right + 0.1, i, times(w), fontsize=8, color=MUTED, va="center")
            labels.append(st["label"])
        else:
            ax.plot([prev, prev], [i - 1, i], color=AXIS, lw=0.8, zorder=2)
            ax.plot([x], [i], marker="D", ms=8, color=INK, zorder=4)
            p_lo, p_hi = s["posterior_prior_low"], s["posterior_prior_high"]
            ax.plot([math.log2(weights.odds(p_lo)), math.log2(weights.odds(p_hi))], [i, i],
                    color=INK, lw=1, zorder=3)
            labels.append("Posterior")
            ax.text(math.log2(weights.odds(p_hi)) + 0.1, i,
                    f"{100 * float(st['probability']):.1f}% (prior range: {100 * p_lo:.0f}–{100 * p_hi:.0f}%)",
                    fontsize=8, color=INK, va="center", fontweight="bold")
        prev = x
    first_letter = 1
    ax.axhline(first_letter - 0.5, color=RULE, lw=0.8)
    if divider is not None:
        ax.axhline(divider, color=INK, lw=0.8)
        ax.text(lo + 0.05, first_letter - 0.35, "The 1881 letter", fontsize=8, color=MUTED, va="top")
        ax.text(lo + 0.05, divider + 0.15, "Other evidence", fontsize=8, color=MUTED, va="top")
    ax.set_yticks(range(n))
    ax.set_yticklabels(labels, fontsize=8.5, color=INK)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("Probability that the sealing was eternity-only (log-odds scale)", fontsize=9)
    save(fig, "fig2_waterfall.svg", digest)


# --- fig3: the annotated letter -------------------------------------------------------------------------

WRAP = 76
FONT = 8.6
CHAR_EM = 0.6021  # advance width of DejaVu Sans Mono, in em
LINE = 1.55  # line height, in multiples of the font size


def display_lines(letter: str) -> list[tuple[str, int]]:
    """The excerpt shown in fig3 as (text, offset of its first character in the letter)."""
    start = letter.index("Just previous to my father’s starting")
    poem_start = letter.index("I thought through this life")
    poem_end = letter.index("Two years after the martyrdom")
    proxy_end = letter.index("Feb. 1846.") + len("Feb. 1846.")
    thanks = letter.index("I am thankful that He")
    thanks_end = letter.index("will bring to the human family") + len("will bring to the human family")
    sign = letter.index("Helen Mar Kimball Smith Whitney")
    out: list[tuple[str, int]] = []

    def wrap(lo: int, hi: int):
        pos = lo
        while pos < hi:
            while pos < hi and letter[pos] in " \n":
                pos += 1
            if pos >= hi:
                break
            end = min(pos + WRAP, hi)
            if end < hi:
                cut = letter.rfind(" ", pos, end + 1)
                end = cut if cut > pos else end
            nl = letter.find("\n", pos, end)
            if nl != -1:
                end = nl
            out.append((letter[pos:end], pos))
            pos = end

    for para_lo, para_hi in _paragraphs(letter, start, poem_start):
        wrap(para_lo, para_hi)
        out.append(("", -1))
    pos = poem_start
    for line in letter[poem_start:poem_end].rstrip().split("\n"):
        if line.strip():
            out.append((line, letter.index(line, pos)))
        pos += len(line) + 1
    out.append(("", -1))
    wrap(poem_end, proxy_end)
    out.append(("[…]", -1))
    wrap(thanks, thanks_end)
    out.append(("[…]", -1))
    out.append((letter[sign:sign + len("Helen Mar Kimball Smith Whitney")] + ".", sign))
    return out


def _paragraphs(letter: str, lo: int, hi: int):
    pos = lo
    for block in letter[lo:hi].split("\n\n"):
        if block.strip():
            yield pos, pos + len(block)
        pos += len(block) + 2


def fig_letter(data, digest):
    letter = data["letter_1881.txt"]
    ev = [e for e in data["evidence.csv"] if e["section"] in weights.LETTER_SECTIONS]
    cluster_rows = [c for c in data["clusters.csv"] if c["section"] in ("letter", "both")]
    palette = {}
    slot = iter(CLUSTER_SLOTS)
    for c in cluster_rows:
        palette[c["cluster"]] = NEUTRAL_FILL if c["favors"] == "neither" else next(slot)
    lines = display_lines(letter)
    header = 4
    n = len(lines) + header
    cols = WRAP + 30
    char_pt = FONT * CHAR_EM
    fig = plt.figure(figsize=(cols * char_pt / 72, n * FONT * LINE / 72))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, cols)
    ax.set_ylim(n, -0.6)
    ax.axis("off")
    mono = {"family": ["DejaVu Sans Mono"], "size": FONT}

    # legend on the header lines: cluster colors and what the arrows mean
    x = 0.0
    for c in cluster_rows:
        ax.add_patch(Rectangle((x, 0.05), 1.6, 0.75, facecolor=palette[c["cluster"]], alpha=0.55,
                               edgecolor="none"))
        ax.text(x + 2.1, 0.45, c["cluster"], fontdict=mono, va="center", color=INK)
        x += len(c["cluster"]) + 5
    styles = {"retracts": "-", "echoes": (0, (4, 2)), "frames": (0, (1, 1.5))}
    x = 0.0
    for rel, ls in styles.items():
        ax.plot([x, x + 4], [1.45, 1.45], color=MUTED, lw=1.2, linestyle=ls)
        ax.text(x + 4.8, 1.45, rel, fontdict=mono, va="center", color=INK)
        x += len(rel) + 9
    ax.text(x + 1, 1.45, "(an arrow from A to B reads \"A <relation> B\")",
            fontdict={**mono, "size": FONT - 0.8}, color=MUTED, va="center")
    ax.text(0, 2.35, "Highlight color = cluster; tag = evidence row in Table 3.",
            fontdict={**mono, "size": FONT - 0.8}, color=MUTED, va="center")

    span_line: dict[str, int] = {}
    tags: dict[int, list[tuple[str, str]]] = {}
    for e in ev:
        start, end = weights.letter_span(letter, e["quote"])
        color = palette[e["cluster"]]
        for i, (text, off) in enumerate(lines):
            if off < 0:
                continue
            lo, hi = max(start, off), min(end, off + len(text))
            if lo < hi:
                ax.add_patch(Rectangle((lo - off, header + i - 0.42), hi - lo, 0.84,
                                       facecolor=color, alpha=0.45, edgecolor="none", zorder=1))
                if e["id"] not in span_line:
                    span_line[e["id"]] = header + i
                    tags.setdefault(header + i, []).append((e["id"], color))
    for i, (text, _) in enumerate(lines):
        ax.text(0, header + i, text, fontdict=mono, va="center", ha="left", color=INK, zorder=2)
    for y, items in tags.items():
        x = WRAP + 1.5
        for rid, color in items:
            ax.add_patch(Rectangle((x, y - 0.36), 4.2, 0.72, facecolor=color, alpha=0.45,
                                   edgecolor="none"))
            ax.text(x + 0.3, y, rid, fontdict={**mono, "size": FONT - 0.6}, va="center", color=INK)
            x += 4.8
    # Each link is a bracket in its own lane to the right of the tags; lanes never overlap.
    lanes: list[float] = []
    stub = WRAP + 11.5
    for lk in sorted(data["links.csv"], key=lambda r: (min(span_line[r["from_id"]], span_line[r["to_id"]]),
                                                        max(span_line[r["from_id"]], span_line[r["to_id"]]))):
        y0, y1 = span_line[lk["from_id"]], span_line[lk["to_id"]]
        top, bottom = min(y0, y1), max(y0, y1)
        lane = next((i for i, end in enumerate(lanes) if end < top - 0.5), len(lanes))
        if lane == len(lanes):
            lanes.append(bottom)
        else:
            lanes[lane] = bottom
        xl = stub + 1.5 + 2.0 * lane
        d = 0.12 * (lane % 3) - 0.12
        path = MplPath([(stub, y0 + d), (xl, y0 + d), (xl, y1 + d), (stub, y1 + d)],
                       [MplPath.MOVETO, MplPath.LINETO, MplPath.LINETO, MplPath.LINETO])
        ax.add_patch(FancyArrowPatch(path=path, arrowstyle="-|>", mutation_scale=7, lw=1.1,
                                     color=MUTED, linestyle=styles[lk["relation"]], zorder=3))
    with plt.rc_context({"svg.fonttype": "path"}):
        save(fig, "fig3_letter.svg", digest)


def main() -> int:
    data = weights.load()
    errors = weights.validate(data)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    digest = weights.input_hash()
    fig_weights(data, digest)
    fig_waterfall(data, digest)
    fig_letter(data, digest)
    print(f"wrote 3 figures; input-sha256 {digest[:12]}…")
    return 0


if __name__ == "__main__":
    sys.exit(main())
