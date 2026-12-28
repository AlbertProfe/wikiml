"""Own teaching diagrams for Classic ML: Decision tree.

Three light/dark SVG pairs, original to the wiki, in the same style as
make_linear_regression_diagrams.py and make_logistic_regression_diagrams.py:
  decision-tree-splits-vs-regions-{light,dark}.svg
  decision-tree-impurity-curves-{light,dark}.svg
  decision-tree-depth-overfitting-{light,dark}.svg
Run:  python algorithms/make_decision_tree_diagrams.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

matplotlib.rcParams["svg.fonttype"] = "path"
matplotlib.rcParams["font.family"] = "DejaVu Sans"

OUT = Path(__file__).resolve().parents[1] / "images" / "algorithms"
OUT.mkdir(parents=True, exist_ok=True)
PREV = Path("/tmp/dt-diagram-previews")
PREV.mkdir(exist_ok=True)

LIGHT = {
    "bg": "#f7f7f8", "text": "#2a2a2e", "muted": "#5c5c66", "card": "#ffffff",
    "edge": "#c9c9d1", "point": "#3b6d8c", "line": "#2a2a2e", "resid": "#b5532e",
    "curve": "#3d6b4f", "bad": "#b5532e", "fill": "#e8f1f6", "mark": "#5b4a8a",
    "fillA": "#dce8f0", "fillB": "#f6e3d8", "split": "#5b4a8a",
}
DARK = {
    "bg": "#232136", "text": "#e0def4", "muted": "#a8a4c0", "card": "#2a273f",
    "edge": "#4a4668", "point": "#9ccfd8", "line": "#e0def4", "resid": "#ebbcba",
    "curve": "#9ece6a", "bad": "#eb6f92", "fill": "#2d3a4a", "mark": "#c4a7e1",
    "fillA": "#24384a", "fillB": "#3d2f3a", "split": "#c4a7e1",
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


def _pts(ax, pal, A, B, size=58):
    ax.scatter(A[:, 0], A[:, 1], s=size, color=pal["point"], edgecolor=pal["card"], linewidth=1.1, zorder=5)
    ax.scatter(B[:, 0], B[:, 1], s=size, facecolor=pal["card"], edgecolor=pal["resid"], linewidth=2.1, zorder=5)


# ---------------------------------------------------------------- figure 1
# Two numeric features. Class A (filled) sits mostly at low x1 or low x2; class B (open) elsewhere.
A1 = np.array([
    [1.2, 1.4], [2.0, 3.1], [1.6, 5.2], [2.6, 6.6], [3.3, 2.2], [3.8, 4.4],
    [4.4, 1.8], [4.7, 6.9], [2.2, 8.0], [6.2, 1.5], [7.4, 2.3], [8.3, 1.2],
    [6.8, 3.0], [8.8, 2.6], [5.9, 2.7],
])
B1 = np.array([
    [6.1, 4.6], [7.0, 5.8], [8.1, 4.9], [6.6, 7.2], [7.8, 8.1], [8.9, 6.4],
    [5.8, 6.0], [7.3, 4.2], [8.5, 7.6], [6.4, 8.6], [9.1, 5.2], [7.6, 6.8],
    [3.0, 8.8], [4.2, 8.3],
])


def splits_vs_regions(pal, name):
    fig = plt.figure(figsize=(11.4, 5.3))
    fig.patch.set_facecolor(pal["bg"])
    gs = fig.add_gridspec(1, 2, width_ratios=[1.08, 1.0], wspace=0.16, left=0.05, right=0.98, top=0.84, bottom=0.12)
    ax = fig.add_subplot(gs[0, 0])
    tr = fig.add_subplot(gs[0, 1])

    _style(ax, pal, "Axis-aligned splits cut the plane into rectangles", "feature $x_1$", "feature $x_2$")
    # regions: root split x1 <= 5.2 ; left child split x2 <= 7.6
    ax.add_patch(Rectangle((0, 0), 5.2, 7.6, color=pal["fillA"], zorder=0))
    ax.add_patch(Rectangle((0, 7.6), 5.2, 2.4, color=pal["fillB"], zorder=0))
    ax.add_patch(Rectangle((5.2, 0), 4.8, 3.6, color=pal["fillA"], zorder=0))
    ax.add_patch(Rectangle((5.2, 3.6), 4.8, 6.4, color=pal["fillB"], zorder=0))

    # split 1: vertical, full height
    ax.plot([5.2, 5.2], [0, 10], color=pal["split"], lw=2.6, zorder=3)
    # split 2: horizontal on the left
    ax.plot([0, 5.2], [7.6, 7.6], color=pal["curve"], lw=2.4, zorder=3)
    # split 3: horizontal on the right
    ax.plot([5.2, 10], [3.6, 3.6], color=pal["resid"], lw=2.4, zorder=3)

    _pts(ax, pal, A1, B1)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    for v in (0, 5, 10):
        ax.text(v, -0.45, str(v), color=pal["muted"], fontsize=10, ha="center", va="top", clip_on=False)
        ax.text(-0.35, v, str(v), color=pal["muted"], fontsize=10, ha="right", va="center", clip_on=False)
    ax.text(5.35, 9.55, "1   $x_1 \\leq 5.2$", color=pal["split"], fontsize=10.5, fontweight="bold", ha="left")
    ax.text(0.25, 7.85, "2   $x_2 \\leq 7.6$", color=pal["curve"], fontsize=10.5, fontweight="bold", ha="left")
    ax.text(7.55, 3.85, "3   $x_2 \\leq 3.6$", color=pal["resid"], fontsize=10.5, fontweight="bold", ha="left")
    ax.text(2.5, 3.6, "A", color=pal["point"], fontsize=16, fontweight="bold", ha="center", va="center", alpha=0.9)
    ax.text(2.4, 8.9, "B", color=pal["resid"], fontsize=16, fontweight="bold", ha="center", va="center", alpha=0.9)
    ax.text(7.6, 1.7, "A", color=pal["point"], fontsize=16, fontweight="bold", ha="center", va="center", alpha=0.9)
    ax.text(7.7, 6.3, "B", color=pal["resid"], fontsize=16, fontweight="bold", ha="center", va="center", alpha=0.9)

    # tree
    tr.set_facecolor(pal["bg"])
    tr.set_xlim(0, 10)
    tr.set_ylim(0, 10)
    tr.axis("off")
    tr.set_title("The same splits, drawn as a tree", color=pal["text"], fontsize=13, fontweight="bold", pad=12)

    def node(x, y, w, h, text, fc, ec, tc=None, fs=10.2):
        tr.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.18",
                                    facecolor=fc, edgecolor=ec, linewidth=1.6, zorder=3))
        tr.text(x, y, text, color=tc or pal["text"], fontsize=fs, ha="center", va="center", zorder=4, linespacing=1.25)

    def link(x1, y1, x2, y2, label, lx, ly):
        tr.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-", color=pal["muted"], lw=1.4), zorder=2)
        tr.text(lx, ly, label, color=pal["muted"], fontsize=9.5, ha="center", va="center")

    node(5.0, 8.7, 3.6, 1.35, "1   $x_1 \\leq 5.2$?\n29 examples", pal["card"], pal["split"])
    node(2.35, 5.55, 3.3, 1.35, "2   $x_2 \\leq 7.6$?\n13 examples", pal["card"], pal["curve"])
    node(7.65, 5.55, 3.3, 1.35, "3   $x_2 \\leq 3.6$?\n16 examples", pal["card"], pal["resid"])
    node(1.15, 2.15, 2.05, 1.25, "leaf\nclass A", pal["fillA"], pal["point"], pal["point"], 11)
    node(3.55, 2.15, 2.05, 1.25, "leaf\nclass B", pal["fillB"], pal["resid"], pal["resid"], 11)
    node(6.45, 2.15, 2.05, 1.25, "leaf\nclass A", pal["fillA"], pal["point"], pal["point"], 11)
    node(8.85, 2.15, 2.05, 1.25, "leaf\nclass B", pal["fillB"], pal["resid"], pal["resid"], 11)

    link(4.2, 8.05, 2.7, 6.25, "yes", 3.05, 7.35)
    link(5.8, 8.05, 7.3, 6.25, "no", 6.95, 7.35)
    link(1.8, 4.9, 1.25, 2.8, "yes", 1.15, 3.95)
    link(2.9, 4.9, 3.45, 2.8, "no", 3.55, 3.95)
    link(7.1, 4.9, 6.55, 2.8, "yes", 6.45, 3.95)
    link(8.2, 4.9, 8.75, 2.8, "no", 8.85, 3.95)

    fig.suptitle("A decision tree asks one yes / no question at a time, each about one feature",
                 color=pal["text"], fontsize=15, fontweight="bold", y=0.98)
    _save(fig, name)


# ---------------------------------------------------------------- figure 2
def impurity_curves(pal, name):
    fig, ax = plt.subplots(figsize=(8.6, 5.2))
    fig.patch.set_facecolor(pal["bg"])
    fig.subplots_adjust(left=0.10, right=0.97, top=0.84, bottom=0.17)
    _style(ax, pal, "Three ways to measure how mixed a node is", None, "impurity")
    ax.set_xlabel("share of class 1 in the node,  $p$", color=pal["muted"], fontsize=11, labelpad=26)
    p = np.linspace(0.001, 0.999, 400)
    gini = 1 - p**2 - (1 - p)**2
    ent = -(p * np.log2(p) + (1 - p) * np.log2(1 - p)) / 2  # scaled to max 0.5
    mis = np.minimum(p, 1 - p)
    ax.plot(p, gini, color=pal["point"], lw=2.8, label="Gini impurity   $1 - p^2 - (1-p)^2$", zorder=3)
    ax.plot(p, ent, color=pal["curve"], lw=2.8, label="Entropy / 2   (scaled to the same peak)", zorder=3)
    ax.plot(p, mis, color=pal["resid"], lw=2.4, ls=(0, (5, 3)), label="Misclassification error   $\\min(p, 1-p)$", zorder=3)
    ax.axvline(0.5, color=pal["edge"], lw=1.1, ls=(0, (2, 3)), zorder=1)
    ax.scatter([0, 1], [0, 0], s=46, color=pal["text"], zorder=5)
    ax.scatter([0.5], [0.5], s=54, color=pal["mark"], zorder=5)
    ax.annotate("most mixed,  $p = 0.5$", xy=(0.5, 0.5), xytext=(0.60, 0.585),
                color=pal["mark"], fontsize=10.5, ha="left", va="center", fontweight="bold",
                arrowprops=dict(arrowstyle="-", color=pal["mark"], lw=1.1))
    ax.text(0.03, 0.035, "pure", color=pal["text"], fontsize=10.5, ha="left", fontweight="bold")
    ax.text(0.97, 0.035, "pure", color=pal["text"], fontsize=10.5, ha="right", fontweight="bold")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 0.64)
    for v in (0, 0.25, 0.5, 0.75, 1):
        ax.text(v, -0.035, f"{v:g}", color=pal["muted"], fontsize=10, ha="center", va="top", clip_on=False)
    for v in (0, 0.25, 0.5):
        ax.text(-0.03, v, f"{v:g}", color=pal["muted"], fontsize=10, ha="right", va="center", clip_on=False)
    leg = ax.legend(frameon=False, fontsize=10.5, loc="lower center", bbox_to_anchor=(0.5, 0.0))
    for t in leg.get_texts():
        t.set_color(pal["text"])
    fig.suptitle("Gini and entropy bend, so they reward a split that makes a child purer",
                 color=pal["text"], fontsize=14.5, fontweight="bold", y=0.98)
    _save(fig, name)



def _leaf_boxes(model, lo=0.0, hi=10.0):
    """Axis-aligned rectangle of every leaf, with the class the leaf predicts."""
    t = model.tree_
    boxes = []

    def walk(node, x0, x1, y0, y1):
        if t.children_left[node] == -1:
            boxes.append((x0, x1, y0, y1, int(np.argmax(t.value[node][0]))))
            return
        thr = t.threshold[node]
        if t.feature[node] == 0:
            walk(t.children_left[node], x0, thr, y0, y1)
            walk(t.children_right[node], thr, x1, y0, y1)
        else:
            walk(t.children_left[node], x0, x1, y0, thr)
            walk(t.children_right[node], x0, x1, thr, y1)

    walk(0, lo, hi, lo, hi)
    return boxes

# ---------------------------------------------------------------- figure 3
def _make_depth_data(seed=0):
    rng = np.random.default_rng(seed)
    n = 320
    X = rng.uniform(0, 10, size=(n, 2))
    # diagonal quadrants: class 1 when both features are on the same side of 5
    y = (((X[:, 0] - 5) * (X[:, 1] - 5)) > 0).astype(int)
    flip = rng.random(n) < 0.15
    y = np.where(flip, 1 - y, y)
    return X, y


def depth_overfitting(pal, name):
    from sklearn.tree import DecisionTreeClassifier
    from sklearn.model_selection import train_test_split

    X, y = _make_depth_data()
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.35, random_state=3, stratify=y)
    depths = list(range(1, 13))
    tr_acc, te_acc = [], []
    for d in depths:
        m = DecisionTreeClassifier(max_depth=d, random_state=0)
        m.fit(Xtr, ytr)
        tr_acc.append(m.score(Xtr, ytr))
        te_acc.append(m.score(Xte, yte))
    best = int(np.argmax(te_acc))

    fig = plt.figure(figsize=(11.6, 5.2))
    fig.patch.set_facecolor(pal["bg"])
    gs = fig.add_gridspec(1, 4, width_ratios=[1, 1, 1, 1.25], wspace=0.22, left=0.04, right=0.98, top=0.80, bottom=0.13)
    panels = [(1, "Shallow: depth 1"), (4, "Balanced: depth 4"), (12, "Deep: depth 12")]
    xx, yy = np.meshgrid(np.linspace(0, 10, 240), np.linspace(0, 10, 240))
    grid = np.c_[xx.ravel(), yy.ravel()]
    for i, (d, title) in enumerate(panels):
        ax = fig.add_subplot(gs[0, i])
        m = DecisionTreeClassifier(max_depth=d, random_state=0).fit(Xtr, ytr)
        for x0, x1, y0, y1, cls in _leaf_boxes(m):
            ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0,
                                   color=pal["fillB"] if cls == 1 else pal["fillA"], zorder=0, lw=0))
        _pts(ax, pal, Xtr[ytr == 0][:48], Xtr[ytr == 1][:48], size=17)
        _style(ax, pal, title)
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_xlabel(f"train {m.score(Xtr, ytr):.2f}   test {m.score(Xte, yte):.2f}", color=pal["muted"], fontsize=10.5, labelpad=6)

    ax = fig.add_subplot(gs[0, 3])
    _style(ax, pal, "Accuracy against depth", "maximum depth", None)
    ax.plot(depths, tr_acc, color=pal["point"], lw=2.6, marker="o", ms=4.5, label="training", zorder=3)
    ax.plot(depths, te_acc, color=pal["resid"], lw=2.6, marker="o", ms=4.5, label="test", zorder=3)
    ax.axvline(depths[best], color=pal["curve"], lw=1.5, ls=(0, (4, 3)), zorder=2)
    ax.text(depths[best] + 0.3, 0.50, "best test\naccuracy", color=pal["curve"], fontsize=10, fontweight="bold", va="bottom")
    ax.set_xlim(0.6, 12.4)
    ax.set_ylim(0.45, 1.04)
    for v in (1, 4, 8, 12):
        ax.text(v, 0.605, str(v), color=pal["muted"], fontsize=10, ha="center", va="top", clip_on=False)
    for v in (0.5, 0.6, 0.7, 0.8, 0.9, 1.0):
        ax.text(0.3, v, f"{v:.1f}", color=pal["muted"], fontsize=10, ha="right", va="center", clip_on=False)
    leg = ax.legend(frameon=False, fontsize=10.5, loc="lower right")
    for t in leg.get_texts():
        t.set_color(pal["text"])

    fig.suptitle("A deeper tree fits the training data better, then starts to memorise noise",
                 color=pal["text"], fontsize=15, fontweight="bold", y=0.97)
    print("depth curve train", [round(v, 3) for v in tr_acc])
    print("depth curve test ", [round(v, 3) for v in te_acc], "best depth", depths[best])
    _save(fig, name)


if __name__ == "__main__":
    for tag, pal in (("light", LIGHT), ("dark", DARK)):
        splits_vs_regions(pal, f"decision-tree-splits-vs-regions-{tag}.svg")
        impurity_curves(pal, f"decision-tree-impurity-curves-{tag}.svg")
        depth_overfitting(pal, f"decision-tree-depth-overfitting-{tag}.svg")


def _shrink_svgs():
    """Keep the SVG pairs small: shared marker styles, one decimal, no metadata."""
    import re
    for path in sorted(OUT.glob("decision-tree-*.svg")):
        s = path.read_text()
        styles = sorted(set(re.findall(r'<use [^>]*style="([^"]+)"', s)))
        for i, st in enumerate(styles):
            s = s.replace(f'style="{st}"', f'class="p{i}"')
        if styles:
            css = "<style>" + "".join(f".p{i}{{{st}}}" for i, st in enumerate(styles)) + "</style>"
            s = s.replace("<defs>", css + "<defs>", 1)
        def _round(m):
            v = float(m.group(1))
            if abs(v) < 1:  # keep small scale factors such as 0.015625
                return m.group(1)
            return ("%.1f" % v).rstrip("0").rstrip(".")
        s = re.sub(r"(\d+\.\d{2,})", _round, s)
        s = re.sub(r"<metadata>.*?</metadata>\s*", "", s, flags=re.S)
        s = re.sub(r"<!DOCTYPE[^>]*>\s*", "", s)
        s = re.sub(r">\s+<", "><", s)
        path.write_text(s)
        print("shrunk", path.name, path.stat().st_size)


if __name__ == "__main__":
    _shrink_svgs()
