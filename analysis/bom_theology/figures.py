"""The theology catalogue's figures (§T.39).

    python3 analysis/bom_theology/figures.py

Reads catalogue.toml, claims.toml, and review/surprise.csv under static/documents/bom_theology/
and writes, beside them:

fig1_grades_by_category.svg   doctrines in each category, stacked by grade
fig2_claims.svg               the published claims of new teaching, by origin, stacked by verdict
fig3_surprise_map.svg         each doctrine by its familiarity today and its grade
figures.sha256                the SHA-256 of each figure

deck_svgs() draws the same figures with larger type for the slides, which deck.py embeds.

Colors: the grades A to D are an ordinal ramp of one hue (steps 650, 500, 350, 250 of the
dataviz reference blue, validated with --ordinal against the page color); N and the verdicts
without a grade are grays. The surprise map uses categorical slots 1 and 2 (blue, orange).
"""

from __future__ import annotations

import csv
import hashlib
import io
import random
import sys
import tomllib
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CAT_TEXT, CATEGORIES, surprise_label  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "static" / "documents" / "bom_theology"
PAPER, INK, MUTED, RULE = "#fdfcfa", "#191919", "#666666", "#e3e0da"
GRADE_COLOR = {"A": "#0f4a96", "B": "#2370cd", "C": "#519ced", "D": "#84b9f3", "N": "#b9b9b9"}
GRADE_TEXT = {"A": "A  same doctrine, similar terms", "B": "B  same doctrine, different terms",
              "C": "C  one of the period's answers, or all its parts",
              "D": "D  only the kind of question", "N": "N  no parallel found"}
STORY, DOCTRINE = "#f47230", "#257de0"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "svg.hashsalt": "bom-theology",
                     "svg.fonttype": "none", "figure.facecolor": PAPER, "axes.facecolor": PAPER,
                     "savefig.facecolor": PAPER, "text.color": INK, "axes.edgecolor": RULE,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.labelcolor": INK})
# Labelled points on the surprise map: id -> (short label, label offset in points).
EXAMPLES = {"infinite-atonement": ("infinite atonement", (-62, -40)),
            "infant-baptism-condemned": ("infant baptism condemned", (10, -16)),
            "opposition-in-all-things": ("opposition in all things", (-20, 22)),
            "fall-necessary": ("the Fall was necessary", (-60, -22)),
            "christ-premortal": ("premortal Christ", (-70, -22)),
            "brass-plates-contents": ("the brass plates", (10, 8)),
            "land-cursed-for-iniquity": ("slippery treasures", (8, 16)),
            "christ-tangible-body": ("risen Christ's tangible body", (-60, 20))}


# Two variants of each figure: for the page, and with larger type for the slides (deck_svgs()).
VARIANTS = {"page": {"k": 1.0, "size": {1: (7.2, 6.2), 2: (7.6, 5.0), 3: (7.4, 2.9)}},
            "deck": {"k": 1.45, "size": {1: (10.5, 5.8), 2: (10.5, 5.8), 3: (11.0, 4.4)}}}
V = VARIANTS["page"]


SVGS: dict[str, str] = {}  # the slide variants, kept in memory for deck.py


def save(fig, name: str, out: list[str]) -> None:
    if V is VARIANTS["deck"]:
        buf = io.StringIO()
        fig.savefig(buf, format="svg", metadata={"Date": None, "Creator": None}, bbox_inches="tight")
        SVGS[name] = buf.getvalue()
    else:
        fig.savefig(DATA / name, format="svg", metadata={"Date": None, "Creator": None}, bbox_inches="tight")
        out.append(name)
    plt.close(fig)


def clean(ax) -> None:
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)


def fig1(cat: list[dict], out: list[str]) -> None:
    rows = []
    for c in CATEGORIES:
        ds = [d for d in cat if d["category"] == c]
        n = Counter(d["grade"] for d in ds)
        rows.append((CAT_TEXT[c], n, (n["A"] + n["B"]) / len(ds)))
    rows.sort(key=lambda r: r[2])
    fig, ax = plt.subplots(figsize=V["size"][1])
    for y, (label, n, _) in enumerate(rows):
        left = 0
        for g in "ABCDN":
            if n[g]:
                ax.barh(y, n[g], left=left, height=0.72, color=GRADE_COLOR[g], edgecolor=PAPER, linewidth=1.5)
            left += n[g]
        ax.text(left + 0.6, y, f"{left}", va="center", fontsize=8 * V["k"], color=MUTED)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.set_xlabel("Doctrines")
    ax.xaxis.grid(True, color=RULE, linewidth=0.6)
    ax.set_axisbelow(True)
    clean(ax)
    handles = [plt.Rectangle((0, 0), 1, 1, color=GRADE_COLOR[g]) for g in "ABCDN"]
    ax.legend(handles, [GRADE_TEXT[g] for g in "ABCDN"], loc="lower right", frameon=False, fontsize=8 * V["k"],
              title="Closest parallel before 1830", title_fontsize=8 * V["k"], alignment="left")
    save(fig, "fig1_grades_by_category.svg", out)


def fig_surprise(cat: list[dict], out: list[str]) -> None:
    sur = {r["id"]: r for r in csv.DictReader(open(DATA / "review" / "surprise.csv", encoding="utf-8"))}
    rng = random.Random(39)
    gy = {"A": 4, "B": 3, "C": 2, "D": 1, "N": 0}
    fig, ax = plt.subplots(figsize=V["size"][2])
    ax.add_patch(plt.Rectangle((0.5, 2.5), 2.0, 2.0, color="#fff1e6", zorder=0, linewidth=0))
    ax.text(0.58, 4.42, "unfamiliar today, yet in print before 1830", fontsize=8 * V["k"], color="#b24d12", va="top")
    pts = {}
    for d in cat:
        f = float(sur[d["id"]]["f_median"])
        x, y = f + rng.uniform(-0.32, 0.32), gy[d["grade"]] + rng.uniform(-0.3, 0.3)
        pts[d["id"]] = (x, y)
        ax.scatter(x, y, s=16, color=STORY if d.get("subject") else DOCTRINE, alpha=0.75,
                   edgecolors=PAPER, linewidths=0.6, zorder=2)
    for i, (label, off) in EXAMPLES.items():
        if i in pts:
            x, y = pts[i]
            ax.annotate(label, (x, y), xytext=(off[0] * V["k"], off[1] * V["k"]), textcoords="offset points", fontsize=7.5 * V["k"], color=INK,
                        arrowprops={"arrowstyle": "-", "color": MUTED, "linewidth": 0.6}, zorder=3)
    ax.set_xlim(0.5, 5.5)
    ax.set_ylim(-0.6, 4.6)
    ax.set_xticks([1, 2, 3, 4, 5], ["1\nunknown outside\nLatter-day Saints", "2\nobscure", "3\nknown to\nthe literate",
                                    "4\nknown,\nstill argued", "5\nwidely\ntaught"])
    ax.set_yticks([4, 3, 2, 1, 0], ["A", "B", "C", "D", "N"])
    ax.set_xlabel("Familiarity to a present-day Christian reader (median of four ratings)")
    ax.set_ylabel("Closest parallel before 1830")
    ax.grid(True, color=RULE, linewidth=0.6)
    ax.set_axisbelow(True)
    clean(ax)
    ax.legend([plt.Line2D([], [], marker="o", linestyle="", color=DOCTRINE),
               plt.Line2D([], [], marker="o", linestyle="", color=STORY)],
              ["doctrine", "about the book's own story"], loc="lower right", frameon=False, fontsize=8 * V["k"])
    save(fig, "fig3_surprise_map.svg", out)


def fig_claims(claims: list[dict], out: list[str]) -> None:
    origin = {"s1": "Claims answered\non this site", "s4": "Latter-day Saint\nwriters' lists", "s3": "Reddit\nthreads"}
    def key(v: str) -> str:
        for g in "ABCDN":
            if v.endswith(f"({g})"):
                return g
        return "not taught" if v.startswith("not taught") else "general"
    order = ["A", "B", "C", "D", "N", "not taught", "general"]
    color = {**GRADE_COLOR, "not taught": "#8a8a8a", "general": "#d6d6d6"}
    text = {**{g: GRADE_TEXT[g] for g in "ABCDN"}, "not taught": "the book does not teach it",
            "general": "too general to test"}
    fig, ax = plt.subplots(figsize=V["size"][3])
    for y, s in enumerate(["s3", "s4", "s1"]):
        n = Counter(key(c["verdict"]) for c in claims if c["id"].split(":")[0] == s)
        left = 0
        for k in order:
            if n[k]:
                ax.barh(y, n[k], left=left, height=0.62, color=color[k], edgecolor=PAPER, linewidth=1.5)
                if n[k] >= 12:
                    ax.text(left + n[k] / 2, y, str(n[k]), ha="center", va="center", fontsize=7.5 * V["k"],
                            color="white" if k in "AB" else INK)
            left += n[k]
        ax.text(left + 2, y, f"{left}", va="center", fontsize=8 * V["k"], color=MUTED)
    ax.set_yticks(range(3), [origin[s] for s in ["s3", "s4", "s1"]])
    ax.set_xlabel("Published claims that a teaching of the Book of Mormon was new or distinctive")
    ax.xaxis.grid(True, color=RULE, linewidth=0.6)
    ax.set_axisbelow(True)
    clean(ax)
    used = [k for k in order if any(key(c["verdict"]) == k for c in claims)]
    handles = [plt.Rectangle((0, 0), 1, 1, color=color[k]) for k in used]
    ax.legend(handles, [text[k] for k in used], loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=3,
              frameon=False, fontsize=7.5 * V["k"])
    save(fig, "fig2_claims.svg", out)


def draw(variant: str, out: list[str]) -> None:
    global V
    V = VARIANTS[variant]
    cat = tomllib.loads((DATA / "catalogue.toml").read_text(encoding="utf-8"))["doctrine"]
    claims = tomllib.loads((DATA / "claims.toml").read_text(encoding="utf-8"))["claim"]
    plt.rcParams["font.size"] = 9 * V["k"]
    fig1(cat, out)
    if (DATA / "review" / "surprise.csv").exists():
        fig_surprise(cat, out)
    fig_claims(claims, out)


def deck_svgs() -> dict[str, str]:
    """The figures with larger type, as SVG text, for the slides."""
    draw("deck", [])
    return dict(SVGS)


def main() -> int:
    out: list[str] = []
    draw("page", out)
    (DATA / "figures.sha256").write_text("".join(
        f"{hashlib.sha256((DATA / o).read_bytes()).hexdigest()}  {o}\n" for o in out), encoding="utf-8")
    print(f"wrote {', '.join(out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
