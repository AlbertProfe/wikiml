"""Machine Learning Algorithms taxonomy tree: theme-aware SVG pair for the
margin of algorithms/algo-index.qmd. Recreated as clean vector art from the
taxonomy Albert shared. Laid out vertically so it stays readable in the margin.
Run:  python3 algorithms/make_algo_index_taxonomy.py
"""
from __future__ import annotations
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parents[1] / "images" / "algorithms"
FONT = "Inter, 'Liberation Sans', 'DejaVu Sans', Arial, sans-serif"

LIGHT = dict(bg="#ffffff", text="#1f2430", muted="#5b6272", edge="#c5cad6", line="#9aa2b3",
             root=("#f6dfc4", "#b9772f", "#3b2a17"),
             cats=[("#d9efdc", "#3f8f55", "#1d3d28"),   # Supervised green
                   ("#fbf1c4", "#b89a1e", "#3f3508"),   # Unsupervised yellow
                   ("#e6e7ea", "#8a8f9c", "#2c2f36"),   # Semi-supervised gray
                   ("#d9e8f8", "#3f78b5", "#17304d")],  # Reinforcement blue
             leaf="#ffffff", leafedge="#d3d7e0")
DARK = dict(bg="#232136", text="#e6e3f5", muted="#b4b0cc", edge="#45415f", line="#6e6a8a",
            root=("#4a3a2c", "#d9a066", "#f6e3cc"),
            cats=[("#24402f", "#6cc58a", "#d9f3e1"),
                  ("#45401f", "#e2c75a", "#f7efc8"),
                  ("#36344a", "#9a9fb0", "#e4e4ec"),
                  ("#23354d", "#6fa6e6", "#dbe9fb")],
            leaf="#2a2740", leafedge="#45415f")

TREE = [
 ("Supervised", [("Classification", ["Naive Bayes", "Logistic Regression", "K-Nearest Neighbor (KNN)", "Random Forest", "Support Vector Machine (SVM)", "Decision Tree"]),
                 ("Regression", ["Simple Linear Regression", "Multivariate Regression", "Lasso Regression"])]),
 ("Unsupervised", [("Clustering", ["K-Means Clustering", "DBSCAN Algorithm"]),
                   ("Association", ["Principal Component Analysis", "Independent Component Analysis", "Frequent Pattern growth", "Apriori Algorithm"]),
                   ("Anomaly Detection", ["Z-score Algorithm", "Isolation Forest Algorithm"])]),
 ("Semi-supervised", [("Classification", ["Self-Training"]),
                      ("Regression", ["Co-Training"])]),
 ("Reinforcement", [("Model-Free", ["Policy Optimization", "Q-Learning"]),
                    ("Model-Based", ["Learn the Model", "Given the Model"])]),
]

W = 900

def T(x, y, s, size, fill, weight="400", anchor="start", extra=""):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}" {extra}>{escape(s)}</text>'

def build(pal):
    parts = []
    y = 118
    spine_x = 34
    cat_x, cat_w = 62, 214
    sub_x, sub_w = 312, 190
    leaf_x = 530
    branch_starts = []
    for ci, (cat, subs) in enumerate(TREE):
        fill, stroke, txt = pal["cats"][ci]
        block_top = y
        sub_centers = []
        for sub, leaves in subs:
            lh = 27
            box_h = max(46, 18 + lh * len(leaves))
            top = y
            cy = top + box_h / 2
            sub_centers.append((cy, top, box_h, sub, leaves))
            y += box_h + 12
        block_bottom = y - 12
        cat_cy = (block_top + block_bottom) / 2
        branch_starts.append(cat_cy)
        # category node
        parts.append(f'<rect x="{cat_x}" y="{cat_cy-27}" width="{cat_w}" height="54" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
        parts.append(T(cat_x + cat_w/2, cat_cy + 8, cat, 24, txt, "700", "middle"))
        for (cy, top, box_h, sub, leaves) in sub_centers:
            # elbow from category to subcategory
            mx = (cat_x + cat_w + sub_x) / 2
            parts.append(f'<path d="M{cat_x+cat_w},{cat_cy} C{mx},{cat_cy} {mx},{cy} {sub_x},{cy}" fill="none" stroke="{pal["line"]}" stroke-width="2"/>')
            parts.append(f'<rect x="{sub_x}" y="{cy-21}" width="{sub_w}" height="42" rx="11" fill="{fill}" stroke="{stroke}" stroke-width="1.6" opacity="0.95"/>')
            parts.append(T(sub_x + sub_w/2, cy + 7, sub, 20, txt, "600", "middle"))
            # leaves
            first = top + 9 + 13.5
            for k, lf in enumerate(leaves):
                ly = first + k * 27
                parts.append(f'<path d="M{sub_x+sub_w},{cy} C{sub_x+sub_w+14},{cy} {leaf_x-18},{ly-6} {leaf_x-6},{ly-6}" fill="none" stroke="{pal["line"]}" stroke-width="1.6"/>')
                parts.append(f'<circle cx="{leaf_x}" cy="{ly-6}" r="4" fill="{stroke}"/>')
                parts.append(T(leaf_x + 12, ly, lf, 19, pal["text"], "500"))
        y += 30
    H = y + 4
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}" role="img" aria-label="Machine Learning Algorithms taxonomy: Machine Learning branches into Supervised, Unsupervised, Semi-supervised and Reinforcement, each with its sub-groups and algorithms.">']
    s.append(f'<rect width="{W}" height="{H}" rx="18" fill="{pal["bg"]}" stroke="{pal["edge"]}" stroke-width="1.5"/>')
    s.append(T(W/2, 58, "Machine Learning Algorithms", 40, pal["text"], "800", "middle"))
    s.append(T(W/2, 90, "(Every data scientist must know)", 22, pal["muted"], "400", "middle", 'font-style="italic"'))
    # root
    rf, rs, rt = pal["root"]
    root_cy = (branch_starts[0] + branch_starts[-1]) / 2
    s.append(f'<line x1="{spine_x}" y1="{branch_starts[0]}" x2="{spine_x}" y2="{branch_starts[-1]}" stroke="{pal["line"]}" stroke-width="2.2"/>')
    for cy in branch_starts:
        s.append(f'<path d="M{spine_x},{cy} C{spine_x+14},{cy} {cat_x-14},{cy} {cat_x},{cy}" fill="none" stroke="{pal["line"]}" stroke-width="2.2"/>')
    s.append(f'<line x1="{spine_x-16}" y1="{root_cy}" x2="{spine_x}" y2="{root_cy}" stroke="{pal["line"]}" stroke-width="2.2"/>')
    s.append(f'<rect x="14" y="{root_cy-78}" width="40" height="156" rx="14" fill="{rf}" stroke="{rs}" stroke-width="2"/>')
    s.append(f'<text transform="translate(39,{root_cy}) rotate(-90)" font-size="21" fill="{rt}" font-weight="800" text-anchor="middle">Machine Learning</text>')
    s.extend(parts)
    s.append("</svg>")
    return "".join(s)

OUT.mkdir(parents=True, exist_ok=True)
for t, pal in (("light", LIGHT), ("dark", DARK)):
    (OUT / f"ml-algorithms-taxonomy-{t}.svg").write_text(build(pal), encoding="utf-8")
print("ok")
