"""Own teaching diagrams for Classic ML: Logistic regression.

Three light/dark SVG pairs, original to the wiki, in the same style as
make_linear_regression_diagrams.py:
  logistic-regression-line-vs-sigmoid-{light,dark}.svg
  logistic-regression-log-loss-{light,dark}.svg
  logistic-regression-threshold-roc-{light,dark}.svg
Run:  python algorithms/make_logistic_regression_diagrams.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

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


def sig(z):
    return 1.0 / (1.0 + np.exp(-z))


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
    prev = Path("/tmp/logr-diagram-previews"); prev.mkdir(exist_ok=True)
    fig.savefig(prev / (path.stem + ".png"), dpi=110, bbox_inches="tight", pad_inches=0.3, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("wrote", path)


def _classes(ax, pal, x0, x1, size=62):
    ax.scatter(x0, np.zeros_like(x0), s=size, color=pal["point"], edgecolor=pal["card"], linewidth=1.2, zorder=5)
    ax.scatter(x1, np.ones_like(x1), s=size, facecolor=pal["card"], edgecolor=pal["resid"], linewidth=2.2, zorder=5)


# ---------------------------------------------------------------- figure 1
X0 = np.array([0.6, 1.3, 2.0, 2.6, 3.3, 3.9, 4.4])
X1 = np.array([4.9, 5.5, 6.1, 6.8, 7.4, 8.1, 8.8])
XOUT = 13.6


def line_vs_sigmoid(pal, name):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.2, 4.8))
    fig.patch.set_facecolor(pal["bg"])
    fig.subplots_adjust(wspace=0.18, bottom=0.16, top=0.82, left=0.05, right=0.98)

    xa = np.concatenate([X0, X1]); ya = np.concatenate([np.zeros_like(X0), np.ones_like(X1)])
    xb = np.concatenate([xa, [XOUT]]); yb = np.concatenate([ya, [0.0]])
    wa, ba = np.polyfit(xa, ya, 1)
    wb, bb = np.polyfit(xb, yb, 1)

    _style(a1, pal, "A straight line fitted to yes / no answers", "x  (feature)", "prediction")
    xs = np.linspace(-0.2, 15.0, 200)
    a1.axhspan(-0.75, 0, color=pal["fill"], alpha=0.55, zorder=0)
    a1.axhspan(1, 1.6, color=pal["fill"], alpha=0.55, zorder=0)
    a1.axhline(0, color=pal["edge"], lw=1.0, zorder=1)
    a1.axhline(1, color=pal["edge"], lw=1.0, zorder=1)
    a1.plot(xs, wa * xs + ba, color=pal["muted"], lw=1.8, ls=(0, (5, 3)), zorder=3)
    a1.plot(xs, wb * xs + bb, color=pal["bad"], lw=2.6, zorder=3)
    _classes(a1, pal, X0, X1)
    a1.scatter([XOUT], [0], s=110, marker="D", color=pal["bad"], edgecolor=pal["card"], linewidth=1.2, zorder=6)
    a1.annotate("one far-away\nclass-0 point", xy=(XOUT, 0.05), xytext=(11.9, 0.40),
                color=pal["bad"], fontsize=10.5, ha="center", va="center", fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color=pal["bad"], lw=1.4, shrinkA=2, shrinkB=6))
    # where the tilted line crosses 0.5
    cross_b = (0.5 - bb) / wb
    a1.plot([cross_b], [0.5], marker="o", ms=8, color=pal["bad"], zorder=6)
    a1.annotate("the boundary moves:\nclass-1 points now\nfall on the wrong side", xy=(cross_b, 0.5), xytext=(9.3, -0.42),
                color=pal["bad"], fontsize=10.5, ha="center", va="center", fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color=pal["bad"], lw=1.4, shrinkA=2, shrinkB=6))
    a1.text(0.0, 1.42, "above 1: not a probability", color=pal["muted"], fontsize=10, ha="left", va="center")
    a1.text(0.0, -0.6, "below 0: not a probability", color=pal["muted"], fontsize=10, ha="left", va="center")
    a1.text(6.55, 1.47, "dashed: line before", color=pal["muted"], fontsize=10, ha="left", va="center")
    a1.set_xlim(-0.3, 15.0)
    a1.set_ylim(-0.75, 1.75)

    _style(a2, pal, "The same answers, fitted with a sigmoid", "x  (feature)", "probability of class 1")
    w, b = 1.9, -8.9
    xs2 = np.linspace(-0.2, 15.0, 400)
    a2.plot(xs2, sig(w * xs2 + b), color=pal["curve"], lw=2.8, zorder=3)
    bnd = -b / w
    a2.axhline(0.5, color=pal["muted"], lw=1.2, ls=(0, (4, 3)), zorder=2)
    a2.plot([bnd, bnd], [0, 0.5], color=pal["mark"], lw=1.6, ls=(0, (3, 3)), zorder=2)
    a2.scatter([bnd], [0.5], s=80, color=pal["mark"], edgecolor=pal["card"], linewidth=1.3, zorder=6)
    a2.text(bnd + 0.25, 0.2, "decision boundary\np = 0.5", color=pal["mark"], fontsize=10.5, ha="left", va="center", fontweight="bold")
    a2.text(14.8, 0.53, "p = 0.5", color=pal["muted"], fontsize=10, ha="right", va="bottom")
    _classes(a2, pal, X0, X1)
    a2.scatter([XOUT], [0], s=110, marker="D", color=pal["bad"], edgecolor=pal["card"], linewidth=1.2, zorder=6)
    a2.text(13.6, 0.1, "still class 0,\nand p stays in [0, 1]", color=pal["muted"], fontsize=10, ha="center", va="bottom")
    a2.text(0.0, 1.1, "p = σ(w·x + b)", color=pal["curve"], fontsize=12, ha="left", va="bottom", fontweight="bold")
    a2.set_xlim(-0.3, 15.0)
    a2.set_ylim(-0.12, 1.25)
    a2.text(-0.15, 1.0, "1", color=pal["muted"], fontsize=10, ha="right", va="center")
    a2.text(-0.15, 0.0, "0", color=pal["muted"], fontsize=10, ha="right", va="center")

    fig.suptitle("Why a straight line struggles with yes / no, and the sigmoid fixes it", color=pal["text"], fontsize=15, fontweight="bold", y=0.98)
    fig.text(0.5, 0.012, "filled dots = class 0   ·   open dots = class 1   ·   diamond = one extra class-0 point far to the right",
             ha="center", color=pal["muted"], fontsize=10.5)
    _save(fig, name)


# ---------------------------------------------------------------- figure 2
def log_loss(pal, name):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.2, 4.8), gridspec_kw={"width_ratios": [1.1, 1]})
    fig.patch.set_facecolor(pal["bg"])
    fig.subplots_adjust(wspace=0.2, bottom=0.16, top=0.82, left=0.05, right=0.98)

    _style(a1, pal, "The penalty for one prediction p", "predicted probability p of class 1", "loss")
    p = np.linspace(0.004, 0.996, 500)
    l1 = -np.log(p)
    l0 = -np.log(1 - p)
    a1.plot(p, l1, color=pal["point"], lw=2.8, zorder=3)
    a1.plot(p, l0, color=pal["resid"], lw=2.8, zorder=3)
    a1.text(0.80, 2.75, "true class 1:\nloss = −log p", color=pal["point"], fontsize=11, ha="center", va="center", fontweight="bold")
    a1.text(0.20, 2.75, "true class 0:\nloss = −log(1 − p)", color=pal["resid"], fontsize=11, ha="center", va="center", fontweight="bold")
    for pv, col in ((0.9, pal["point"]), (0.1, pal["resid"])):
        pass
    a1.scatter([0.9], [-np.log(0.9)], s=70, color=pal["point"], edgecolor=pal["card"], linewidth=1.2, zorder=5)
    a1.annotate("confident and right:\nloss ≈ 0.11", xy=(0.9, -np.log(0.9)), xytext=(0.60, 1.75),
                color=pal["text"], fontsize=10, ha="center", va="center",
                arrowprops=dict(arrowstyle="-|>", color=pal["muted"], lw=1.2, shrinkA=2, shrinkB=5))
    a1.scatter([0.05], [-np.log(0.05)], s=70, color=pal["bad"], edgecolor=pal["card"], linewidth=1.2, zorder=5)
    a1.annotate("confident and wrong:\nloss ≈ 3.0, and it\nkeeps climbing", xy=(0.05, -np.log(0.05)), xytext=(0.25, 3.75),
                color=pal["bad"], fontsize=10, ha="center", va="center", fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color=pal["bad"], lw=1.3, shrinkA=2, shrinkB=5))
    a1.axhline(-np.log(0.5), color=pal["muted"], lw=1.0, ls=(0, (4, 3)), zorder=2)
    a1.text(0.40, -np.log(0.5) - 0.12, "p = 0.5: loss = 0.69", color=pal["muted"], fontsize=9.5, ha="center", va="top")
    a1.set_xlim(0, 1)
    a1.set_ylim(0, 4.6)
    for v in (0, 0.5, 1):
        a1.text(v, -0.18, f"{v:g}", color=pal["muted"], fontsize=10, ha="center", va="top")

    _style(a2, pal, "Log-loss as the slope w moves", "slope  w", "mean log-loss")
    x = np.array([1, 2, 3, 4, 5, 6, 7, 8.0]); y = np.array([0, 0, 0, 1, 0, 1, 1, 1.0])
    bfix = -5.77
    ws = np.linspace(-0.6, 3.2, 300)
    loss = []
    for wi in ws:
        pi = np.clip(sig(wi * x + bfix), 1e-12, 1 - 1e-12)
        loss.append(np.mean(-(y * np.log(pi) + (1 - y) * np.log(1 - pi))))
    loss = np.array(loss)
    k = int(np.argmin(loss)); wbest = ws[k]
    a2.fill_between(ws, loss, loss.max() * 1.02, color=pal["fill"], alpha=0.9, zorder=1)
    a2.plot(ws, loss, color=pal["curve"], lw=2.6, zorder=3)
    a2.scatter([wbest], [loss[k]], s=95, color=pal["mark"], edgecolor=pal["card"], linewidth=1.5, zorder=5)
    rng_y = loss.max() - loss.min()
    a2.annotate("one global minimum:\nthe best slope", xy=(wbest, loss[k]), xytext=(wbest + 0.15, loss[k] - 0.2 * rng_y),
                color=pal["mark"], fontsize=11, ha="center", va="center", fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color=pal["mark"], lw=1.4, shrinkA=4, shrinkB=6))
    wl = 0.1
    ml = loss[int(np.argmin(np.abs(ws - wl)))]
    a2.scatter([wl], [ml], s=70, color=pal["resid"], edgecolor=pal["card"], linewidth=1.3, zorder=5)
    a2.text(wl + 0.1, ml + 0.05 * rng_y, "a worse model,\nbigger log-loss", color=pal["resid"], fontsize=10.5, ha="left", va="bottom", fontweight="bold")
    a2.set_xlim(ws[0], ws[-1])
    a2.set_ylim(loss.min() - 0.36 * rng_y, loss.max() * 1.03)

    fig.suptitle("Log-loss punishes confident mistakes, and it is still one smooth bowl", color=pal["text"], fontsize=15, fontweight="bold", y=0.98)
    _save(fig, name)


# ---------------------------------------------------------------- figure 3
def _roc(scores, labels):
    order = np.argsort(-scores)
    lab = labels[order]
    tps = np.cumsum(lab == 1); fps = np.cumsum(lab == 0)
    tpr = np.concatenate([[0], tps / max((labels == 1).sum(), 1)])
    fpr = np.concatenate([[0], fps / max((labels == 0).sum(), 1)])
    auc = np.trapezoid(tpr, fpr)
    return fpr, tpr, auc


def threshold_roc(pal, name):
    rng = np.random.default_rng(11)
    s0 = rng.normal(0.36, 0.13, 60).clip(0.02, 0.98)
    s1 = rng.normal(0.66, 0.13, 60).clip(0.02, 0.98)
    scores = np.concatenate([s0, s1]); labels = np.concatenate([np.zeros(60, int), np.ones(60, int)])

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.2, 4.8), gridspec_kw={"width_ratios": [1.2, 1]})
    fig.patch.set_facecolor(pal["bg"])
    fig.subplots_adjust(wspace=0.18, bottom=0.16, top=0.82, left=0.05, right=0.98)

    _style(a1, pal, "Predicted probabilities and the threshold", "predicted probability p of class 1", None)
    bins = np.linspace(0, 1, 26)
    h0, _ = np.histogram(s0, bins=bins); h1, _ = np.histogram(s1, bins=bins)
    ctr = (bins[:-1] + bins[1:]) / 2; wid = bins[1] - bins[0]
    a1.bar(ctr, h0, width=wid * 0.92, color=pal["point"], alpha=0.85, zorder=3, label="class 0")
    a1.bar(ctr, -h1, width=wid * 0.92, color=pal["resid"], alpha=0.8, zorder=3, label="class 1")
    top = max(h0.max(), h1.max())
    for t, ls, lab, ha, dx in ((0.5, "-", "threshold 0.5", "left", 0.012), (0.3, (0, (4, 3)), "threshold 0.3", "right", -0.012)):
        a1.axvline(t, color=pal["mark"], lw=2.0, ls=ls, zorder=4)
        a1.text(t + dx, top * 1.2, lab, color=pal["mark"], fontsize=10.5, ha=ha, va="center", fontweight="bold")
    a1.axhline(0, color=pal["edge"], lw=1.0, zorder=2)
    a1.text(0.005, top * 0.62, "class 0", color=pal["point"], fontsize=11, ha="left", va="center", fontweight="bold")
    a1.text(0.01, -top * 1.02, "class 1", color=pal["resid"], fontsize=11, ha="left", va="top", fontweight="bold")
    a1.text(0.99, -top * 1.25, "right of the line → predicted class 1\nleft of the line → predicted class 0",
            color=pal["muted"], fontsize=10, ha="right", va="top")
    a1.set_xlim(0, 1)
    a1.set_ylim(-top * 1.75, top * 1.5)
    for v in (0, 0.5, 1):
        a1.text(v, -top * 1.78, f"{v:g}", color=pal["muted"], fontsize=10, ha="center", va="top", clip_on=False)

    _style(a2, pal, "ROC curve: every threshold at once", None, "true positive rate")
    a2.set_xlabel("false positive rate", color=pal["muted"], fontsize=11, labelpad=20)
    fpr, tpr, auc = _roc(scores, labels)
    a2.plot([0, 1], [0, 1], color=pal["muted"], lw=1.3, ls=(0, (4, 3)), zorder=2)
    a2.plot(fpr, tpr, color=pal["curve"], lw=2.8, zorder=3)
    a2.fill_between(fpr, tpr, 0, color=pal["fill"], alpha=0.8, zorder=1)
    for t, mk in ((0.5, "o"), (0.3, "s")):
        pred = scores >= t
        fp = np.mean(pred[labels == 0]); tp = np.mean(pred[labels == 1])
        a2.scatter([fp], [tp], s=80, marker=mk, color=pal["mark"], edgecolor=pal["card"], linewidth=1.3, zorder=5)
        a2.text(fp + 0.03, tp - 0.06, f"t = {t:g}", color=pal["mark"], fontsize=10.5, ha="left", va="top", fontweight="bold")
    a2.text(0.62, 0.3, f"AUC ≈ {auc:.2f}", color=pal["curve"], fontsize=13, ha="center", va="center", fontweight="bold")
    a2.text(0.66, 0.56, "random\nguessing", color=pal["muted"], fontsize=10, ha="center", va="center", rotation=38)
    a2.scatter([0], [1], s=70, marker="*", color=pal["text"], zorder=5)
    a2.text(0.03, 0.97, "perfect", color=pal["text"], fontsize=10, ha="left", va="top")
    a2.set_xlim(-0.02, 1.02)
    a2.set_ylim(-0.02, 1.04)
    for v in (0, 0.5, 1):
        a2.text(v, -0.07, f"{v:g}", color=pal["muted"], fontsize=10, ha="center", va="top", clip_on=False)
        a2.text(-0.04, v, f"{v:g}", color=pal["muted"], fontsize=10, ha="right", va="center", clip_on=False)

    fig.suptitle("The threshold turns probabilities into labels; the ROC curve tries them all", color=pal["text"], fontsize=15, fontweight="bold", y=0.98)
    _save(fig, name)


if __name__ == "__main__":
    for tag, pal in (("light", LIGHT), ("dark", DARK)):
        line_vs_sigmoid(pal, f"logistic-regression-line-vs-sigmoid-{tag}.svg")
        log_loss(pal, f"logistic-regression-log-loss-{tag}.svg")
        threshold_roc(pal, f"logistic-regression-threshold-roc-{tag}.svg")
