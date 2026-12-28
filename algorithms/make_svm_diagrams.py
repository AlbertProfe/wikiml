"""Own teaching diagrams for Classic ML: Support Vector Machines.

Three light/dark SVG pairs, original to the wiki, in the same style as
make_linear_regression_diagrams.py and make_logistic_regression_diagrams.py:
  svm-maximum-margin-{light,dark}.svg
  svm-soft-margin-c-{light,dark}.svg
  svm-kernel-trick-{light,dark}.svg
Run:  python algorithms/make_svm_diagrams.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from sklearn.svm import SVC

matplotlib.rcParams["svg.fonttype"] = "path"
matplotlib.rcParams["font.family"] = "DejaVu Sans"

OUT = Path(__file__).resolve().parents[1] / "images" / "algorithms"
OUT.mkdir(parents=True, exist_ok=True)

LIGHT = {
    "bg": "#f7f7f8", "text": "#2a2a2e", "muted": "#5c5c66", "card": "#ffffff",
    "edge": "#c9c9d1", "point": "#3b6d8c", "line": "#2a2a2e", "resid": "#b5532e",
    "curve": "#3d6b4f", "bad": "#b5532e", "fill": "#e8f1f6", "mark": "#5b4a8a",
    "fill2": "#f8ebe3",
}
DARK = {
    "bg": "#232136", "text": "#e0def4", "muted": "#a8a4c0", "card": "#2a273f",
    "edge": "#4a4668", "point": "#9ccfd8", "line": "#e0def4", "resid": "#ebbcba",
    "curve": "#9ece6a", "bad": "#eb6f92", "fill": "#2d3a4a", "mark": "#c4a7e1",
    "fill2": "#3a2f3a",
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
    prev = Path("/workspace/wmc-svm-work/figprev"); prev.mkdir(exist_ok=True)
    fig.savefig(prev / (path.stem + ".png"), dpi=100, bbox_inches="tight", pad_inches=0.3, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("wrote", path, path.stat().st_size)


def _pts(ax, pal, X, y, size=64, zorder=5):
    X = np.asarray(X, float); y = np.asarray(y)
    pos, neg = X[y > 0], X[y < 0]
    ax.scatter(pos[:, 0], pos[:, 1], s=size, color=pal["point"], edgecolor=pal["card"], linewidth=1.2, zorder=zorder)
    ax.scatter(neg[:, 0], neg[:, 1], s=size, marker="s", facecolor=pal["card"], edgecolor=pal["resid"], linewidth=2.2, zorder=zorder)


def _rings(ax, pal, cx, cy, r=0.2, color=None):
    for x, yy in zip(cx, cy):
        ax.add_patch(plt.Circle((x, yy), r, fill=False, edgecolor=color or pal["mark"], lw=2.0, zorder=6))


def _line(ax, w, b, level, xlim, ylim):
    """Points where w·x + b = level, clipped to the box. Returns arrays or None."""
    xs = np.linspace(xlim[0] - 1, xlim[1] + 1, 400)
    if abs(w[1]) > 1e-12:
        ys = (level - b - w[0] * xs) / w[1]
    else:
        x = (level - b) / w[0]
        return np.array([x, x]), np.array([ylim[0] - 1, ylim[1] + 1])
    return xs, ys


# ---------------------------------------------------------------- data
POS = np.array([[1.0, 3.0], [1.6, 1.4], [2.2, 4.2], [2.4, 2.6], [3.0, 3.4], [1.2, 4.6], [3.1, 1.6]])
NEG = np.array([[5.4, 2.2], [5.8, 4.4], [6.6, 1.2], [6.8, 3.2], [7.4, 5.0], [7.8, 2.4], [6.2, 5.4]])


def _fit(Xp, Xn, C=1e6, kernel="linear", gamma=0.5):
    X = np.vstack([Xp, Xn]); y = np.r_[np.ones(len(Xp)), -np.ones(len(Xn))]
    m = SVC(kernel=kernel, C=C, gamma=gamma).fit(X, y)
    return m, X, y


# ---------------------------------------------------------------- figure 1
def maximum_margin(pal, name):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.4, 5.2))
    fig.patch.set_facecolor(pal["bg"])
    fig.subplots_adjust(wspace=0.14, bottom=0.14, top=0.84, left=0.04, right=0.98)
    xlim, ylim = (0.2, 8.6), (0.4, 6.3)

    _style(a1, pal, "Many lines separate the two classes", "feature x₁", "feature x₂")
    _pts(a1, pal, POS, np.ones(len(POS)))
    _pts(a1, pal, NEG, -np.ones(len(NEG)))
    # a few separating lines, all valid but with different gaps
    cands = [((1.0, 0.18), 4.25), ((1.0, -0.55), 4.55), ((1.0, 0.75), 3.3), ((0.55, 1.0), 6.3)]
    for k, (w, c) in enumerate(cands):
        xs, ys = _line(a1, w, -c, 0, xlim, ylim)
        a1.plot(xs, ys, color=pal["muted"], lw=1.7, ls=(0, (5, 3)), zorder=3)
    a1.text(4.55, 5.95, "which one is best?", color=pal["muted"], fontsize=11.5, ha="center", va="center", fontweight="bold")
    a1.text(1.3, 0.75, "class +1", color=pal["point"], fontsize=11.5, ha="center", fontweight="bold")
    a1.text(7.6, 0.75, "class −1", color=pal["resid"], fontsize=11.5, ha="center", fontweight="bold")
    a1.set_xlim(*xlim); a1.set_ylim(*ylim); a1.set_aspect("equal")

    _style(a2, pal, "The SVM picks the widest street", "feature x₁", None)
    m, X, y = _fit(POS, NEG)
    w, b = m.coef_[0], m.intercept_[0]
    # decision regions
    gx, gy = np.meshgrid(np.linspace(*xlim, 300), np.linspace(*ylim, 300))
    f = m.decision_function(np.c_[gx.ravel(), gy.ravel()]).reshape(gx.shape)
    a2.contourf(gx, gy, f, levels=[-1e9, 0, 1e9], colors=[pal["fill2"], pal["fill"]], alpha=0.75, zorder=0)
    band = np.ma.masked_where(np.abs(f) > 1, np.ones_like(f))
    a2.contourf(gx, gy, np.abs(f), levels=[0, 1], colors=[pal["mark"]], alpha=0.13, zorder=1)
    xs, ys = _line(a2, w, b, 0, xlim, ylim)
    a2.plot(xs, ys, color=pal["line"], lw=2.8, zorder=3)
    for lev in (1, -1):
        xs, ys = _line(a2, w, b, lev, xlim, ylim)
        a2.plot(xs, ys, color=pal["mark"], lw=1.8, ls=(0, (5, 3)), zorder=3)
    _pts(a2, pal, POS, np.ones(len(POS)))
    _pts(a2, pal, NEG, -np.ones(len(NEG)))
    sv = m.support_vectors_
    _rings(a2, pal, sv[:, 0], sv[:, 1], r=0.26)

    # margin arrow perpendicular to the boundary, from gutter -1 to gutter +1
    n = w / np.linalg.norm(w)
    # foot of perpendicular from origin: point on boundary closest to origin
    p0 = -b * w / np.dot(w, w)
    # shift along the boundary to a clear spot
    t = np.array([-w[1], w[0]]) / np.linalg.norm(w)
    if t[1] < 0:
        t = -t  # point t upwards
    y_tar = 4.35
    mid = p0 + ((y_tar - p0[1]) / t[1]) * t if abs(t[1]) > 1e-9 else p0
    a_start = mid - n / np.linalg.norm(w)
    a_end = mid + n / np.linalg.norm(w)
    a2.annotate("", xy=tuple(a_end), xytext=tuple(a_start),
                arrowprops=dict(arrowstyle="<|-|>", color=pal["curve"], lw=2.2, shrinkA=0, shrinkB=0), zorder=7)
    a2.text(mid[0] + 0.1, mid[1] + 0.18, "margin width  2 / ‖w‖", color=pal["curve"], fontsize=11, ha="center", va="bottom", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.2", fc=pal["card"], ec="none", alpha=0.85))

    # gutter labels: follow each gutter near the top, rotated with the line
    ang = np.degrees(np.arctan2(-w[0], w[1]))  # direction of the boundary in data units (equal aspect)
    def on_level(level, ytar):
        # x on the line w·x + b = level at height ytar
        return (level - b - w[1] * ytar) / w[0]
    a2.text(on_level(1, 5.75) - 0.14, 5.75, "w·x + b = +1", color=pal["mark"], fontsize=10.5, ha="right", va="center",
            rotation=ang - 90 if ang > 0 else ang + 90, rotation_mode="anchor", fontweight="bold")
    a2.text(on_level(-1, 5.75) + 0.14, 5.75, "w·x + b = −1", color=pal["mark"], fontsize=10.5, ha="left", va="center",
            rotation=ang - 90 if ang > 0 else ang + 90, rotation_mode="anchor", fontweight="bold")
    a2.text(on_level(0, 0.62) + 0.12, 0.62, "w·x + b = 0", color=pal["text"], fontsize=10.5, ha="left", va="bottom", fontweight="bold")
    a2.text(0.35, 0.55, "circled: support vectors", color=pal["mark"], fontsize=10.5, ha="left", va="bottom", fontweight="bold")
    a2.set_xlim(*xlim); a2.set_ylim(*ylim); a2.set_aspect("equal")

    fig.suptitle("Among all separating lines, the SVM chooses the one with the widest margin", color=pal["text"], fontsize=15, fontweight="bold", y=0.98)
    fig.text(0.5, 0.012, "filled dots = class +1   ·   open squares = class −1   ·   dashed lines = the two gutters of the margin   ·   circles = support vectors",
             ha="center", color=pal["muted"], fontsize=10.5)
    _save(fig, name)


# ---------------------------------------------------------------- figure 2
SP = np.array([[1.0, 2.0], [1.5, 3.6], [2.2, 1.2], [2.4, 2.8], [3.0, 4.4], [3.2, 2.0], [1.8, 5.0], [2.8, 0.8]])
SN = np.array([[5.6, 1.6], [5.8, 3.4], [6.4, 5.0], [6.8, 2.4], [7.4, 4.0], [7.8, 1.0], [6.2, 0.6], [7.2, 5.6]])
OUTL = np.array([[4.9, 4.6]])  # a class −1 point that strays towards class +1? we'll place a +? check
# outlier: a class −1 square inside the +1 side
OUTLIER = np.array([[3.3, 3.4]])


def _soft_panel(ax, pal, C, title):
    Xn = np.vstack([SN, OUTLIER])
    m, X, y = _fit(SP, Xn, C=C)
    w, b = m.coef_[0], m.intercept_[0]
    xlim, ylim = (0.2, 8.6), (0.0, 6.4)
    gx, gy = np.meshgrid(np.linspace(*xlim, 300), np.linspace(*ylim, 300))
    f = m.decision_function(np.c_[gx.ravel(), gy.ravel()]).reshape(gx.shape)
    ax.contourf(gx, gy, f, levels=[-1e9, 0, 1e9], colors=[pal["fill2"], pal["fill"]], alpha=0.75, zorder=0)
    ax.contourf(gx, gy, np.abs(f), levels=[0, 1], colors=[pal["mark"]], alpha=0.13, zorder=1)
    xs, ys = _line(ax, w, b, 0, xlim, ylim)
    ax.plot(xs, ys, color=pal["line"], lw=2.6, zorder=3)
    for lev in (1, -1):
        xs, ys = _line(ax, w, b, lev, xlim, ylim)
        ax.plot(xs, ys, color=pal["mark"], lw=1.6, ls=(0, (5, 3)), zorder=3)
    _pts(ax, pal, SP, np.ones(len(SP)))
    _pts(ax, pal, Xn, -np.ones(len(Xn)))
    sv = m.support_vectors_
    _rings(ax, pal, sv[:, 0], sv[:, 1], r=0.25)
    # slack of the outlier: distance from its gutter, in units of the margin
    fo = float(m.decision_function(OUTLIER)[0])
    xi = max(0.0, 1 - (-1) * fo)
    if xi > 1e-3:
        n = w / np.dot(w, w)
        # foot on the gutter of the outlier's own class, w·x + b = -1
        foot = OUTLIER[0] - (fo + 1) * n
        d = foot - OUTLIER[0]
        d = d / np.linalg.norm(d)
        start = OUTLIER[0] + 0.2 * d
        ax.plot([start[0], foot[0]], [start[1], foot[1]], color=pal["bad"], lw=2.4, zorder=7, solid_capstyle="butt")
        ax.plot([foot[0]], [foot[1]], marker="|", ms=12, mew=2.2, color=pal["bad"], zorder=7,
                transform=ax.transData)
        midp = (OUTLIER[0] + foot) / 2
        ax.text(midp[0] + 0.1, midp[1] - 0.22, f"slack ξ = {xi:.2f}", color=pal["bad"], fontsize=10.5,
                ha="center", va="top", fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.2", fc=pal["card"], ec="none", alpha=0.85))
    else:
        ax.annotate("the outlier is now\non its own gutter", xy=tuple(OUTLIER[0]), xytext=(OUTLIER[0, 0] + 2.3, OUTLIER[0, 1] - 2.1),
                    color=pal["bad"], fontsize=10.5, ha="center", va="top", fontweight="bold",
                    arrowprops=dict(arrowstyle="-|>", color=pal["bad"], lw=1.4, shrinkA=2, shrinkB=12))
    wn = np.linalg.norm(w)
    ax.text(0.35, 0.18, f"margin 2/‖w‖ = {2 / wn:.2f}    support vectors: {len(sv)}", color=pal["text"], fontsize=10.5,
            ha="left", va="bottom", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.25", fc=pal["card"], ec=pal["edge"], lw=0.8))
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect("equal")
    _style(ax, pal, title, "feature x₁", None)
    return m


def soft_margin_c(pal, name):
    fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(14.2, 5.0), gridspec_kw={"width_ratios": [1.15, 1.15, 1]})
    fig.patch.set_facecolor(pal["bg"])
    fig.subplots_adjust(wspace=0.12, bottom=0.15, top=0.82, left=0.03, right=0.985)
    _soft_panel(a1, pal, 0.05, "Small C: a wide street, some slack allowed")
    a1.set_ylabel("feature x₂", color=pal["muted"], fontsize=11, labelpad=8)
    _soft_panel(a2, pal, 100.0, "Large C: a narrow street that chases the outlier")

    _style(a3, pal, "Hinge loss of one point", "margin score  yᵢ (w·xᵢ + b)", "loss")
    z = np.linspace(-2.0, 3.0, 400)
    hinge = np.maximum(0, 1 - z)
    logl = np.log(1 + np.exp(-z)) / np.log(2)  # logistic loss in bits, comparable scale
    zero_one = (z < 0).astype(float)
    a3.plot(z, zero_one, color=pal["muted"], lw=1.6, ls=(0, (2, 2)), zorder=2)
    a3.plot(z, logl, color=pal["resid"], lw=2.2, ls=(0, (6, 3)), zorder=3)
    a3.plot(z, hinge, color=pal["curve"], lw=3.0, zorder=4)
    a3.axvline(1, color=pal["mark"], lw=1.2, ls=(0, (4, 3)), zorder=1)
    a3.axvline(0, color=pal["edge"], lw=1.0, zorder=1)
    a3.text(1.05, 3.55, "on the gutter\ny·f = 1", color=pal["mark"], fontsize=10, ha="left", va="top", fontweight="bold")
    a3.text(2.1, 0.55, "hinge loss\nmax(0, 1 − y·f)", color=pal["curve"], fontsize=10.5, ha="center", va="bottom", fontweight="bold")
    a3.text(-1.95, 3.62, "logistic log-loss", color=pal["resid"], fontsize=10.5, ha="left", va="top", fontweight="bold")
    a3.text(-0.12, 1.06, "0–1 loss", color=pal["muted"], fontsize=10, ha="right", va="bottom")
    a3.text(-1.7, 0.12, "wrong side", color=pal["muted"], fontsize=9.5, ha="center")
    a3.text(2.95, 1.95, "correct and beyond\nthe gutter: loss 0", color=pal["muted"], fontsize=9.5, ha="right", va="bottom")
    a3.set_xlim(-2.0, 3.0); a3.set_ylim(-0.05, 3.8)
    for v in (-2, -1, 0, 1, 2, 3):
        a3.text(v, -0.14, f"{v:g}".replace("-", "−"), color=pal["muted"], fontsize=10, ha="center", va="top", clip_on=False)
    for v in (0, 1, 2, 3):
        a3.text(-2.08, v, f"{v:g}", color=pal["muted"], fontsize=10, ha="right", va="center", clip_on=False)

    fig.suptitle("Soft margin: C decides how much the street may bend around awkward points", color=pal["text"], fontsize=15, fontweight="bold", y=0.98)
    fig.text(0.5, 0.012, "filled dots = class +1   ·   open squares = class −1   ·   the outlier is the class −1 square that strayed towards the class +1 side   ·   circles = support vectors",
             ha="center", color=pal["muted"], fontsize=10.5)
    _save(fig, name)


# ---------------------------------------------------------------- figure 3
def _circles_data(seed=3):
    rng = np.random.default_rng(seed)
    inner, outer = [], []
    for i in range(26):
        t = 2 * np.pi * i / 26 + rng.normal(0, 0.05)
        r = 1.0 + rng.normal(0, 0.12)
        inner.append([r * np.cos(t), r * np.sin(t)])
    for i in range(40):
        t = 2 * np.pi * i / 40 + rng.normal(0, 0.04)
        r = 2.6 + rng.normal(0, 0.14)
        outer.append([r * np.cos(t), r * np.sin(t)])
    return np.array(inner), np.array(outer)


def kernel_trick(pal, name):
    fig = plt.figure(figsize=(14.4, 5.0))
    fig.patch.set_facecolor(pal["bg"])
    a1 = fig.add_subplot(1, 3, 1)
    a2 = fig.add_subplot(1, 3, 2)
    a3 = fig.add_subplot(1, 3, 3)
    fig.subplots_adjust(wspace=0.08, bottom=0.14, top=0.82, left=0.03, right=0.98)
    inner, outer = _circles_data()
    xlim = (-3.6, 3.6)

    _style(a1, pal, "No straight line separates the rings", "feature x₁", "feature x₂")
    _pts(a1, pal, inner, np.ones(len(inner)), size=52)
    _pts(a1, pal, outer, -np.ones(len(outer)), size=52)
    xs = np.linspace(-3.4, 3.4, 10)
    a1.plot(xs, 0.35 * xs + 0.2, color=pal["muted"], lw=1.8, ls=(0, (5, 3)), zorder=3)
    a1.plot(xs, -0.8 * xs - 0.3, color=pal["muted"], lw=1.8, ls=(0, (5, 3)), zorder=3)
    a1.text(0, -3.35, "every straight line cuts both classes", color=pal["muted"], fontsize=10.5, ha="center", va="center", fontweight="bold")
    a1.set_xlim(*xlim); a1.set_ylim(*xlim); a1.set_aspect("equal")

    _style(a2, pal, "An RBF kernel bends the boundary", "feature x₁", None)
    X = np.vstack([inner, outer]); y = np.r_[np.ones(len(inner)), -np.ones(len(outer))]
    m = SVC(kernel="rbf", C=10, gamma=0.5).fit(X, y)
    gx, gy = np.meshgrid(np.linspace(*xlim, 320), np.linspace(*xlim, 320))
    f = m.decision_function(np.c_[gx.ravel(), gy.ravel()]).reshape(gx.shape)
    a2.contourf(gx, gy, f, levels=[-1e9, 0, 1e9], colors=[pal["fill2"], pal["fill"]], alpha=0.75, zorder=0)
    a2.contourf(gx, gy, np.abs(f), levels=[0, 1], colors=[pal["mark"]], alpha=0.13, zorder=1)
    a2.contour(gx, gy, f, levels=[-1, 1], colors=[pal["mark"]], linestyles=[(0, (5, 3))], linewidths=1.5, zorder=3)
    a2.contour(gx, gy, f, levels=[0], colors=[pal["line"]], linewidths=2.6, zorder=3)
    _pts(a2, pal, inner, np.ones(len(inner)), size=52)
    _pts(a2, pal, outer, -np.ones(len(outer)), size=52)
    sv = m.support_vectors_
    _rings(a2, pal, sv[:, 0], sv[:, 1], r=0.2)
    a2.text(0, 0, "class +1", color=pal["point"], fontsize=11, ha="center", va="center", fontweight="bold")
    a2.text(3.45, -3.32, f"{len(sv)} support vectors", color=pal["mark"], fontsize=10.5, ha="right", va="center", fontweight="bold")
    a2.set_xlim(*xlim); a2.set_ylim(*xlim); a2.set_aspect("equal")

    # lifting: height z = x1^2 + x2^2, drawn against x1
    _style(a3, pal, "Lifted by z = x₁² + x₂²: a flat cut separates", "feature x₁", "height  z = x₁² + x₂²")
    zi, zo = np.sum(inner ** 2, axis=1), np.sum(outer ** 2, axis=1)
    a3.axhspan(3.4, 13.8, color=pal["fill2"], alpha=0.55, zorder=0)
    a3.axhspan(-0.6, 3.4, color=pal["fill"], alpha=0.75, zorder=0)
    a3.scatter(inner[:, 0], zi, s=52, color=pal["point"], edgecolor=pal["card"], linewidth=1.2, zorder=5)
    a3.scatter(outer[:, 0], zo, s=52, marker="s", facecolor=pal["card"], edgecolor=pal["resid"], linewidth=2.0, zorder=5)
    a3.axhline(3.4, color=pal["mark"], lw=2.4, zorder=3)
    a3.text(-3.45, 3.62, "separating plane  z = 3.4", color=pal["mark"], fontsize=10.5, ha="left", va="bottom", fontweight="bold")
    a3.text(-3.45, 0.12, "inner ring, class +1: lifted only a little", color=pal["point"], fontsize=10, ha="left", va="bottom", fontweight="bold")
    a3.text(0, 9.9, "outer ring, class −1: lifted high", color=pal["resid"], fontsize=10.5, ha="center", va="center", fontweight="bold")
    a3.text(0, 13.6, "a curve in 2D becomes a flat cut in 3D; the kernel gets\nthe dot products there without building the lifted points", color=pal["muted"], fontsize=9.6, ha="center", va="top")
    a3.set_xlim(-3.6, 3.6); a3.set_ylim(-0.6, 13.8)
    for v in (-3, -2, -1, 0, 1, 2, 3):
        a3.text(v, -0.85, f"{v:g}".replace("-", "−"), color=pal["muted"], fontsize=10, ha="center", va="top", clip_on=False)
    for v in (0, 2, 4, 6, 8, 10, 12):
        a3.text(-3.72, v, f"{v:g}", color=pal["muted"], fontsize=10, ha="right", va="center", clip_on=False)

    fig.suptitle("The kernel trick: a curved boundary in the original space is a flat margin in a lifted space", color=pal["text"], fontsize=15, fontweight="bold", y=0.98)
    fig.text(0.5, 0.012, "filled dots = inner ring, class +1   ·   open squares = outer ring, class −1   ·   circles = support vectors   ·   dashed curves = margin gutters",
             ha="center", color=pal["muted"], fontsize=10.5)
    _save(fig, name)


if __name__ == "__main__":
    for tag, pal in (("light", LIGHT), ("dark", DARK)):
        maximum_margin(pal, f"svm-maximum-margin-{tag}.svg")
        soft_margin_c(pal, f"svm-soft-margin-c-{tag}.svg")
        kernel_trick(pal, f"svm-kernel-trick-{tag}.svg")
