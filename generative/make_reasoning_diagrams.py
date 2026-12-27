"""Own teaching diagrams for the six reasoning / fine-tuning articles (Dec 2026).

Light and dark WebP pairs, same palette as make_post_training_diagrams.py.
Original to the wiki.
"""
from __future__ import annotations
import io
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
from PIL import Image

OUT = Path(__file__).resolve().parents[1] / "images" / "generative" / "reasoning"
OUT.mkdir(parents=True, exist_ok=True)

LIGHT = {"bg": "#f7f7f8", "text": "#2a2a2e", "muted": "#5c5c66", "card": "#ffffff",
         "edge": "#d0d0d6", "c0": "#3b6d8c", "f0": "#e8f1f6", "c1": "#5b4a8a",
         "f1": "#efeaf8", "c2": "#3d6b4f", "f2": "#e7f3ea", "c3": "#8a4b2f",
         "f3": "#f6eee8", "arrow": "#4a4a52", "bad": "#a33a3a", "fbad": "#f8e8e8",
         "grid": "#c9c9d0"}
DARK = {"bg": "#232136", "text": "#e0def4", "muted": "#908caa", "card": "#2a273f",
        "edge": "#393552", "c0": "#9ccfd8", "f0": "#2d3a4a", "c1": "#c4a7e1",
        "f1": "#352c45", "c2": "#9ece6a", "f2": "#2a3a2e", "c3": "#ebbcba",
        "f3": "#3a2e32", "arrow": "#908caa", "bad": "#eb6f92", "fbad": "#3d2a36",
        "grid": "#4a4666"}
FONT = "DejaVu Sans"


def canvas(w, h, pal):
    fig, ax = plt.subplots(figsize=(w, h), dpi=200)
    fig.patch.set_facecolor(pal["bg"]); ax.set_facecolor(pal["bg"])
    ax.set_xlim(0, w); ax.set_ylim(0, h); ax.set_aspect("equal"); ax.axis("off")
    return fig, ax


def t(ax, x, y, s, pal, size=10, weight="regular", color="text", ha="center", style="normal", family=FONT):
    return ax.text(x, y, s, fontsize=size, fontweight=weight, color=pal.get(color, color),
                   ha=ha, va="center", fontfamily=family, linespacing=1.3, zorder=5, style=style)


def box(ax, x, y, w, h, pal, c="c0", f="f0", lw=1.5, r=0.12, ls="-"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                facecolor=pal.get(f, f), edgecolor=pal.get(c, c), linewidth=lw,
                                linestyle=ls, zorder=2))


def arrow(ax, x1, y1, x2, y2, pal, color="arrow", lw=1.6, style="-|>", rad=0.0, ls="-"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=14,
                                 color=pal.get(color, color), linewidth=lw, linestyle=ls,
                                 connectionstyle=f"arc3,rad={rad}", zorder=3,
                                 shrinkA=0, shrinkB=0))


def title(ax, w, h, s, sub, pal):
    t(ax, w / 2, h - 0.42, s, pal, 15, "bold")
    if sub:
        t(ax, w / 2, h - 0.86, sub, pal, 9.5, color="muted")


def save(fig, name, theme):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200, facecolor=fig.get_facecolor())
    plt.close(fig)
    buf.seek(0)
    im = Image.open(buf).convert("RGB")
    p = OUT / f"{name}-{theme}.webp"
    im.save(p, "WEBP", quality=92, method=6)
    return p


# ---------------------------------------------------------------- 1. fine-tuning
def ft_pipeline(pal, theme):
    W, H = 12.6, 5.6
    fig, ax = canvas(W, H, pal)
    title(ax, W, H, "From a pretrained model to an assistant",
          "Each step keeps the same next-token machinery and changes the signal.", pal)
    steps = [
        ("Pretrained\nmodel", "next-token prediction\non a huge text mix", "c0", "f0"),
        ("Supervised\nfine-tuning", "imitate written\ngood answers", "c1", "f1"),
        ("Preference\nlearning", "RLHF with a reward model,\nor DPO directly", "c2", "f2"),
        ("Assistant", "follows the request,\nhelpful and careful", "c3", "f3"),
    ]
    bw, bh, gap = 2.55, 1.9, 0.62
    x0 = (W - (4 * bw + 3 * gap)) / 2
    y = 1.75
    for i, (name, sub, c, f) in enumerate(steps):
        x = x0 + i * (bw + gap)
        box(ax, x, y, bw, bh, pal, c, f)
        t(ax, x + bw / 2, y + bh - 0.55, name, pal, 12, "bold", c)
        t(ax, x + bw / 2, y + 0.55, sub, pal, 9, color="muted")
        if i < 3:
            arrow(ax, x + bw + 0.06, y + bh / 2, x + bw + gap - 0.06, y + bh / 2, pal)
    labels = ["demonstrations:\na request and a good reply", "comparisons:\nanswer A is better than B"]
    for i, lab in enumerate(labels):
        xa = x0 + (i + 1) * (bw + gap) + bw / 2 - gap / 2 - bw / 2 + bw / 2
        xm = x0 + (i + 1) * (bw + gap) - gap / 2
        t(ax, xm, y - 0.62, lab, pal, 8.6, color="muted")
        arrow(ax, xm, y - 0.28, xm, y + 0.02, pal, lw=1.2)
    t(ax, W / 2, 0.42, "LoRA can replace full fine-tuning inside any of these steps: train a small adapter, keep the base frozen.", pal, 9.2, color="muted")
    return save(fig, "ft-pipeline", theme)


def ft_lora(pal, theme):
    W, H = 12.6, 5.6
    fig, ax = canvas(W, H, pal)
    title(ax, W, H, "LoRA: a small adapter beside a frozen weight matrix",
          "The update is forced to be low-rank: two thin matrices instead of a full one.", pal)
    # input
    t(ax, 0.85, 2.6, "input $x$", pal, 11, "bold")
    # frozen W (top path)
    wx, wy, ww, wh = 3.0, 2.95, 3.0, 1.35
    box(ax, wx, wy, ww, wh, pal, "c0", "f0")
    t(ax, wx + ww / 2, wy + wh / 2 + 0.25, "W    frozen,  $d \\times k$", pal, 12, "bold", "c0")
    t(ax, wx + ww / 2, wy + wh / 2 - 0.3, "pretrained weights, not trained", pal, 9, color="muted")
    # adapter path (bottom): A then scale then B
    ay = 1.05
    box(ax, 3.0, ay, 1.7, 0.95, pal, "c1", "f1")
    t(ax, 3.85, ay + 0.48, "A\n$r \\times k$", pal, 10.5, "bold", "c1")
    box(ax, 5.35, ay, 1.1, 0.95, pal, "c1", "card", lw=1.1)
    t(ax, 5.9, ay + 0.48, "$\\times\\,\\alpha/r$", pal, 11, color="c1")
    box(ax, 7.1, ay, 1.7, 0.95, pal, "c1", "f1")
    t(ax, 7.95, ay + 0.48, "B\n$d \\times r$", pal, 10.5, "bold", "c1")
    t(ax, 5.9, ay - 0.32, "trainable adapter, rank $r \\ll d,\\, k$", pal, 9.2, "bold", "c1")
    # split
    jx = 1.95
    ax.plot([1.55, jx], [2.6, 2.6], color=pal["arrow"], lw=1.6, zorder=3)
    ax.plot([jx, jx], [wy + wh / 2, ay + 0.48], color=pal["arrow"], lw=1.6, zorder=3)
    arrow(ax, jx, wy + wh / 2, wx - 0.05, wy + wh / 2, pal)
    arrow(ax, jx, ay + 0.48, 2.95, ay + 0.48, pal)
    arrow(ax, 4.72, ay + 0.48, 5.32, ay + 0.48, pal)
    arrow(ax, 6.47, ay + 0.48, 7.07, ay + 0.48, pal)
    # sum
    sx, sy = 10.0, wy + wh / 2
    arrow(ax, wx + ww + 0.05, sy, sx - 0.33, sy, pal)
    ax.plot([8.82, 9.3, 9.3], [ay + 0.48, ay + 0.48, sy], color=pal["arrow"], lw=1.6, zorder=3)
    arrow(ax, 9.3, sy, sx - 0.33, sy, pal)
    ax.add_patch(plt.Circle((sx, sy), 0.3, facecolor=pal["card"], edgecolor=pal["text"], lw=1.5, zorder=4))
    t(ax, sx, sy, "+", pal, 15, "bold")
    arrow(ax, sx + 0.32, sy, 11.25, sy, pal)
    t(ax, 11.75, sy, "output $h$", pal, 11, "bold")
    t(ax, W / 2, 0.3, "$h = Wx + \\frac{\\alpha}{r} BAx$   ·   only A and B are trained; B starts at zero, so training starts from the base model", pal, 10, color="muted")
    return save(fig, "ft-lora", theme)


def rm_direct_vs_trace(pal, theme):
    W, H = 12.6, 6.2
    fig, ax = canvas(W, H, pal)
    title(ax, W, H, "Answering at once, or thinking on paper first",
          "Same kind of model, same question. The difference is the work written before the answer.", pal)
    pw = 5.6
    # left panel
    box(ax, 0.45, 0.45, pw, 4.35, pal, "edge", "card", lw=1.2)
    t(ax, 0.45 + pw / 2, 4.45, "Direct answer", pal, 12.5, "bold", "c0")
    box(ax, 0.8, 3.25, pw - 0.7, 0.8, pal, "c0", "f0")
    t(ax, 0.8 + (pw - 0.7) / 2, 3.65, "Question: a shop sells 3 pens for 6 euros.\nWhat do 7 pens cost?", pal, 9.2)
    arrow(ax, 0.45 + pw / 2, 3.2, 0.45 + pw / 2, 2.55, pal)
    t(ax, 0.45 + pw / 2 + 0.15, 2.88, "one step", pal, 8.6, color="muted", ha="left")
    box(ax, 1.9, 1.55, 2.7, 0.95, pal, "c3", "f3")
    t(ax, 3.25, 2.02, "Answer: 14 euros", pal, 11, "bold", "c3")
    t(ax, 0.45 + pw / 2, 0.95, "Fast and cheap. Fine when the answer is easy to see.", pal, 9, color="muted")
    # right panel
    rx = 6.55
    box(ax, rx, 0.45, pw, 4.35, pal, "edge", "card", lw=1.2)
    t(ax, rx + pw / 2, 4.45, "Reasoning trace, then answer", pal, 12.5, "bold", "c2")
    box(ax, rx + 0.35, 3.25, pw - 0.7, 0.8, pal, "c0", "f0")
    t(ax, rx + 0.35 + (pw - 0.7) / 2, 3.65, "Question: a shop sells 3 pens for 6 euros.\nWhat do 7 pens cost?", pal, 9.2)
    arrow(ax, rx + pw / 2, 3.2, rx + pw / 2, 2.95, pal)
    box(ax, rx + 0.35, 1.45, pw - 0.7, 1.45, pal, "c1", "f1")
    t(ax, rx + 0.55, 2.55, "<think>", pal, 9, "bold", "c1", ha="left", family="DejaVu Sans Mono")
    t(ax, rx + 0.55, 2.18, "One pen costs 6 / 3 = 2 euros.", pal, 9.2, ha="left")
    t(ax, rx + 0.55, 1.86, "Seven pens cost 7 × 2 = 14 euros.", pal, 9.2, ha="left")
    t(ax, rx + 0.55, 1.58, "</think>", pal, 9, "bold", "c1", ha="left", family="DejaVu Sans Mono")
    arrow(ax, rx + pw / 2, 1.4, rx + pw / 2, 1.18, pal)
    box(ax, rx + 1.45, 0.62, 2.7, 0.55, pal, "c3", "f3")
    t(ax, rx + 2.8, 0.9, "Answer: 14 euros", pal, 11, "bold", "c3")
    return save(fig, "rm-direct-vs-trace", theme)


def rm_two_knobs(pal, theme):
    W, H = 12.6, 5.8
    fig, ax = canvas(W, H, pal)
    title(ax, W, H, "Two knobs that make a model reason better",
          "One is turned while the model is trained. The other is turned when the question arrives.", pal)
    # centre
    box(ax, 4.75, 2.05, 3.1, 1.5, pal, "c3", "f3")
    t(ax, 6.3, 3.05, "Reasoning model", pal, 12, "bold", "c3")
    t(ax, 6.3, 2.55, "a language model that\nspends work on the problem", pal, 9, color="muted")
    # left knob
    box(ax, 0.45, 1.05, 3.6, 3.5, pal, "c0", "f0")
    t(ax, 2.25, 4.15, "Training-time knob", pal, 12, "bold", "c0")
    for i, s in enumerate(["supervised fine-tuning\non good traces", "reinforcement learning\nwith a verifier (RLVR)", "distillation from\na larger reasoner"]):
        yy = 3.45 - i * 0.82
        box(ax, 0.75, yy - 0.32, 3.0, 0.66, pal, "c0", "card", lw=1.1)
        t(ax, 2.25, yy, s, pal, 9)
    t(ax, 2.25, 0.7, "Paid once, when the model is built", pal, 9, color="muted")
    # right knob
    box(ax, 8.55, 1.05, 3.6, 3.5, pal, "c2", "f2")
    t(ax, 10.35, 4.15, "Test-time knob", pal, 12, "bold", "c2")
    for i, s in enumerate(["a longer chain of thought", "several attempts,\nthen a vote or a pick", "a second pass\nthat checks and revises"]):
        yy = 3.45 - i * 0.82
        box(ax, 8.85, yy - 0.32, 3.0, 0.66, pal, "c2", "card", lw=1.1)
        t(ax, 10.35, yy, s, pal, 9)
    t(ax, 10.35, 0.7, "Paid again, on every question", pal, 9, color="muted")
    arrow(ax, 4.1, 2.8, 4.7, 2.8, pal)
    arrow(ax, 8.5, 2.8, 7.9, 2.8, pal)
    return save(fig, "rm-two-knobs", theme)


# ---------------------------------------------------------------- 3. evolution
def er_timeline(pal, theme):
    W, H = 12.6, 7.4
    fig, ax = canvas(W, H, pal)
    title(ax, W, H, "Evolution of reasoning models",
          "Each stage exists because the previous one left a problem.", pal)
    stages = [
        ("2022", "Think\nstep by step", "chain-of-thought\nprompting", 0),
        ("2022–23", "Many attempts,\nthen a vote", "self-consistency,\nbest-of-N", 1),
        ("2024", "A model that\nthinks longer", "OpenAI o1,\ntest-time compute", 2),
        ("2025", "Learn to reason\nfrom a checker", "RLVR, GRPO,\nDeepSeek-R1", 3),
        ("2025", "Smaller students\nlearn the traces", "distillation into\nsmall open models", 0),
        ("2025–26", "One model,\nseveral efforts", "thinking modes,\nlength control", 1),
    ]
    walls = ["one pass,\nprompt only", "closed recipe,\npaid per question", "expensive to run,\nneeds a checker",
             "the teacher is\nstill large", "long answers\ncost money"]
    xs = [2.1, 6.3, 10.5]
    bw, bh = 2.7, 1.5
    yt, yb = 5.05, 2.55
    pos = []
    for i, (yr, name, sub, c) in enumerate(stages):
        x = xs[i] if i < 3 else xs[5 - i]
        y = yt if i < 3 else yb
        pos.append((x, y))
        box(ax, x - bw / 2, y - bh / 2, bw, bh, pal, f"c{c}", f"f{c}")
        t(ax, x - bw / 2 + 0.2, y + bh / 2 - 0.24, yr, pal, 8.8, "bold", f"c{c}", ha="left")
        t(ax, x, y + 0.1, name, pal, 11, "bold")
        t(ax, x, y - 0.47, sub, pal, 8.8, color="muted")
    for i in range(5):
        (x1, y1), (x2, y2) = pos[i], pos[i + 1]
        if y1 == y2:
            d = 1 if x2 > x1 else -1
            arrow(ax, x1 + d * (bw / 2 + 0.05), y1, x2 - d * (bw / 2 + 0.05), y2, pal)
            mx = (x1 + x2) / 2
            t(ax, mx, y1 - bh / 2 - 0.42, "left open:", pal, 7.6, "bold", color="muted")
            t(ax, mx, y1 - bh / 2 - 0.92, walls[i], pal, 8.2, color="muted")
        else:
            arrow(ax, x1, y1 - bh / 2 - 0.05, x2, y2 + bh / 2 + 0.05, pal)
            t(ax, x1 - 0.25, (y1 + y2) / 2 + 0.2, "left open:", pal, 7.6, "bold", color="muted", ha="right")
            t(ax, x1 - 0.25, (y1 + y2) / 2 - 0.25, walls[i], pal, 8.2, color="muted", ha="right")
    t(ax, W / 2, 0.35, "Under each arrow: the problem that stage left open, and that the next stage tried to solve.", pal, 9, color="muted")
    return save(fig, "er-timeline", theme)


def er_signal(pal, theme):
    W, H = 12.6, 4.6
    fig, ax = canvas(W, H, pal)
    title(ax, W, H, "Where the reasoning skill comes from",
          "Over time, the skill moved from the prompt into the weights, and then into smaller models.", pal)
    cards = [
        ("In the prompt", "2022", "Show a few worked\nexamples, or just say\n\"think step by step\".", "c0", "f0"),
        ("In the sampling", "2022–24", "Draw many attempts and\nvote, pick or search.\nNothing is trained.", "c1", "f1"),
        ("In the weights", "2024–25", "Train with a verifier so the\nmodel learns to plan,\ncheck and retry.", "c2", "f2"),
        ("Passed on", "2025–26", "Distil the traces into\nsmaller models; mix\nthinking and effort.", "c3", "f3"),
    ]
    bw, bh, gap = 2.7, 2.3, 0.45
    x0 = (W - (4 * bw + 3 * gap)) / 2
    y = 0.7
    for i, (name, yr, sub, c, f) in enumerate(cards):
        x = x0 + i * (bw + gap)
        box(ax, x, y, bw, bh, pal, c, f)
        t(ax, x + bw / 2, y + bh - 0.38, name, pal, 12, "bold", c)
        t(ax, x + bw / 2, y + bh - 0.78, yr, pal, 8.8, "bold", color="muted")
        t(ax, x + bw / 2, y + 0.72, sub, pal, 9)
        if i < 3:
            arrow(ax, x + bw + 0.05, y + bh / 2, x + bw + gap - 0.05, y + bh / 2, pal)
    return save(fig, "er-where-skill-lives", theme)


# ---------------------------------------------------------------- 4. inference-time scaling
def its_vote(pal, theme):
    W, H = 12.6, 6.0
    fig, ax = canvas(W, H, pal)
    title(ax, W, H, "One attempt, or several attempts and a vote",
          "Self-consistency samples many chains of thought and keeps the answer that appears most often.", pal)
    box(ax, 0.45, 0.5, 4.3, 4.3, pal, "edge", "card", lw=1.2)
    t(ax, 2.6, 4.45, "One chain of thought", pal, 12, "bold", "c0")
    box(ax, 1.35, 3.35, 2.5, 0.62, pal, "c0", "f0")
    t(ax, 2.6, 3.66, "Question", pal, 10, "bold", "c0")
    arrow(ax, 2.6, 3.32, 2.6, 2.85, pal)
    box(ax, 1.35, 2.2, 2.5, 0.62, pal, "c1", "f1")
    t(ax, 2.6, 2.51, "one trace", pal, 10, color="c1")
    arrow(ax, 2.6, 2.17, 2.6, 1.7, pal)
    box(ax, 1.35, 1.05, 2.5, 0.62, pal, "c3", "f3")
    t(ax, 2.6, 1.36, "answer: 42", pal, 10, "bold", "c3")
    rx = 5.15
    box(ax, rx, 0.5, 7.0, 4.3, pal, "edge", "card", lw=1.2)
    t(ax, rx + 3.5, 4.45, "Self-consistency: five sampled traces", pal, 12, "bold", "c2")
    box(ax, rx + 0.25, 2.25, 1.45, 0.7, pal, "c0", "f0")
    t(ax, rx + 0.975, 2.6, "Question", pal, 10, "bold", "c0")
    traces = [("trace 1", "42", True), ("trace 2", "36", False), ("trace 3", "42", True),
              ("trace 4", "42", True), ("trace 5", "40", False)]
    tx = rx + 2.2
    tw = 1.35
    ys = [3.85 - i * 0.68 for i in range(5)]
    for i, (nm, ans, ok) in enumerate(traces):
        yy = ys[i]
        c, f = ("c2", "f2") if ok else ("c3", "f3")
        box(ax, tx, yy - 0.26, tw, 0.52, pal, c, f, lw=1.2)
        t(ax, tx + tw / 2, yy, nm, pal, 9, color=c)
        arrow(ax, rx + 1.72, 2.6, tx - 0.05, yy, pal, lw=1.1)
        arrow(ax, tx + tw + 0.04, yy, tx + tw + 0.5, yy, pal, lw=1.1)
        t(ax, tx + tw + 0.78, yy, ans, pal, 10, "bold", c)
    # gather answers on a vertical bus, then into the vote box
    bus = tx + tw + 1.15
    for yy in ys:
        ax.plot([tx + tw + 1.02, bus], [yy, yy], color=pal["arrow"], lw=1.0, zorder=3)
    ax.plot([bus, bus], [ys[-1], ys[0]], color=pal["arrow"], lw=1.0, zorder=3)
    vx = bus + 0.45
    box(ax, vx, 1.95, 1.55, 1.3, pal, "c2", "f2")
    t(ax, vx + 0.775, 2.88, "vote", pal, 10.5, "bold", "c2")
    t(ax, vx + 0.775, 2.4, "42: 3 votes\n36: 1,  40: 1", pal, 8.4, color="muted")
    arrow(ax, bus, 2.6, vx - 0.04, 2.6, pal, lw=1.2)
    t(ax, rx + 3.5, 0.8, "Majority answer: 42", pal, 10.5, "bold", "c2")
    return save(fig, "its-vote", theme)


def its_refine(pal, theme):
    W, H = 12.6, 5.2
    fig, ax = canvas(W, H, pal)
    title(ax, W, H, "A second look: the self-refinement loop",
          "The model writes an attempt, checks it, and revises it, until a check passes or the budget runs out.", pal)
    y, bh = 2.05, 1.35
    items = [
        (0.5, 2.3, "Question", "c0", "f0"),
        (3.55, 2.5, "Attempt", "c1", "f1"),
        (6.8, 2.6, "Check or critique", "c2", "f2"),
        (10.15, 2.0, "Final answer", "c3", "f3"),
    ]
    for x, w, nm, c, f in items:
        box(ax, x, y, w, bh, pal, c, f)
        t(ax, x + w / 2, y + bh / 2, nm, pal, 11.5, "bold", c)
    arrow(ax, 2.85, y + bh / 2, 3.5, y + bh / 2, pal)
    arrow(ax, 6.1, y + bh / 2, 6.75, y + bh / 2, pal)
    arrow(ax, 9.45, y + bh / 2, 10.1, y + bh / 2, pal)
    t(ax, 9.78, y + bh / 2 + 0.28, "passes", pal, 8.6, color="muted")
    # loop back
    cx = 6.8 + 1.3
    ax.plot([cx, cx], [y - 0.02, 1.15], color=pal["arrow"], lw=1.6, zorder=3)
    ax.plot([cx, 4.8], [1.15, 1.15], color=pal["arrow"], lw=1.6, zorder=3)
    arrow(ax, 4.8, 1.15, 4.8, y - 0.05, pal)
    t(ax, (cx + 4.8) / 2, 0.78, "fails: revise the attempt, then check again", pal, 9, color="muted")
    t(ax, 8.05, y - 0.35, "", pal)
    t(ax, W / 2, 4.0 - 0.25, "", pal)
    t(ax, 8.1, y + bh + 0.0, "", pal)
    # note under check
    t(ax, cx, y + bh + 0.3, "a verifier, tests, or the model itself", pal, 8.6, color="muted")
    return save(fig, "its-refine", theme)


# ---------------------------------------------------------------- 5. RL for reasoning
def rl_group(pal, theme):
    W, H = 12.6, 6.2
    fig, ax = canvas(W, H, pal)
    title(ax, W, H, "GRPO in outline: a group of attempts, marked by a verifier",
          "Each attempt is compared with the average of its group. No separate critic network is needed.", pal)
    box(ax, 0.4, 2.45, 1.9, 1.0, pal, "c0", "f0")
    t(ax, 1.35, 2.95, "Problem", pal, 11, "bold", "c0")
    rows = [("attempt 1", "correct", 1, "+0.5"), ("attempt 2", "wrong", 0, "−0.5"),
            ("attempt 3", "correct", 1, "+0.5"), ("attempt 4", "wrong", 0, "−0.5")]
    ax0, aw = 3.0, 2.3
    vx, vw = 6.0, 2.2
    gx, gw = 8.9, 1.5
    for i, (nm, verdict, r, adv) in enumerate(rows):
        yy = 4.35 - i * 0.95
        box(ax, ax0, yy - 0.33, aw, 0.66, pal, "c1", "f1", lw=1.2)
        t(ax, ax0 + aw / 2, yy, nm, pal, 10, color="c1")
        arrow(ax, 2.32, 2.95, ax0 - 0.05, yy, pal, lw=1.1)
        arrow(ax, ax0 + aw + 0.05, yy, vx - 0.05, yy, pal, lw=1.1)
        ok = r == 1
        c, f = ("c2", "f2") if ok else ("bad", "fbad")
        box(ax, vx, yy - 0.33, vw, 0.66, pal, c, f, lw=1.2)
        t(ax, vx + vw / 2, yy, f"{verdict}   r = {r}", pal, 10, "bold", c)
        arrow(ax, vx + vw + 0.05, yy, gx - 0.05, yy, pal, lw=1.1)
        box(ax, gx, yy - 0.33, gw, 0.66, pal, c, "card", lw=1.2)
        t(ax, gx + gw / 2, yy, f"A = {adv}", pal, 10, "bold", c)
    t(ax, ax0 + aw / 2, 4.95, "group of attempts", pal, 9.5, "bold", "c1")
    t(ax, vx + vw / 2, 4.95, "verifier", pal, 9.5, "bold", color="muted")
    t(ax, gx + gw / 2, 4.95, "advantage", pal, 9.5, "bold", color="muted")
    # update
    ux = 10.85
    box(ax, ux, 2.2, 1.45, 1.5, pal, "c3", "f3")
    t(ax, ux + 0.72, 2.95, "Update\nthe model", pal, 10, "bold", "c3")
    for i in range(4):
        yy = 4.35 - i * 0.95
        arrow(ax, gx + gw + 0.05, yy, ux - 0.05, 2.95, pal, lw=1.0)
    t(ax, W / 2, 0.45, "Group mean reward = 0.5.   Advantage ≈ (reward − group mean) / group spread.   Positive: make it more likely. Negative: less likely.", pal, 9, color="muted")
    return save(fig, "rl-group", theme)


def rl_pipeline(pal, theme):
    W, H = 12.6, 5.2
    fig, ax = canvas(W, H, pal)
    title(ax, W, H, "A DeepSeek-R1-style recipe, in two halves",
          "Reinforcement learning grows the reasoner. Distillation passes it on to smaller models.", pal)
    y, bh = 1.55, 1.7
    steps = [
        (0.45, 2.5, "Base model", "pretrained, not yet\na careful reasoner", "c0", "f0"),
        (3.55, 2.9, "RLVR with GRPO", "reward checkable answers;\nlong traces emerge", "c1", "f1"),
        (7.05, 2.6, "Large reasoner", "e.g. DeepSeek-R1,\n671B parameters", "c2", "f2"),
        (10.25, 1.95, "Small students", "trained on the\nteacher's traces", "c3", "f3"),
    ]
    for x, w, nm, sub, c, f in steps:
        box(ax, x, y, w, bh, pal, c, f)
        t(ax, x + w / 2, y + bh - 0.5, nm, pal, 11.5, "bold", c)
        t(ax, x + w / 2, y + 0.55, sub, pal, 9, color="muted")
    arrow(ax, 2.98, y + bh / 2, 3.5, y + bh / 2, pal)
    arrow(ax, 6.48, y + bh / 2, 7.0, y + bh / 2, pal)
    arrow(ax, 9.68, y + bh / 2, 10.2, y + bh / 2, pal)
    t(ax, 9.95, y - 0.32, "distillation", pal, 8.6, color="muted")
    t(ax, 5.05, 0.95, "This page: learning from a verifier", pal, 9.5, "bold", "c1")
    t(ax, 11.2, 0.95, "What is distillation?", pal, 9.5, "bold", "c3")
    ax.plot([0.45, 9.65], [1.3, 1.3], color=pal["c1"], lw=1.2, zorder=3)
    ax.plot([10.25, 12.2], [1.3, 1.3], color=pal["c3"], lw=1.2, zorder=3)
    t(ax, 5.0, y + bh + 0.42, "Cold-start traces and rejection sampling\ncan be added between stages.", pal, 8.6, color="muted")
    return save(fig, "rl-pipeline", theme)


def ev_pipeline(pal, theme):
    W, H = 12.6, 4.8
    fig, ax = canvas(W, H, pal)
    title(ax, W, H, "How an outcome verifier grades one answer",
          "Only the final answer is compared with the gold answer. The working is not read.", pal)
    y, bh = 1.7, 1.55
    steps = [
        (0.4, 1.9, "Problem", "with a known\ngold answer", "c0", "f0"),
        (2.85, 2.2, "Model trace", "working, then\nthe final answer", "c1", "f1"),
        (5.6, 2.3, "Extract", "read the boxed or\nlast stated answer", "c1", "f1"),
        (8.45, 2.1, "Normalise", "same form: fractions,\nunits, spacing", "c2", "f2"),
        (10.95, 1.3, "Compare", "", "c3", "f3"),
    ]
    for x, w, nm, sub, c, f in steps:
        box(ax, x, y, w, bh, pal, c, f)
        if sub:
            t(ax, x + w / 2, y + bh - 0.48, nm, pal, 11.5, "bold", c)
            t(ax, x + w / 2, y + 0.52, sub, pal, 8.8, color="muted")
        else:
            t(ax, x + w / 2, y + bh / 2, nm, pal, 11.5, "bold", c)
    for (x, w, *_), (x2, *_) in zip(steps, steps[1:]):
        arrow(ax, x + w + 0.04, y + bh / 2, x2 - 0.04, y + bh / 2, pal)
    cx = 10.95 + 0.65
    box(ax, cx - 0.55, 0.35, 1.1, 0.6, pal, "c2", "f2", lw=1.2)
    t(ax, cx, 0.65, "tick", pal, 10, "bold", "c2")
    box(ax, cx - 0.55, 3.35 - 0.0, 1.1, 0.0, pal, "c2", "f2", lw=0)
    arrow(ax, cx, y - 0.03, cx, 1.0, pal)
    t(ax, cx + 0.0, 1.2, "", pal)
    t(ax, W / 2, 0.0 + 0.0, "", pal)
    t(ax, cx, 3.5, "", pal)
    return save(fig, "ev-verifier-pipeline", theme)


def ev_pipeline2(pal, theme):
    # redraw with tick/cross outputs to the right of compare for clarity
    W, H = 12.6, 4.6
    fig, ax = canvas(W, H, pal)
    title(ax, W, H, "How an outcome verifier grades one answer",
          "Only the final answer is compared with the gold answer. The working is not read.", pal)
    y, bh = 1.55, 1.55
    steps = [
        (0.4, 1.8, "Problem", "with a known\ngold answer", "c0", "f0"),
        (2.7, 2.1, "Model trace", "working, then\nthe final answer", "c1", "f1"),
        (5.3, 2.1, "Extract", "read the boxed or\nlast stated answer", "c1", "f1"),
        (7.9, 2.0, "Normalise", "same form: fractions,\nunits, spacing", "c2", "f2"),
        (10.4, 1.8, "Compare", "with the\ngold answer", "c3", "f3"),
    ]
    for x, w, nm, sub, c, f in steps:
        box(ax, x, y, w, bh, pal, c, f)
        t(ax, x + w / 2, y + bh - 0.48, nm, pal, 11.5, "bold", c)
        t(ax, x + w / 2, y + 0.52, sub, pal, 8.8, color="muted")
    for (x, w, *_), (x2, *_) in zip(steps, steps[1:]):
        arrow(ax, x + w + 0.04, y + bh / 2, x2 - 0.04, y + bh / 2, pal)
    t(ax, W / 2, 0.75, "Result: a tick or a cross for this problem. Accuracy is the share of ticks over the test set.", pal, 9.5, color="muted")
    # gold answer feeds compare from below
    gx = 10.4 + 0.9
    box(ax, gx - 0.9, 0.98 - 0.0, 1.8, 0.0, pal, "c0", "f0", lw=0)
    return save(fig, "ev-verifier-pipeline", theme)


def ev_path(pal, theme):
    W, H = 12.6, 5.8
    fig, ax = canvas(W, H, pal)
    title(ax, W, H, "The boxed answer and the working can disagree",
          "An outcome check sees only the last line. A process check reads the steps.", pal)
    pw = 5.6
    panels = [
        (0.45, "Right answer, faulty working", "c3",
         ["A rectangle is 6 cm by 4 cm.", "Area = 6 × 4 = 24", "(used the area by mistake)", "Perimeter = 24 cm"],
         "Outcome check: tick (24 is right)", "Process check: finds the slip on line 2", False),
        (6.55, "Sound method, slip at the end", "c1",
         ["A rectangle is 6 cm by 4 cm.", "Perimeter = 2 × (length + width)", "= 2 × (6 + 4)", "= 2 × 10 = 22 cm"],
         "Outcome check: cross (22 is wrong)", "Process check: the method was right", True),
    ]
    for x, head, c, lines, oc, pc, sound in panels:
        box(ax, x, 0.4, pw, 4.3, pal, "edge", "card", lw=1.2)
        t(ax, x + pw / 2, 4.35, head, pal, 12, "bold", c)
        box(ax, x + 0.35, 1.85, pw - 0.7, 2.1, pal, c, "f3" if c == "c3" else "f1", lw=1.1)
        for i, ln in enumerate(lines):
            yy = 3.6 - i * 0.45
            last = i == len(lines) - 1
            t(ax, x + 0.6, yy, ln, pal, 9.6, "bold" if last else "regular", ha="left",
              family="DejaVu Sans Mono" if i > 0 else FONT)
        t(ax, x + pw / 2, 1.38, oc, pal, 9.6, "bold", "c2" if not sound else "bad")
        t(ax, x + pw / 2, 0.9, pc, pal, 9.6, color="muted")
    return save(fig, "ev-answer-vs-path", theme)


FIGS = [ft_pipeline, ft_lora, rm_direct_vs_trace, rm_two_knobs, er_timeline, er_signal,
        its_vote, its_refine, rl_group, rl_pipeline, ev_pipeline2, ev_path]

if __name__ == "__main__":
    for fn in FIGS:
        for theme, pal in (("light", LIGHT), ("dark", DARK)):
            p = fn(pal, theme)
            im = Image.open(p)
            print(p.name, im.size, p.stat().st_size // 1024, "KB")
