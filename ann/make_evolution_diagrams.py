"""Own teaching diagrams for Evolution of Neural Networks.

Light and dark PNG pairs, drawn to match the distillation / DL-0002 palette.
Original to the wiki; not copied from any book or blog figure.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, FancyBboxPatch, FancyArrowPatch, Rectangle
from matplotlib.collections import PatchCollection

OUT = Path(__file__).resolve().parents[1] / "images" / "ann"
OUT.mkdir(parents=True, exist_ok=True)

LIGHT = {
    "bg": "#f7f7f8",
    "text": "#2a2a2e",
    "muted": "#5c5c66",
    "card": "#ffffff",
    "edge": "#d0d0d6",
    "teacher": "#3b6d8c",
    "teacher_fill": "#e8f1f6",
    "student": "#3d6b4f",
    "student_fill": "#e7f3ea",
    "accent": "#8a4b2f",
    "accent_fill": "#f6eee8",
    "soft": "#5b4a8a",
    "soft_fill": "#efeaf8",
    "arrow": "#4a4a52",
    "zero": "#8a4b2f",
    "one": "#3b6d8c",
}
DARK = {
    "bg": "#232136",
    "text": "#e0def4",
    "muted": "#908caa",
    "card": "#2a273f",
    "edge": "#393552",
    "teacher": "#9ccfd8",
    "teacher_fill": "#2d3a4a",
    "student": "#9ece6a",
    "student_fill": "#2a3a2e",
    "accent": "#ebbcba",
    "accent_fill": "#3a2e32",
    "soft": "#c4a7e1",
    "soft_fill": "#352c45",
    "arrow": "#908caa",
    "zero": "#ebbcba",
    "one": "#9ccfd8",
}


def _setup(w, h, pal):
    """Coordinate units are inches, matching figsize, so aspect is equal."""
    fig, ax = plt.subplots(figsize=(w, h), dpi=200)
    fig.patch.set_facecolor(pal["bg"])
    ax.set_facecolor(pal["bg"])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def _box(ax, x, y, w, h, pal, fill="card", edge=None, lw=1.2, r=0.08):
    p = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0.02,rounding_size={r}",
        facecolor=pal[fill] if fill in pal else fill,
        edgecolor=pal[edge] if edge in pal else (edge or pal["edge"]),
        linewidth=lw,
        zorder=2,
        clip_on=False,
    )
    ax.add_patch(p)
    return p


def _arrow(ax, x1, y1, x2, y2, pal, color=None, lw=1.25):
    ax.add_patch(
        FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            arrowstyle="-|>,head_width=1.8,head_length=2.2",
            mutation_scale=7,
            linewidth=lw,
            color=color or pal["arrow"],
            shrinkA=0,
            shrinkB=1.5,
            zorder=3,
            clip_on=False,
        )
    )


def _text(ax, x, y, s, pal, size=10, weight="regular", color="text", ha="center", va="center", **kw):
    return ax.text(
        x,
        y,
        s,
        fontsize=size,
        fontweight=weight,
        color=pal[color] if color in pal else color,
        ha=ha,
        va=va,
        fontfamily="DejaVu Sans",
        linespacing=1.25,
        zorder=4,
        **kw,
    )


def save(fig, stem, theme):
    path = OUT / f"{stem}-{theme}.png"
    fig.savefig(path, facecolor=fig.get_facecolor(), bbox_inches="tight", pad_inches=0.24)
    plt.close(fig)
    print("wrote", path, path.stat().st_size)


EVENTS = [
    ("1943", "A logical\nneuron", "McCulloch–Pitts"),
    ("1958", "The perceptron\nlearns", "Rosenblatt"),
    ("1969", "XOR, and a\nwinter", "Minsky & Papert"),
    ("1986", "Backprop, and\nhidden layers", "Rumelhart, Hinton,\nWilliams"),
    ("1989", "CNNs for\npictures", "LeNet"),
    ("1997", "LSTM for\nsequences", "Hochreiter &\nSchmidhuber"),
    ("2012", "Deep learning\nreturns", "AlexNet"),
    ("2017", "ResNet, then\nthe Transformer", "a hand-off"),
]


def timeline(pal, theme):
    W, H = 12.6, 7.35
    fig, ax = _setup(W, H, pal)
    _text(ax, W / 2, 6.98, "Evolution of neural networks", pal, size=14, weight="bold")
    _text(
        ax,
        W / 2,
        6.58,
        "Each step is there because the previous design hit a wall.",
        pal,
        size=9,
        color="muted",
    )

    xs = [1.55, 4.70, 7.85, 11.00]
    y_top, y_bot = 4.30, 2.20
    mid = (y_top + y_bot) / 2
    r = 0.28
    card_w, card_h, gap = 2.55, 1.22, 0.52

    ax.plot([xs[0], xs[-1]], [y_top, y_top], color=pal["edge"], lw=2.0, solid_capstyle="round", zorder=1, clip_on=False)
    ax.plot([xs[-1], xs[-1], xs[0], xs[0]], [y_top, mid, mid, y_bot], color=pal["edge"], lw=2.0, solid_capstyle="round", zorder=1, clip_on=False)
    ax.plot([xs[0], xs[-1]], [y_bot, y_bot], color=pal["edge"], lw=2.0, solid_capstyle="round", zorder=1, clip_on=False)

    fills = ["teacher_fill", "student_fill", "accent_fill", "soft_fill"]
    edges = ["teacher", "student", "accent", "soft"]

    for i, ev in enumerate(EVENTS):
        year, title, credit = ev
        x = xs[i % 4]
        y = y_top if i < 4 else y_bot
        fill, edge = fills[i % 4], edges[i % 4]
        ax.add_patch(Circle((x, y), r, facecolor=pal[fill], edgecolor=pal[edge], linewidth=1.7, zorder=3, clip_on=False))
        _text(ax, x, y, year, pal, size=7.2, weight="bold", color=edge)

        if i < 4:
            cy = y + gap
            _box(ax, x - card_w / 2, cy, card_w, card_h, pal, fill="card", edge=edge, lw=1.15)
            _text(ax, x, cy + card_h * 0.68, title, pal, size=8.4, weight="bold")
            _text(ax, x, cy + card_h * 0.24, credit, pal, size=7.0, color="muted")
        else:
            cy = y - gap - card_h
            _box(ax, x - card_w / 2, cy, card_w, card_h, pal, fill="card", edge=edge, lw=1.15)
            _text(ax, x, cy + card_h * 0.68, title, pal, size=8.4, weight="bold")
            _text(ax, x, cy + card_h * 0.24, credit, pal, size=7.0, color="muted")

    save(fig, "ann-evolution-timeline", theme)


XOR_PTS = [((0, 0), 0), ((0, 1), 1), ((1, 0), 1), ((1, 1), 0)]


def _xor_panel(ax, pal, title, title_color, kind):
    ax.set_facecolor(pal["card"])
    for spine in ax.spines.values():
        spine.set_color(pal["edge"])
        spine.set_linewidth(1.0)
    ax.set_xlim(-0.25, 1.35)
    ax.set_ylim(-0.25, 1.35)
    ax.set_aspect("equal")
    ax.tick_params(colors=pal["muted"], labelsize=7.5, length=0)
    ax.set_xticks([0, 1])
    ax.set_yticks([0, 1])
    ax.set_xlabel(r"$x_1$", fontsize=8.5, color=pal["muted"], labelpad=1)
    ax.set_ylabel(r"$x_2$", fontsize=8.5, color=pal["muted"], labelpad=1)
    ax.xaxis.label.set_color(pal["muted"])
    ax.yaxis.label.set_color(pal["muted"])
    ax.set_title(title, fontsize=11, fontweight="bold", color=pal[title_color], pad=8, fontfamily="DejaVu Sans")

    if kind == "line":
        xs = np.array([-0.15, 1.25])
        ys = 0.72 - xs
        ax.plot(xs, ys, color=pal["accent"], lw=1.8, ls="--", zorder=3)
    else:
        # band between x1+x2 = 0.5 and 1.5, clipped to the view
        xx = np.linspace(-0.25, 1.35, 200)
        yy0 = 0.5 - xx
        yy1 = 1.5 - xx
        ax.fill_between(xx, yy0, yy1, color=pal["student_fill"], alpha=0.95, zorder=1, linewidth=0)
        ax.plot(xx, yy0, color=pal["student"], lw=1.5, zorder=3)
        ax.plot(xx, yy1, color=pal["student"], lw=1.5, zorder=3)

    for (x, y), lab in XOR_PTS:
        if lab == 0:
            ax.plot(
                x, y, "o", markersize=11,
                markerfacecolor=pal["accent_fill"],
                markeredgecolor=pal["zero"],
                markeredgewidth=1.7, zorder=5,
            )
            ax.text(x + 0.08, y - 0.10, "0", color=pal["zero"], fontsize=8, ha="left", va="top", fontfamily="DejaVu Sans", zorder=6)
        else:
            ax.plot(
                x, y, "s", markersize=10,
                markerfacecolor=pal["teacher_fill"],
                markeredgecolor=pal["one"],
                markeredgewidth=1.7, zorder=5,
            )
            ax.text(x + 0.08, y + 0.10, "1", color=pal["one"], fontsize=8, ha="left", va="bottom", fontfamily="DejaVu Sans", zorder=6)


def xor_picture(pal, theme):
    fig = plt.figure(figsize=(12.2, 6.55), dpi=200)
    fig.patch.set_facecolor(pal["bg"])
    fig.text(
        0.5, 0.965, "Why a straight fence cannot do XOR",
        ha="center", va="center", fontsize=14, fontweight="bold",
        color=pal["text"], fontfamily="DejaVu Sans",
    )
    fig.text(
        0.5, 0.918,
        "Same four points. A perceptron can only draw one line. A hidden layer can bend the boundary.",
        ha="center", va="center", fontsize=9, color=pal["muted"], fontfamily="DejaVu Sans",
    )

    ax1 = fig.add_axes([0.07, 0.15, 0.40, 0.66])
    ax2 = fig.add_axes([0.55, 0.15, 0.40, 0.66])
    _xor_panel(ax1, pal, "A perceptron", "accent", "line")
    _xor_panel(ax2, pal, "A network with a hidden layer", "student", "band")

    fig.text(
        0.27, 0.052,
        "No straight line puts both 1s on one side\nand both 0s on the other.",
        ha="center", va="center", fontsize=8.2, color=pal["muted"], fontfamily="DejaVu Sans",
        linespacing=1.3,
    )
    fig.text(
        0.75, 0.052,
        "Two hidden lines, then a combination:\nthe 1s sit in the band, the 0s sit outside.",
        ha="center", va="center", fontsize=8.2, color=pal["muted"], fontfamily="DejaVu Sans",
        linespacing=1.3,
    )
    save(fig, "ann-evolution-xor", theme)


WALLS = [
    ("No way to learn\nthe weights", "The perceptron\nrule (1958)", "teacher"),
    ("A line cannot\ndo XOR", "Hidden layers and\nbackprop (1986)", "student"),
    ("Images have too\nmany weights", "Convolution and\nweight sharing", "accent"),
    ("Sequences forget\nwhat they just read", "LSTM memory\ncells (1997)", "soft"),
    ("Deep nets will\nnot train well", "ReLU, dropout,\nbatch norm, ResNet", "teacher"),
    ("A slow queue, and\none sticky-note memory", "Attention, then the\nTransformer (2017)", "student"),
]


def walls_chain(pal, theme):
    W, H = 12.6, 6.70
    fig, ax = _setup(W, H, pal)
    _text(ax, W / 2, 6.40, "A wall, then a fix, then a new wall", pal, size=14, weight="bold")
    _text(
        ax,
        W / 2,
        6.04,
        "The story is not a list of inventions. Each fix leaves a new limitation, which the next idea has to face.",
        pal,
        size=9,
        color="muted",
    )

    # 2 x 3 cards. Each card is wall stacked on fix, with a tiny chevron between.
    card_w, wall_h, fix_h, gap_v = 3.55, 1.15, 1.05, 0.0
    xs = [0.70, 4.52, 8.34]
    ys = [3.40, 0.48]  # bottom of each row's card stack

    centers = []
    for i, (wall, fix, tone) in enumerate(WALLS):
        row, col = divmod(i, 3)
        x = xs[col]
        y = ys[row]
        # fix at the bottom, wall on top
        _box(ax, x, y, card_w, fix_h, pal, fill=f"{tone}_fill", edge=tone, lw=1.3)
        _text(ax, x + card_w / 2, y + fix_h - 0.22, "Fix", pal, size=6.8, weight="bold", color=tone)
        _text(ax, x + card_w / 2, y + 0.42, fix, pal, size=8.0)

        _box(ax, x, y + fix_h + 0.08, card_w, wall_h, pal, fill="accent_fill", edge="accent", lw=1.15)
        _text(ax, x + card_w / 2, y + fix_h + 0.08 + wall_h - 0.22, "Wall", pal, size=6.8, weight="bold", color="accent")
        _text(ax, x + card_w / 2, y + fix_h + 0.08 + 0.48, wall, pal, size=8.0)

        cx = x + card_w / 2
        top = y + fix_h + 0.08 + wall_h
        bot = y
        centers.append((cx, top, bot, x, y))

        # small chevron between wall and fix, inside the 0.08 gap — skip, the gap is enough

    # right arrows between columns, mid-height of each row
    for row in range(2):
        for col in range(2):
            i = row * 3 + col
            x1 = centers[i][0] + card_w / 2 + 0.06
            x2 = centers[i + 1][0] - card_w / 2 - 0.06
            mid_y = (centers[i][1] + centers[i][2]) / 2
            _arrow(ax, x1, mid_y, x2, mid_y, pal)

    # Wrap from card 3 (top right) to card 4 (bottom left):
    # out to the right margin, down into the gap, across to the left, into card 4.
    c0 = centers[2]
    c1 = centers[3]
    y0 = (c0[1] + c0[2]) / 2
    y1 = (c1[1] + c1[2]) / 2
    gap_y = (c0[2] + c1[1]) / 2
    x_right = W - 0.22
    x_left = 0.28
    ax.plot(
        [c0[0] + card_w / 2 + 0.02, x_right, x_right, x_left, x_left],
        [y0, y0, gap_y, gap_y, y1],
        color=pal["arrow"],
        lw=1.25,
        zorder=3,
        solid_capstyle="round",
        solid_joinstyle="round",
    )
    _arrow(ax, x_left, y1, c1[3] - 0.02, y1, pal)

    save(fig, "ann-evolution-walls", theme)


if __name__ == "__main__":
    for pal, theme in ((LIGHT, "light"), (DARK, "dark")):
        timeline(pal, theme)
        xor_picture(pal, theme)
        walls_chain(pal, theme)
