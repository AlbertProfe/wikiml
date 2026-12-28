"""Own teaching diagrams for Classic ML: Gradient boosting.

Three light/dark SVG pairs, original to the wiki, in the same style as
make_linear_regression_diagrams.py and make_logistic_regression_diagrams.py:
  gradient-boosting-residual-stages-{light,dark}.svg
  gradient-boosting-bagging-vs-boosting-{light,dark}.svg
  gradient-boosting-lr-and-trees-{light,dark}.svg
Run:  python algorithms/make_gradient_boosting_diagrams.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Rectangle
from sklearn.tree import DecisionTreeRegressor

matplotlib.rcParams["svg.fonttype"] = "path"
matplotlib.rcParams["font.family"] = "DejaVu Sans"

OUT = Path(__file__).resolve().parents[1] / "images" / "algorithms"
OUT.mkdir(parents=True, exist_ok=True)

LIGHT = {
    "bg": "#f7f7f8", "text": "#2a2a2e", "muted": "#5c5c66", "card": "#ffffff",
    "edge": "#c9c9d1", "point": "#3b6d8c", "line": "#2a2a2e", "resid": "#b5532e",
    "curve": "#3d6b4f", "bad": "#b5532e", "fill": "#e8f1f6", "mark": "#5b4a8a",
    "warm": "#c98a2b",
}
DARK = {
    "bg": "#232136", "text": "#e0def4", "muted": "#a8a4c0", "card": "#2a273f",
    "edge": "#4a4668", "point": "#9ccfd8", "line": "#e0def4", "resid": "#ebbcba",
    "curve": "#9ece6a", "bad": "#eb6f92", "fill": "#2d3a4a", "mark": "#c4a7e1",
    "warm": "#f6c177",
}


def _style(ax, pal, title, xlabel=None, ylabel=None, tsize=12.5):
    ax.set_facecolor(pal["card"])
    for s in ax.spines.values():
        s.set_color(pal["edge"])
        s.set_linewidth(1.2)
    ax.tick_params(left=False, bottom=False, labelleft=False, labelbottom=False)
    ax.set_title(title, color=pal["text"], fontsize=tsize, fontweight="bold", pad=10)
    if xlabel:
        ax.set_xlabel(xlabel, color=pal["muted"], fontsize=10.5, labelpad=8)
    if ylabel:
        ax.set_ylabel(ylabel, color=pal["muted"], fontsize=10.5, labelpad=8)


def _shrink(path):
    """Keep each SVG under 100 KB with svgo when it is available (optional)."""
    import shutil, subprocess
    if shutil.which("npx"):
        try:
            subprocess.run(["npx", "--yes", "svgo", "--multipass", "-p", "1", str(path)],
                           check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
        except Exception:
            pass


def _save(fig, name):
    path = OUT / name
    fig.savefig(path, format="svg", bbox_inches="tight", pad_inches=0.3, facecolor=fig.get_facecolor())
    prev = Path("/tmp/gb-diagram-previews"); prev.mkdir(exist_ok=True)
    fig.savefig(prev / (path.stem + ".png"), dpi=110, bbox_inches="tight", pad_inches=0.3, facecolor=fig.get_facecolor())
    plt.close(fig)
    _shrink(path)
    print("wrote", path, path.stat().st_size // 1024, "KB")


def _minus(v, d=1):
    s = f"{v:.{d}f}"
    return s.replace("-", "\u2212")


# ---------------------------------------------------------------- boosting
def boost(x, y, M, eta, depth=1):
    """Squared-error gradient boosting with regression trees. Returns F after each round."""
    F = np.full(len(y), y.mean())
    out = [F.copy()]
    trees = []
    for _ in range(M):
        t = DecisionTreeRegressor(max_depth=depth).fit(x.reshape(-1, 1), y - F)
        F = F + eta * t.predict(x.reshape(-1, 1))
        out.append(F.copy())
        trees.append(t)
    return out, trees


def step_xy(x, values, xmin, xmax):
    """Coordinates of a step function that is constant between neighbouring x values."""
    order = np.argsort(x)
    xs, vs = np.asarray(x)[order], np.asarray(values)[order]
    mids = (xs[:-1] + xs[1:]) / 2
    edges = np.concatenate([[xmin], mids, [xmax]])
    X, Y = [], []
    for k in range(len(vs)):
        X += [edges[k], edges[k + 1]]
        Y += [vs[k], vs[k]]
    return np.array(X), np.array(Y)


# ---------------------------------------------------------------- figure 1
WX = np.arange(1, 9, dtype=float)
WY = np.array([47, 55, 59, 63, 73, 75, 83, 89], dtype=float)
ETA = 0.5


def residual_stages(pal, name):
    out, trees = boost(WX, WY, 5, ETA, depth=1)
    fig, axes = plt.subplots(2, 4, figsize=(13.6, 6.6), sharex=True,
                             gridspec_kw={"height_ratios": [1.35, 1.0]})
    fig.patch.set_facecolor(pal["bg"])
    fig.subplots_adjust(wspace=0.16, hspace=0.22, bottom=0.09, top=0.82, left=0.085, right=0.985)
    stages = [0, 1, 2, 5]
    titles = ["$F_0$: start from the mean", "$F_1 = F_0 + \\eta\\, h_1$",
              "$F_2 = F_1 + \\eta\\, h_2$", "$F_5$: after five stumps"]
    for col, m in enumerate(stages):
        F = out[m]
        top, bot = axes[0, col], axes[1, col]
        _style(top, pal, titles[col], ylabel="exam score" if col == 0 else None)
        top.set_xlim(0.4, 8.6)
        top.set_ylim(40, 96)
        for xi, yi, fi in zip(WX, WY, F):
            top.plot([xi, xi], [yi, fi], color=pal["resid"], lw=1.6, zorder=2)
        sx, sy = step_xy(WX, F, 0.4, 8.6)
        top.plot(sx, sy, color=pal["curve"], lw=2.8, zorder=3)
        top.scatter(WX, WY, s=52, color=pal["point"], edgecolor=pal["card"], linewidth=1.2, zorder=5)
        mse = np.mean((WY - F) ** 2)
        top.text(0.04, 0.95, f"MSE = {mse:.4g}".replace("-", "\u2212"), transform=top.transAxes,
                 color=pal["muted"], fontsize=10.5, ha="left", va="top", fontweight="bold")
        for v in (50, 60, 70, 80, 90):
            top.text(-0.03 if col == 0 else -0.02, v, str(v), transform=top.get_yaxis_transform(),
                     color=pal["muted"], fontsize=9.5, ha="right", va="center")
            top.plot([0.4, 8.6], [v, v], color=pal["edge"], lw=0.6, alpha=0.5, zorder=1)

        # residuals that the next stump will fit
        r = WY - F
        _style(bot, pal, "", xlabel="hours studied" if True else None,
               ylabel="residual  $y - F_m$" if col == 0 else None, tsize=11)
        if col == 0:
            bot.yaxis.labelpad = 26
        bot.set_ylim(-24, 24)
        bot.axhline(0, color=pal["muted"], lw=1.0, zorder=1)
        for xi, ri in zip(WX, r):
            bot.plot([xi, xi], [0, ri], color=pal["resid"], lw=1.6, zorder=2)
        bot.scatter(WX, r, s=40, color=pal["resid"], edgecolor=pal["card"], linewidth=1.0, zorder=4)
        if m < 5:
            nxt = trees[m]
            thr = nxt.tree_.threshold[0]
            left = nxt.tree_.value[1][0][0]
            right = nxt.tree_.value[2][0][0]
            bot.plot([0.4, thr], [left, left], color=pal["mark"], lw=2.6, zorder=3)
            bot.plot([thr, 8.6], [right, right], color=pal["mark"], lw=2.6, zorder=3)
            bot.plot([thr, thr], [left, right], color=pal["mark"], lw=1.4, ls=(0, (3, 2)), zorder=3)
            bot.text(0.97, 0.95, f"next stump $h_{{{m + 1}}}$", transform=bot.transAxes,
                     color=pal["mark"], fontsize=10, ha="right", va="top", fontweight="bold")
        else:
            bot.text(0.97, 0.95, "residuals are small", transform=bot.transAxes,
                     color=pal["muted"], fontsize=10, ha="right", va="top", fontweight="bold")
        for v in (-20, -10, 0, 10, 20):
            if col == 0:
                bot.text(-0.03, v, _minus(v, 0), transform=bot.get_yaxis_transform(),
                         color=pal["muted"], fontsize=9.5, ha="right", va="center")
        for v in range(1, 9):
            bot.text(v, -0.06, str(v), transform=bot.get_xaxis_transform(),
                     color=pal["muted"], fontsize=9.5, ha="center", va="top")

    fig.suptitle("Gradient boosting, round by round: each stump fits what the ensemble still gets wrong",
                 color=pal["text"], fontsize=15, fontweight="bold", y=0.975)
    fig.text(0.5, 0.905, "top: the data and the ensemble $F_m$ (green), with residuals as orange stems"
             "      bottom: the residuals left after round $m$, and the next stump (purple) fitted to them,   $\\eta = 0.5$",
             color=pal["muted"], fontsize=10.5, ha="center", va="center")
    _save(fig, name)


# ---------------------------------------------------------------- figure 2
def _tree_icon(ax, cx, cy, s, color, lw=1.8):
    """A tiny depth-2 tree: one root, two children, four leaves."""
    root = (cx, cy + 1.0 * s)
    kids = [(cx - 0.9 * s, cy), (cx + 0.9 * s, cy)]
    leaves = [(cx - 1.35 * s, cy - 1.0 * s), (cx - 0.45 * s, cy - 1.0 * s),
              (cx + 0.45 * s, cy - 1.0 * s), (cx + 1.35 * s, cy - 1.0 * s)]
    for k in kids:
        ax.plot([root[0], k[0]], [root[1], k[1]], color=color, lw=lw, zorder=3)
    for j, lf in enumerate(leaves):
        k = kids[j // 2]
        ax.plot([k[0], lf[0]], [k[1], lf[1]], color=color, lw=lw, zorder=3)
    for p in [root] + kids:
        ax.add_patch(Circle(p, 0.2 * s, facecolor=color, edgecolor=color, zorder=4))
    for lf in leaves:
        ax.add_patch(Rectangle((lf[0] - 0.2 * s, lf[1] - 0.16 * s), 0.4 * s, 0.32 * s,
                               facecolor=color, edgecolor=color, zorder=4))


def _box(ax, x, y, w, h, text, pal, fc, ec, fs=10.5, weight="bold", tc=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                facecolor=fc, edgecolor=ec, lw=1.4, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, color=tc or pal["text"], fontsize=fs, ha="center", va="center",
            fontweight=weight, zorder=5, linespacing=1.3)


def _arrow(ax, p, q, color, lw=1.6, style="-|>"):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=13, color=color, lw=lw,
                                 shrinkA=0, shrinkB=0, zorder=3))


def bagging_vs_boosting(pal, name):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.4, 6.2))
    fig.patch.set_facecolor(pal["bg"])
    fig.subplots_adjust(wspace=0.08, bottom=0.04, top=0.86, left=0.02, right=0.98)
    for ax in (a1, a2):
        ax.set_xlim(0, 10)
        ax.set_ylim(-0.1, 10)
        ax.set_facecolor(pal["card"])
        for s in ax.spines.values():
            s.set_color(pal["edge"])
            s.set_linewidth(1.2)
        ax.set_xticks([]); ax.set_yticks([])

    # ---- left: bagging / random forest
    a1.set_title("Bagging (Random Forest): trees in parallel", color=pal["text"], fontsize=13.5,
                 fontweight="bold", pad=12)
    _box(a1, 3.3, 8.55, 3.4, 0.95, "training data", pal, pal["fill"], pal["edge"])
    xs = [1.35, 3.8, 6.25, 8.7]
    for k, cx in enumerate(xs):
        _arrow(a1, (5.0, 8.5), (cx, 7.75), pal["muted"], lw=1.3)
        _box(a1, cx - 0.95, 6.85, 1.9, 0.85, f"sample {k + 1}", pal, pal["bg"], pal["edge"], fs=9.2, weight="normal")
        _arrow(a1, (cx, 6.8), (cx, 6.15), pal["muted"], lw=1.3)
        _tree_icon(a1, cx, 5.05, 0.62, pal["point"])
        a1.text(cx, 3.75, f"deep tree {k + 1}", color=pal["muted"], fontsize=9.5, ha="center", va="center")
        _arrow(a1, (cx, 3.5), (5.0, 2.75), pal["muted"], lw=1.3)
    _box(a1, 2.9, 1.75, 4.2, 0.95, "average the trees", pal, pal["fill"], pal["point"])
    a1.text(5.0, 1.0, "each tree is deep and overfits on its own\naveraging cancels their different mistakes\n→  lower variance",
            color=pal["text"], fontsize=10.3, ha="center", va="center", linespacing=1.4)

    # ---- right: boosting
    a2.set_title("Boosting (Gradient Boosting): trees in sequence", color=pal["text"], fontsize=13.5,
                 fontweight="bold", pad=12)
    _box(a2, 0.35, 8.55, 2.6, 0.95, "$F_0 = \\bar{y}$\n(the mean)", pal, pal["fill"], pal["edge"], fs=10)
    labels_r = ["residuals\n$y - F_0$", "residuals\n$y - F_1$", "residuals\n$y - F_2$"]
    cxs = [1.65, 4.55, 7.45]
    for k, cx in enumerate(cxs):
        if k == 0:
            _arrow(a2, (2.95, 9.0), (cx, 7.8), pal["muted"], lw=1.3)
        _box(a2, cx - 1.05, 6.9, 2.1, 0.85, labels_r[k], pal, pal["bg"], pal["resid"], fs=9.2, weight="normal")
        _arrow(a2, (cx, 6.85), (cx, 6.2), pal["muted"], lw=1.3)
        _tree_icon(a2, cx, 5.1, 0.55, pal["mark"])
        a2.text(cx, 3.85, f"small tree $h_{k + 1}$", color=pal["muted"], fontsize=9.5, ha="center", va="center")
        _arrow(a2, (cx, 3.6), (cx, 2.8), pal["muted"], lw=1.3)
        if k < 2:
            _arrow(a2, (cx + 1.1, 7.32), (cxs[k + 1] - 1.1, 7.32), pal["resid"], lw=1.5)
            a2.text((cx + cxs[k + 1]) / 2, 7.62, f"$F_{k + 1}$", color=pal["resid"], fontsize=10,
                    ha="center", va="center", fontweight="bold")
    _arrow(a2, (cxs[2] + 1.1, 7.32), (9.0, 7.32), pal["resid"], lw=1.5)
    a2.text(9.45, 7.32, "\u2026", color=pal["resid"], fontsize=14, ha="center", va="center", fontweight="bold")
    _box(a2, 0.6, 1.8, 8.8, 0.95, "$F_M = F_0 + \\eta\\, h_1 + \\eta\\, h_2 + \\eta\\, h_3 + \\cdots + \\eta\\, h_M$",
         pal, pal["fill"], pal["mark"], fs=12)
    a2.text(5.0, 1.0, "each tree is shallow and weak on its own\nevery new tree corrects what the sum still gets wrong\n→  lower bias",
            color=pal["text"], fontsize=10.3, ha="center", va="center", linespacing=1.4)

    fig.suptitle("Two ways to combine trees: average many independent trees, or add small trees that fix the errors",
                 color=pal["text"], fontsize=15, fontweight="bold", y=0.965)
    _save(fig, name)


# ---------------------------------------------------------------- figure 3
def lr_and_trees(pal, name):
    rng = np.random.default_rng(2)
    n = 800
    X = rng.uniform(0, 1, n)
    Y = np.sin(2 * np.pi * X) * 0.8 + X + rng.normal(0, 0.3, n)
    idx = rng.permutation(n)
    tr, va = idx[:400], idx[400:]
    M = 300
    curves = {}
    for eta in (0.05, 0.1, 0.5):
        F0 = Y[tr].mean()
        Ftr = np.full(len(tr), F0)
        Fva = np.full(len(va), F0)
        tl, vl = [np.mean((Y[tr] - Ftr) ** 2)], [np.mean((Y[va] - Fva) ** 2)]
        for _ in range(M):
            t = DecisionTreeRegressor(max_depth=3).fit(X[tr].reshape(-1, 1), Y[tr] - Ftr)
            Ftr = Ftr + eta * t.predict(X[tr].reshape(-1, 1))
            Fva = Fva + eta * t.predict(X[va].reshape(-1, 1))
            tl.append(np.mean((Y[tr] - Ftr) ** 2))
            vl.append(np.mean((Y[va] - Fva) ** 2))
        curves[eta] = (np.array(tl), np.array(vl))

    fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.9), sharey=True)
    fig.patch.set_facecolor(pal["bg"])
    fig.subplots_adjust(wspace=0.1, bottom=0.15, top=0.8, left=0.06, right=0.985)
    cols = {0.05: pal["point"], 0.1: pal["curve"], 0.5: pal["bad"]}
    rounds = np.arange(M + 1)
    for ax, eta in zip(axes, (0.05, 0.1, 0.5)):
        tl, vl = curves[eta]
        c = cols[eta]
        _style(ax, pal, f"learning rate $\\eta = {eta:g}$", xlabel="boosting rounds (trees added)")
        ax.plot(rounds, tl, color=pal["muted"], lw=1.8, ls=(0, (5, 3)), zorder=3)
        ax.plot(rounds, vl, color=c, lw=2.8, zorder=4)
        b = int(vl.argmin())
        ax.axvline(b, color=c, lw=1.2, ls=(0, (2, 2)), alpha=0.9, zorder=2)
        ax.scatter([b], [vl[b]], s=70, color=c, edgecolor=pal["card"], linewidth=1.3, zorder=5)
        ax.set_xlim(0, M)
        ax.set_ylim(0, 0.36)
        for v in (0, 100, 200, 300):
            ax.text(v, -0.025, str(v), transform=ax.get_xaxis_transform(), color=pal["muted"],
                    fontsize=9.5, ha="center", va="top")
        if eta == 0.05:
            for v in (0, 0.1, 0.2, 0.3):
                ax.text(-0.02, v, f"{v:.1f}", transform=ax.get_yaxis_transform(), color=pal["muted"],
                        fontsize=9.5, ha="right", va="center")
            ax.set_ylabel("mean squared error", color=pal["muted"], fontsize=10.5, labelpad=26)
        # annotations
        if eta == 0.05:
            ax.annotate(f"best: round {b}", xy=(b, vl[b]), xytext=(150, 0.2),
                        color=c, fontsize=10, ha="center", va="center", fontweight="bold",
                        arrowprops=dict(arrowstyle="-|>", color=c, lw=1.2))
            ax.text(215, 0.075, "training", color=pal["muted"], fontsize=10, ha="center", fontweight="bold")
            ax.text(215, 0.135, "validation", color=c, fontsize=10, ha="center", fontweight="bold")
        elif eta == 0.1:
            ax.annotate(f"best: round {b}", xy=(b, vl[b]), xytext=(140, 0.2),
                        color=c, fontsize=10, ha="center", va="center", fontweight="bold",
                        arrowprops=dict(arrowstyle="-|>", color=c, lw=1.2))
            ax.text(230, 0.165, "validation rises:\noverfitting", color=c, fontsize=10, ha="center", va="center")
        else:
            ax.annotate(f"best: round {b}", xy=(b, vl[b]), xytext=(95, 0.2),
                        color=c, fontsize=10, ha="center", va="center", fontweight="bold",
                        arrowprops=dict(arrowstyle="-|>", color=c, lw=1.2))
            ax.text(215, 0.225, "validation rises:\noverfitting", color=c, fontsize=10, ha="center", va="center")
            ax.text(215, 0.03, "training \u2248 0", color=pal["muted"], fontsize=10, ha="center", fontweight="bold")
        print(eta, "best", b, round(vl[b], 4), "end", round(vl[-1], 4))

    fig.suptitle("Learning rate and number of trees: small steps need more rounds, large steps overfit sooner",
                 color=pal["text"], fontsize=15, fontweight="bold", y=0.965)
    fig.text(0.5, 0.885, "squared-error boosting with depth-3 trees on a noisy curve; dashed = training error, solid = validation error;"
             " the dotted vertical line marks the best validation round (early stopping)",
             color=pal["muted"], fontsize=10.3, ha="center", va="center")
    _save(fig, name)


if __name__ == "__main__":
    for tag, pal in (("light", LIGHT), ("dark", DARK)):
        residual_stages(pal, f"gradient-boosting-residual-stages-{tag}.svg")
        bagging_vs_boosting(pal, f"gradient-boosting-bagging-vs-boosting-{tag}.svg")
        lr_and_trees(pal, f"gradient-boosting-lr-and-trees-{tag}.svg")
