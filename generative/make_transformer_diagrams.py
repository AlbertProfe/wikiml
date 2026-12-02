"""Own teaching diagrams for The Transformer page.

Light and dark PNG pairs, in the palette of the other LLM diagrams.
Original to the wiki. The numbers in the mask grid are the ones the
live cell Ex#LL08-1 prints.
"""

from __future__ import annotations

from pathlib import Path

from matplotlib.patches import FancyArrowPatch, Rectangle

from make_llm_evolution_diagrams import DARK, LIGHT, _box, _setup, _text

OUT = Path(__file__).resolve().parents[1] / "images" / "transformer-training-generation"
OUT.mkdir(parents=True, exist_ok=True)


def _arrow(ax, x1, y1, x2, y2, pal, lw=1.1):
    """A thin arrow with a small head."""
    ax.add_patch(
        FancyArrowPatch(
            (x1, y1), (x2, y2),
            arrowstyle="-|>,head_width=0.9,head_length=1.4",
            mutation_scale=6, linewidth=lw, color=pal["arrow"],
            shrinkA=0, shrinkB=0, zorder=3, clip_on=False,
        )
    )


def save(fig, stem, theme):
    path = OUT / f"{stem}-{theme}.png"
    fig.savefig(path, facecolor=fig.get_facecolor(), bbox_inches="tight", pad_inches=0.24)
    import matplotlib.pyplot as plt

    plt.close(fig)
    print("wrote", path, path.stat().st_size)


INPUT = ["the", "quick", "brown", "fox", "jumps"]
TARGET = ["quick", "brown", "fox", "jumps", "over"]
LOSS = [2.19, 2.07, 1.70, 1.66, 1.84]


def mask_grid(pal, theme):
    W, H = 10.2, 6.1
    fig, ax = _setup(W, H, pal)
    _text(ax, W / 2, 5.75, "One pass, five lessons", pal, size=14, weight="bold")
    _text(
        ax, W / 2, 5.38,
        "Each row reads only the words at or before it, and is graded on the next word.",
        pal, size=9, color="muted",
    )
    n, cell = 5, 0.74
    x0, y0 = 3.05, 0.95           # grid origin (bottom-left)
    top = y0 + n * cell
    # column heads
    _text(ax, x0 + n * cell / 2, top + 0.52, "word the row may look at", pal, size=8.5, color="muted")
    for j, w in enumerate(INPUT):
        _text(ax, x0 + j * cell + cell / 2, top + 0.22, w, pal, size=8.5, color="muted")
    _text(ax, 1.55, top + 0.52, "input", pal, size=8.5, color="muted")
    _text(ax, x0 + n * cell + 1.15, top + 0.52, "target", pal, size=8.5, color="muted")
    _text(ax, x0 + n * cell + 2.45, top + 0.52, "loss", pal, size=8.5, color="muted")
    for i in range(n):
        yc = top - i * cell - cell / 2
        _text(ax, 1.55, yc, INPUT[i], pal, size=10.5, weight="bold", color="soft")
        _arrow(ax, 2.05, yc, 2.95, yc, pal)
        for j in range(n):
            xc = x0 + j * cell
            ok = j <= i
            ax.add_patch(
                Rectangle(
                    (xc + 0.04, yc - cell / 2 + 0.04), cell - 0.08, cell - 0.08,
                    facecolor=pal["soft_fill"] if ok else pal["off_fill"],
                    edgecolor=pal["soft"] if ok else pal["edge"],
                    linewidth=1.1 if ok else 0.8, zorder=2,
                )
            )
            if not ok:
                _text(ax, xc + cell / 2, yc, "×", pal, size=10, color="off")
            else:
                _text(ax, xc + cell / 2, yc, "✓", pal, size=10, color="soft")
        xt = x0 + n * cell + 0.25
        _arrow(ax, xt, yc, xt + 0.45, yc, pal)
        _text(ax, xt + 1.0, yc, TARGET[i], pal, size=10.5, weight="bold", color="student")
        _text(ax, x0 + n * cell + 2.45, yc, f"{LOSS[i]:.2f}", pal, size=10.5, color="accent")
    mean = 1.90  # printed by the cell; the five rounded losses above add to 1.89
    _text(
        ax, x0 + n * cell + 2.45, y0 - 0.38, f"mean {mean:.2f}",
        pal, size=9.5, weight="bold", color="accent",
    )
    _text(
        ax, W / 2, 0.22,
        "Illustrative numbers: an untrained toy model, as printed by the live cell below.",
        pal, size=8, color="muted",
    )
    save(fig, "mask-grid", theme)


def _stack(ax, pal, x, y, title, sub, parts, w=2.7):
    """A small column: title, then boxes from bottom (input) to top (output)."""
    _text(ax, x + w / 2, y + 4.45, title, pal, size=11, weight="bold")
    _text(ax, x + w / 2, y + 4.10, sub, pal, size=8.5, color="muted")
    yy = y + 0.95 * (4 - len(parts))      # the stacks hang from the same top
    y0 = yy
    for label, kind in parts:
        fill, edge = {
            "in": ("card", "edge"),
            "enc": ("teacher_fill", "teacher"),
            "dec": ("student_fill", "student"),
            "out": ("accent_fill", "accent"),
        }[kind]
        _box(ax, x, yy, w, 0.62, pal, fill=fill, edge=edge)
        _text(ax, x + w / 2, yy + 0.31, label, pal, size=9, color="text")
        if yy > y0:
            _arrow(ax, x + w / 2, yy - 0.33, x + w / 2, yy, pal)
        yy += 0.95


def three_shapes(pal, theme):
    W, H = 12.4, 6.0
    fig, ax = _setup(W, H, pal)
    _text(ax, W / 2, 5.72, "Three shapes, one block", pal, size=14, weight="bold")
    _text(
        ax, W / 2, 5.36,
        "The same attention and feed-forward block, wired three ways.",
        pal, size=9, color="muted",
    )
    y = 0.15
    _stack(
        ax, pal, 0.35, y, "Encoder–decoder", "translate: read, then write",
        [("source words", "in"), ("encoder (sees all)", "enc"),
         ("decoder (masked) + cross-attention", "dec"), ("next target word", "out")], w=3.3,
    )
    _stack(
        ax, pal, 4.55, y, "Decoder-only", "write: continue the text",
        [("words so far", "in"), ("decoder (masked)", "dec"), ("next word", "out")], w=3.3,
    )
    _stack(
        ax, pal, 8.75, y, "Encoder-only", "understand: label or fill a gap",
        [("whole sentence", "in"), ("encoder (sees all)", "enc"), ("label, or a filled-in word", "out")], w=3.3,
    )
    save(fig, "three-shapes", theme)


if __name__ == "__main__":
    for pal, theme in ((LIGHT, "light"), (DARK, "dark")):
        mask_grid(pal, theme)
        three_shapes(pal, theme)
