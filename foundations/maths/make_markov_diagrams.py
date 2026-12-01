"""Own teaching diagrams for Markov Chains: a weather state graph.

Light and dark PNG pairs. Original to the wiki.
"""
from __future__ import annotations

import math
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Arc

OUT = Path(__file__).resolve().parents[2] / "images" / "maths-markov-chains"
OUT.mkdir(parents=True, exist_ok=True)

LIGHT = {
    "bg": "#f7f7f8",
    "text": "#2a2a2e",
    "muted": "#5c5c66",
    "sunny": "#e8c15a",
    "sunny_edge": "#b08920",
    "cloud": "#b7c4d4",
    "cloud_edge": "#6b7c90",
    "rain": "#6a93b8",
    "rain_edge": "#3b5e7c",
    "arrow": "#4a4a52",
}
DARK = {
    "bg": "#232136",
    "text": "#e0def4",
    "muted": "#908caa",
    "sunny": "#f6c177",
    "sunny_edge": "#ea9d34",
    "cloud": "#6e6a86",
    "cloud_edge": "#908caa",
    "rain": "#3e8fb0",
    "rain_edge": "#9ccfd8",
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


def _arrow(ax, p1, p2, color, lw=1.5, rad=0.0, shrink=18, mutation=12):
    ax.add_patch(
        FancyArrowPatch(
            p1,
            p2,
            arrowstyle="-|>",
            mutation_scale=mutation,
            linewidth=lw,
            color=color,
            connectionstyle=f"arc3,rad={rad}",
            shrinkA=shrink,
            shrinkB=shrink,
            zorder=3,
            clip_on=False,
        )
    )


def _self_loop(ax, xy, r, direction, color, label, pal):
    """A visible loop sitting clearly outside the node.

    direction: 'nw', 'ne', 'south'
    """
    x, y = xy
    if direction == "nw":
        cx, cy = x - 0.72, y + 0.72
        theta1, theta2 = -40, 220
        lx, ly = cx - 0.42, cy + 0.42
        # arrowhead at the end of the arc
        end_ang = math.radians(theta1)
    elif direction == "ne":
        cx, cy = x + 0.72, y + 0.72
        theta1, theta2 = -40, 220
        # flip: start from the right
        theta1, theta2 = -40 + 80, 220 + 80  # will refine
        theta1, theta2 = 140, 400  # 140 to 40+360
        lx, ly = cx + 0.42, cy + 0.42
        end_ang = math.radians(40)
    else:  # south, slightly to the right so it does not sit on a caption
        cx, cy = x + 0.85, y - 0.55
        theta1, theta2 = 110, 430
        lx, ly = cx + 0.55, cy - 0.15
        end_ang = math.radians(70)

    loop_r = 0.42
    ax.add_patch(
        Arc(
            (cx, cy),
            2 * loop_r,
            2 * loop_r,
            angle=0,
            theta1=theta1,
            theta2=theta2,
            color=color,
            linewidth=1.5,
            zorder=3,
        )
    )
    # arrowhead
    if direction == "nw":
        ang = math.radians(-25)
        hx = cx + loop_r * math.cos(ang)
        hy = cy + loop_r * math.sin(ang)
        ax.annotate(
            "",
            xy=(hx, hy),
            xytext=(hx + 0.08 * math.sin(ang), hy - 0.08 * math.cos(ang)),
            arrowprops=dict(arrowstyle="-|>", color=color, lw=1.2),
            zorder=4,
        )
    elif direction == "ne":
        ang = math.radians(205)
        hx = cx + loop_r * math.cos(ang)
        hy = cy + loop_r * math.sin(ang)
        ax.annotate(
            "",
            xy=(hx, hy),
            xytext=(hx + 0.08 * math.sin(ang), hy - 0.08 * math.cos(ang)),
            arrowprops=dict(arrowstyle="-|>", color=color, lw=1.2),
            zorder=4,
        )
    else:
        ang = math.radians(100)
        hx = cx + loop_r * math.cos(ang)
        hy = cy + loop_r * math.sin(ang)
        ax.annotate(
            "",
            xy=(hx, hy),
            xytext=(hx + 0.08 * math.sin(ang), hy - 0.08 * math.cos(ang)),
            arrowprops=dict(arrowstyle="-|>", color=color, lw=1.2),
            zorder=4,
        )
    ax.text(lx, ly, label, ha="center", va="center", fontsize=9, color=pal["text"], zorder=6)


def weather(pal, suffix):
    w, h = 7.4, 6.1
    fig, ax = _setup(w, h, pal)
    r = 0.66
    nodes = {
        "Sunny": ((1.85, 4.15), pal["sunny"], pal["sunny_edge"]),
        "Cloudy": ((5.55, 4.15), pal["cloud"], pal["cloud_edge"]),
        "Rainy": ((3.70, 1.85), pal["rain"], pal["rain_edge"]),
    }
    for name, ((x, y), fill, edge) in nodes.items():
        ax.add_patch(Circle((x, y), r, facecolor=fill, edgecolor=edge, linewidth=1.8, zorder=4))
        ax.text(x, y, name, ha="center", va="center", fontsize=11, color=pal["text"], fontweight="bold", zorder=5)

    S, C, R = nodes["Sunny"][0], nodes["Cloudy"][0], nodes["Rainy"][0]
    col = pal["arrow"]

    _self_loop(ax, S, r, "nw", col, "0.7", pal)
    _self_loop(ax, C, r, "ne", col, "0.4", pal)
    _self_loop(ax, R, r, "south", col, "0.5", pal)

    # Sunny <-> Cloudy
    _arrow(ax, S, C, col, rad=-0.22, shrink=22)
    ax.text(3.70, 4.95, "0.2", ha="center", va="center", fontsize=9, color=pal["text"])
    _arrow(ax, C, S, col, rad=-0.22, shrink=22)
    ax.text(3.70, 3.32, "0.3", ha="center", va="center", fontsize=9, color=pal["text"])

    # Sunny <-> Rainy: labels sit on the outside of each curve
    _arrow(ax, S, R, col, rad=0.22, shrink=22)
    ax.text(2.05, 2.85, "0.1", ha="center", va="center", fontsize=9, color=pal["text"])
    _arrow(ax, R, S, col, rad=0.22, shrink=22)
    ax.text(3.15, 3.15, "0.2", ha="center", va="center", fontsize=9, color=pal["text"])

    # Cloudy <-> Rainy
    _arrow(ax, C, R, col, rad=-0.22, shrink=22)
    ax.text(5.35, 2.85, "0.3", ha="center", va="center", fontsize=9, color=pal["text"])
    _arrow(ax, R, C, col, rad=-0.22, shrink=22)
    ax.text(4.25, 3.15, "0.3", ha="center", va="center", fontsize=9, color=pal["text"])

    ax.text(
        w / 2,
        0.32,
        "Tomorrow’s weather depends on today, not on last Tuesday.",
        ha="center",
        va="center",
        fontsize=9,
        color=pal["muted"],
        style="italic",
    )
    _save(fig, f"weather-chain-{suffix}.png")


if __name__ == "__main__":
    weather(LIGHT, "light")
    weather(DARK, "dark")
