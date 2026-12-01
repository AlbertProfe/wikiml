"""Own teaching diagrams for Evolution of LLM Architecture.

Light and dark PNG pairs, in the same palette as the ANN flagship
and the distillation diagrams. Original to the wiki; not copied from
Outcome School or any paper figure.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle

OUT = Path(__file__).resolve().parents[1] / "images" / "generative"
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
    "off": "#b8b8c0",
    "off_fill": "#ececee",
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
    "off": "#6e6a86",
    "off_fill": "#2a2838",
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


def _box(ax, x, y, w, h, pal, fill="card", edge=None, lw=1.15, r=0.08):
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
        x, y, s,
        fontsize=size, fontweight=weight,
        color=pal[color] if color in pal else color,
        ha=ha, va=va, fontfamily="DejaVu Sans",
        linespacing=1.25, zorder=4, **kw,
    )


def save(fig, stem, theme):
    path = OUT / f"{stem}-{theme}.png"
    fig.savefig(path, facecolor=fig.get_facecolor(), bbox_inches="tight", pad_inches=0.24)
    plt.close(fig)
    print("wrote", path, path.stat().st_size)


EVENTS = [
    ("2017", "The\nTransformer", "encoder–decoder"),
    ("2018–20", "Three families", "BERT, GPT, T5"),
    ("2020", "Scaling", "GPT-3, Kaplan"),
    ("2022", "More data", "Chinchilla"),
    ("2023", "The LLaMA\nrecipe", "a modern block"),
    ("2023–24", "Mixture of\nExperts", "Switch, Mixtral"),
    ("2023", "Other shapes", "Mamba, hybrids"),
    ("now", "Reasoning", "a hand-off"),
]


def timeline(pal, theme):
    W, H = 12.6, 7.35
    fig, ax = _setup(W, H, pal)
    _text(ax, W / 2, 6.98, "Evolution of LLM architecture", pal, size=14, weight="bold")
    _text(
        ax, W / 2, 6.58,
        "Each step is there because the previous design hit a wall.",
        pal, size=9, color="muted",
    )

    xs = [1.55, 4.70, 7.85, 11.00]
    y_top, y_bot = 4.30, 2.20
    mid = (y_top + y_bot) / 2
    r = 0.28
    card_w, card_h, gap = 2.55, 1.22, 0.52

    ax.plot([xs[0], xs[-1]], [y_top, y_top], color=pal["edge"], lw=2.0, solid_capstyle="round", zorder=1, clip_on=False)
    ax.plot(
        [xs[-1], xs[-1], xs[0], xs[0]],
        [y_top, mid, mid, y_bot],
        color=pal["edge"], lw=2.0, solid_capstyle="round", zorder=1, clip_on=False,
    )
    ax.plot([xs[0], xs[-1]], [y_bot, y_bot], color=pal["edge"], lw=2.0, solid_capstyle="round", zorder=1, clip_on=False)

    fills = ["teacher_fill", "student_fill", "accent_fill", "soft_fill"]
    edges = ["teacher", "student", "accent", "soft"]

    for i, ev in enumerate(EVENTS):
        year, title, credit = ev
        x = xs[i % 4]
        y = y_top if i < 4 else y_bot
        fill, edge = fills[i % 4], edges[i % 4]
        ax.add_patch(Circle((x, y), r, facecolor=pal[fill], edgecolor=pal[edge], linewidth=1.7, zorder=3, clip_on=False))
        _text(ax, x, y, year, pal, size=6.6 if "–" in year or len(year) > 4 else 7.2, weight="bold", color=edge)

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

    save(fig, "ll-evolution-timeline", theme)


def families(pal, theme):
    W, H = 12.4, 6.15
    fig, ax = _setup(W, H, pal)
    _text(ax, W / 2, 5.82, "One Transformer, three families", pal, size=14, weight="bold")
    _text(
        ax, W / 2, 5.46,
        "The 2017 paper is an encoder–decoder. The years that followed split that shape three ways.",
        pal, size=9, color="muted",
    )

    # parent
    _box(ax, 3.85, 4.15, 4.70, 0.98, pal, fill="teacher_fill", edge="teacher", lw=1.4)
    _text(ax, 6.20, 4.78, "2017 Transformer", pal, size=11, weight="bold", color="teacher")
    _text(ax, 6.20, 4.40, "encoder + decoder, built for translation", pal, size=8, color="muted")

    kids = [
        (0.40, "Encoder-only", "BERT, 2018", "Read both ways.\nGood at understanding.\nDoes not write a story.", "accent"),
        (4.45, "Decoder-only", "GPT, 2018", "Write the next token.\nToday's chat models\nlive here.", "student"),
        (8.50, "Encoder–decoder", "T5, 2019", "Read, then write.\nText-to-text:\none stack, many tasks.", "soft"),
    ]
    centers = [x + 1.75 for x, *_ in kids]
    rail_y = 3.78
    child_top = 3.22
    # a proper fork: down from the parent, across, then down into each child
    ax.plot([6.20, 6.20], [4.15, rail_y], color=pal["arrow"], lw=1.25, zorder=3, solid_capstyle="round")
    ax.plot([centers[0], centers[-1]], [rail_y, rail_y], color=pal["arrow"], lw=1.25, zorder=3, solid_capstyle="round")
    for (x, title, credit, blurb, tone), cx in zip(kids, centers):
        _arrow(ax, cx, rail_y, cx, child_top + 0.04, pal, color=pal[tone], lw=1.2)
        _box(ax, x, 0.45, 3.50, 2.77, pal, fill=f"{tone}_fill", edge=tone, lw=1.35)
        _text(ax, cx, 2.82, title, pal, size=10.5, weight="bold", color=tone)
        _text(ax, cx, 2.40, credit, pal, size=8.0, color="muted")
        _text(ax, cx, 1.40, blurb, pal, size=8.2)

    save(fig, "ll-evolution-families", theme)


def block_compare(pal, theme):
    W, H = 12.4, 6.95
    fig, ax = _setup(W, H, pal)
    _text(ax, W / 2, 6.62, "A decoder block: 2017, and a modern one", pal, size=14, weight="bold")
    _text(
        ax, W / 2, 6.26,
        "The same two steps — look, then think — with a different norm, a different position signal, and fewer KV heads.",
        pal, size=9, color="muted",
    )

    def stack(x, title, tone, note, rows, footer):
        _box(ax, x, 5.42, 5.20, 0.56, pal, fill=f"{tone}_fill", edge=tone, lw=1.35)
        _text(ax, x + 2.60, 5.70, title, pal, size=11, weight="bold", color=tone)
        _text(ax, x + 2.60, 5.16, note, pal, size=7.8, color="muted")
        y = 4.92
        h = 0.72
        gap = 0.10
        for label, fill in rows:
            y -= h + gap
            _box(ax, x + 0.25, y, 4.70, h, pal, fill=fill, edge=tone if fill != "card" else "edge", lw=1.05)
            _text(ax, x + 2.60, y + h / 2, label, pal, size=8.6)
        _text(ax, x + 2.60, 0.48, footer, pal, size=7.6, color="muted")

    stack(
        0.55,
        "2017 (the paper)",
        "accent",
        "Positions: a sinusoidal pattern, added once at the input.",
        [
            ("Masked multi-head attention", "accent_fill"),
            ("Residual, then LayerNorm  (post-norm)", "card"),
            ("Feed-forward net  (ReLU)", "card"),
            ("Residual, then LayerNorm  (post-norm)", "card"),
        ],
        "One KV head for every query head.",
    )
    stack(
        6.65,
        "A modern decoder (LLaMA-style)",
        "student",
        "Positions: RoPE, applied to the queries and keys.",
        [
            ("RMSNorm, then grouped-query attention", "student_fill"),
            ("Residual add", "card"),
            ("RMSNorm, then a SwiGLU feed-forward", "card"),
            ("Residual add", "card"),
        ],
        "Fewer KV heads shrink the cache. The look-then-think shape stays.",
    )

    save(fig, "ll-evolution-block", theme)


def moe_picture(pal, theme):
    W, H = 12.4, 6.30
    fig, ax = _setup(W, H, pal)
    _text(ax, W / 2, 5.95, "Dense versus Mixture of Experts", pal, size=14, weight="bold")
    _text(
        ax, W / 2, 5.58,
        "The attention stays shared. The feed-forward step is either one big network, or a router plus many experts.",
        pal, size=9, color="muted",
    )

    # left: dense
    _box(ax, 0.35, 0.45, 5.55, 4.70, pal, fill="card", edge="edge", lw=1.15)
    _text(ax, 3.12, 4.80, "Dense", pal, size=12, weight="bold", color="accent")
    _text(ax, 3.12, 4.45, "every token uses every weight", pal, size=8, color="muted")
    _box(ax, 1.15, 3.45, 3.95, 0.70, pal, fill="teacher_fill", edge="teacher", lw=1.2)
    _text(ax, 3.12, 3.80, "Shared attention", pal, size=9.5, weight="bold", color="teacher")
    _arrow(ax, 3.12, 3.42, 3.12, 3.08, pal)
    _box(ax, 1.15, 1.70, 3.95, 1.25, pal, fill="accent_fill", edge="accent", lw=1.25)
    _text(ax, 3.12, 2.45, "One feed-forward net", pal, size=9.5, weight="bold", color="accent")
    _text(ax, 3.12, 2.05, "all parameters are active", pal, size=8, color="muted")
    _text(ax, 3.12, 0.85, "Doubling the model\ndoubles the work per token.", pal, size=8, color="muted")

    # right: MoE
    _box(ax, 6.50, 0.45, 5.55, 4.70, pal, fill="card", edge="edge", lw=1.15)
    _text(ax, 9.27, 4.80, "Mixture of Experts", pal, size=12, weight="bold", color="student")
    _text(ax, 9.27, 4.45, "each token wakes only a few experts", pal, size=8, color="muted")
    _box(ax, 7.30, 3.45, 3.95, 0.70, pal, fill="teacher_fill", edge="teacher", lw=1.2)
    _text(ax, 9.27, 3.80, "Shared attention", pal, size=9.5, weight="bold", color="teacher")
    _arrow(ax, 9.27, 3.42, 9.27, 3.12, pal)
    _box(ax, 7.30, 2.62, 3.95, 0.42, pal, fill="soft_fill", edge="soft", lw=1.15)
    _text(ax, 9.27, 2.83, "Router  —  pick the top 2 of 8", pal, size=8.4, weight="bold", color="soft")

    # 8 expert chips, 2 on
    xs0 = 7.45
    ys0 = 1.70
    on = {0, 2}
    for i in range(8):
        col, row = i % 4, i // 4
        x = xs0 + col * 0.95
        y = ys0 + (1 - row) * 0.42
        fill, edge, tc = ("student_fill", "student", "student") if i in on else ("off_fill", "off", "muted")
        _box(ax, x, y, 0.85, 0.34, pal, fill=fill, edge=edge, lw=1.05, r=0.06)
        _text(ax, x + 0.425, y + 0.17, f"E{i+1}", pal, size=7.2, weight="bold", color=tc)

    _text(
        ax, 9.27, 0.85,
        "Total parameters hold the knowledge.\nActive parameters are the work per token.",
        pal, size=8, color="muted",
    )

    save(fig, "ll-evolution-moe", theme)


if __name__ == "__main__":
    for pal, theme in ((LIGHT, "light"), (DARK, "dark")):
        timeline(pal, theme)
        families(pal, theme)
        block_compare(pal, theme)
        moe_picture(pal, theme)
