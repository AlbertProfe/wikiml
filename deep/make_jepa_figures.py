#!/usr/bin/env python3
"""Figures for deep/jepa.qmd, drawn with matplotlib.

  jepa-training-loop-{light,dark}.svg   the JEPA training loop
  jepa-toy-training-{light,dark}.svg    toy NumPy JEPA: loss and embedding spread, with and without the EMA target

Run from the repository root:  python3 deep/make_jepa_figures.py
"""
import os
import numpy as np
import matplotlib
matplotlib.use("svg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "images", "deep")

THEMES = {
    "light": dict(bg="#ffffff", fg="#1f2328", muted="#57606a", line="#57606a",
                  ctx="#dbeafe", ctx_e="#2563eb", tgt="#dcfce7", tgt_e="#16a34a",
                  pred="#fef3c7", pred_e="#d97706", loss="#fee2e2", loss_e="#dc2626",
                  inp="#f3f4f6", inp_e="#6b7280", ema="#7c3aed",
                  jepa="#2563eb", naive="#dc2626", grid="#e5e7eb"),
    "dark": dict(bg="#191724", fg="#e0def4", muted="#908caa", line="#908caa",
                 ctx="#1e3a5f", ctx_e="#7aa2f7", tgt="#1f3d2b", tgt_e="#6fcf97",
                 pred="#4a3b12", pred_e="#f6c177", loss="#4a1f24", loss_e="#eb6f92",
                 inp="#26233a", inp_e="#908caa", ema="#c4a7e7",
                 jepa="#7aa2f7", naive="#eb6f92", grid="#403d52"),
}


def box(ax, x, y, w, h, text, fc, ec, fg, fs=10.5, lw=1.6, weight="normal"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=fc, ec=ec, lw=lw))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", color=fg, fontsize=fs,
            weight=weight, linespacing=1.35)


def arrow(ax, p, q, color, lw=1.6, style="-|>", ls="-", rad=0.0):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=14, color=color, lw=lw,
                                 linestyle=ls, connectionstyle=f"arc3,rad={rad}",
                                 shrinkA=0, shrinkB=0))


def loop(theme):
    c = THEMES[theme]
    fig, ax = plt.subplots(figsize=(11, 6.6))
    fig.patch.set_facecolor(c["bg"]); ax.set_facecolor(c["bg"])
    ax.set_xlim(0, 22); ax.set_ylim(0, 13.2); ax.axis("off")

    ax.text(11, 12.6, "The JEPA training loop", ha="center", va="center", color=c["fg"],
            fontsize=15, weight="bold")

    # inputs
    box(ax, 0.6, 8.6, 4.2, 1.7, "Context x\nvisible part\n(left half)", c["inp"], c["inp_e"], c["fg"])
    box(ax, 0.6, 2.4, 4.2, 1.7, "Target y\nthe whole signal\n(or the hidden part)", c["inp"], c["inp_e"], c["fg"])

    # encoders
    box(ax, 6.4, 8.6, 4.4, 1.7, "Context encoder\n" + r"$f_\theta$", c["ctx"], c["ctx_e"], c["fg"], weight="bold")
    box(ax, 6.4, 2.4, 4.4, 1.7, "Target encoder\n" + r"$f_{\bar\theta}$", c["tgt"], c["tgt_e"], c["fg"], weight="bold")
    ax.text(8.6, 2.15, "no gradient (stop-grad)", ha="center", va="center", color=c["tgt_e"], fontsize=9.5)

    # predictor
    box(ax, 12.4, 8.6, 4.2, 1.7, "Predictor\n" + r"$g_\phi$" + "\n(+ target positions)", c["pred"], c["pred_e"], c["fg"], weight="bold")

    # embeddings labels
    arrow(ax, (4.8, 9.45), (6.4, 9.45), c["line"])
    arrow(ax, (4.8, 3.25), (6.4, 3.25), c["line"])
    arrow(ax, (10.8, 9.45), (12.4, 9.45), c["line"])
    ax.text(11.6, 9.85, r"$s_x$", ha="center", color=c["muted"], fontsize=11)

    # loss
    box(ax, 16.9, 4.7, 5.0, 3.1, "", c["loss"], c["loss_e"], c["fg"])
    ax.text(19.4, 6.85, "Loss in\nembedding space\n" + r"$D(\hat s_y,\, s_y)$", ha="center", va="center", color=c["fg"], fontsize=10.5, weight="bold", linespacing=1.35)
    arrow(ax, (16.6, 9.45), (19.5, 9.45), c["line"], style="-")
    arrow(ax, (19.5, 9.45), (19.5, 7.8), c["line"])
    ax.text(18.0, 9.85, r"$\hat s_y$  prediction", ha="center", color=c["muted"], fontsize=10.5)

    arrow(ax, (10.8, 3.25), (19.5, 3.25), c["line"], style="-")
    arrow(ax, (19.5, 3.25), (19.5, 4.7), c["line"])
    ax.text(15.0, 3.65, r"$s_y$  target embedding", ha="center", color=c["muted"], fontsize=10.5)

    # EMA arrow between encoders
    arrow(ax, (8.6, 8.6), (8.6, 4.1), c["ema"], lw=2.0, ls=(0, (5, 3)))
    ax.text(8.25, 6.35, "EMA\n" + r"$\bar\theta \leftarrow m\,\bar\theta + (1-m)\,\theta$",
            ha="right", va="center", color=c["ema"], fontsize=10.5, linespacing=1.5)

    # gradient update, drawn as a note inside the loss box
    ax.text(19.4, 5.25, "gradients update the predictor\nand the context encoder only", ha="center",
            va="center", color=c["loss_e"], fontsize=8.6, linespacing=1.35)

    ax.text(11, 0.75, "The loss compares embeddings, never raw values. The target encoder is not trained by gradient descent:\n"
            "it follows the context encoder slowly, through the exponential moving average (EMA).",
            ha="center", va="center", color=c["muted"], fontsize=10, linespacing=1.4)

    fig.savefig(os.path.join(OUT, f"jepa-training-loop-{theme}.svg"), facecolor=c["bg"], bbox_inches="tight")
    plt.close(fig)


# ---- toy model, same code as the runnable cells on the page ----
T = 16
LEFT = np.arange(0, 8)
RIGHT = np.arange(8, 16)
ALL = np.arange(16)


def make_signals(rng, n):
    t = np.arange(T) / T
    freqs = rng.choice([1, 2, 3], size=n)
    amps = rng.uniform(0.6, 1.0, size=n)
    phases = rng.uniform(0, 2 * np.pi, size=n)
    x = amps[:, None] * np.sin(2 * np.pi * freqs[:, None] * t[None, :] + phases[:, None])
    return x + rng.normal(scale=0.05, size=x.shape), freqs


def inputs(x, visible):
    v = np.zeros_like(x); v[:, visible] = x[:, visible]
    flag = np.zeros_like(x); flag[:, visible] = 1.0
    return np.concatenate([v, flag], axis=1)


def spread(s):
    return float(s.std(axis=0).mean())


def train(mode="jepa", steps=3000, lr=0.05, m=0.99, seed=0, d=4, hid=32, every=50):
    rng = np.random.default_rng(seed)
    init = lambda a, b: rng.normal(scale=1 / np.sqrt(a), size=(a, b))
    Wc1 = init(2 * T, hid); bc1 = np.zeros(hid); Wc2 = init(hid, d); bc2 = np.zeros(d)
    Wt1, bt1, Wt2, bt2 = Wc1.copy(), bc1.copy(), Wc2.copy(), bc2.copy()
    P1 = init(d, 16); bp1 = np.zeros(16); P2 = init(16, d); bp2 = np.zeros(d)
    hist = []

    def enc_c(u):
        h = np.tanh(u @ Wc1 + bc1); return h @ Wc2 + bc2, h

    def enc_t(u):
        h = np.tanh(u @ Wt1 + bt1); return h @ Wt2 + bt2, h

    for s in range(steps + 1):
        x, _ = make_signals(rng, 64)
        uc = inputs(x, LEFT)
        sc, hc = enc_c(uc)
        hp = np.tanh(sc @ P1 + bp1); p = hp @ P2 + bp2
        if mode == "jepa":
            ut = inputs(x, ALL); st, ht = enc_t(ut)
        else:
            ut = inputs(x, RIGHT); st, ht = enc_c(ut)
        err = p - st
        loss = float((err ** 2).mean())
        if s % every == 0 or s == steps:
            xe, _ = make_signals(np.random.default_rng(99), 300)
            e = enc_t(inputs(xe, ALL))[0] if mode == "jepa" else enc_c(inputs(xe, ALL))[0]
            hist.append((s, loss, spread(e)))
        if s == steps:
            break
        g = 2 * err / err.size
        gP2 = hp.T @ g; gbp2 = g.sum(0)
        ghp = (g @ P2.T) * (1 - hp ** 2)
        gP1 = sc.T @ ghp; gbp1 = ghp.sum(0)
        gsc = ghp @ P1.T
        gWc2 = hc.T @ gsc; gbc2 = gsc.sum(0)
        ghc = (gsc @ Wc2.T) * (1 - hc ** 2)
        gWc1 = uc.T @ ghc; gbc1 = ghc.sum(0)
        if mode == "naive":
            gst = -g
            gWc2 = gWc2 + ht.T @ gst; gbc2 = gbc2 + gst.sum(0)
            ght = (gst @ Wc2.T) * (1 - ht ** 2)
            gWc1 = gWc1 + ut.T @ ght; gbc1 = gbc1 + ght.sum(0)
        P1 -= lr * gP1; bp1 -= lr * gbp1; P2 -= lr * gP2; bp2 -= lr * gbp2
        Wc1 -= lr * gWc1; bc1 -= lr * gbc1; Wc2 -= lr * gWc2; bc2 -= lr * gbc2
        if mode == "jepa":
            Wt1 = m * Wt1 + (1 - m) * Wc1; bt1 = m * bt1 + (1 - m) * bc1
            Wt2 = m * Wt2 + (1 - m) * Wc2; bt2 = m * bt2 + (1 - m) * bc2
    return np.array(hist)


def curves(theme, runs):
    c = THEMES[theme]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    fig.patch.set_facecolor(c["bg"])
    labels = {"jepa": "JEPA: EMA target encoder, stop-gradient",
              "naive": "Naive: one shared encoder, gradients on both sides"}
    colors = {"jepa": c["jepa"], "naive": c["naive"]}
    for ax in axes:
        ax.set_facecolor(c["bg"])
        for sp in ax.spines.values():
            sp.set_color(c["grid"])
        ax.tick_params(colors=c["muted"], labelsize=9)
        ax.grid(True, color=c["grid"], lw=0.7)
        ax.set_xlabel("training step", color=c["fg"], fontsize=10)
    for mode, h in runs.items():
        axes[0].plot(h[:, 0], h[:, 1], color=colors[mode], lw=2, label=labels[mode])
        axes[1].plot(h[:, 0], h[:, 2], color=colors[mode], lw=2, label=labels[mode])
    axes[0].set_yscale("log")
    axes[0].set_title("Loss in embedding space", color=c["fg"], fontsize=12)
    axes[0].set_ylabel("mean squared error (log scale)", color=c["fg"], fontsize=10)
    axes[1].set_title("Embedding spread: how different the inputs stay", color=c["fg"], fontsize=12)
    axes[1].set_ylabel("average standard deviation across inputs", color=c["fg"], fontsize=10)
    axes[1].set_ylim(0, None)
    axes[1].axhline(0, color=c["muted"], lw=1, ls=":")
    axes[1].text(2950, 0.012, "0 = collapse: every input gets the same embedding", ha="right",
                 color=c["muted"], fontsize=8.8)
    leg = axes[0].legend(frameon=False, fontsize=9, loc="upper right")
    for t in leg.get_texts():
        t.set_color(c["fg"])
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, f"jepa-toy-training-{theme}.svg"), facecolor=c["bg"])
    plt.close(fig)


if __name__ == "__main__":
    runs = {m: train(m) for m in ("jepa", "naive")}
    for m, h in runs.items():
        print(m, "start", np.round(h[0], 4), "end", np.round(h[-1], 4))
    for theme in THEMES:
        loop(theme)
        curves(theme, runs)
    for f in sorted(os.listdir(OUT)):
        if f.startswith("jepa-t"):
            print(f, os.path.getsize(os.path.join(OUT, f)))
