"""Own teaching diagram for Evolution of post-training.

Light and dark PNG pair, same palette as make_llm_evolution_diagrams.py.
Original to the wiki; the stages follow the story on the page.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = Path(__file__).resolve().parents[1] / "images" / "generative" / "post-training"
OUT.mkdir(parents=True, exist_ok=True)

LIGHT = {"bg": "#f7f7f8", "text": "#2a2a2e", "muted": "#5c5c66", "card": "#ffffff",
         "edge": "#d0d0d6", "c0": "#3b6d8c", "f0": "#e8f1f6", "c1": "#5b4a8a",
         "f1": "#efeaf8", "c2": "#3d6b4f", "f2": "#e7f3ea", "c3": "#8a4b2f",
         "f3": "#f6eee8", "arrow": "#4a4a52"}
DARK = {"bg": "#232136", "text": "#e0def4", "muted": "#908caa", "card": "#2a273f",
        "edge": "#393552", "c0": "#9ccfd8", "f0": "#2d3a4a", "c1": "#c4a7e1",
        "f1": "#352c45", "c2": "#9ece6a", "f2": "#2a3a2e", "c3": "#ebbcba",
        "f3": "#3a2e32", "arrow": "#908caa"}

STAGES = [
    ("2022", "Follow the\nrequest", "SFT on demonstrations\n(InstructGPT)", 0),
    ("2022", "Learn what\npeople prefer", "reward model + PPO\n(RLHF)", 1),
    ("2023", "Preferences,\nno RL loop", "DPO", 1),
    ("2024–25", "Reward what\na program checks", "verifiers + GRPO\n(RLVR, DeepSeek-R1)", 2),
    ("2025–26", "Grade every\nreal job", "agentic tasks, judges,\nlength cost", 2),
    ("2026", "Train specialists,\nthen merge", "on-policy distillation\n(Beam MOPD)", 3),
]


def _t(ax, x, y, s, pal, size=10, weight="regular", color="text"):
    ax.text(x, y, s, fontsize=size, fontweight=weight, color=pal.get(color, color),
            ha="center", va="center", fontfamily="DejaVu Sans", linespacing=1.25, zorder=4)


def draw(pal, theme):
    W, H = 12.6, 6.4
    fig, ax = plt.subplots(figsize=(W, H), dpi=200)
    fig.patch.set_facecolor(pal["bg"]); ax.set_facecolor(pal["bg"])
    ax.set_xlim(0, W); ax.set_ylim(0, H); ax.set_aspect("equal"); ax.axis("off")
    _t(ax, W / 2, 6.05, "Evolution of post-training", pal, 14, "bold")
    _t(ax, W / 2, 5.65, "Each stage keeps the last one and adds a better signal.", pal, 9, color="muted")
    xs = [1.55, 4.70, 7.85, 11.0]
    rows = [(3.85, STAGES[:3]), (1.45, STAGES[3:])]
    bw, bh = 2.75, 1.85
    centers = []
    for y, items in rows:
        for i, (year, title, sub, c) in enumerate(items):
            x = [2.3, 6.3, 10.3][i]
            box = FancyBboxPatch((x - bw / 2, y - bh / 2), bw, bh,
                                 boxstyle="round,pad=0.02,rounding_size=0.12",
                                 facecolor=pal[f"f{c}"], edgecolor=pal[f"c{c}"], linewidth=1.4, zorder=2)
            ax.add_patch(box)
            _t(ax, x, y + 0.63, year, pal, 9, "bold", f"c{c}")
            _t(ax, x, y + 0.12, title, pal, 10.5, "bold")
            _t(ax, x, y - 0.58, sub, pal, 8.3, color="muted")
            centers.append((x, y))
    def arrow(a, b, rad=0.0):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>,head_width=1.8,head_length=2.2",
                                     mutation_scale=3.2, linewidth=1.3, color=pal["arrow"],
                                     connectionstyle=f"arc3,rad={rad}", zorder=3))
    for i in (0, 1, 3, 4):
        (x1, y1), (x2, y2) = centers[i], centers[i + 1]
        arrow((x1 + bw / 2 + 0.05, y1), (x2 - bw / 2 - 0.05, y2))
    (x1, y1), (x2, y2) = centers[2], centers[3]
    arrow((x1, y1 - bh / 2 - 0.05), (x2, y2 + bh / 2 + 0.05), rad=-0.12)
    _t(ax, W / 2, 0.22, "Pretraining and midtraining come first; this is what happens after.", pal, 8.5, color="muted")
    path = OUT / f"post-training-timeline-{theme}.png"
    fig.savefig(path, facecolor=fig.get_facecolor(), bbox_inches="tight", pad_inches=0.24)
    plt.close(fig)
    print("wrote", path)


if __name__ == "__main__":
    draw(LIGHT, "light")
    draw(DARK, "dark")
