"""Own teaching diagram for the differentiation page: secant to tangent.

Writes a light and a dark SVG pair to images/foundations/. Original to the wiki.
Run from anywhere:  python3 foundations/maths/make_differentiation_diagrams.py
The curve is f(x) = x**2 / 4 + 0.4. P sits at x = 1 and Q at x = 3 (so h = 2).
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parents[2] / "images" / "foundations"
OUT.mkdir(parents=True, exist_ok=True)

LIGHT = {
    "bg": "#f7f7f8",
    "text": "#2a2a2e",
    "muted": "#5c5c66",
    "curve": "#3d3c96",
    "secant": "#c2410c",
    "tangent": "#0f7b6c",
    "guide": "#9a9aa6",
}
DARK = {
    "bg": "#232136",
    "text": "#e0def4",
    "muted": "#908caa",
    "curve": "#c4a7e7",
    "secant": "#f6c177",
    "tangent": "#9ccfd8",
    "guide": "#6e6a86",
}


def f(x):
    return x**2 / 4 + 0.4


def fprime(x):
    return x / 2


def draw(pal, name):
    plt.rcParams["svg.fonttype"] = "path"
    fig, ax = plt.subplots(figsize=(7.2, 4.6), dpi=150)
    fig.patch.set_facecolor(pal["bg"])
    ax.set_facecolor(pal["bg"])

    x0, h = 1.0, 2.0
    x1 = x0 + h
    y0, y1 = f(x0), f(x1)

    xs = np.linspace(0, 4.1, 300)
    ax.plot(xs, f(xs), color=pal["curve"], lw=2.6, zorder=3)

    # tangent at P (slope f'(x0)), drawn long
    tx = np.array([0.1, 3.0])
    ax.plot(tx, y0 + fprime(x0) * (tx - x0), color=pal["tangent"], lw=2.2, ls=(0, (6, 3)), zorder=2)
    # secant through P and Q
    sx = np.array([0.1, 3.6])
    slope = (y1 - y0) / h
    ax.plot(sx, y0 + slope * (sx - x0), color=pal["secant"], lw=2.2, zorder=2)

    # run / rise triangle
    ax.plot([x0, x1], [y0, y0], color=pal["guide"], lw=1.4, zorder=1)
    ax.plot([x1, x1], [y0, y1], color=pal["guide"], lw=1.4, zorder=1)
    ax.plot([x0, x0], [0, y0], color=pal["guide"], lw=1.0, ls=":", zorder=1)
    ax.plot([x1, x1], [0, y0], color=pal["guide"], lw=1.0, ls=":", zorder=1)

    ax.scatter([x0, x1], [y0, y1], s=70, color=pal["text"], zorder=5)

    kw = dict(color=pal["text"], fontsize=13)
    ax.text(x0 - 0.06, y0 + 0.22, r"$P$", ha="right", **kw)
    ax.text(x1 + 0.1, y1 - 0.02, r"$Q$", ha="left", va="top", **kw)
    ax.text((x0 + x1) / 2, y0 - 0.16, r"$h$ (run)", ha="center", va="top", color=pal["muted"], fontsize=12)
    ax.text(x1 + 0.1, (y0 + y1) / 2, r"$f(x+h)-f(x)$" + "\n(rise)", ha="left", va="center", color=pal["muted"], fontsize=12)

    ax.text(0.16, 3.05, "secant: slope = rise / run", color=pal["secant"], fontsize=12.5, ha="left")
    ax.text(0.16, 2.72, r"tangent: slope = $f'(x)$, when $h\to 0$", color=pal["tangent"], fontsize=12.5, ha="left")

    # x ticks for x and x+h
    ax.set_xticks([x0, x1])
    ax.set_xticklabels([r"$x$", r"$x+h$"], color=pal["text"], fontsize=13)
    ax.set_yticks([])
    ax.set_xlim(0, 4.3)
    ax.set_ylim(0, 3.4)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(pal["guide"])
    ax.tick_params(axis="x", colors=pal["guide"], length=4)
    ax.text(4.25, 3.2, r"$y=f(x)$", ha="right", color=pal["curve"], fontsize=13)

    path = OUT / name
    fig.savefig(path, format="svg", bbox_inches="tight", pad_inches=0.2, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("wrote", path)


if __name__ == "__main__":
    draw(LIGHT, "secant-to-tangent-light.svg")
    draw(DARK, "secant-to-tangent-dark.svg")
