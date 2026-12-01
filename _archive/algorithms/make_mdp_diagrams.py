"""Own teaching diagrams for the classroom MDP (same board as the @mathemetica video).

Light and dark PNG pairs. Original drawing; not a screenshot of the video.
"""
from __future__ import annotations

import math
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, FancyArrowPatch

OUT = Path(__file__).resolve().parents[1] / "images" / "algorithms"
OUT.mkdir(parents=True, exist_ok=True)

LIGHT = {
    "bg": "#f7f7f8",
    "text": "#2a2a2e",
    "muted": "#5c5c66",
    "node": "#d7e6df",
    "node_edge": "#3d6b4f",
    "chance": "#efe2c8",
    "chance_edge": "#8a4b2f",
    "exit": "#d9e3f0",
    "exit_edge": "#3b6d8c",
    "action": "#4a4a52",
    "policy": "#2f6b45",
    "chance_arr": "#6b4ea0",
}
DARK = {
    "bg": "#232136",
    "text": "#e0def4",
    "muted": "#908caa",
    "node": "#2d3a34",
    "node_edge": "#9ece6a",
    "chance": "#3a3228",
    "chance_edge": "#f6c177",
    "exit": "#2d3a4a",
    "exit_edge": "#9ccfd8",
    "action": "#908caa",
    "policy": "#9ece6a",
    "chance_arr": "#c4a7e1",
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
    fig.savefig(path, dpi=200, bbox_inches="tight", pad_inches=0.22, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("wrote", path)


def _arrow(ax, p1, p2, color, lw=1.4, rad=0.0, shrink=20, mutation=11):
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


def _self_loop(ax, xy, direction, color, label, pal):
    x, y = xy
    loop_r = 0.40
    if direction == "west":
        cx, cy = x - 0.95, y
        theta1, theta2 = -50, 230
        lx, ly = cx - 0.55, cy
        head_ang = math.radians(-35)
    elif direction == "south-west":
        cx, cy = x - 0.95, y - 0.35
        theta1, theta2 = -10, 260
        lx, ly = cx - 0.55, cy - 0.15
        head_ang = math.radians(5)
    else:
        raise ValueError(direction)
    ax.add_patch(
        Arc((cx, cy), 2 * loop_r, 2 * loop_r, angle=0, theta1=theta1, theta2=theta2, color=color, linewidth=1.6, zorder=3)
    )
    hx = cx + loop_r * math.cos(head_ang)
    hy = cy + loop_r * math.sin(head_ang)
    ax.annotate(
        "",
        xy=(hx, hy),
        xytext=(hx + 0.07 * math.sin(head_ang), hy - 0.07 * math.cos(head_ang)),
        arrowprops=dict(arrowstyle="-|>", color=color, lw=1.2),
        zorder=4,
    )
    ax.text(lx, ly, label, ha="center", va="center", fontsize=8.5, color=color, fontweight="bold", zorder=6)


def mdp(pal, suffix):
    w, h = 8.2, 9.1
    fig, ax = _setup(w, h, pal)
    r = 0.74
    nodes = {
        1: ((2.25, 7.15), "Start  1", pal["node"], pal["node_edge"]),
        2: ((5.95, 7.15), "2", pal["node"], pal["node_edge"]),
        4: ((2.25, 4.15), "4  chance", pal["chance"], pal["chance_edge"]),
        3: ((5.95, 4.15), "3", pal["node"], pal["node_edge"]),
        5: ((4.10, 1.70), "Exit  5", pal["exit"], pal["exit_edge"]),
    }
    for _, ((x, y), label, fill, edge) in nodes.items():
        ax.add_patch(Circle((x, y), r, facecolor=fill, edgecolor=edge, linewidth=1.8, zorder=4))
        ax.text(x, y, label, ha="center", va="center", fontsize=10, color=pal["text"], fontweight="bold", zorder=5)

    P = {k: v[0] for k, v in nodes.items()}
    pol, act, ch = pal["policy"], pal["action"], pal["chance_arr"]

    # 1 <-> 2
    _arrow(ax, P[1], P[2], act, rad=-0.16, shrink=23)
    ax.text(4.10, 7.95, "Move to 2\nR = −5", ha="center", va="center", fontsize=7.5, color=pal["text"], linespacing=1.15)
    _arrow(ax, P[2], P[1], act, rad=-0.16, shrink=23)
    ax.text(4.10, 6.35, "Move to 1\nR = −10", ha="center", va="center", fontsize=7.5, color=pal["text"], linespacing=1.15)

    # policy 1 -> 4 and 2 -> 3
    _arrow(ax, P[1], P[4], pol, lw=2.0, rad=0.0, shrink=23)
    ax.text(1.15, 5.85, "Move to 4\nR = −2", ha="center", va="center", fontsize=7.5, color=pol, fontweight="bold", linespacing=1.15)
    _arrow(ax, P[2], P[3], pol, lw=2.0, rad=0.0, shrink=23)
    ax.text(6.95, 5.85, "Move to 3\nR = −1", ha="center", va="center", fontsize=7.5, color=pol, fontweight="bold", linespacing=1.15)

    # unused 3 -> 2 (curve on the outside) and 3 -> 4
    _arrow(ax, P[3], P[2], act, rad=-0.28, shrink=23)
    ax.text(7.15, 5.35, "Move to 2\nR = −5", ha="left", va="center", fontsize=7.5, color=pal["text"], linespacing=1.15)
    _arrow(ax, P[3], P[4], act, rad=0.0, shrink=23)
    ax.text(4.10, 4.62, "Move to 4   R = −5", ha="center", va="center", fontsize=7.5, color=pal["text"])

    # policy 3 -> 5
    _arrow(ax, P[3], P[5], pol, lw=2.0, rad=0.08, shrink=23)
    ax.text(5.70, 2.75, "Move to 5\nR = 0", ha="center", va="center", fontsize=7.5, color=pol, fontweight="bold", linespacing=1.15)

    # chance from 4
    _arrow(ax, P[4], P[1], ch, lw=1.7, rad=0.28, shrink=23)
    ax.text(1.15, 5.35, "0.1", ha="center", va="center", fontsize=8.5, color=ch, fontweight="bold")
    _arrow(ax, P[4], P[3], ch, lw=1.7, rad=-0.20, shrink=23)
    ax.text(4.10, 3.62, "0.4", ha="center", va="center", fontsize=8.5, color=ch, fontweight="bold")
    _self_loop(ax, P[4], "west", ch, "0.5", pal)

    # Exit absorbing loop, to the left, well above the caption
    _self_loop(ax, P[5], "south-west", ch, "1", pal)

    ax.text(w / 2, 8.72, "A small Markov decision process", ha="center", va="center", fontsize=12, color=pal["text"], fontweight="bold")
    ax.text(
        w / 2,
        8.32,
        "Green arrows: a good policy once the values have settled.  Purple: chance.",
        ha="center",
        va="center",
        fontsize=8,
        color=pal["muted"],
    )
    ax.text(
        w / 2,
        0.32,
        "State 4 is pure chance: back to Start (0.1), on to 3 (0.4), or stay (0.5).  γ = 0.9",
        ha="center",
        va="center",
        fontsize=8,
        color=pal["muted"],
    )
    _save(fig, f"algo-mdp-board-{suffix}.png")


if __name__ == "__main__":
    mdp(LIGHT, "light")
    mdp(DARK, "dark")
