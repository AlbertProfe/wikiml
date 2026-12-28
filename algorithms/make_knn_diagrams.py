"""Own teaching diagrams for Classic ML: K-nearest neighbor.

Three light/dark SVG pairs, original to the wiki, in the same style as
make_logistic_regression_diagrams.py:
  knn-k-decision-boundaries-{light,dark}.svg
  knn-distance-metrics-{light,dark}.svg
  knn-curse-of-dimensionality-{light,dark}.svg
Run:  python algorithms/make_knn_diagrams.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.lines import Line2D

matplotlib.rcParams["svg.fonttype"] = "path"
matplotlib.rcParams["font.family"] = "DejaVu Sans"

OUT = Path(__file__).resolve().parents[1] / "images" / "algorithms"
OUT.mkdir(parents=True, exist_ok=True)

LIGHT = {
    "bg": "#f7f7f8", "text": "#2a2a2e", "muted": "#5c5c66", "card": "#ffffff",
    "edge": "#c9c9d1", "point": "#3b6d8c", "line": "#2a2a2e", "resid": "#b5532e",
    "curve": "#3d6b4f", "bad": "#b5532e", "fill": "#e8f1f6", "mark": "#5b4a8a",
    "zoneA": "#d9e6ef", "zoneB": "#f6e2d8", "gold": "#b8860b",
}
DARK = {
    "bg": "#232136", "text": "#e0def4", "muted": "#a8a4c0", "card": "#2a273f",
    "edge": "#4a4668", "point": "#9ccfd8", "line": "#e0def4", "resid": "#ebbcba",
    "curve": "#9ece6a", "bad": "#eb6f92", "fill": "#2d3a4a", "mark": "#c4a7e1",
    "zoneA": "#2b3a4d", "zoneB": "#43313c", "gold": "#f6c177",
}


def _style(ax, pal, title, xlabel=None, ylabel=None, ticks=False):
    ax.set_facecolor(pal["card"])
    for s in ax.spines.values():
        s.set_color(pal["edge"])
        s.set_linewidth(1.2)
    if ticks:
        ax.tick_params(colors=pal["muted"], labelsize=9.5, length=3)
        for t in ax.get_xticklabels() + ax.get_yticklabels():
            t.set_color(pal["muted"])
    else:
        ax.tick_params(left=False, bottom=False, labelleft=False, labelbottom=False)
    ax.set_title(title, color=pal["text"], fontsize=13, fontweight="bold", pad=12)
    if xlabel:
        ax.set_xlabel(xlabel, color=pal["muted"], fontsize=11, labelpad=8)
    if ylabel:
        ax.set_ylabel(ylabel, color=pal["muted"], fontsize=11, labelpad=8)


def _save(fig, name):
    path = OUT / name
    fig.savefig(path, format="svg", bbox_inches="tight", pad_inches=0.3, facecolor=fig.get_facecolor())
    prev = Path("/tmp/knn-diagram-previews"); prev.mkdir(exist_ok=True)
    fig.savefig(prev / (path.stem + ".png"), dpi=110, bbox_inches="tight", pad_inches=0.3, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("wrote", path, path.stat().st_size // 1024, "KB")


def knn_predict(X, y, Q, k):
    d = np.sqrt(((Q[:, None, :] - X[None, :, :]) ** 2).sum(-1))
    idx = np.argsort(d, axis=1)[:, :k]
    votes = y[idx].mean(axis=1)
    return (votes > 0.5).astype(int)


# ---------------------------------------------------------------- figure 1
def make_data():
    rng = np.random.default_rng(4)
    n = 45
    t = rng.uniform(0, 1, n)
    # class A: lower-left band along a diagonal curve; class B: upper-right
    xa = np.c_[rng.normal(0.35, 0.17, n), rng.normal(0.38, 0.17, n)]
    xb = np.c_[rng.normal(0.66, 0.17, n), rng.normal(0.64, 0.17, n)]
    X = np.vstack([xa, xb])
    y = np.r_[np.zeros(n, int), np.ones(n, int)]
    keep = (X > 0.02).all(1) & (X < 0.98).all(1)
    return X[keep], y[keep]


def k_boundaries(pal, name):
    X, y = make_data()
    g = np.linspace(0, 1, 80)
    gx, gy = np.meshgrid(g, g)
    Q = np.c_[gx.ravel(), gy.ravel()]
    fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.7))
    fig.patch.set_facecolor(pal["bg"])
    fig.subplots_adjust(wspace=0.12, bottom=0.2, top=0.84, left=0.03, right=0.98)
    cmap = ListedColormap([pal["zoneA"], pal["zoneB"]])
    titles = ["k = 1: jagged, follows the noise", "k = 5: smooth and balanced", "k = 15: over-smoothed"]
    notes = ["overfitting: every point owns\na small island around itself",
             "the boundary follows the\noverlap between the classes",
             "underfitting: the boundary drifts\ntowards the majority class"]
    for ax, k, ti, no in zip(axes, (1, 5, 15), titles, notes):
        z = knn_predict(X, y, Q, k).reshape(gx.shape)
        ax.contourf(gx, gy, z, levels=[-0.5, 0.5, 1.5], cmap=cmap, zorder=0)
        ax.contour(gx, gy, z, levels=[0.5], colors=[pal["line"]], linewidths=1.6, zorder=2)
        ax.scatter(X[y == 0, 0], X[y == 0, 1], s=34, color=pal["point"], edgecolor=pal["card"], lw=0.8, zorder=3)
        ax.scatter(X[y == 1, 0], X[y == 1, 1], s=40, marker="s", facecolor=pal["card"], edgecolor=pal["resid"], lw=1.8, zorder=3)
        _style(ax, pal, ti, "feature 1")
        ax.set_xlim(0, 1); ax.set_ylim(0, 1)
        ax.text(0.5, -0.1, no, transform=ax.transAxes, ha="center", va="top", color=pal["muted"], fontsize=10.5)
    axes[0].set_ylabel("feature 2")
    handles = [
        Line2D([], [], marker="o", ls="", color=pal["point"], ms=8, label="class A"),
        Line2D([], [], marker="s", ls="", markerfacecolor=pal["card"], markeredgecolor=pal["resid"], markeredgewidth=1.8, ms=8, label="class B"),
        Line2D([], [], color=pal["line"], lw=1.6, label="decision boundary"),
    ]
    leg = fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.04), fontsize=10.5)
    for t in leg.get_texts():
        t.set_color(pal["text"])
    _save(fig, name)


# ---------------------------------------------------------------- figure 2
def distance_metrics(pal, name):
    fig, axes = plt.subplots(1, 4, figsize=(14.2, 4.4))
    fig.patch.set_facecolor(pal["bg"])
    fig.subplots_adjust(wspace=0.28, bottom=0.2, top=0.84, left=0.04, right=0.98)
    th = np.linspace(0, 2 * np.pi, 400)

    def ball(ax, p, color):
        # points with L_p norm = 1
        c, s = np.cos(th), np.sin(th)
        if np.isinf(p):
            xs = np.array([1, 1, -1, -1, 1]); ys = np.array([1, -1, -1, 1, 1])
        else:
            xs = np.sign(c) * np.abs(c) ** (2 / p)
            ys = np.sign(s) * np.abs(s) ** (2 / p)
        ax.fill(xs, ys, color=color, alpha=0.16, zorder=1)
        ax.plot(xs, ys, color=color, lw=2.6, zorder=3)

    specs = [
        (2, "Euclidean  $L_2$", "straight-line distance\n$\\sqrt{\\Delta x^2 + \\Delta y^2}$", pal["point"]),
        (1, "Manhattan  $L_1$", "along the axes, like city blocks\n$|\\Delta x| + |\\Delta y|$", pal["curve"]),
        (np.inf, "Chebyshev  $L_\\infty$", "only the largest gap counts\n$\\max(|\\Delta x|, |\\Delta y|)$", pal["mark"]),
    ]
    for ax, (p, ti, no, col) in zip(axes[:3], specs):
        ax.axhline(0, color=pal["edge"], lw=1); ax.axvline(0, color=pal["edge"], lw=1)
        ball(ax, p, col)
        ax.scatter([0], [0], s=40, color=pal["text"], zorder=4)
        _style(ax, pal, ti)
        ax.set_xlim(-1.6, 1.6); ax.set_ylim(-1.6, 1.6); ax.set_aspect("equal")
        ax.text(0.5, -0.08, no, transform=ax.transAxes, ha="center", va="top", color=pal["muted"], fontsize=10.5)

    # scaling panel: income (thousands) vs age (years)
    ax = axes[3]
    _style(ax, pal, "Why scaling matters", ticks=True)
    # query q, neighbour a close in age but far in income? use raw units
    # raw: x = income in k€ (20..80), y = age (20..60)
    q = (50, 40)
    a = (51, 30)   # income almost equal, age far
    b = (63, 41)   # income far, age almost equal
    ax.scatter(*q, marker="*", s=260, color=pal["gold"], edgecolor=pal["card"], lw=1, zorder=5)
    ax.scatter(*a, s=70, color=pal["point"], edgecolor=pal["card"], zorder=5)
    ax.scatter(*b, s=80, marker="s", facecolor=pal["card"], edgecolor=pal["resid"], lw=2, zorder=5)
    for p_, col in ((a, pal["point"]), (b, pal["resid"])):
        ax.plot([q[0], p_[0]], [q[1], p_[1]], color=col, lw=1.6, ls=(0, (4, 3)), zorder=3)
    da = np.hypot(a[0] - q[0], a[1] - q[1]); db = np.hypot(b[0] - q[0], b[1] - q[1])
    ax.text(q[0] - 1.2, q[1] + 3.2, "query", color=pal["text"], fontsize=10, fontweight="bold", ha="right")
    ax.text(a[0] + 1.5, a[1] - 0.5, f"P: d = {da:.1f}", color=pal["point"], fontsize=10, fontweight="bold", ha="left", va="center")
    ax.text(b[0] + 1.5, b[1] + 2.2, f"R: d = {db:.1f}", color=pal["resid"], fontsize=10, fontweight="bold", ha="left")
    ax.set_xlim(34, 80); ax.set_ylim(20, 58)
    ax.set_xlabel("income (thousand €)", color=pal["muted"], fontsize=10.5)
    ax.set_ylabel("age (years)", color=pal["muted"], fontsize=10.5)
    sx, sy = 15.0, 6.0
    za = np.hypot((a[0] - q[0]) / sx, (a[1] - q[1]) / sy)
    zb = np.hypot((b[0] - q[0]) / sx, (b[1] - q[1]) / sy)
    ax.text(0.5, -0.2, f"raw units: P looks nearer ({da:.1f} < {db:.1f})\nstandardised: R is nearer ({zb:.2f} < {za:.2f})",
            transform=ax.transAxes, ha="center", va="top", color=pal["muted"], fontsize=10.5)
    _save(fig, name)


# ---------------------------------------------------------------- figure 3
def curse(pal, name):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.6, 4.8))
    fig.patch.set_facecolor(pal["bg"])
    fig.subplots_adjust(wspace=0.24, bottom=0.16, top=0.84, left=0.07, right=0.97)

    _style(a1, pal, "Neighbours drift away as dimensions grow", "dimension d", ticks=True)
    dims = np.arange(1, 51)
    n = 500
    # expected distance from a query at the centre to its nearest neighbour,
    # n uniform points in the unit hypercube (Monte Carlo, fixed seed)
    rng = np.random.default_rng(1)
    nn, edge = [], []
    for d in dims:
        pts = rng.uniform(0, 1, size=(40, n, d))
        q = np.full(d, 0.5)
        dist = np.sqrt(((pts - q) ** 2).sum(-1))
        nn.append(np.median(dist.min(1)))
        # side length of a cube that holds 10% of the volume: 0.1^(1/d)
        edge.append(0.1 ** (1.0 / d))
    a1.plot(dims, nn, color=pal["point"], lw=2.6, label="median distance to the nearest neighbour")
    a1.plot(dims, edge, color=pal["resid"], lw=2.4, ls=(0, (5, 3)), label="side of a cube holding 10% of the volume")
    a1.set_xlim(1, 50); a1.set_ylim(0, 1.75)
    a1.set_ylabel("distance (unit cube)", color=pal["muted"], fontsize=11)
    leg = a1.legend(frameon=False, fontsize=9.8, loc="upper left")
    for t in leg.get_texts():
        t.set_color(pal["text"])
    a1.text(36, 0.42, "in high dimensions even the\nnearest point is far away", color=pal["muted"], fontsize=10.2, ha="center")

    # train vs validation error over k
    _style(a2, pal, "Choosing k: training vs validation error", "k (number of neighbours)", ticks=True)
    rng = np.random.default_rng(11)
    n = 120
    Xa = rng.normal([0.35, 0.38], 0.17, size=(n, 2))
    Xb = rng.normal([0.66, 0.64], 0.17, size=(n, 2))
    X = np.vstack([Xa, Xb]); y = np.r_[np.zeros(n, int), np.ones(n, int)]
    idx = rng.permutation(len(y)); X, y = X[idx], y[idx]
    Xtr, ytr, Xva, yva = X[:160], y[:160], X[160:], y[160:]
    ks = list(range(1, 60, 2))
    tr, va = [], []
    for k in ks:
        # training error with leave-one-out (a point is its own nearest neighbour)
        d = np.sqrt(((Xtr[:, None] - Xtr[None]) ** 2).sum(-1))
        nb = np.argsort(d, axis=1)[:, :k]
        tr.append(np.mean((ytr[nb].mean(1) > 0.5).astype(int) != ytr))
        va.append(np.mean(knn_predict(Xtr, ytr, Xva, k) != yva))
    a2.plot(ks, tr, color=pal["point"], lw=2.4, marker="o", ms=4, label="training error")
    a2.plot(ks, va, color=pal["resid"], lw=2.4, marker="s", ms=4, label="validation error")
    kb = ks[int(np.argmin(va))]
    a2.axvline(kb, color=pal["curve"], lw=1.6, ls=(0, (3, 3)))
    a2.text(kb + 1.2, max(va) * 0.92, f"best k ≈ {kb}", color=pal["curve"], fontsize=10.5, fontweight="bold")
    a2.text(2, 0.012, "k = 1: training\nerror is 0", color=pal["muted"], fontsize=10)
    a2.set_ylabel("error rate", color=pal["muted"], fontsize=11)
    a2.set_ylim(bottom=0)
    leg = a2.legend(frameon=False, fontsize=9.8, loc="lower right")
    for t in leg.get_texts():
        t.set_color(pal["text"])
    _save(fig, name)


if __name__ == "__main__":
    for suffix, pal in (("light", LIGHT), ("dark", DARK)):
        k_boundaries(pal, f"knn-k-decision-boundaries-{suffix}.svg")
        distance_metrics(pal, f"knn-distance-metrics-{suffix}.svg")
        curse(pal, f"knn-curse-of-dimensionality-{suffix}.svg")


def _simplify_svg(path):
    """Drop metadata and collinear points, and round coordinates, to keep each SVG under 100 KB."""
    import re
    def simplify_d(d):
        toks = re.findall(r'[MLZmlz]|-?\d*\.?\d+', d)
        subs, cur, cmd, i = [], None, None, 0
        while i < len(toks):
            t = toks[i]
            if t in 'MLml':
                cmd = t; i += 1; continue
            if t in 'Zz':
                if cur is not None:
                    cur.append('Z')
                i += 1; continue
            x, y = float(t), float(toks[i + 1]); i += 2
            if cmd in 'Mm':
                cur = [(x, y)]; subs.append(cur); cmd = 'L'
            else:
                cur.append((x, y))
        res = []
        for sub in subs:
            closed = 'Z' in sub
            pts = [q for q in sub if q != 'Z']
            keep = [pts[0]]
            for j in range(1, len(pts) - 1):
                a, b, c = keep[-1], pts[j], pts[j + 1]
                if abs((b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])) > 1e-6:
                    keep.append(b)
            if len(pts) > 1:
                keep.append(pts[-1])
            s_ = 'M ' + ' L '.join(f'{x:g} {y:g}' for x, y in keep)
            res.append(s_ + (' Z' if closed else ''))
        return ' '.join(res)
    s = path.read_text()
    s = re.sub(r'\s*<metadata>.*?</metadata>', '', s, flags=re.S)
    s = re.sub(r'(\d+\.\d{3,})', lambda m: ('%.2f' % float(m.group(1))).rstrip('0').rstrip('.'), s)
    s = re.sub(r'(<path[^>]*\sd=")([^"]*)(")', lambda m: m.group(1) + simplify_d(m.group(2)) + m.group(3), s)
    path.write_text(s)


if __name__ == "__main__":
    for f in sorted(OUT.glob("knn-*.svg")):
        _simplify_svg(f)
        print("simplified", f.name, f.stat().st_size // 1024, "KB")
