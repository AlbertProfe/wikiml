"""Own teaching diagrams for What is distillation and Lab#LL01-1.

Light and dark PNG pairs, drawn to match the DL-0002 palette.
This script is original to the wiki; it does not copy Raschka book figures.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
from matplotlib.patheffects import withStroke

OUT = Path(__file__).resolve().parents[2] / "images" / "generative"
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


def _setup(w=11.6, h=5.4, pal=None):
    fig, ax = plt.subplots(figsize=(w, h), dpi=200)
    fig.patch.set_facecolor(pal["bg"])
    ax.set_facecolor(pal["bg"])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    ax.set_aspect("auto")
    return fig, ax


def _box(ax, x, y, w, h, pal, fill="card", edge=None, lw=1.4, r=0.6):
    p = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0.15,rounding_size={r}",
        facecolor=pal[fill] if fill in pal else fill,
        edgecolor=pal[edge] if edge in pal else (edge or pal["edge"]),
        linewidth=lw,
        mutation_aspect=0.6,
    )
    ax.add_patch(p)
    return p


def _arrow(ax, x1, y1, x2, y2, pal, color=None):
    ax.add_patch(
        FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            arrowstyle="-|>,head_width=3.2,head_length=3.6",
            mutation_scale=10,
            linewidth=1.5,
            color=color or pal["arrow"],
            shrinkA=1,
            shrinkB=1,
        )
    )


def _text(ax, x, y, s, pal, size=10, weight="regular", color="text", ha="center", va="center"):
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
    )


def save(fig, stem, theme):
    path = OUT / f"{stem}-{theme}.png"
    fig.savefig(path, facecolor=fig.get_facecolor(), bbox_inches="tight", pad_inches=0.18)
    plt.close(fig)
    print("wrote", path, path.stat().st_size)


def teacher_student(pal, theme):
    fig, ax = _setup(11.6, 4.6, pal)
    # Teacher (larger)
    _box(ax, 4, 28, 28, 52, pal, fill="teacher_fill", edge="teacher", lw=1.8, r=0.8)
    _text(ax, 18, 68, "Teacher", pal, size=15, weight="bold", color="teacher")
    _text(ax, 18, 58, "a large reasoning model", pal, size=9, color="muted")
    _text(ax, 18, 48, "writes the solution\nout loud, step by step", pal, size=9.5)
    _text(ax, 18, 36, "e.g. DeepSeek-R1, 671B", pal, size=8, color="muted")

    # traces card
    _box(ax, 38, 34, 24, 40, pal, fill="accent_fill", edge="accent", lw=1.6, r=0.7)
    _text(ax, 50, 64, "Reasoning traces", pal, size=12, weight="bold", color="accent")
    _text(ax, 50, 52, "<think> … </think>\nthen the final answer", pal, size=9.5)
    _text(ax, 50, 40, "the student's training text", pal, size=8, color="muted")

    # Student (smaller)
    _box(ax, 70, 32, 26, 44, pal, fill="student_fill", edge="student", lw=1.8, r=0.8)
    _text(ax, 83, 64, "Student", pal, size=15, weight="bold", color="student")
    _text(ax, 83, 54, "a smaller model", pal, size=9, color="muted")
    _text(ax, 83, 44, "learns to write\nthat kind of solution", pal, size=9.5)
    _text(ax, 83, 34, "e.g. Qwen3 0.6B", pal, size=8, color="muted")

    _arrow(ax, 33, 54, 37.5, 54, pal, pal["teacher"])
    _arrow(ax, 62.5, 54, 69.5, 54, pal, pal["student"])
    _text(ax, 50, 18, "The large model teaches by example. The small model practises on those examples.", pal, size=9.5, color="muted")
    save(fig, "ll-distill-teacher-student", theme)


def three_losses(pal, theme):
    fig, ax = _setup(11.8, 5.2, pal)
    panels = [
        (3, "Hard", "teacher", "teacher_fill",
         "Cross-entropy on the\nteacher's tokens",
         "L = CE(y_teacher, y_student)",
         "The student must emit\nthe same text.\nNo teacher logits needed."),
        (36, "Soft", "soft", "soft_fill",
         "Match the teacher's\nprobability distribution",
         "L = KL(p_teacher || p_student)",
         "Needs teacher logits\nand a shared tokenizer."),
        (69, "Combined", "accent", "accent_fill",
         "Classic knowledge\ndistillation (2015)",
         "L = CE + λ · KL",
         "The hard tokens, plus\nthe soft distribution."),
    ]
    _text(ax, 50, 94, "Three ways to train the student", pal, size=13, weight="bold")
    for x, title, edge, fill, mid, formula, foot in panels:
        _box(ax, x, 8, 28, 78, pal, fill=fill, edge=edge, lw=1.8, r=0.8)
        _text(ax, x + 14, 76, title, pal, size=15, weight="bold", color=edge)
        _text(ax, x + 14, 62, mid, pal, size=9.5)
        # formula card
        _box(ax, x + 1.6, 38, 24.8, 14, pal, fill="card", edge=edge, lw=1.0, r=0.4)
        _text(ax, x + 14, 45, formula, pal, size=8.6, weight="bold")
        _text(ax, x + 14, 22, foot, pal, size=8.6, color="muted")
    save(fig, "ll-distill-three-losses", theme)


def soft_vs_traces(pal, theme):
    fig, ax = _setup(11.8, 5.6, pal)
    _text(ax, 50, 95, "Two kinds of things a teacher can pass on", pal, size=13, weight="bold")

    # Top: soft labels
    _box(ax, 3, 52, 94, 38, pal, fill="soft_fill", edge="soft", lw=1.7, r=0.7)
    _text(ax, 18, 80, "Soft labels", pal, size=14, weight="bold", color="soft")
    _text(ax, 18, 70, "Hinton, Vinyals\nand Dean, 2015", pal, size=8, color="muted")
    _text(ax, 18, 60, "A distribution over\nclasses or tokens", pal, size=9)

    # bars
    labels = [("cat", 0.70), ("dog", 0.22), ("car", 0.08)]
    bx, by, bw, bh = 42, 60, 50, 22
    maxv = 0.70
    colors = [pal["soft"], pal["teacher"], pal["accent"]]
    for i, ((lab, v), c) in enumerate(zip(labels, colors)):
        yy = by + (2 - i) * 7.2
        ax.add_patch(Rectangle((bx, yy), bw * (v / maxv) * 0.7, 5.2, facecolor=c, edgecolor="none", alpha=0.9))
        _text(ax, bx - 1, yy + 2.6, lab, pal, size=8.5, ha="right", color="text")
        _text(ax, bx + bw * (v / maxv) * 0.7 + 1.4, yy + 2.6, f"{v:.2f}", pal, size=8, ha="left", color="muted")
    _text(ax, 67, 56.5, "The softness carries the teacher's uncertainty.", pal, size=8, color="muted")

    # Bottom: traces
    _box(ax, 3, 6, 94, 42, pal, fill="teacher_fill", edge="teacher", lw=1.7, r=0.7)
    _text(ax, 18, 39, "Reasoning traces", pal, size=14, weight="bold", color="teacher")
    _text(ax, 18, 28, "DeepSeek-R1,\nand chapter 8", pal, size=8, color="muted")
    _text(ax, 18, 16, "The whole written\nsolution, not just\na soft label", pal, size=9)

    _box(ax, 42, 12, 50, 30, pal, fill="card", edge="teacher", lw=1.1, r=0.4)
    _text(ax, 67, 35, "<think>", pal, size=8, color="muted", ha="center")
    _text(ax, 67, 27.5, "3 pencils at 2 euros is 6.\nChange from 10 is 4.", pal, size=9)
    _text(ax, 67, 19.5, "</think>", pal, size=8, color="muted")
    _text(ax, 67, 14.5, "Final answer: 4 euros", pal, size=9, weight="bold", color="teacher")
    save(fig, "ll-distill-soft-vs-traces", theme)


def pipeline(pal, theme):
    fig, ax = _setup(12.0, 4.4, pal)
    steps = [
        (2, "MATH problems", "12,000 items\nnot in MATH-500", "card", "edge"),
        (22.4, "Teacher answers", "DeepSeek-R1 traces\nalready generated", "teacher_fill", "teacher"),
        (42.8, "Format", "<think> … </think>\nplus the answer", "accent_fill", "accent"),
        (63.2, "Filter", "keep length ≤ 2,048\n12,000 → 6,695", "soft_fill", "soft"),
        (83.6, "Train student", "Qwen3 0.6B base\non a GPU or Colab", "student_fill", "student"),
    ]
    y, h, w = 32, 46, 14.8
    for i, (x, title, body, fill, edge) in enumerate(steps):
        _box(ax, x, y, w, h, pal, fill=fill, edge=edge, lw=1.7, r=0.7)
        _text(ax, x + w / 2, 68, f"{i+1}", pal, size=8, color="muted")
        _text(ax, x + w / 2, 60, title, pal, size=10.5, weight="bold", color=edge if edge != "edge" else "text")
        _text(ax, x + w / 2, 46, body, pal, size=8.4)
        if i < len(steps) - 1:
            _arrow(ax, x + w + 0.2, 55, steps[i + 1][0] - 0.2, 55, pal)
    _text(
        ax,
        50,
        16,
        "The 12,000 traces are prepared once. Training the 0.6B student needs about 15 GB and a few hours on a GPU — not the browser.",
        pal,
        size=8.8,
        color="muted",
    )
    save(fig, "ll-distill-pipeline", theme)


def main():
    for pal, theme in ((LIGHT, "light"), (DARK, "dark")):
        teacher_student(pal, theme)
        three_losses(pal, theme)
        soft_vs_traces(pal, theme)
        pipeline(pal, theme)


if __name__ == "__main__":
    main()
