"""Own teaching diagrams for ANN: Gradient.

Light and dark PNG pairs. Original to the wiki; not copied from the MLTut poster.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Circle, FancyBboxPatch

OUT = Path(__file__).resolve().parents[1] / "images" / "ann"
OUT.mkdir(parents=True, exist_ok=True)

LIGHT = {
    "bg": "#f7f7f8",
    "text": "#2a2a2e",
    "muted": "#5c5c66",
    "card": "#ffffff",
    "edge": "#d0d0d6",
    "bowl": "#3b6d8c",
    "bowl_fill": "#e8f1f6",
    "up": "#8a4b2f",
    "down": "#3d6b4f",
    "start": "#5b4a8a",
    "arrow": "#4a4a52",
}
DARK = {
    "bg": "#232136",
    "text": "#e0def4",
    "muted": "#908caa",
    "card": "#2a273f",
    "edge": "#393552",
    "bowl": "#9ccfd8",
    "bowl_fill": "#2d3a4a",
    "up": "#ebbcba",
    "down": "#9ece6a",
    "start": "#c4a7e1",
    "arrow": "#908caa",
}


def _setup(w, h, pal):
    fig, ax = plt.subplots(figsize=(w, h), dpi=200)
    fig.patch.set_facecolor(pal["bg"])
    ax.set_facecolor(pal["bg"])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def _save(fig, name):
    path = OUT / name
    fig.savefig(path, dpi=200, bbox_inches="tight", pad_inches=0.24, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("wrote", path)


def _arrow(ax, x1, y1, x2, y2, color, lw=1.6, rad=0.0, style="-|>", shrink=2):
    ax.add_patch(
        FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            arrowstyle=style,
            mutation_scale=11,
            linewidth=lw,
            color=color,
            connectionstyle=f"arc3,rad={rad}",
            shrinkA=shrink,
            shrinkB=shrink,
            zorder=5,
            clip_on=False,
        )
    )


def hill(pal, tag):
    """A bowl of loss, a starting point, the gradient uphill, a step downhill."""
    W, H = 7.2, 4.55
    fig, ax = _setup(W, H, pal)

    # Bowl y = 0.55*(x-cx)^2 + y0, drawn in figure coords
    cx, y0, a = 3.55, 0.72, 0.55
    xs = np.linspace(0.85, 6.25, 400)
    ys = a * (xs - cx) ** 2 + y0
    ax.fill_between(xs, ys, 0.35, color=pal["bowl_fill"], zorder=1, linewidth=0)
    ax.plot(xs, ys, color=pal["bowl"], lw=2.2, zorder=2, solid_capstyle="round")

    # Starting point on the left slope. In 1D, dJ/dw = 2a(w-cx) is negative
    # here, so the gradient points left (up the hill) and the step points
    # right, along the bowl, toward the minimum.
    x0 = 1.85
    y_pt = a * (x0 - cx) ** 2 + y0
    slope = 2 * a * (x0 - cx)
    t = np.array([1.0, slope], dtype=float)  # rightward, downhill on this side
    t = t / np.linalg.norm(t)

    ax.add_patch(Circle((x0, y_pt), 0.10, facecolor=pal["start"], edgecolor=pal["text"], lw=0.7, zorder=6, clip_on=False))
    ax.text(x0 - 0.22, y_pt + 0.22, "start", color=pal["start"], fontsize=8.2, ha="right", va="bottom")

    # Gradient: steepest increase of the loss — up the hill.
    g = -t * 1.25
    _arrow(ax, x0, y_pt, x0 + g[0], y_pt + g[1], pal["up"], lw=1.8)
    ax.text(x0 + g[0] - 0.10, y_pt + g[1] + 0.10, "gradient\n(steepest increase)", color=pal["up"], fontsize=8.2, ha="right", va="bottom", zorder=6)

    # Our step: the opposite way, down toward the minimum.
    s = t * 1.15
    _arrow(ax, x0, y_pt, x0 + s[0], y_pt + s[1], pal["down"], lw=1.8)
    ax.text(x0 + s[0] * 0.55 + 0.22, y_pt + s[1] * 0.55, "our step\n(opposite way)", color=pal["down"], fontsize=8.2, ha="left", va="center", zorder=6)

    # Minimum
    ax.add_patch(Circle((cx, y0), 0.09, facecolor=pal["bowl"], edgecolor=pal["text"], lw=0.6, zorder=6, clip_on=False))
    ax.text(cx, y0 - 0.28, "minimum", color=pal["muted"], fontsize=8.2, ha="center", va="top")

    ax.text(W / 2, 0.12, "loss  (how wrong the network is)", color=pal["muted"], fontsize=8.0, ha="center", va="bottom")
    ax.text(0.85, H - 0.28, "Walking downhill in the fog", color=pal["text"], fontsize=11.0, ha="left", va="center", fontweight="bold")
    _save(fig, f"ann-gradient-hill-{tag}.png")


def steps(pal, tag):
    """Three learning rates on the same bowl."""
    W, H = 7.2, 4.7
    fig, ax = _setup(W, H, pal)

    panels = [
        (0.25, "too small", "crawls", 0.10, pal["muted"]),
        (2.55, "just right", "steady steps", 0.32, pal["down"] if "down" in pal else pal["bowl"]),
        (4.85, "too big", "overshoots", 0.92, pal["up"]),
    ]
    # local bowl in each panel
    pw, ph = 2.10, 3.55
    base_y = 0.45

    def bowl_y(x, cx, y0=0.35, a=1.15):
        return a * (x - cx) ** 2 + y0

    for xleft, title, caption, eta, color in panels:
        # card
        ax.add_patch(
            FancyBboxPatch(
                (xleft, base_y),
                pw,
                ph,
                boxstyle="round,pad=0.02,rounding_size=0.08",
                facecolor=pal["card"],
                edgecolor=pal["edge"],
                linewidth=1.1,
                zorder=2,
                clip_on=False,
            )
        )
        cx = xleft + pw / 2
        xs = np.linspace(xleft + 0.18, xleft + pw - 0.18, 200)
        # scale x into a local [-1, 1] for a nice bowl
        def local(x):
            return (x - cx) / (pw / 2 - 0.18)

        ys = 0.55 + 1.55 * local(xs) ** 2
        # shift up inside the card
        y_off = 0.85
        ys = ys + y_off
        ax.plot(xs, ys, color=pal["bowl"], lw=1.7, zorder=3, solid_capstyle="round")

        # Simulate GD on J(u)=u^2, u in [-1,1], start u=-0.92
        u = -0.92
        pts = [u]
        for _ in range(9):
            grad = 2 * u
            u = u - eta * grad
            if abs(u) > 1.05:
                u = max(-1.05, min(1.05, u))
                pts.append(u)
                break
            pts.append(u)

        def to_xy(u):
            x = cx + u * (pw / 2 - 0.18)
            y = 0.55 + 1.55 * (u ** 2) + y_off
            return x, y

        xs_p, ys_p = zip(*[to_xy(u) for u in pts])
        ax.plot(xs_p, ys_p, color=color, lw=1.5, zorder=4, solid_capstyle="round")
        ax.scatter(xs_p, ys_p, s=18, color=color, zorder=5, edgecolors=pal["card"], linewidths=0.4)
        ax.scatter([xs_p[0]], [ys_p[0]], s=36, color=color, zorder=6, edgecolors=pal["text"], linewidths=0.5)

        ax.text(cx, base_y + ph - 0.28, title, color=pal["text"], fontsize=10.0, ha="center", va="center", fontweight="bold")
        ax.text(cx, base_y + 0.22, caption, color=pal["muted"], fontsize=8.0, ha="center", va="bottom")

    ax.text(0.25, H - 0.22, "The learning rate is the size of each step", color=pal["text"], fontsize=11.0, ha="left", va="center", fontweight="bold")
    _save(fig, f"ann-gradient-steps-{tag}.png")


def vanish(pal, tag):
    """A chain of activations: a useful slope vs a shrinking slope."""
    W, H = 7.2, 3.55
    fig, ax = _setup(W, H, pal)

    def row(y, label, slopes, title_color):
        ax.text(0.22, y + 0.42, label, color=title_color, fontsize=9.0, ha="left", va="center", fontweight="bold")
        n = len(slopes)
        xs = np.linspace(0.9, 6.85, n)
        for i, (x, s) in enumerate(zip(xs, slopes)):
            r = 0.22
            ax.add_patch(Circle((x, y), r, facecolor=pal["bowl_fill"], edgecolor=pal["bowl"], lw=1.2, zorder=3, clip_on=False))
            ax.text(x, y, f"×{s:g}" if i else "loss", color=pal["text"], fontsize=7.4, ha="center", va="center", zorder=4)
            if i < n - 1:
                x2 = xs[i + 1]
                # thinner arrow when slope is small
                lw = 1.0 + 1.4 * min(s, 1.0)
                _arrow(ax, x + r + 0.02, y, x2 - r - 0.02, y, pal["down"] if s >= 0.8 else pal["up"], lw=lw, style="-|>")

    row(2.35, "A useful slope (about 1) keeps the message", [1, 1, 1, 1], pal["down"])
    row(0.95, "A tiny slope (0.25) shrinks it at every layer", [1, 0.25, 0.25, 0.25], pal["up"])
    ax.text(0.22, H - 0.25, "Why an activation needs a useful derivative", color=pal["text"], fontsize=11.0, ha="left", va="center", fontweight="bold")
    _save(fig, f"ann-gradient-vanish-{tag}.png")


def main():
    for pal, tag in ((LIGHT, "light"), (DARK, "dark")):
        hill(pal, tag)
        steps(pal, tag)
        vanish(pal, tag)


if __name__ == "__main__":
    main()
