"""Own teaching diagrams for Language model architecture and LLMs: Inference.

Light and dark PNG pairs, in the palette of the other LLM diagrams.
Original to the wiki. The KV-cache numbers use the formula and the
classroom example of the live cell Ex#LL07-1 (32 layers, head size 128,
16-bit); the batching and hybrid pictures are illustrative.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from make_llm_evolution_diagrams import DARK, LIGHT, _arrow, _box, _setup, _text

OUT = Path(__file__).resolve().parents[1] / "images" / "lm-architecture-inference"
OUT.mkdir(parents=True, exist_ok=True)


def save(fig, stem, theme):
    path = OUT / f"{stem}-{theme}.png"
    fig.savefig(path, facecolor=fig.get_facecolor(), bbox_inches="tight", pad_inches=0.24)
    plt.close(fig)
    print("wrote", path, path.stat().st_size)


def _sarrow(ax, x1, y1, x2, y2, pal, color=None, both=False):
    """A thin arrow with a small head, as in make_transformer_diagrams.py."""
    from matplotlib.patches import FancyArrowPatch

    ax.add_patch(
        FancyArrowPatch(
            (x1, y1), (x2, y2),
            arrowstyle=("<|-|>" if both else "-|>") + ",head_width=0.9,head_length=1.4",
            mutation_scale=6, linewidth=1.1, color=color or pal["arrow"],
            shrinkA=0, shrinkB=0, zorder=3, clip_on=False,
        )
    )


def _cell(ax, x, y, s, pal, on, kind="soft"):
    ax.add_patch(
        Rectangle(
            (x, y), s, s,
            facecolor=pal[kind + "_fill"] if on else pal["off_fill"],
            edgecolor=pal[kind] if on else pal["edge"],
            linewidth=1.0 if on else 0.7, zorder=2,
        )
    )


# ---------------------------------------------------------------- architecture

def memory(pal, theme):
    W, H = 12.6, 7.0
    fig, ax = _setup(W, H, pal)
    _text(ax, W / 2, 6.68, "What each model keeps of the past", pal, size=14, weight="bold")
    _text(ax, W / 2, 6.32, "Twelve tokens have been read. The next one is being predicted.",
          pal, size=9, color="muted")
    rows = [
        ("N-gram", "a fixed window", "window"),
        ("RNN / LSTM", "one running state", "state"),
        ("Transformer", "every earlier token", "all"),
        ("Linear attention", "a fixed-size summary", "summary"),
        ("Hybrid", "a few full look-backs + a summary", "hybrid"),
    ]
    n, s, gap = 12, 0.36, 0.06
    x0 = 2.75
    for r, (name, sub, kind) in enumerate(rows):
        y = 5.45 - r * 1.12
        _text(ax, 0.2, y + 0.26, name, pal, size=10.5, weight="bold", ha="left")
        _text(ax, 0.2, y - 0.08, sub, pal, size=8, color="muted", ha="left")
        for i in range(n):
            x = x0 + i * (s + gap)
            if kind == "window":
                on, k = i >= n - 3, "teacher"
            elif kind == "all":
                on, k = True, "teacher"
            elif kind == "hybrid":
                on, k = i in (0, 4, 8, 11), "teacher"
            else:
                on, k = False, "teacher"
            _cell(ax, x, y - 0.05, s, pal, on, k)
        xe = x0 + n * (s + gap)
        _sarrow(ax, xe + 0.05, y + 0.13, xe + 0.55, y + 0.13, pal)
        if kind in ("state", "summary", "hybrid"):
            _box(ax, xe + 0.65, y - 0.07, 1.15, 0.42, pal, fill="student_fill", edge="student")
            _text(ax, xe + 1.225, y + 0.14, "state", pal, size=8.5, color="student")
            xn = xe + 1.95
        else:
            xn = xe + 0.65
        _box(ax, xn, y - 0.07, 1.05, 0.42, pal, fill="accent_fill", edge="accent")
        _text(ax, xn + 0.525, y + 0.14, "next", pal, size=8.5, color="accent")
        note = {
            "window": "forgets anything older than the window",
            "state": "cheap per step; old details must survive the squeeze",
            "all": "nothing forgotten; the notepad grows with the text",
            "summary": "constant memory; the notes are a summary",
            "hybrid": "a compromise, common in new models",
        }[kind]
        _text(ax, x0, y - 0.36, note, pal, size=8, color="muted", ha="left")
    _cell(ax, 0.25, 0.12, 0.26, pal, True, "teacher")
    _text(ax, 0.6, 0.25, "token the model can look at again", pal, size=8, color="muted", ha="left")
    _cell(ax, 4.6, 0.12, 0.26, pal, False)
    _text(ax, 4.95, 0.25, "token only kept through a state, or lost", pal, size=8, color="muted", ha="left")
    save(fig, "lma-memory", theme)


def _plot_setup(pal, w=11.6, h=4.6):
    fig, axes = plt.subplots(1, 2, figsize=(w, h), dpi=200)
    fig.patch.set_facecolor(pal["bg"])
    for ax in axes:
        ax.set_facecolor(pal["card"])
        for sp in ax.spines.values():
            sp.set_color(pal["edge"])
        ax.tick_params(colors=pal["muted"], labelsize=8.5)
        ax.xaxis.label.set_color(pal["muted"])
        ax.yaxis.label.set_color(pal["muted"])
        ax.title.set_color(pal["text"])
        ax.grid(True, color=pal["edge"], linewidth=0.6, alpha=0.7)
    return fig, axes


def cost(pal, theme):
    import numpy as np

    n = np.linspace(1, 100, 200)
    fig, (a1, a2) = _plot_setup(pal)
    # time: work to read a context of n (thousand) tokens, relative units
    a1.plot(n, n ** 2 / 10, color=pal["teacher"], lw=2.2, label="softmax attention, about n²")
    a1.plot(n, 0.25 * n ** 2 / 10 + 0.75 * n, color=pal["soft"], lw=2.0, ls="--",
            label="hybrid, 1 global layer in 4")
    a1.plot(n, n, color=pal["student"], lw=2.2, label="linear attention, about n")
    a1.set_title("Work to read the context", fontsize=11, fontweight="bold")
    a1.set_xlabel("context length n (thousands of tokens)")
    a1.set_ylabel("relative work")
    # memory kept while writing
    a2.plot(n, n, color=pal["teacher"], lw=2.2, label="softmax: KV cache, about n")
    a2.plot(n, 0.25 * n + 0.75 * 6, color=pal["soft"], lw=2.0, ls="--", label="hybrid")
    a2.plot(n, np.full_like(n, 6), color=pal["student"], lw=2.2, label="linear: fixed-size state")
    a2.set_title("Memory kept while writing", fontsize=11, fontweight="bold")
    a2.set_xlabel("context length n (thousands of tokens)")
    a2.set_ylabel("relative memory")
    for ax in (a1, a2):
        leg = ax.legend(fontsize=8.5, facecolor=pal["card"], edgecolor=pal["edge"], loc="upper left")
        for t in leg.get_texts():
            t.set_color(pal["text"])
    fig.text(0.5, -0.02, "Illustrative curves, not measurements: they show the shape of the bill, not its size.",
             ha="center", fontsize=8.5, color=pal["muted"])
    fig.tight_layout()
    save(fig, "lma-cost", theme)


def hybrid(pal, theme):
    W, H = 11.0, 4.0
    fig, ax = _setup(W, H, pal)
    _text(ax, W / 2, 3.7, "A hybrid stack, layer by layer", pal, size=14, weight="bold")
    _text(ax, W / 2, 3.36, "Most layers keep a cheap summary; a few still look at every token.",
          pal, size=9, color="muted")
    pattern = "LLLGLLLG"
    w, h = 1.12, 1.55
    x0 = (W - len(pattern) * (w + 0.14)) / 2
    for i, p in enumerate(pattern):
        x = x0 + i * (w + 0.14)
        g = p == "G"
        _box(ax, x, 1.2, w, h, pal, fill="teacher_fill" if g else "student_fill",
             edge="teacher" if g else "student")
        _text(ax, x + w / 2, 2.2, f"layer {i + 1}", pal, size=8.5, color="muted")
        _text(ax, x + w / 2, 1.8, "global" if g else "linear", pal, size=9.5, weight="bold",
              color="teacher" if g else "student")
        _text(ax, x + w / 2, 1.45, "KV cache" if g else "state", pal, size=8, color="muted")
        if i:
            _sarrow(ax, x - 0.13, 1.97, x - 0.01, 1.97, pal)
    _text(ax, W / 2, 0.75, "Illustrative pattern: real models choose their own ratio and order.",
          pal, size=8.5, color="muted")
    _text(ax, W / 2, 0.38, "Only the global layers pay a cache that grows with the text.",
          pal, size=8.5, color="muted")
    save(fig, "lma-hybrid", theme)


# ------------------------------------------------------------------ inference

def phases(pal, theme):
    W, H = 12.6, 5.4
    fig, ax = _setup(W, H, pal)
    _text(ax, W / 2, 5.1, "One request, two phases", pal, size=14, weight="bold")
    _text(ax, W / 2, 4.76, "Prefill reads the whole prompt at once. Decode writes one token per step.",
          pal, size=9, color="muted")
    y = 3.35
    # queue
    _box(ax, 0.3, y, 1.2, 0.7, pal, fill="off_fill", edge="edge")
    _text(ax, 0.9, y + 0.35, "queue", pal, size=9, color="muted")
    # prefill: many tokens in one block
    _box(ax, 1.65, y, 3.2, 0.7, pal, fill="teacher_fill", edge="teacher")
    _text(ax, 3.25, y + 0.47, "prefill", pal, size=10, weight="bold", color="teacher")
    _text(ax, 3.25, y + 0.2, "all prompt tokens, in parallel", pal, size=8, color="muted")
    # decode steps
    x = 5.05
    for i in range(8):
        _box(ax, x, y, 0.72, 0.7, pal, fill="student_fill", edge="student")
        _text(ax, x + 0.36, y + 0.35, f"t{i + 1}", pal, size=9, color="student")
        x += 0.92
    _text(ax, 5.05 + 4 * 0.92 - 0.1, y + 1.0, "decode: one token per step, until a stop token",
          pal, size=8.5, color="muted")
    # clocks
    _sarrow(ax, 0.3, y - 0.35, 5.77, y - 0.35, pal, color=pal["accent"], both=True)
    _text(ax, 3.0, y - 0.6, "TTFT: time to first token (queue + prefill + first step)", pal, size=8.5, color="accent")
    _sarrow(ax, 5.77, y - 0.35, 6.69, y - 0.35, pal, color=pal["soft"], both=True)
    _text(ax, 7.4, y - 0.6, "ITL: gap between tokens", pal, size=8.5, color="soft")
    # cache growing
    yc = 1.25
    _text(ax, 0.3, yc + 0.95, "KV cache (the notepad)", pal, size=9.5, weight="bold", ha="left")
    _box(ax, 1.65, yc, 3.2, 0.45, pal, fill="accent_fill", edge="accent")
    _text(ax, 3.25, yc + 0.225, "written by prefill", pal, size=8, color="accent")
    x = 5.05
    for i in range(8):
        _box(ax, x, yc, 0.72, 0.45, pal, fill="accent_fill", edge="accent")
        _text(ax, x + 0.36, yc + 0.225, "+1", pal, size=8, color="accent")
        x += 0.92
    _text(ax, W / 2, 0.55,
          "Prefill: much arithmetic per byte loaded, usually compute-bound.   "
          "Decode: little arithmetic per byte, usually memory-bound.",
          pal, size=8.5, color="muted")
    save(fig, "inf-phases", theme)


def kv_growth(pal, theme):
    import numpy as np

    def gib(t, kv_heads, layers=32, head_dim=128, nbytes=2):
        return 2 * layers * t * kv_heads * head_dim * nbytes / 1024 ** 3

    t = np.linspace(0, 32768, 200)
    fig, axes = _plot_setup(pal, w=13.0, h=4.6)
    axes[1].remove()
    ax = axes[0]
    ax.set_position([0.08, 0.14, 0.84, 0.76])
    for heads, name, col, ls in ((32, "MHA, 32 KV heads", "accent", "-"),
                                 (8, "GQA, 8 KV heads", "teacher", "-"),
                                 (1, "MQA, 1 KV head", "student", "-")):
        ax.plot(t / 1024, gib(t, heads), color=pal[col], lw=2.2, ls=ls, label=name)
    ax.scatter([8], [gib(8192, 8)], color=pal["teacher"], zorder=5, s=28)
    ax.annotate("8k tokens, GQA: 1 GiB", (8, gib(8192, 8)), (1.0, 8.5), color=pal["text"], fontsize=8.5,
                arrowprops=dict(arrowstyle="-", color=pal["muted"], lw=0.8))
    ax.set_title("KV cache for one sequence", fontsize=11, fontweight="bold")
    ax.set_xlabel("tokens in the context (thousands)")
    ax.set_ylabel("GiB, 16-bit")
    leg = ax.legend(fontsize=8.5, facecolor=pal["card"], edgecolor=pal["edge"], loc="upper left")
    for tx in leg.get_texts():
        tx.set_color(pal["text"])
    fig.text(0.5, 0.0, "2 × layers × tokens × KV heads × head size × bytes, with 32 layers and head size 128,"
             " as in the live cell.", ha="center", fontsize=8.5, color=pal["muted"])
    save(fig, "inf-kv-growth", theme)


def batching(pal, theme):
    W, H = 12.6, 7.6
    fig, ax = _setup(W, H, pal)
    _text(ax, W / 2, 7.3, "Static versus continuous batching", pal, size=14, weight="bold")
    _text(ax, W / 2, 6.96, "Six requests of different lengths on one GPU. Each square is one decode step.",
          pal, size=9, color="muted")
    lengths = {"A": 3, "B": 7, "C": 2, "D": 5, "E": 4, "F": 3}
    s = 0.5
    x0 = 1.4

    def lane(y, name, start, n, kind):
        for i in range(n):
            _box(ax, x0 + (start + i) * (s + 0.06), y, s, 0.38, pal,
                 fill=kind + "_fill", edge=kind, r=0.04)
        _text(ax, x0 - 0.35, y + 0.19, name, pal, size=9, weight="bold")

    # static: A-D start together; E, F wait for the longest (B, 7 steps)
    _text(ax, 0.2, 6.4, "Static: the next batch waits for the slowest request", pal, size=10,
          weight="bold", ha="left")
    yy = 5.85
    for name in "ABCD":
        lane(yy, name, 0, lengths[name], "teacher")
        yy -= 0.45
    for name in "EF":
        lane(yy, name, 7, lengths[name], "student")
        yy -= 0.45
    # continuous: E joins when C ends, F when A ends
    _text(ax, 0.2, 3.05, "Continuous: a new request joins as soon as a seat is free",
          pal, size=10, weight="bold", ha="left")
    yy = 2.5
    starts = {"A": 0, "B": 0, "C": 0, "D": 0, "E": 2, "F": 3}
    rows = [("A", "F"), ("B", None), ("C", "E"), ("D", None)]
    for a, b in rows:
        lane(yy, a + (f" {b}" if b else ""), 0, lengths[a], "teacher")
        if b:
            for i in range(lengths[b]):
                _box(ax, x0 + (starts[b] + i) * (s + 0.06), yy, s, 0.38, pal,
                     fill="student_fill", edge="student", r=0.04)
        yy -= 0.45
    _text(ax, x0 + 11 * 0.56 + 0.6, 4.95, "11 steps\nfor six requests", pal, size=9, color="accent")
    _text(ax, x0 + 11 * 0.56 + 0.6, 1.85, "7 steps\nfor the same six", pal, size=9, color="accent")
    _text(ax, W / 2, 0.55, "Illustrative: real servers also mix in prefill chunks and limit the batch by KV memory.",
          pal, size=8.5, color="muted")
    save(fig, "inf-batching", theme)


if __name__ == "__main__":
    for pal, theme in ((LIGHT, "light"), (DARK, "dark")):
        memory(pal, theme)
        cost(pal, theme)
        hybrid(pal, theme)
        phases(pal, theme)
        kv_growth(pal, theme)
        batching(pal, theme)
