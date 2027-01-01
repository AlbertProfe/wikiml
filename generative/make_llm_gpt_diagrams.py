"""Own teaching diagrams for the Large Language Models and GPT articles.

Light and dark pairs, in the same palette as the Evolution of LLM Architecture
diagrams. Original to the wiki; not copied from a paper figure.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from PIL import Image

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
}


def _setup(w, h, pal):
    fig, ax = plt.subplots(figsize=(w, h), dpi=160)
    fig.patch.set_facecolor(pal["bg"])
    ax.set_facecolor(pal["bg"])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def _box(ax, x, y, w, h, pal, fill="card", edge=None, lw=1.15, r=0.08):
    ax.add_patch(
        FancyBboxPatch(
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
    )


def _arrow(ax, x1, y1, x2, y2, pal, lw=1.25):
    ax.add_patch(
        FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            arrowstyle="-|>,head_width=1.8,head_length=2.2",
            mutation_scale=7,
            linewidth=lw,
            color=pal["arrow"],
            shrinkA=0,
            shrinkB=1.5,
            zorder=3,
            clip_on=False,
        )
    )


def _text(ax, x, y, s, pal, size=10, weight="regular", color="text", ha="center", va="center"):
    return ax.text(
        x, y, s,
        fontsize=size, fontweight=weight,
        color=pal[color] if color in pal else color,
        ha=ha, va=va, fontfamily="DejaVu Sans",
        linespacing=1.28, zorder=4,
    )


def save(fig, stem, theme):
    png = OUT / f"{stem}-{theme}.png"
    webp = OUT / f"{stem}-{theme}.webp"
    fig.savefig(png, facecolor=fig.get_facecolor(), bbox_inches="tight", pad_inches=0.22)
    plt.close(fig)
    im = Image.open(png).convert("RGB")
    im.save(webp, "WEBP", quality=86, method=6)
    png.unlink()
    print("wrote", webp, webp.stat().st_size, im.size)


GPT = [
    ("2018", "GPT-1", "pre-train, then\nfine-tune a head", "teacher"),
    ("2019", "GPT-2", "1.5B parameters\nzero-shot tasks", "student"),
    ("2020", "GPT-3", "175B parameters\nfew-shot prompts", "accent"),
    ("2022", "InstructGPT", "instructions\nand RLHF", "soft"),
    ("2022", "ChatGPT", "a conversation\nbuilt on GPT-3.5", "teacher"),
    ("2023", "GPT-4", "image and text in,\ntext out", "student"),
    ("2024", "GPT-4o", "audio, vision\nand text", "accent"),
    ("2025–26", "GPT-5 and GPT-6", "a fast answer, or\nlonger thinking", "soft"),
]


def gpt_timeline(pal, theme):
    W, H = 12.8, 7.15
    fig, ax = _setup(W, H, pal)
    _text(ax, W / 2, 6.78, "The GPT family, from 2018 to today", pal, size=15, weight="bold")
    _text(
        ax, W / 2, 6.38,
        "The same decoder-only idea: write the next token. What changed is the scale, and then the training after pretraining.",
        pal, size=9, color="muted",
    )
    xs = [1.62, 4.72, 7.82, 10.92]
    y_top, y_bot = 4.15, 1.85
    mid = (y_top + y_bot) / 2
    ax.plot([xs[0], xs[-1]], [y_top, y_top], color=pal["edge"], lw=2.0, solid_capstyle="round", zorder=1)
    ax.plot([xs[-1], xs[-1], xs[0], xs[0]], [y_top, mid, mid, y_bot], color=pal["edge"], lw=2.0, solid_capstyle="round", zorder=1)
    ax.plot([xs[0], xs[-1]], [y_bot, y_bot], color=pal["edge"], lw=2.0, solid_capstyle="round", zorder=1)

    card_w, card_h = 2.62, 1.42
    for i, (year, title, note, tone) in enumerate(GPT):
        x = xs[i % 4]
        y = y_top if i < 4 else y_bot
        _box(ax, x - card_w / 2, y - card_h / 2, card_w, card_h, pal, fill=f"{tone}_fill", edge=tone, lw=1.3)
        _text(ax, x, y + 0.42, year, pal, size=8.5, color="muted")
        _text(ax, x, y + 0.12, title, pal, size=12, weight="bold", color=tone)
        _text(ax, x, y - 0.32, note, pal, size=8.4, color="text")
    save(fig, "gpt-family-timeline", theme)


LLM = [
    ("Text", "a prompt, or\na training page", "teacher"),
    ("Tokens", "pieces of text,\nthen ids", "student"),
    ("Pretraining", "predict the\nnext token", "accent"),
    ("Fine-tuning\nand alignment", "follow a request,\nprefer a good reply", "soft"),
    ("Inference", "one token,\nthen the next", "teacher"),
]


def llm_pipeline(pal, theme):
    W, H = 13.2, 4.55
    fig, ax = _setup(W, H, pal)
    _text(ax, W / 2, 4.18, "A large language model, end to end", pal, size=15, weight="bold")
    _text(
        ax, W / 2, 3.78,
        "Text becomes tokens. Pretraining teaches the next token. Later training shapes the replies. Inference writes them out.",
        pal, size=9, color="muted",
    )
    n = len(LLM)
    card_w, card_h = 2.05, 1.72
    gap = 0.42
    total = n * card_w + (n - 1) * gap
    x0 = (W - total) / 2
    y = 1.55
    for i, (title, note, tone) in enumerate(LLM):
        x = x0 + i * (card_w + gap)
        _box(ax, x, y - card_h / 2, card_w, card_h, pal, fill=f"{tone}_fill", edge=tone, lw=1.3)
        _text(ax, x + card_w / 2, y + 0.32, title, pal, size=11, weight="bold", color=tone)
        _text(ax, x + card_w / 2, y - 0.32, note, pal, size=8.3)
        if i < n - 1:
            _arrow(ax, x + card_w + 0.04, y, x + card_w + gap - 0.04, y, pal)
    save(fig, "llm-end-to-end", theme)


if __name__ == "__main__":
    for theme, pal in (("light", LIGHT), ("dark", DARK)):
        gpt_timeline(pal, theme)
        llm_pipeline(pal, theme)
