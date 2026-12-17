# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib>=3.9"]
#
# [tool.uv]
# exclude-newer = "2026-11-01T00:00:00Z"
# ///
"""Draw the eternity-alone figures from the same computation as weights.py (§I.8).

    uv run analysis/hmk_eternity_alone/figures.py

fig1_weights.svg   each rated evidence row's pooled weight as an arrow from 1× (log2 scale), red
                   toward eternity-only and blue toward time-and-eternity, with every run's rating
                   as a dot, and each section's pooled combined weight.
fig2_waterfall.svg the pooled estimate moving from the starting probability through each cluster.
fig3_letter.svg    the letter's prose and poem with each rated phrase highlighted by its pooled
                   weight, and the curator's links between phrases (links.csv).
fig4_runs.svg      every run's posterior by model and stance, with each cell's pooled posterior.
fig5_round2.svg    each model's result in each second-round arm, and each arm's pooled result
                   (§T.14), once every second-round reply is present.

Each SVG carries the SHA-256 of the inputs and replies it was drawn from (§V.18). The packages are
pinned by the header above (§C.6); the tests never import this file.
"""

from __future__ import annotations

import logging
import math
import textwrap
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

NEUTRAL_FILL = "#d9d5cd"
STANCE_COLOR = {"pro": EO_RAMP[2], "neutral": MUTED, "con": TE_RAMP[2]}
MODEL_MARK = {"claude": "o", "chatgpt": "s", "gemini": "^"}

# Second-round arms (fig5): identity, so categorical. The baseline is the reference, in ink. The
# three arms take categorical slots that are neither red nor blue, which mean direction in the
# other figures (aqua, yellow, violet: validate_palette.js --pairs all passes on PAPER; contrast
# is below 3:1, so the legend, the marker shapes, and round2_models.csv carry identity too).
ARM_STYLE = {"baseline": (INK, "D"), "holistic": ("#00b894", "o"), "redacted": ("#f2a600", "s"),
             "advocate": ("#6a4ce2", "^")}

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
    stamp = f"<!-- input-sha256: {digest} (weights.py inputs and replies; see static/documents/hmk_eternity_alone) -->\n"
    path.write_text(head + sep + stamp + rest if sep else stamp + text, encoding="utf-8")


def ramp_color(log2: float) -> str:
    """Red toward EO, blue toward TE, darker as the weight grows; neutral near 1×."""
    w = 2 ** abs(log2)
    if w < 1.05:
        return NEUTRAL_FILL
    ramp = EO_RAMP if log2 > 0 else TE_RAMP
    return ramp[0] if w < 1.3 else ramp[1] if w < 1.8 else ramp[2]


def times(w: float) -> str:
    return f"{w:.2f}".rstrip("0").rstrip(".") + "×"


def weight_axis(ax, lo: float, hi: float) -> None:
    ax.set_xlim(lo, hi)
    ticks = [k for k in range(-3, 4) if lo <= k <= hi]
    ax.set_xticks(ticks)
    ax.set_xticklabels([times(2 ** abs(k)) for k in ticks], fontsize=8.5)
    ax.axvline(0, color=MUTED, lw=1, zorder=1)
    ax.tick_params(axis="x", length=0)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)
    ax.grid(axis="x", color=RULE, lw=0.8, zorder=0)


def arrow(ax, x: float, y: float, color: str, lw: float = 2.2, scale: float = 9, x0: float = 0) -> None:
    ax.add_patch(FancyArrowPatch((x0, y), (x, y), arrowstyle="-|>", mutation_scale=scale,
                                 lw=lw, color=color, shrinkA=0, shrinkB=0, zorder=3,
                                 capstyle="round", joinstyle="round"))


def pooled_rows(rs) -> dict[str, float]:
    return {rid: sum(r["rows"][rid] for r in rs) / len(rs) for rid in rs[0]["rows"]}


# --- fig1: pooled weight per row ------------------------------------------------------------------


def fig_weights(data, rs, digest):
    table = {r["id"]: r for r in weights.table(data, rs, weights.pool(rs))}
    s = {r["key"]: float(r["value"]) for r in weights.summary(data, rs, weights.pool(rs))}
    pooled = pooled_rows(rs)
    rated = [r for r in data["rows"] if r["id"] in pooled]
    letter = [r["id"] for r in rated if r["section"] in weights.LETTER_SECTIONS]
    other = [r["id"] for r in rated if r["section"] not in weights.LETTER_SECTIONS]
    blocks = [("The 1881 letter", letter, s["letter_lr"]), ("Other evidence", other, s["other_lr"])]
    n = sum(len(ids) + 2 for _, ids, _ in blocks) + 1.5
    fig, ax = plt.subplots(figsize=(8.4, 0.27 * n + 0.9))
    lo, hi = -2.7, 2.7
    weight_axis(ax, lo, hi)
    ax.set_ylim(n, -1.2)
    y = 0.0
    ticks, labels = [], []
    offset = {"claude": -0.2, "chatgpt": 0.0, "gemini": 0.2}
    for b, (title, ids, net) in enumerate(blocks):
        if b:
            ax.axhline(y - 0.5, color=INK, lw=0.8, zorder=2)
        ax.text(lo, y + 0.1, title, fontsize=10, fontweight="bold", va="center", ha="left")
        y += 1
        for rid in sorted(ids, key=lambda i: (-pooled[i], i)):
            x = pooled[rid]
            for r in rs:
                ax.plot([r["rows"][rid]], [y + offset[r["model"]]], marker=MODEL_MARK[r["model"]],
                        ms=3.2, color=MUTED, alpha=0.45, lw=0, zorder=2)
            arrow(ax, x, y, ramp_color(x) if abs(x) > 0.02 else MUTED)
            ticks.append(y)
            labels.append(f"{rid}  {textwrap.shorten(table[rid]['label'], 46, placeholder='…')}")
            y += 1
        xnet = math.log2(net)
        arrow(ax, xnet, y, INK, lw=3.2, scale=12)
        direction = "time-and-eternity" if net < 1 else "eternity-only"
        ax.text(-0.06 if xnet > 0 else 0.06, y, f"{times(max(net, 1 / net))} toward {direction}",
                fontsize=8.5, color=INK, va="center", ha="right" if xnet > 0 else "left",
                fontweight="bold")
        ticks.append(y)
        labels.append(f"Combined: {title.lower()} (pooled clusters)")
        y += 1.5
    ax.set_yticks(ticks)
    ax.set_yticklabels(labels, fontsize=8.5, color=INK)
    ax.tick_params(axis="y", length=0)
    ax.text(0.05, -1.0, "eternity-only →", color=EO_RAMP[2], fontsize=9, ha="left", va="center")
    ax.text(-0.05, -1.0, "← time-and-eternity", color=TE_RAMP[2], fontsize=9, ha="right", va="center")
    handles = [plt.Line2D([], [], marker=MODEL_MARK[m], color=MUTED, lw=0, ms=4.5,
                          label=weights.MODEL_LABEL[m]) for m in MODEL_MARK]
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.06), ncol=3,
              frameon=False, fontsize=8, title="Dots: one run's rating of the row",
              title_fontsize=8)
    ax.set_xlabel("Weight of the evidence (likelihood ratio, log scale); arrow = mean over 27 runs",
                  fontsize=9)
    save(fig, "fig1_weights.svg", digest)


# --- fig2: prior to posterior --------------------------------------------------------------------------


PROBS = (0.00001, 0.0001, 0.001, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5, 0.9)


def prob_label(p: float) -> str:
    return f"{100 * p:.3f}".rstrip("0").rstrip(".") + "%"


def prob_axis(ax, lo: float, hi: float, ps=PROBS) -> None:
    ax.set_xlim(lo, hi)
    keep = [(math.log2(weights.odds(p)), p) for p in ps if lo <= math.log2(weights.odds(p)) <= hi]
    ax.set_xticks([x for x, _ in keep])
    ax.set_xticklabels([prob_label(p) for _, p in keep], fontsize=8.5)
    ax.tick_params(axis="x", length=0)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)
    ax.grid(axis="x", color=RULE, lw=0.8, zorder=0)


def fig_waterfall(data, rs, digest):
    pooled = weights.pool(rs)
    steps = weights.results(data, rs, pooled)
    s = {r["key"]: float(r["value"]) for r in weights.summary(data, rs, pooled)}
    n = len(steps)
    fig, ax = plt.subplots(figsize=(8.4, 0.34 * n + 0.9))
    lo, hi = math.log2(weights.odds(0.01)), math.log2(weights.odds(0.5)) + 0.3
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
            p_lo, p_hi = (math.log2(weights.odds(s[k])) for k in ("prior_min", "prior_max"))
            ax.plot([p_lo, p_hi], [i, i], color=INK, lw=1, zorder=3)
            labels.append("Start: pooled starting probability")
            ax.text(p_hi + 0.1, i, f"{100 * s['prior']:.1f}% (runs: {100 * s['prior_min']:.0f}–"
                    f"{100 * s['prior_max']:.0f}%)", fontsize=8, color=MUTED, va="center")
        elif st["kind"] == "cluster":
            if st["section"] == "other" and divider is None:
                divider = i - 0.5
            step = float(st["log2_step"])
            ax.add_patch(FancyArrowPatch((prev, i), (x, i), arrowstyle="-|>", mutation_scale=9,
                                         lw=2.2, color=ramp_color(step) if abs(step) > 0.02 else MUTED,
                                         shrinkA=0, shrinkB=0, zorder=3))
            ax.plot([prev, prev], [i - 1, i], color=AXIS, lw=0.8, zorder=2)
            ax.text(max(prev, x) + 0.1, i, times(float(st["weight"])), fontsize=8, color=MUTED,
                    va="center")
            labels.append(st["label"])
        else:
            ax.plot([prev, prev], [i - 1, i], color=AXIS, lw=0.8, zorder=2)
            ax.plot([x], [i], marker="D", ms=8, color=INK, zorder=4)
            labels.append("Posterior (pooled)")
            ax.text(x + 0.15, i, f"{100 * s['posterior']:.1f}% (runs range from below 0.01% to "
                    f"{100 * s['posterior_max']:.0f}%; Figure 4)", fontsize=8, color=INK,
                    va="center", fontweight="bold")
        prev = x
    ax.axhline(0.5, color=RULE, lw=0.8)
    if divider is not None:
        ax.axhline(divider, color=INK, lw=0.8)
        ax.text(lo + 0.05, 0.65, "The 1881 letter", fontsize=8, color=MUTED, va="top")
        ax.text(lo + 0.05, divider + 0.15, "Other evidence", fontsize=8, color=MUTED, va="top")
    ax.set_yticks(range(n))
    ax.set_yticklabels(labels, fontsize=8.5, color=INK)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("Probability that the sealing was eternity-only (log-odds scale)", fontsize=9)
    save(fig, "fig2_waterfall.svg", digest)


# --- fig4: every run -----------------------------------------------------------------------------------


def fig_runs(data, rs, digest):
    pooled = weights.pool(rs)
    stances = ("pro", "neutral", "con")
    fig, ax = plt.subplots(figsize=(8.4, 4.6))
    lo, hi = math.log2(weights.odds(0.000005)), math.log2(weights.odds(0.97))
    prob_axis(ax, lo, hi, (0.00001, 0.0001, 0.001, 0.01, 0.1, 0.5, 0.9))
    ax.axvline(0, color=MUTED, lw=1, ls=(0, (3, 3)), zorder=1)
    y, ticks, labels = 0.0, [], []
    for m in weights.review.MODELS:
        for s in stances:
            ys = [weights.posterior(r) for r in rs if (r["model"], r["stance"]) == (m, s)]
            ax.plot(ys, [y] * len(ys), marker=MODEL_MARK[m], ms=7, lw=0, color=STANCE_COLOR[s],
                    alpha=0.85, zorder=3, markeredgecolor=PAPER, markeredgewidth=1)
            cell = pooled["cell"][(m, s)]
            ax.plot([cell, cell], [y - 0.32, y + 0.32], color=INK, lw=2, zorder=4)
            ticks.append(y)
            labels.append(f"{weights.MODEL_LABEL[m]} · {s}")
            y += 1
        y += 0.6
    x = pooled["log2_odds"]
    ax.plot([x], [y], marker="D", ms=8, color=INK, zorder=4)
    ax.text(x + 0.4, y, f"{100 * weights.prob(x):.1f}%", fontsize=8.5, color=INK, va="center",
            fontweight="bold")
    ticks.append(y)
    labels.append("All 27 runs (pooled)")
    ax.set_ylim(y + 0.8, -0.8)
    ax.set_yticks(ticks)
    ax.set_yticklabels(labels, fontsize=8.5, color=INK)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("Posterior probability of eternity-only (log-odds scale); dot = one run, "
                  "bar = cell's pooled posterior", fontsize=9)
    save(fig, "fig4_runs.svg", digest)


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


def fig_letter(data, rs, digest):
    letter = data["letter"]
    pooled = pooled_rows(rs)
    ev = [r for r in data["rows"] if r["section"] in weights.LETTER_SECTIONS]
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

    # legend on the header lines: highlight colors and what the arrows mean
    ax.text(0, 0.45, "toward TE", fontdict=mono, va="center", color=INK)
    x = len("toward TE") + 1.0
    for color in (*TE_RAMP[::-1], NEUTRAL_FILL, *EO_RAMP):
        ax.add_patch(Rectangle((x, 0.05), 1.6, 0.75, facecolor=color, alpha=0.55, edgecolor="none"))
        x += 2.0
    ax.text(x + 0.4, 0.45, "toward EO   (grey: about 1×)", fontdict=mono, va="center", color=INK)
    styles = {"retracts": "-", "echoes": (0, (4, 2)), "frames": (0, (1, 1.5))}
    x = 0.0
    for rel, ls in styles.items():
        ax.plot([x, x + 4], [1.45, 1.45], color=MUTED, lw=1.2, linestyle=ls)
        ax.text(x + 4.8, 1.45, rel, fontdict=mono, va="center", color=INK)
        x += len(rel) + 9
    ax.text(x + 1, 1.45, "(curator's reading, not used in the calculation)",
            fontdict={**mono, "size": FONT - 0.8}, color=MUTED, va="center")
    ax.text(0, 2.35, "Highlight = the row's pooled weight over 27 runs; tag = evidence row in Table 3.",
            fontdict={**mono, "size": FONT - 0.8}, color=MUTED, va="center")

    span_line: dict[str, int] = {}
    tags: dict[int, list[tuple[str, str]]] = {}
    for e in ev:
        start, end = weights.letter_span(letter, e["quote"])
        color = ramp_color(pooled[e["id"]])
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


def fig_round2(data, rs, digest) -> bool:
    """Each model's mean posterior in each arm, and each arm's pooled result (protocol §6)."""
    data2 = weights.load2()
    if set(weights.planned2()) - set(data2["replies"]):
        return False
    rs2 = weights.runs2(data2)
    cmp = weights.compare2(weights.baseline_runs(data, rs, rs2), rs2)
    models = list(cmp["posterior"]["holistic"])
    fig, ax = plt.subplots(figsize=(8.4, 4.4))
    lo, hi = math.log2(weights.odds(0.005)), math.log2(weights.odds(0.985))
    prob_axis(ax, lo, hi, (0.01, 0.1, 0.5, 0.9))
    ax.axvline(0, color=MUTED, lw=1, ls=(0, (3, 3)), zorder=1)
    offsets = dict(zip(weights.ARM_LABEL, (-0.27, -0.09, 0.09, 0.27)))
    rows = [(weights.MODEL_LABEL[m], {a: cmp["posterior"][a][m] for a in weights.ARM_LABEL})
            for m in models]
    rows.append(("All models (each counts once)", cmp["pooled"]))
    for y, (_, values) in enumerate(rows):
        y = y + (0.6 if y == len(rows) - 1 else 0)
        for arm, x in values.items():
            color, mark = ARM_STYLE[arm]
            ax.plot([min(max(x, lo), hi)], [y + offsets[arm]], marker=mark, ms=7.5, lw=0,
                    color=color, zorder=3, markeredgecolor=PAPER, markeredgewidth=1)
    ticks = [y + (0.6 if y == len(rows) - 1 else 0) for y in range(len(rows))]
    ax.set_ylim(ticks[-1] + 0.7, -0.7)
    ax.set_yticks(ticks)
    ax.set_yticklabels([label for label, _ in rows], fontsize=8.5, color=INK)
    ax.tick_params(axis="y", length=0)
    handles = [plt.Line2D([], [], marker=ARM_STYLE[a][1], color=ARM_STYLE[a][0], lw=0, ms=7.5)
               for a in weights.ARM_LABEL]
    ax.legend(handles, list(weights.ARM_LABEL.values()), loc="lower center", ncol=4, frameon=False,
              bbox_to_anchor=(0.5, 1.0), fontsize=8.5, handletextpad=0.3, columnspacing=1.4)
    ax.set_xlabel("Posterior probability of eternity-only (log-odds scale); each marker is the mean "
                  "log odds of the model's runs in that arm", fontsize=9)
    save(fig, "fig5_round2.svg", digest)
    return True


def main() -> int:
    data = weights.load()
    errors = weights.validate(data)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    digest = weights.input_hash()
    rs = weights.runs(data)
    fig_weights(data, rs, digest)
    fig_waterfall(data, rs, digest)
    fig_letter(data, rs, digest)
    fig_runs(data, rs, digest)
    drew = 5 if fig_round2(data, rs, digest) else 4
    print(f"wrote {drew} figures; input-sha256 {digest[:12]}…")
    return 0


if __name__ == "__main__":
    sys.exit(main())
