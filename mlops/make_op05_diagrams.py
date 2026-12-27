"""Own teaching diagram for Lab#OP05-1: A model life cycle end to end (Dec 2026).

Light and dark WebP pair, same palette as generative/make_reasoning_diagrams.py.
Original to the wiki. Run from the repo root: python3 mlops/make_op05_diagrams.py
"""
from __future__ import annotations
import io
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = Path(__file__).resolve().parents[1] / "images" / "mlops"
OUT.mkdir(parents=True, exist_ok=True)

LIGHT = {"bg": "#f7f7f8", "text": "#2a2a2e", "muted": "#5c5c66",
         "c0": "#3b6d8c", "f0": "#e8f1f6", "c1": "#5b4a8a", "f1": "#efeaf8",
         "c2": "#3d6b4f", "f2": "#e7f3ea", "c3": "#8a4b2f", "f3": "#f6eee8",
         "arrow": "#4a4a52"}
DARK = {"bg": "#232136", "text": "#e0def4", "muted": "#908caa",
        "c0": "#9ccfd8", "f0": "#2d3a4a", "c1": "#c4a7e1", "f1": "#352c45",
        "c2": "#9ece6a", "f2": "#2a3a2e", "c3": "#ebbcba", "f3": "#3a2e32",
        "arrow": "#908caa"}
FONT = "DejaVu Sans"


def canvas(w, h, pal):
    fig, ax = plt.subplots(figsize=(w, h), dpi=200)
    fig.patch.set_facecolor(pal["bg"]); ax.set_facecolor(pal["bg"])
    ax.set_xlim(0, w); ax.set_ylim(0, h); ax.set_aspect("equal"); ax.axis("off")
    return fig, ax


def t(ax, x, y, s, pal, size=10, weight="regular", color="text", ha="center"):
    return ax.text(x, y, s, fontsize=size, fontweight=weight, color=pal.get(color, color),
                   ha=ha, va="center", fontfamily=FONT, linespacing=1.35, zorder=5)


def box(ax, x, y, w, h, pal, c, f):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.12",
                                facecolor=pal[f], edgecolor=pal[c], linewidth=1.6, zorder=2))


def arrow(ax, x1, y1, x2, y2, pal, rad=0.0, lw=1.7):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=15,
                                 color=pal["arrow"], linewidth=lw,
                                 connectionstyle=f"arc3,rad={rad}", zorder=3,
                                 shrinkA=0, shrinkB=0))


STAGES = [
    ("1", "Data and baseline", "fixed seeds, fingerprints\na majority-class baseline", "c0", "f0"),
    ("2", "Train and track", "seven runs, different k\nsettings and metrics logged", "c1", "f1"),
    ("3", "Register and gate", "version, run, data and\nartifact fingerprints\npromote if validation >= 85%", "c2", "f2"),
    ("6", "Retrain and compare", "train on recent labelled data\npromote only if better\nthan production", "c3", "f3"),
    ("5", "Monitor", "PSI on the inputs\naccuracy when labels arrive\nweek by week", "c0", "f0"),
    ("4", "Serve", "inference contract checks\nthe request; returns the\nprediction and model version", "c1", "f1"),
]


def life_cycle(pal, theme):
    W, H = 12.6, 6.6
    fig, ax = canvas(W, H, pal)
    t(ax, W / 2, H - 0.42, "A model life cycle end to end", pal, 16, "bold")
    t(ax, W / 2, H - 0.88, "Six stages in a loop: after retraining, the new version is registered, served and monitored again.", pal, 10, color="muted")

    bw, bh = 3.5, 1.95
    xs = [0.45, 4.55, 8.65]
    y_top, y_bot = 3.35, 0.55
    pos = [(xs[0], y_top), (xs[1], y_top), (xs[2], y_top),
           (xs[0], y_bot), (xs[1], y_bot), (xs[2], y_bot)]
    for (num, name, sub, c, f), (x, y) in zip(STAGES, pos):
        box(ax, x, y, bw, bh, pal, c, f)
        # number badge
        ax.add_patch(plt.Circle((x + 0.38, y + bh - 0.38), 0.22, facecolor=pal[c], edgecolor="none", zorder=4))
        ax.text(x + 0.38, y + bh - 0.38, num, fontsize=10, fontweight="bold", color=pal["bg"],
                ha="center", va="center", fontfamily=FONT, zorder=5)
        t(ax, x + bw / 2 + 0.15, y + bh - 0.38, name, pal, 12, "bold", c)
        lines = sub.split("\n")
        top = y + bh - 0.88
        for i, line in enumerate(lines):
            t(ax, x + bw / 2, top - i * 0.36, line, pal, 9.2, color="muted")

    # top row arrows 1 -> 2 -> 3
    arrow(ax, xs[0] + bw + 0.06, y_top + bh / 2, xs[1] - 0.06, y_top + bh / 2, pal)
    arrow(ax, xs[1] + bw + 0.06, y_top + bh / 2, xs[2] - 0.06, y_top + bh / 2, pal)
    # 3 down to 4
    arrow(ax, xs[2] + bw / 2, y_top - 0.06, xs[2] + bw / 2, y_bot + bh + 0.06, pal)
    # bottom row arrows 4 -> 5 -> 6 (right to left)
    arrow(ax, xs[2] - 0.06, y_bot + bh / 2, xs[1] + bw + 0.06, y_bot + bh / 2, pal)
    arrow(ax, xs[1] - 0.06, y_bot + bh / 2, xs[0] + bw + 0.06, y_bot + bh / 2, pal)
    # 6 up to 3
    arrow(ax, xs[0] + bw / 2, y_bot + bh + 0.06, xs[0] + bw / 2, y_top - 0.06, pal)
    t(ax, xs[0] + bw / 2 + 0.12, (y_bot + bh + y_top) / 2, "the loop starts\nagain, with new data", pal, 8.4, color="muted", ha="left")
    t(ax, xs[2] + bw / 2 + 0.12, (y_bot + bh + y_top) / 2, "deploy", pal, 8.4, color="muted", ha="left")

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200, facecolor=fig.get_facecolor())
    plt.close(fig)
    buf.seek(0)
    from PIL import Image
    im = Image.open(buf).convert("RGB")
    p = OUT / f"op05-1-model-life-cycle-{theme}.webp"
    im.save(p, "WEBP", quality=92, method=6)
    return p


if __name__ == "__main__":
    for theme, pal in (("light", LIGHT), ("dark", DARK)):
        p = life_cycle(pal, theme)
        print(p, p.stat().st_size)
