"""Own teaching diagrams for Classic ML: Naive Bayes.

Three light/dark SVG pairs, original to the wiki, in the same style as
make_linear_regression_diagrams.py and make_logistic_regression_diagrams.py:
  naive-bayes-bayes-update-{light,dark}.svg
  naive-bayes-gaussian-distributions-{light,dark}.svg
  naive-bayes-laplace-smoothing-{light,dark}.svg
Run:  python algorithms/make_naive_bayes_diagrams.py
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

matplotlib.rcParams["svg.fonttype"] = "path"
matplotlib.rcParams["font.family"] = "DejaVu Sans"

OUT = Path(__file__).resolve().parents[1] / "images" / "algorithms"
OUT.mkdir(parents=True, exist_ok=True)

LIGHT = {
    "bg": "#f7f7f8", "text": "#2a2a2e", "muted": "#5c5c66", "card": "#ffffff",
    "edge": "#c9c9d1", "point": "#3b6d8c", "line": "#2a2a2e", "resid": "#b5532e",
    "curve": "#3d6b4f", "bad": "#b5532e", "fill": "#e8f1f6", "mark": "#5b4a8a",
}
DARK = {
    "bg": "#232136", "text": "#e0def4", "muted": "#a8a4c0", "card": "#2a273f",
    "edge": "#4a4668", "point": "#9ccfd8", "line": "#e0def4", "resid": "#ebbcba",
    "curve": "#9ece6a", "bad": "#eb6f92", "fill": "#2d3a4a", "mark": "#c4a7e1",
}


def _style(ax, pal, title, xlabel=None, ylabel=None):
    ax.set_facecolor(pal["card"])
    for s in ax.spines.values():
        s.set_color(pal["edge"])
        s.set_linewidth(1.2)
    ax.tick_params(left=False, bottom=False, labelleft=False, labelbottom=False)
    ax.set_title(title, color=pal["text"], fontsize=13, fontweight="bold", pad=12)
    if xlabel:
        ax.set_xlabel(xlabel, color=pal["muted"], fontsize=11, labelpad=8)
    if ylabel:
        ax.set_ylabel(ylabel, color=pal["muted"], fontsize=11, labelpad=8)


def _save(fig, name):
    path = OUT / name
    fig.savefig(path, format="svg", bbox_inches="tight", pad_inches=0.3, facecolor=fig.get_facecolor())
    prev = Path("/workspace/wiki-team/scratch/nb-work/diagram-previews"); prev.mkdir(exist_ok=True)
    fig.savefig(prev / (path.stem + ".png"), dpi=110, bbox_inches="tight", pad_inches=0.3, facecolor=fig.get_facecolor())
    plt.close(fig)
    import re
    svg = path.read_text()
    svg = re.sub(r"(\d+\.\d{2})\d+", r"\1", svg)
    path.write_text(svg)
    print("wrote", path, path.stat().st_size)


def _ticks(ax, pal, xs=(), ys=(), fmt="{:g}", dx=0.0, dy=0.0, fs=10):
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    for v in xs:
        ax.text(v, y0 - dy, fmt.format(v), color=pal["muted"], fontsize=fs, ha="center", va="top", clip_on=False)
    for v in ys:
        ax.text(x0 - dx, v, fmt.format(v), color=pal["muted"], fontsize=fs, ha="right", va="center", clip_on=False)


# ---------------------------------------------------------------- figure 1
def bayes_update(pal, name):
    fig, axes = plt.subplots(1, 4, figsize=(12.4, 4.9))
    fig.patch.set_facecolor(pal["bg"])
    fig.subplots_adjust(wspace=0.42, bottom=0.2, top=0.78, left=0.04, right=0.98)

    spam_c, ham_c = pal["resid"], pal["point"]
    panels = [
        ("1  Prior  P(y)", [0.5, 0.5], ["0.50", "0.50"], "before reading\nthe message"),
        ("2  Likelihood  P(x | y)", [0.25 * 0.25 * 0.0625, 0.0625 * 0.0625 * 0.25],
         ["0.00391", "0.00098"], "how typical is\n“free prize lunch”?"),
        ("3  Prior × likelihood", [0.001953125, 0.00048828125], ["0.00195", "0.00049"], "unnormalised\nposterior"),
        ("4  Posterior  P(y | x)", [0.8, 0.2], ["0.80", "0.20"], "after dividing\nby the total"),
    ]
    for k, (ax, (title, vals, labels, note)) in enumerate(zip(axes, panels)):
        _style(ax, pal, title)
        top = max(vals) * 1.38
        ax.set_ylim(0, top)
        ax.set_xlim(-0.6, 1.6)
        ax.bar([0, 1], vals, width=0.62, color=[spam_c, ham_c], zorder=3)
        for x, v, lab in zip([0, 1], vals, labels):
            ax.text(x, v + top * 0.03, lab, color=pal["text"], fontsize=11.5, ha="center", va="bottom", fontweight="bold")
        ax.text(0, -top * 0.06, "spam", color=spam_c, fontsize=11.5, ha="center", va="top", fontweight="bold", clip_on=False)
        ax.text(1, -top * 0.06, "ham", color=ham_c, fontsize=11.5, ha="center", va="top", fontweight="bold", clip_on=False)
        ax.text(0.5, -top * 0.2, note, color=pal["muted"], fontsize=10.5, ha="center", va="top", clip_on=False)
        if k == 1:
            ax.text(0.5, -top * 0.40, "free 0.25 / 0.0625 · prize 0.25 / 0.0625\nlunch 0.0625 / 0.25   (spam / ham)",
                    color=pal["muted"], fontsize=9.0, ha="center", va="top", clip_on=False)
        if False:
            ax.text(1.52, top * 0.80, "free   0.25 vs 0.0625\nprize  0.25 vs 0.0625\nlunch  0.0625 vs 0.25",
                    color=pal["muted"], fontsize=9.2, ha="right", va="top", family="DejaVu Sans Mono",
                    bbox=dict(boxstyle="round,pad=0.3", fc=pal["card"], ec=pal["edge"], lw=0.8))

    # arrows between panels, in figure coordinates
    fig.canvas.draw()
    syms = ["×", "=", "÷ total"]
    for k, s in enumerate(syms):
        b1 = axes[k].get_position(); b2 = axes[k + 1].get_position()
        xm = (b1.x1 + b2.x0) / 2
        ym = (b1.y0 + b1.y1) / 2
        fig.text(xm, ym, s, color=pal["mark"], fontsize=17 if s != "÷ total" else 12,
                 ha="center", va="center", fontweight="bold")

    fig.suptitle("Bayes' theorem on one message: “free prize lunch”", color=pal["text"], fontsize=15, fontweight="bold", y=0.97)
    _save(fig, name)


# ---------------------------------------------------------------- figure 2
def _gauss(x, m, s):
    return np.exp(-0.5 * ((x - m) / s) ** 2) / (s * math.sqrt(2 * math.pi))


# class A and class B parameters per feature: (mean, sd)
FA = [(-1.2, 1.0), (0.6, 0.9)]
FB = [(1.4, 1.1), (-0.8, 1.0)]
PRIOR = (0.5, 0.5)


def _logpost(x1, x2):
    la = math.log(PRIOR[0]) + np.log(_gauss(x1, *FA[0])) + np.log(_gauss(x2, *FA[1]))
    lb = math.log(PRIOR[1]) + np.log(_gauss(x1, *FB[0])) + np.log(_gauss(x2, *FB[1]))
    return la, lb


def gaussian_distributions(pal, name):
    fig = plt.figure(figsize=(12.4, 4.9))
    fig.patch.set_facecolor(pal["bg"])
    gs = fig.add_gridspec(1, 3, width_ratios=[1, 1, 1.15], wspace=0.28, bottom=0.16, top=0.8, left=0.05, right=0.98)
    a1 = fig.add_subplot(gs[0]); a2 = fig.add_subplot(gs[1]); a3 = fig.add_subplot(gs[2])

    for ax, (pa, pb), feat in ((a1, (FA[0], FB[0]), "feature 1"), (a2, (FA[1], FB[1]), "feature 2")):
        _style(ax, pal, f"P({feat} | class)", feat, "density")
        xs = np.linspace(-5, 5.5, 160)
        da, db = _gauss(xs, *pa), _gauss(xs, *pb)
        ax.add_patch(Polygon(np.vstack([[xs[0], 0], np.c_[xs, da], [xs[-1], 0]]), closed=True, color=pal["point"], alpha=0.22, lw=0, zorder=2))
        ax.add_patch(Polygon(np.vstack([[xs[0], 0], np.c_[xs, db], [xs[-1], 0]]), closed=True, color=pal["resid"], alpha=0.22, lw=0, zorder=2))
        ax.plot(xs, da, color=pal["point"], lw=2.6, zorder=3)
        ax.plot(xs, db, color=pal["resid"], lw=2.6, zorder=3)
        ax.set_xlim(-5, 5.5)
        ax.set_ylim(0, 0.52)
        if feat == "feature 1":
            ax.text(pa[0], _gauss(pa[0], *pa) + 0.02, "class A", color=pal["point"], fontsize=11, ha="center", va="bottom", fontweight="bold")
            ax.text(pb[0] + 0.3, _gauss(pb[0], *pb) + 0.02, "class B", color=pal["resid"], fontsize=11, ha="center", va="bottom", fontweight="bold")
        else:
            ax.text(pa[0] + 0.45, _gauss(pa[0], *pa) + 0.015, "class A", color=pal["point"], fontsize=11, ha="left", va="bottom", fontweight="bold")
            ax.text(pb[0], _gauss(pb[0], *pb) + 0.02, "class B", color=pal["resid"], fontsize=11, ha="center", va="bottom", fontweight="bold")
        # a query value
        q = 0.2 if feat == "feature 1" else -0.1
        ax.axvline(q, color=pal["mark"], lw=1.6, ls=(0, (4, 3)), zorder=4)
        ya, yb = _gauss(q, *pa), _gauss(q, *pb)
        ax.scatter([q, q], [ya, yb], s=55, color=pal["mark"], edgecolor=pal["card"], linewidth=1.2, zorder=5)
        if feat == "feature 1":
            ax.text(q + 0.2, 0.50, "new point", color=pal["mark"], fontsize=10, ha="left", va="top", fontweight="bold")
        else:
            ax.text(q - 0.2, 0.50, "new point", color=pal["mark"], fontsize=10, ha="right", va="top", fontweight="bold")
        _ticks(ax, pal, xs=(-4, -2, 0, 2, 4), ys=(0, 0.2, 0.4), fmt="{:g}", dx=0.18, dy=0.018)

    _style(a3, pal, "Decision boundary from both features", "feature 1", "feature 2")
    g1 = np.linspace(-5, 5.5, 220); g2 = np.linspace(-4.5, 4.5, 220)
    X1, X2 = np.meshgrid(g1, g2)
    la, lb = _logpost(X1, X2)
    # boundary: where the two log-posteriors are equal; shade each side with a polygon
    diff = la - lb
    cs = a3.contour(X1, X2, diff, levels=[0])
    seg = cs.allsegs[0][0]
    cs.remove()
    order = np.argsort(seg[:, 1])
    seg = seg[order]
    full = seg
    seg = full[::4]
    if not np.allclose(seg[-1], full[-1]):
        seg = np.vstack([seg, full[-1]])
    left = np.vstack([[-5, seg[0, 1]], seg, [[-5, seg[-1, 1]]]])
    right = np.vstack([[5.5, seg[0, 1]], seg, [[5.5, seg[-1, 1]]]])
    # class A is the side with the larger posterior of A: check the left edge
    la_l, lb_l = _logpost(np.array([-4.9]), np.array([0.0]))
    a_left = la_l[0] > lb_l[0]
    pass
    a3.add_patch(Polygon(left, closed=True, color=pal["point"] if a_left else pal["resid"], alpha=0.14, lw=0, zorder=1))
    a3.add_patch(Polygon(right, closed=True, color=pal["resid"] if a_left else pal["point"], alpha=0.14, lw=0, zorder=1))
    a3.plot(seg[:, 0], seg[:, 1], color=pal["line"], lw=2.2, zorder=3)
    rng = np.random.default_rng(3)
    for (p1, p2), col, mk in (((FA[0], FA[1]), pal["point"], "o"), ((FB[0], FB[1]), pal["resid"], "s")):
        pts1 = rng.normal(p1[0], p1[1], 45); pts2 = rng.normal(p2[0], p2[1], 45)
        a3.scatter(pts1, pts2, s=26, color=col, alpha=0.85, marker=mk, edgecolor=pal["card"], linewidth=0.6, zorder=4)
    a3.scatter([0.2], [-0.1], s=150, marker="*", color=pal["mark"], edgecolor=pal["card"], linewidth=1.0, zorder=6)
    a3.annotate("new point", xy=(0.3, -0.2), xytext=(2.3, -2.6), color=pal["mark"], fontsize=10.5, ha="left", va="center", fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=pal["mark"], lw=1.3))
    a3.text(-4.6, 4.1, "class A", color=pal["point"], fontsize=11.5, ha="left", va="top", fontweight="bold")
    a3.text(5.2, -4.1, "class B", color=pal["resid"], fontsize=11.5, ha="right", va="bottom", fontweight="bold")
    a3.set_xlim(-5, 5.5); a3.set_ylim(-4.5, 4.5)
    _ticks(a3, pal, xs=(-4, -2, 0, 2, 4), ys=(-4, -2, 0, 2, 4), dx=0.18, dy=0.25)

    fig.suptitle("Gaussian Naive Bayes: one bell curve per class and feature, multiplied into a boundary", color=pal["text"], fontsize=15, fontweight="bold", y=0.97)
    _save(fig, name)


# ---------------------------------------------------------------- figure 3
def laplace_smoothing(pal, name):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.6, 4.9), gridspec_kw={"width_ratios": [1.15, 1]})
    fig.patch.set_facecolor(pal["bg"])
    fig.subplots_adjust(wspace=0.25, bottom=0.17, top=0.8, left=0.06, right=0.98)

    # left: word likelihoods in spam, unsmoothed vs smoothed
    words = ["free", "prize", "win", "lunch", "meeting"]
    counts = [3, 3, 2, 0, 0]
    n_docs, V = 4, 12
    _style(a1, pal, "Word likelihoods in spam (4 spam messages)", None, "P(word | spam)")
    idx = np.arange(len(words)); w = 0.26
    series = [
        ("no smoothing, α = 0", 0.0, pal["bad"]),
        ("α = 0.1", 0.1, pal["mark"]),
        ("Laplace, α = 1", 1.0, pal["point"]),
    ]
    for k, (lab, a, col) in enumerate(series):
        vals = [(c + a) / (n_docs + a * V) for c in counts]
        xs = idx + (k - 1) * w
        a1.bar(xs, vals, width=w * 0.92, color=col, zorder=3, label=lab)
        for x, v in zip(xs, vals):
            if v == 0:
                a1.text(x, 0.012, "0", color=pal["bad"], fontsize=11, ha="center", va="bottom", fontweight="bold")
            else:
                a1.text(x, v + 0.012, f"{v:.2f}", color=pal["muted"], fontsize=8.6, ha="center", va="bottom")
    a1.set_xticks(idx)
    a1.set_xticklabels(words, color=pal["text"], fontsize=11)
    a1.tick_params(bottom=False, labelbottom=True)
    a1.set_xlim(-0.55, len(words) - 0.45)
    a1.set_ylim(0, 0.95)
    _ticks(a1, pal, ys=(0, 0.25, 0.5, 0.75), fmt="{:.2f}", dx=0.1)
    leg = a1.legend(frameon=False, fontsize=10, loc="upper right")
    for t in leg.get_texts():
        t.set_color(pal["text"])
    a1.annotate("never seen in spam:\nthe product becomes 0",
                xy=(3.0 - w, 0.03), xytext=(2.55, 0.62),
                color=pal["bad"], fontsize=10.2, ha="center", va="center", fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=pal["bad"], lw=1.4))

    # right: product of many small probabilities, plain vs log
    _style(a2, pal, "Many small factors: product vs sum of logs", None, None)
    a2.set_xlabel("number of words multiplied", color=pal["muted"], fontsize=11, labelpad=22)
    ns = np.arange(0, 401)
    p = 0.01
    prod = p ** ns.astype(float)
    logs = ns * math.log(p)
    floor = -320.0
    lp = np.maximum(ns * math.log10(p), floor)
    a2.plot(ns, lp, color=pal["resid"], lw=2.6, zorder=3)
    a2.axhspan(floor - 12, -308, color=pal["fill"], alpha=0.9, zorder=1)
    a2.axhline(-308, color=pal["muted"], lw=1.2, ls=(0, (4, 3)), zorder=2)
    a2.set_xlim(0, 400)
    a2.set_ylim(floor - 12, 12)
    _ticks(a2, pal, xs=(0, 100, 200, 300, 400), fmt="{:g}", dy=12)
    for e in (0, -100, -200, -300):
        a2.text(-8, e, "$10^{%d}$" % e if e else "1", color=pal["muted"], fontsize=10, ha="right", va="center", clip_on=False)
    a2.set_ylabel("product (log scale)", color=pal["resid"], fontsize=11, labelpad=8)
    a2.text(40, -150, "product of\nprobabilities", color=pal["resid"], fontsize=10.5, ha="left", va="center", fontweight="bold")
    a2.text(395, -322, "underflow: stored as 0", color=pal["text"], fontsize=10, ha="right", va="center", fontweight="bold")
    # log curve on twin axis
    a3 = a2.twinx()
    a3.plot(ns, logs, color=pal["curve"], lw=2.6, zorder=3)
    a3.set_ylim((floor - 12) * 1900 / 332.0 + 0, 12 * 1900 / 332.0)
    a3.tick_params(right=False, labelright=False)
    for s in a3.spines.values():
        s.set_color(pal["edge"]); s.set_linewidth(1.2)
    for v in (0, -600, -1200, -1800):
        a3.text(408, v, f"{v}", color=pal["curve"], fontsize=10, ha="left", va="center", clip_on=False)
    a3.text(215, -640, "sum of log-probabilities:\nstays finite", color=pal["curve"], fontsize=10.5, ha="left", va="center", fontweight="bold")

    fig.suptitle("Laplace smoothing removes zeros; log-probabilities avoid underflow", color=pal["text"], fontsize=15, fontweight="bold", y=0.97)
    _save(fig, name)


if __name__ == "__main__":
    for tag, pal in (("light", LIGHT), ("dark", DARK)):
        bayes_update(pal, f"naive-bayes-bayes-update-{tag}.svg")
        gaussian_distributions(pal, f"naive-bayes-gaussian-distributions-{tag}.svg")
        laplace_smoothing(pal, f"naive-bayes-laplace-smoothing-{tag}.svg")
