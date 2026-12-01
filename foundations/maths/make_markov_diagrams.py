"""Own teaching diagrams for Markov Chains: a weather state graph.

Light and dark PNG pairs. Original to the wiki.
Transition matrix P (rows = from, columns = to, order Sunny, Cloudy, Rainy):

    [[0.7, 0.2, 0.1],
     [0.3, 0.4, 0.3],
     [0.2, 0.3, 0.5]]
"""
from __future__ import annotations

import math
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

OUT = Path(__file__).resolve().parents[2] / "images" / "maths-markov-chains"
OUT.mkdir(parents=True, exist_ok=True)

LIGHT = {
    "bg": "#f7f7f8",
    "text": "#2a2a2e",
    "muted": "#5c5c66",
    "sunny": "#e8c15a",
    "sunny_ink": "#7a5a10",
    "cloudy": "#b7c4d4",
    "cloudy_ink": "#3d4e62",
    "rainy": "#6a93b8",
    "rainy_ink": "#1e3f5a",
}
DARK = {
    "bg": "#232136",
    "text": "#e0def4",
    "muted": "#908caa",
    "sunny": "#f6c177",
    "sunny_ink": "#f6c177",
    "cloudy": "#908caa",
    "cloudy_ink": "#c4c0d8",
    "rainy": "#3e8fb0",
    "rainy_ink": "#9ccfd8",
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
    fig.savefig(path, dpi=200, bbox_inches="tight", pad_inches=0.28, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("wrote", path)


def _pt_on_circle(center, r, angle_deg):
    a = math.radians(angle_deg)
    return (center[0] + r * math.cos(a), center[1] + r * math.sin(a))


def _arrow(ax, p1, p2, color, rad, lw=1.9, mutation=16):
    ax.add_patch(
        FancyArrowPatch(
            p1,
            p2,
            arrowstyle="-|>",
            mutation_scale=mutation,
            linewidth=lw,
            color=color,
            connectionstyle=f"arc3,rad={rad}",
            shrinkA=0,
            shrinkB=0,
            zorder=3,
            capstyle="round",
            clip_on=False,
        )
    )


def _label(ax, xy, text, color, pal, dx=0, dy=0):
    ax.text(
        xy[0] + dx,
        xy[1] + dy,
        text,
        ha="center",
        va="center",
        fontsize=11,
        fontweight="bold",
        color=color,
        zorder=6,
        bbox=dict(boxstyle="round,pad=0.15", facecolor=pal["bg"], edgecolor="none", alpha=0.92),
    )


def _mid_of_arc(p1, p2, rad, t=0.5):
    """Approximate a point along an arc3 curve (quadratic Bezier)."""
    x1, y1 = p1
    x2, y2 = p2
    # control point used by matplotlib arc3: offset from midpoint along the normal
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = x2 - x1, y2 - y1
    # length
    L = math.hypot(dx, dy) or 1
    # unit perpendicular (left of direction)
    nx, ny = -dy / L, dx / L
    # matplotlib's rad is "curvature": control is midpoint + rad * something
    # For FancyArrowPatch connectionstyle arc3, rad is the fraction of the
    # distance between points used as the offset of the control point.
    cx, cy = mx + rad * dy, my - rad * dx  # this matches arc3's "rad" fairly well
    # quadratic bezier at t
    def q(a, b, c):
        return (1 - t) ** 2 * a + 2 * (1 - t) * t * b + t ** 2 * c
    return (q(x1, cx, x2), q(y1, cy, y2))


def weather(pal, suffix):
    # wide canvas so two-way curves and labels never sit on top of each other
    w, h = 9.4, 8.8
    fig, ax = _setup(w, h, pal)
    r = 0.78
    nodes = {
        "Sunny":  ((2.15, 6.15), pal["sunny"], pal["sunny_ink"]),
        "Cloudy": ((7.25, 6.15), pal["cloudy"], pal["cloudy_ink"]),
        "Rainy":  ((4.70, 2.05), pal["rainy"], pal["rainy_ink"]),
    }
    for name, ((x, y), fill, ink) in nodes.items():
        ax.add_patch(
            Circle((x, y), r, facecolor=fill, edgecolor=ink, linewidth=2.2, zorder=4)
        )
        # dark text on light fills; theme text on dark rainy/cloudy in dark mode
        tcol = pal["text"]
        if suffix == "light" and name in ("Sunny", "Cloudy"):
            tcol = "#2a2a2e"
        elif suffix == "light" and name == "Rainy":
            tcol = "#f7f7f8"
        ax.text(x, y, name, ha="center", va="center", fontsize=13, fontweight="bold", color=tcol, zorder=5)

    S = nodes["Sunny"][0]
    C = nodes["Cloudy"][0]
    R = nodes["Rainy"][0]
    s_ink, c_ink, r_ink = pal["sunny_ink"], pal["cloudy_ink"], pal["rainy_ink"]

    # --- self-loops: clearly outside the triangle, big arrowheads ---
    # Sunny, west. rad > 0 keeps the bow outside (to the left).
    p1 = _pt_on_circle(S, r, 125)
    p2 = _pt_on_circle(S, r, 210)
    _arrow(ax, p1, p2, s_ink, rad=1.25, lw=1.9, mutation=18)
    _label(ax, (S[0] - 1.55, S[1] + 0.15), "0.7", s_ink, pal)

    # Cloudy, east. Travel is downward on the right, so rad < 0 bows outward.
    p1 = _pt_on_circle(C, r, 55)
    p2 = _pt_on_circle(C, r, -30)
    _arrow(ax, p1, p2, c_ink, rad=-1.25, lw=1.9, mutation=18)
    _label(ax, (C[0] + 1.55, C[1] + 0.15), "0.4", c_ink, pal)

    # Rainy, south. rad > 0 bows downward, below the node.
    p1 = _pt_on_circle(R, r, 240)
    p2 = _pt_on_circle(R, r, 300)
    _arrow(ax, p1, p2, r_ink, rad=1.25, lw=1.9, mutation=18)
    _label(ax, (R[0], R[1] - 1.38), "0.5", r_ink, pal)

    # --- Sunny <-> Cloudy: two well-separated bows, labels outside ---
    # Sunny → Cloudy (upper bow). 0.2
    p1 = _pt_on_circle(S, r, 55)
    p2 = _pt_on_circle(C, r, 125)
    _arrow(ax, p1, p2, s_ink, rad=-0.28, lw=1.9, mutation=17)
    mid = _mid_of_arc(p1, p2, -0.28, 0.5)
    _label(ax, mid, "0.2", s_ink, pal, dy=0.28)

    # Cloudy → Sunny (lower bow, still above the Rainy triangle). 0.3
    p1 = _pt_on_circle(C, r, 210)
    p2 = _pt_on_circle(S, r, 330)
    _arrow(ax, p1, p2, c_ink, rad=-0.28, lw=1.9, mutation=17)
    mid = _mid_of_arc(p1, p2, -0.28, 0.5)
    _label(ax, mid, "0.3", c_ink, pal, dy=-0.34)

    # --- Sunny <-> Rainy: both on the left, clearly separated ---
    # Sunny → Rainy, outer (left) bow. 0.1
    p1 = _pt_on_circle(S, r, 240)
    p2 = _pt_on_circle(R, r, 160)
    _arrow(ax, p1, p2, s_ink, rad=0.28, lw=1.9, mutation=17)
    mid = _mid_of_arc(p1, p2, 0.28, 0.5)
    _label(ax, mid, "0.1", s_ink, pal, dx=-0.32)

    # Rainy → Sunny, inner-left but still distinct. 0.2
    p1 = _pt_on_circle(R, r, 125)
    p2 = _pt_on_circle(S, r, 285)
    _arrow(ax, p1, p2, r_ink, rad=0.28, lw=1.9, mutation=17)
    mid = _mid_of_arc(p1, p2, 0.28, 0.5)
    _label(ax, mid, "0.2", r_ink, pal, dx=0.22, dy=0.12)

    # --- Cloudy <-> Rainy: both on the right, clearly separated ---
    # Cloudy → Rainy, outer (right) bow. 0.3
    p1 = _pt_on_circle(C, r, 300)
    p2 = _pt_on_circle(R, r, 20)
    _arrow(ax, p1, p2, c_ink, rad=-0.28, lw=1.9, mutation=17)
    mid = _mid_of_arc(p1, p2, -0.28, 0.5)
    _label(ax, mid, "0.3", c_ink, pal, dx=0.32)

    # Rainy → Cloudy, inner-right. 0.3
    p1 = _pt_on_circle(R, r, 55)
    p2 = _pt_on_circle(C, r, 255)
    _arrow(ax, p1, p2, r_ink, rad=-0.28, lw=1.9, mutation=17)
    mid = _mid_of_arc(p1, p2, -0.28, 0.5)
    _label(ax, mid, "0.3", r_ink, pal, dx=-0.22, dy=0.12)

    ax.text(
        w / 2,
        0.28,
        "Each number sits on the arrow it belongs to, in the colour of the state it leaves.",
        ha="center",
        va="center",
        fontsize=9.5,
        color=pal["muted"],
        style="italic",
    )
    _save(fig, f"weather-chain-{suffix}.png")


if __name__ == "__main__":
    weather(LIGHT, "light")
    weather(DARK, "dark")
