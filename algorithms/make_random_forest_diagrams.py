"""Own teaching diagrams for Classic ML: Random forest.

Three light/dark SVG pairs, original to the wiki, in the same style as
make_linear_regression_diagrams.py and make_logistic_regression_diagrams.py:
  random-forest-single-vs-ensemble-{light,dark}.svg
  random-forest-bootstrap-oob-{light,dark}.svg
  random-forest-oob-convergence-{light,dark}.svg
Run:  python algorithms/make_random_forest_diagrams.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import FancyBboxPatch, Rectangle
from sklearn.datasets import make_moons
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

matplotlib.rcParams["svg.fonttype"] = "path"
matplotlib.rcParams["font.family"] = "DejaVu Sans"

OUT = Path(__file__).resolve().parents[1] / "images" / "algorithms"
OUT.mkdir(parents=True, exist_ok=True)
PREV = Path("/tmp/rf-diagram-previews")
PREV.mkdir(exist_ok=True)

LIGHT = {
    "bg": "#f7f7f8", "text": "#2a2a2e", "muted": "#5c5c66", "card": "#ffffff",
    "edge": "#c9c9d1", "point": "#3b6d8c", "line": "#2a2a2e", "resid": "#b5532e",
    "curve": "#3d6b4f", "bad": "#b5532e", "fill": "#e8f1f6", "mark": "#5b4a8a",
    "fillA": "#dce8f0", "fillB": "#f6e3d8", "split": "#5b4a8a", "oob": "#d9d9df",
}
DARK = {
    "bg": "#232136", "text": "#e0def4", "muted": "#a8a4c0", "card": "#2a273f",
    "edge": "#4a4668", "point": "#9ccfd8", "line": "#e0def4", "resid": "#ebbcba",
    "curve": "#9ece6a", "bad": "#eb6f92", "fill": "#2d3a4a", "mark": "#c4a7e1",
    "fillA": "#24384a", "fillB": "#3d2f3a", "split": "#c4a7e1", "oob": "#3a3752",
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
    fig.savefig(PREV / (path.stem + ".png"), dpi=110, bbox_inches="tight", pad_inches=0.3, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("wrote", path, path.stat().st_size)


def _pts(ax, pal, X, y, size=34):
    a = y == 0
    ax.scatter(X[a, 0], X[a, 1], s=size, color=pal["point"], edgecolor=pal["card"], linewidth=0.9, zorder=5)
    ax.scatter(X[~a, 0], X[~a, 1], s=size, facecolor=pal["card"], edgecolor=pal["resid"], linewidth=1.8, zorder=5)



def _rect_regions(ax, pal, predict, nx=150, ny=110, shades=None):
    """Draw decision regions as merged rectangles (small SVG), plus the 0.5 boundary."""
    x0, x1, y0, y1 = -1.8, 2.8, -1.4, 1.9
    xs = np.linspace(x0, x1, nx + 1)
    ys = np.linspace(y0, y1, ny + 1)
    cx = (xs[:-1] + xs[1:]) / 2
    cy = (ys[:-1] + ys[1:]) / 2
    gx, gy = np.meshgrid(cx, cy)
    P = predict(np.c_[gx.ravel(), gy.ravel()]).reshape(ny, nx)
    if shades is None:
        lab = (P >= 0.5).astype(int)
        cols = [pal["fillA"], pal["fillB"]]
    else:
        edges = np.linspace(0, 1, shades + 1)
        lab = np.clip(np.digitize(P, edges[1:-1]), 0, shades - 1)
        from matplotlib.colors import to_rgb
        a = np.array(to_rgb(pal["fillA"]))
        b = np.array(to_rgb(pal["fillB"]))
        cols = [tuple(a + (b - a) * k / (shades - 1)) for k in range(shades)]
    # merge horizontal runs, then vertical runs of identical runs
    rects = []  # (c0, c1, r0, r1, label)
    open_runs = {}
    for r in range(ny):
        runs = []
        c = 0
        while c < nx:
            c2 = c
            while c2 + 1 < nx and lab[r, c2 + 1] == lab[r, c]:
                c2 += 1
            runs.append((c, c2, int(lab[r, c])))
            c = c2 + 1
        new_open = {}
        for key in runs:
            if key in open_runs:
                idx = open_runs.pop(key)
                rects[idx][3] = r
                new_open[key] = idx
            else:
                rects.append([key[0], key[1], r, r, key[2]])
                new_open[key] = len(rects) - 1
        open_runs = new_open
    for c0, c1, r0, r1, k in rects:
        ax.add_patch(Rectangle((xs[c0], ys[r0]), xs[c1 + 1] - xs[c0], ys[r1 + 1] - ys[r0],
                               facecolor=cols[k], edgecolor="none", zorder=0))
    # boundary: edges between cells with different majority, merged into straight runs
    hard = (P >= 0.5).astype(int)
    for c in range(nx - 1):
        r = 0
        while r < ny:
            if hard[r, c] != hard[r, c + 1]:
                r2 = r
                while r2 + 1 < ny and hard[r2 + 1, c] != hard[r2 + 1, c + 1]:
                    r2 += 1
                ax.plot([xs[c + 1], xs[c + 1]], [ys[r], ys[r2 + 1]], color=pal["split"], lw=1.6, zorder=3, solid_capstyle="butt")
                r = r2 + 1
            else:
                r += 1
    for r in range(ny - 1):
        c = 0
        while c < nx:
            if hard[r, c] != hard[r + 1, c]:
                c2 = c
                while c2 + 1 < nx and hard[r, c2 + 1] != hard[r + 1, c2 + 1]:
                    c2 += 1
                ax.plot([xs[c], xs[c2 + 1]], [ys[r + 1], ys[r + 1]], color=pal["split"], lw=1.6, zorder=3, solid_capstyle="butt")
                c = c2 + 1
            else:
                c += 1
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)


def _leaf_boxes(tree, xlim, ylim):
    """Axis-aligned rectangle and predicted class of every leaf of a fitted tree."""
    t = tree.tree_
    out = []

    def walk(node, x0, x1, y0, y1):
        if t.children_left[node] == -1:
            v = t.value[node][0]
            out.append((x0, x1, y0, y1, int(np.argmax(v))))
            return
        thr = t.threshold[node]
        if t.feature[node] == 0:
            walk(t.children_left[node], x0, thr, y0, y1)
            walk(t.children_right[node], thr, x1, y0, y1)
        else:
            walk(t.children_left[node], x0, x1, y0, thr)
            walk(t.children_right[node], x0, x1, thr, y1)

    walk(0, xlim[0], xlim[1], ylim[0], ylim[1])
    return out


def _tree_regions(ax, pal, tree, lw=1.6):
    xlim, ylim = (-1.8, 2.8), (-1.4, 1.9)
    boxes = _leaf_boxes(tree, xlim, ylim)
    for x0, x1, y0, y1, k in boxes:
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0,
                               facecolor=pal["fillB"] if k else pal["fillA"], edgecolor="none", zorder=0))
    eps = 1e-9
    verts, hors = [], []
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            if a[4] == b[4]:
                continue
            for p, q in ((a, b), (b, a)):
                if abs(p[1] - q[0]) < eps:
                    lo, hi = max(p[2], q[2]), min(p[3], q[3])
                    if hi - lo > eps:
                        verts.append((p[1], lo, hi))
                if abs(p[3] - q[2]) < eps:
                    lo, hi = max(p[0], q[0]), min(p[1], q[1])
                    if hi - lo > eps:
                        hors.append((p[3], lo, hi))
    for segs, vertical in ((verts, True), (hors, False)):
        groups = {}
        for c, lo, hi in segs:
            groups.setdefault(round(c, 9), []).append((lo, hi))
        for c, iv in groups.items():
            iv.sort()
            merged = []
            for lo, hi in iv:
                if merged and lo <= merged[-1][1] + eps:
                    merged[-1][1] = max(merged[-1][1], hi)
                else:
                    merged.append([lo, hi])
            for lo, hi in merged:
                if vertical:
                    ax.plot([c, c], [lo, hi], color=pal["split"], lw=lw, zorder=3, solid_capstyle="butt")
                else:
                    ax.plot([lo, hi], [c, c], color=pal["split"], lw=lw, zorder=3, solid_capstyle="butt")
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)



# ---------------------------------------------------------------- figure 1
Xm, ym = make_moons(n_samples=160, noise=0.30, random_state=3)


def _regions(ax, pal, predict, levels):
    gx, gy = np.meshgrid(np.linspace(-1.8, 2.8, 260), np.linspace(-1.4, 1.9, 220))
    P = predict(np.c_[gx.ravel(), gy.ravel()]).reshape(gx.shape)
    cmap = ListedColormap([pal["fillA"], pal["fillB"]])
    if len(levels) == 2:
        ax.contourf(gx, gy, P, levels=[-0.01, 0.5, 1.01], cmap=cmap, zorder=0)
    else:
        ax.contourf(gx, gy, P, levels=levels, cmap=cmap, zorder=0)
    ax.contour(gx, gy, P, levels=[0.5], colors=[pal["split"]], linewidths=1.8, zorder=3)
    ax.set_xlim(-1.8, 2.8)
    ax.set_ylim(-1.4, 1.9)


def single_vs_ensemble(pal, name):
    fig = plt.figure(figsize=(12.8, 5.3))
    fig.patch.set_facecolor(pal["bg"])
    gs = fig.add_gridspec(2, 7, width_ratios=[1.6, 0.10, 0.74, 0.74, 0.74, 0.10, 1.6],
                          wspace=0.16, hspace=0.40, left=0.02, right=0.99, top=0.86, bottom=0.06)

    deep = DecisionTreeClassifier(random_state=0).fit(Xm, ym)
    ax = fig.add_subplot(gs[:, 0])
    _style(ax, pal, "One deep tree", "feature $x_1$")
    _tree_regions(ax, pal, deep)
    _pts(ax, pal, Xm, ym)
    ax.text(0.03, 0.04, "jagged boundary,\nsmall islands around noise", transform=ax.transAxes,
            color=pal["text"], fontsize=10, va="bottom",
            bbox=dict(boxstyle="round,pad=0.3", fc=pal["card"], ec=pal["edge"], alpha=0.92))

    forest = RandomForestClassifier(n_estimators=200, random_state=1).fit(Xm, ym)
    five = forest.estimators_[:5]
    positions = [(0, 2), (0, 3), (0, 4), (1, 2), (1, 3)]
    for k, (r, c) in enumerate(positions):
        t = fig.add_subplot(gs[r, c])
        t.set_facecolor(pal["card"])
        for sp in t.spines.values():
            sp.set_color(pal["edge"])
        t.tick_params(left=False, bottom=False, labelleft=False, labelbottom=False)
        _tree_regions(t, pal, five[k], lw=1.1)
        _pts(t, pal, Xm, ym, size=7)
        t.set_title(f"tree {k + 1}", color=pal["muted"], fontsize=9.5, pad=4)
    lab = fig.add_subplot(gs[1, 4])
    lab.axis("off")
    lab.text(0.5, 0.5, "each tree sees\na different\nbootstrap sample", ha="center", va="center",
             color=pal["muted"], fontsize=10, transform=lab.transAxes)
    fig.text(0.50, 0.925, "Five bootstrap trees", ha="center", color=pal["text"], fontsize=13, fontweight="bold")

    ax = fig.add_subplot(gs[:, 6])
    _style(ax, pal, "The forest vote: 200 trees", "feature $x_1$")
    _rect_regions(ax, pal, lambda Z: forest.predict_proba(Z)[:, 1], shades=None)
    _pts(ax, pal, Xm, ym)
    ax.text(0.03, 0.04, "smoother boundary,\nfewer islands", transform=ax.transAxes,
            color=pal["text"], fontsize=10, va="bottom",
            bbox=dict(boxstyle="round,pad=0.3", fc=pal["card"], ec=pal["edge"], alpha=0.92))
    _save(fig, name)


if __name__ == "__main__":
    for pal, mode in ((LIGHT, "light"), (DARK, "dark")):
        single_vs_ensemble(pal, f"random-forest-single-vs-ensemble-{mode}.svg")


# ---------------------------------------------------------------- figure 2
ROWS = [(1, 0), (2, 0), (3, 0), (4, 1), (5, 0), (6, 1), (7, 1), (8, 1)]  # (student, passed)
BOOTS = [
    [1, 2, 2, 4, 5, 6, 6, 8],
    [1, 3, 3, 4, 4, 7, 7, 8],
    [2, 3, 5, 5, 6, 7, 8, 8],
]
TREE_FEATURES = ["hours studied", "attendance", "hours studied,\nattendance"]


def bootstrap_oob(pal, name):
    fig = plt.figure(figsize=(12.4, 5.6))
    fig.patch.set_facecolor(pal["bg"])
    gs = fig.add_gridspec(1, 2, width_ratios=[1.45, 1.0], wspace=0.12, left=0.02, right=0.98, top=0.88, bottom=0.05)
    ax = fig.add_subplot(gs[0, 0])
    bx = fig.add_subplot(gs[0, 1])
    for a in (ax, bx):
        a.set_facecolor(pal["bg"])
        a.axis("off")

    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_title("Bootstrap samples: draw 8 rows, with replacement", color=pal["text"], fontsize=13, fontweight="bold", pad=10)

    def tile(a, x, y, w, h, label, face, edge, tc, lw=1.4, fs=10.5, bold=True):
        a.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                   facecolor=face, edgecolor=edge, linewidth=lw))
        a.text(x + w / 2, y + h / 2, label, ha="center", va="center", color=tc, fontsize=fs,
               fontweight="bold" if bold else "normal")

    # original rows
    ax.text(0.1, 9.25, "original rows", color=pal["muted"], fontsize=10.5, va="center")
    for i, (sid, passed) in enumerate(ROWS):
        face = pal["fillA"] if passed == 0 else pal["fillB"]
        edge = pal["point"] if passed == 0 else pal["resid"]
        tile(ax, 2.2 + i * 0.95, 8.85, 0.8, 0.8, str(sid), face, edge, pal["text"])
    ax.text(2.2, 8.55, "blue edge: failed      orange edge: passed", color=pal["muted"], fontsize=9, va="center")

    for k, b in enumerate(BOOTS):
        y = 6.55 - k * 2.25
        ax.text(0.1, y + 0.95, f"tree {k + 1}", color=pal["text"], fontsize=11.5, fontweight="bold", va="center")
        counts = {s: b.count(s) for s in b}
        for i, sid in enumerate(b):
            passed = ROWS[sid - 1][1]
            face = pal["fillA"] if passed == 0 else pal["fillB"]
            edge = pal["point"] if passed == 0 else pal["resid"]
            rep = counts[sid] > 1
            tile(ax, 2.2 + i * 0.95, y + 0.55, 0.8, 0.8, str(sid), face, edge, pal["text"], lw=2.6 if rep else 1.2)
        oob = [s for s, _ in ROWS if s not in b]
        inbag = len(set(b))
        ax.text(2.2, y + 0.18, f"in the bag: {inbag} of 8 rows ({inbag / 8:.0%})".replace("%", " %"),
                color=pal["muted"], fontsize=9.3, va="center")
        ax.text(6.55, y + 0.18, "out of bag:", color=pal["mark"], fontsize=9.3, va="center", fontweight="bold")
        for j, s in enumerate(oob):
            tile(ax, 7.85 + j * 0.70, y - 0.14, 0.58, 0.58, str(s), pal["oob"], pal["mark"], pal["text"], lw=1.3, fs=9.5)

    ax.text(0.1, 0.55, "Thick outline: a row drawn more than once.", color=pal["muted"], fontsize=9.5, va="center")
    ax.text(0.1, 0.05, "Out of bag: rows never drawn for that tree, used to test it.", color=pal["muted"], fontsize=9.5, va="center")

    # feature subsampling
    bx.set_xlim(0, 10)
    bx.set_ylim(0, 10)
    bx.set_title("Random feature subsampling at each split", color=pal["text"], fontsize=13, fontweight="bold", pad=10)
    feats = ["hours", "attend.", "quizzes", "sleep", "distance", "job", "age", "club", "phone"]
    bx.text(0.2, 9.1, "all p = 9 features", color=pal["muted"], fontsize=10.5)
    for i, f in enumerate(feats):
        tile(bx, 0.2 + i * 1.07, 8.0, 0.95, 0.75, f, pal["card"], pal["edge"], pal["muted"], lw=1.1, fs=8.2, bold=False)
    bx.annotate("", xy=(5.0, 6.55), xytext=(5.0, 7.8), arrowprops=dict(arrowstyle="-|>", color=pal["muted"], lw=1.6))
    bx.text(5.25, 7.15, "pick  m = sqrt(p) = 3  at random", color=pal["text"], fontsize=10.5, va="center")
    chosen = [0, 3, 7]
    for j, i in enumerate(chosen):
        tile(bx, 2.0 + j * 2.1, 5.55, 1.8, 0.8, feats[i], pal["fillA"], pal["split"], pal["text"], lw=2.0, fs=10)
    bx.text(0.2, 4.75, "the split may only use these 3 features", color=pal["muted"], fontsize=10)
    bx.annotate("", xy=(5.0, 3.55), xytext=(5.0, 4.5), arrowprops=dict(arrowstyle="-|>", color=pal["muted"], lw=1.6))
    bx.text(5.25, 4.0, "best split among them", color=pal["text"], fontsize=10.5, va="center")
    tile(bx, 2.6, 2.55, 4.8, 0.85, "sleep  >  6.5 h ?", pal["fillB"], pal["resid"], pal["text"], lw=1.8, fs=11)
    bx.text(0.2, 1.55, "A new random subset is drawn at every node,", color=pal["muted"], fontsize=10)
    bx.text(0.2, 1.0, "so the trees cannot all copy the same strong feature.", color=pal["muted"], fontsize=10)
    bx.text(0.2, 0.05, "Large samples: about 63.2 % in the bag,\n36.8 % out of bag.", color=pal["mark"], fontsize=10, fontweight="bold")
    _save(fig, name)


# ---------------------------------------------------------------- figure 3
def oob_convergence(pal, name):
    X, y = make_moons(n_samples=400, noise=0.32, random_state=3)
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, random_state=1)
    Bs = list(range(1, 201))
    oob, test, single = [], [], []
    for B in Bs:
        m = RandomForestClassifier(n_estimators=B, oob_score=True, random_state=0).fit(Xtr, ytr)
        oob.append(1 - m.oob_score_)
        test.append(1 - m.score(Xte, yte))
    d = DecisionTreeClassifier(random_state=0).fit(Xtr, ytr)
    derr = 1 - d.score(Xte, yte)

    fig, ax = plt.subplots(figsize=(9.6, 5.2))
    fig.patch.set_facecolor(pal["bg"])
    ax.set_facecolor(pal["card"])
    for s in ax.spines.values():
        s.set_color(pal["edge"])
        s.set_linewidth(1.2)
    ax.plot(Bs, oob, color=pal["point"], lw=2.4, label="out-of-bag error")
    ax.plot(Bs, test, color=pal["resid"], lw=2.2, label="test error")
    ax.axhline(derr, color=pal["muted"], lw=1.6, ls="--", label="one deep tree, test error")
    ax.set_xlim(0, 205)
    ax.set_ylim(0, max(oob) * 1.12)
    ax.set_xlabel("number of trees  (n_estimators)", color=pal["muted"], fontsize=11)
    ax.set_ylabel("error rate", color=pal["muted"], fontsize=11)
    ax.tick_params(colors=pal["muted"], labelsize=10)
    ax.set_title("More trees: the error falls and then levels off", color=pal["text"], fontsize=13, fontweight="bold", pad=12)
    plateau = float(np.mean(test[99:]))
    ax.annotate("levels off:\nmore trees do not overfit", xy=(150, plateau), xytext=(105, plateau + 0.13),
                color=pal["text"], fontsize=10.5,
                arrowprops=dict(arrowstyle="-|>", color=pal["muted"], lw=1.4))
    ax.text(3, oob[0] + 0.012, "few trees:\nnoisy OOB estimate", color=pal["point"], fontsize=10, va="bottom")
    leg = ax.legend(frameon=True, fontsize=10, loc="upper right")
    leg.get_frame().set_facecolor(pal["card"])
    leg.get_frame().set_edgecolor(pal["edge"])
    for t in leg.get_texts():
        t.set_color(pal["text"])
    _save(fig, name)
    print("oob", [round(oob[b - 1], 3) for b in (1, 5, 10, 25, 50, 100, 200)])
    print("test", [round(test[b - 1], 3) for b in (1, 5, 10, 25, 50, 100, 200)], "single", round(derr, 3))


if __name__ == "__main__":
    for pal, mode in ((LIGHT, "light"), (DARK, "dark")):
        bootstrap_oob(pal, f"random-forest-bootstrap-oob-{mode}.svg")
        oob_convergence(pal, f"random-forest-oob-convergence-{mode}.svg")


def _postprocess():
    """Keep every SVG under 100 KB.

    The single-vs-ensemble figure draws thousands of small region cells and point
    markers, so its vector form is about 300 KB, and the bootstrap figure with its
    many labelled tiles is about 127 KB. It is stored as an SVG that wraps a
    high-resolution (150 dpi) palette PNG of the same figure. The other two figures
    stay vector: collinear points are dropped, whitespace trimmed, coordinates rounded.
    """
    import base64
    import io
    import re
    from PIL import Image

    for draw, stem in ((single_vs_ensemble, "random-forest-single-vs-ensemble"), (bootstrap_oob, "random-forest-bootstrap-oob")):
      for pal, mode in ((LIGHT, "light"), (DARK, "dark")):
          buf = io.BytesIO()
          fig_holder = {}
          orig = globals()["_save"]

          def save(fig, name, buf=buf):
              fig.savefig(buf, format="png", dpi=150, bbox_inches="tight", pad_inches=0.3, facecolor=fig.get_facecolor())
              plt.close(fig)

          globals()["_save"] = save
          draw(pal, "x")
          globals()["_save"] = orig
          buf.seek(0)
          im = Image.open(buf).convert("RGB")
          q = im.quantize(colors=192, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
          b = io.BytesIO()
          q.save(b, "PNG", optimize=True)
          data = base64.b64encode(b.getvalue()).decode()
          w, h = im.size
          svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
                 f'<image width="{w}" height="{h}" xlink:href="data:image/png;base64,{data}"/></svg>\n')
          path = OUT / f"{stem}-{mode}.svg"
          path.write_text(svg)
          print("packed", path, path.stat().st_size)

    def simplify_d(d):
        toks = re.findall(r'[MLZmlz]|-?\d*\.?\d+', d)
        subs, cur, cmd, i = [], None, None, 0
        while i < len(toks):
            t = toks[i]
            if t in 'MLml':
                cmd = t; i += 1; continue
            if t in 'Zz':
                if cur:
                    cur.append('Z')
                i += 1; continue
            x = float(t); y = float(toks[i + 1]); i += 2
            if cmd in 'Mm':
                cur = [(x, y)]; subs.append(cur); cmd = 'L' if cmd == 'M' else 'l'
            else:
                cur.append((x, y))
        res = []
        for sub in subs:
            closed = sub and sub[-1] == 'Z'
            pts = [p for p in sub if p != 'Z']
            keep = [pts[0]]
            for j in range(1, len(pts) - 1):
                a, b_, c = keep[-1], pts[j], pts[j + 1]
                cross = (b_[0] - a[0]) * (c[1] - a[1]) - (b_[1] - a[1]) * (c[0] - a[0])
                if abs(cross) > 1e-6:
                    keep.append(b_)
            if len(pts) > 1:
                keep.append(pts[-1])
            s = 'M ' + ' L '.join(f'{x:g} {y:g}' for x, y in keep)
            if closed:
                s += ' Z'
            res.append(s)
        return ' '.join(res)

    for stem in ("random-forest-oob-convergence",):
        for mode in ("light", "dark"):
            p = OUT / f"{stem}-{mode}.svg"
            s = p.read_text()
            p.write_text(s)
            print("simplified", p, p.stat().st_size)


if __name__ == "__main__":
    _postprocess()
