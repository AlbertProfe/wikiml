"""Own teaching diagrams for Classic ML: Linear regression.

Two light/dark SVG pairs, original to the wiki:
  linear-regression-residuals-bowl-{light,dark}.svg
  linear-regression-regularization-{light,dark}.svg
Run:  python algorithms/make_linear_regression_diagrams.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

matplotlib.rcParams["svg.fonttype"] = "path"  # text becomes outlines: renders the same everywhere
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
    prev = Path("/tmp/lr-diagram-previews"); prev.mkdir(exist_ok=True)  # check-only PNGs, not part of the site
    fig.savefig(prev / (path.stem + ".png"), dpi=110, bbox_inches="tight", pad_inches=0.3, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("wrote", path)


def residuals_bowl(pal, name):
    rng = np.random.default_rng(7)
    x = np.linspace(0.6, 9.4, 11)
    y = 1.2 + 0.62 * x + rng.normal(0, 0.75, x.size)
    w, b = np.polyfit(x, y, 1)

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.2, 4.6), gridspec_kw={"width_ratios": [1.15, 1]})
    fig.patch.set_facecolor(pal["bg"])
    fig.subplots_adjust(wspace=0.18, bottom=0.17, top=0.84, left=0.04, right=0.98)

    # left: data, line, residuals
    _style(a1, pal, "The data, the line and its residuals", "x  (feature)", "y  (target)")
    xs = np.array([0, 10.0])
    a1.plot(xs, w * xs + b, color=pal["line"], lw=2.4, zorder=3)
    for xi, yi in zip(x, y):
        a1.plot([xi, xi], [yi, w * xi + b], color=pal["resid"], lw=2.0, zorder=2)
    a1.scatter(x, y, s=62, color=pal["point"], edgecolor=pal["card"], linewidth=1.2, zorder=4)
    a1.set_xlim(0, 10)
    a1.set_ylim(min(y.min(), b) - 1.2, y.max() + 2.2)
    a1.text(9.7, w * 9.7 + b + 0.45, "ŷ = w·x + b", color=pal["text"], fontsize=12, ha="right", va="bottom", fontweight="bold")
    i = int(np.argmax(np.abs(y - (w * x + b))))
    a1.annotate("residual\ne = y − ŷ", xy=(x[i], (y[i] + w * x[i] + b) / 2), xytext=(x[i] - 3.6, y[i] + 1.5),
                color=pal["resid"], fontsize=11, ha="center", va="center", fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color=pal["resid"], lw=1.4, shrinkA=2, shrinkB=2))

    # right: the MSE bowl in w (b fixed at its best value)
    _style(a2, pal, "Mean squared error as the slope w moves", "slope  w", "MSE")
    ws = np.linspace(w - 1.0, w + 1.0, 200)
    mse = np.array([np.mean((y - (wi * x + b)) ** 2) for wi in ws])
    a2.fill_between(ws, mse, mse.max() * 1.02, color=pal["fill"], alpha=0.9, zorder=1)
    a2.plot(ws, mse, color=pal["curve"], lw=2.6, zorder=3)
    a2.scatter([w], [mse.min()], s=95, color=pal["mark"], edgecolor=pal["card"], linewidth=1.5, zorder=5)
    rng_y = mse.max() - mse.min()
    a2.annotate("one global minimum:\nthe best-fit slope", xy=(w, mse.min()), xytext=(w, mse.min() - 0.2 * rng_y),
                color=pal["mark"], fontsize=11, ha="center", va="center", fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color=pal["mark"], lw=1.4, shrinkA=4, shrinkB=6))
    wl = w - 0.6
    ml = np.mean((y - (wl * x + b)) ** 2)
    a2.scatter([wl], [ml], s=70, color=pal["resid"], edgecolor=pal["card"], linewidth=1.3, zorder=5)
    a2.text(wl + 0.07, ml + 0.06 * rng_y, "a worse line,\nbigger MSE", color=pal["resid"], fontsize=10.5, ha="left", va="bottom", fontweight="bold")
    a2.set_xlim(ws[0], ws[-1])
    a2.set_ylim(mse.min() - 0.36 * rng_y, mse.max() * 1.05)

    fig.suptitle("Squaring the residuals turns “fit the line” into one smooth bowl", color=pal["text"], fontsize=15, fontweight="bold", y=0.98)
    _save(fig, name)


def _design(x, deg):
    return np.vander(x, deg + 1, increasing=True)


def regularization(pal, name):
    rng = np.random.default_rng(3)
    f = lambda t: 2.0 * t**3 - 1.3 * t + 0.1
    xt = np.sort(rng.uniform(-1, 1, 16))
    yt = f(xt) + rng.normal(0, 0.16, xt.size)
    xg = np.linspace(-1, 1, 400)

    def fit(deg, lam=0.0):
        X = _design(xt, deg)
        P = np.eye(deg + 1) * lam
        P[0, 0] = 0.0  # never shrink the intercept
        wv = np.linalg.solve(X.T @ X + P, X.T @ yt)
        return _design(xg, deg) @ wv, np.sqrt(np.mean((X @ wv - yt) ** 2))

    panels = [
        ("Underfit", "degree 1", fit(1), pal["bad"]),
        ("Good fit", "degree 3", fit(3), pal["curve"]),
        ("Overfit", "degree 12", fit(12), pal["bad"]),
        ("Ridge-tamed", "degree 12 + L2 penalty", fit(12, 0.1), pal["curve"]),
    ]
    fig, axes = plt.subplots(1, 4, figsize=(14.4, 3.9))
    fig.patch.set_facecolor(pal["bg"])
    fig.subplots_adjust(wspace=0.12, bottom=0.2, top=0.74, left=0.02, right=0.99)
    for ax, (ttl, sub, (yg, _), col) in zip(axes, panels):
        _style(ax, pal, ttl)
        ax.plot(xg, f(xg), color=pal["muted"], lw=1.4, ls=(0, (4, 3)), zorder=2)
        ax.plot(xg, yg, color=col, lw=2.8, zorder=3)
        ax.scatter(xt, yt, s=40, color=pal["point"], edgecolor=pal["card"], linewidth=1, zorder=4)
        ax.set_xlim(-1.08, 1.08)
        ax.set_ylim(-1.7, 1.7)
        ax.text(0.5, -0.11, sub, transform=ax.transAxes, ha="center", va="top", color=pal["muted"], fontsize=11)
    fig.suptitle("Same 16 noisy points, four fits: how flexible should the line be?", color=pal["text"], fontsize=15, fontweight="bold", y=0.97)
    fig.text(0.5, 0.015, "dashed grey = the true curve  ·  dots = the noisy training points  ·  coloured line = the fitted model", ha="center", color=pal["muted"], fontsize=10.5)
    _save(fig, name)


if __name__ == "__main__":
    for tag, pal in (("light", LIGHT), ("dark", DARK)):
        residuals_bowl(pal, f"linear-regression-residuals-bowl-{tag}.svg")
        regularization(pal, f"linear-regression-regularization-{tag}.svg")
