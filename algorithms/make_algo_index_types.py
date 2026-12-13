"""Types of Machine Learning: theme-aware SVG pair for algorithms/algo-index.qmd.

Recreated as clean vector art from the infographic Albert shared
(five numbered rows: bullets, step flow, example; key takeaways + legend).
Run:  python3 algorithms/make_algo_index_types.py
"""
from __future__ import annotations
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parents[1] / "images" / "algorithms"

LIGHT = dict(bg="#ffffff", text="#1f2430", muted="#4b5263", card="#ffffff", edge="#d9dde6",
             example="#f4f6fa", footer="#f6f7fb", shadow="#00000018",
             c=["#2563c9", "#2f8f4e", "#e07b1a", "#d13b3b", "#7a4fc0"],
             tint=["#eaf1fc", "#e9f5ed", "#fdf1e3", "#fbeaea", "#f1ebfa"],
             arrow="#6b7280")
DARK = dict(bg="#232136", text="#e6e3f5", muted="#b4b0cc", card="#2a2740", edge="#45415f",
            example="#2f2b47", footer="#2a2740", shadow="#00000040",
            c=["#5b9bf5", "#6cc58a", "#f0a35a", "#ef7a7a", "#b592ec"],
            tint=["#26324d", "#243a33", "#3d3128", "#3f2a33", "#342c4a"],
            arrow="#a8a4c0")

FONT = "Inter, 'Liberation Sans', 'DejaVu Sans', Arial, sans-serif"

def T(x, y, s, size=15, fill="#000", weight="400", anchor="start", style=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" {style}>{escape(s)}</text>')

def lines(x, y, arr, size, fill, lh, weight="400", anchor="start"):
    return "".join(T(x, y + i * lh, s, size, fill, weight, anchor) for i, s in enumerate(arr))

def arrow(x1, y, x2, col):
    return (f'<line x1="{x1}" y1="{y}" x2="{x2-9}" y2="{y}" stroke="{col}" stroke-width="2.2"/>'
            f'<path d="M{x2-10},{y-6} L{x2},{y} L{x2-10},{y+6} z" fill="{col}"/>')

# ---- small icons (drawn in a 64x64 box, centred at cx, cy) ----
def icon_data(cx, cy, col, pal, labelled=True, pale=False):
    x, y = cx - 32, cy - 32
    op = ' opacity="0.55"' if pale else ""
    s = f'<g{op}>'
    s += f'<rect x="{x+6}" y="{y+14}" width="26" height="36" rx="3" fill="{col}"/>'
    s += f'<ellipse cx="{x+19}" cy="{y+14}" rx="13" ry="5" fill="{col}" stroke="#ffffff88" stroke-width="1.5"/>'
    s += f'<path d="M{x+6},{y+26} Q{x+19},{y+32} {x+32},{y+26}" stroke="#ffffff88" stroke-width="1.5" fill="none"/>'
    s += f'<rect x="{x+28}" y="{y+24}" width="32" height="28" rx="3" fill="{pal["card"]}" stroke="{col}" stroke-width="2"/>'
    for r in range(1, 3):
        s += f'<line x1="{x+28}" y1="{y+24+r*9.3:.1f}" x2="{x+60}" y2="{y+24+r*9.3:.1f}" stroke="{col}" stroke-width="1.2"/>'
    for c in range(1, 3):
        s += f'<line x1="{x+28+c*10.6:.1f}" y1="{y+24}" x2="{x+28+c*10.6:.1f}" y2="{y+52}" stroke="{col}" stroke-width="1.2"/>'
    s += f'<rect x="{x+28}" y="{y+24}" width="32" height="9.3" fill="{col}" opacity="0.35"/>'
    if labelled:
        s += f'<rect x="{x+49.3}" y="{y+24}" width="10.7" height="28" fill="{col}" opacity="0.45"/>'
    s += '</g>'
    return s

def icon_brain(cx, cy, col, pal):
    s = f'<circle cx="{cx}" cy="{cy}" r="30" fill="{col}" opacity="0.14"/>'
    s += (f'<path d="M{cx},{cy-22} C{cx-8},{cy-28} {cx-22},{cy-24} {cx-21},{cy-14} C{cx-30},{cy-10} {cx-28},{cy+2} {cx-21},{cy+5} '
          f'C{cx-24},{cy+15} {cx-12},{cy+23} {cx-4},{cy+18} L{cx},{cy+20} L{cx+4},{cy+18} C{cx+12},{cy+23} {cx+24},{cy+15} {cx+21},{cy+5} '
          f'C{cx+28},{cy+2} {cx+30},{cy-10} {cx+21},{cy-14} C{cx+22},{cy-24} {cx+8},{cy-28} {cx},{cy-22} z" '
          f'fill="{col}" opacity="0.85"/>')
    s += f'<line x1="{cx}" y1="{cy-20}" x2="{cx}" y2="{cy+18}" stroke="{pal["card"]}" stroke-width="2"/>'
    for dy in (-10, 0, 10):
        s += f'<path d="M{cx},{cy+dy} q-8,-2 -12,4 M{cx},{cy+dy} q8,-2 12,4" stroke="{pal["card"]}" stroke-width="1.6" fill="none"/>'
    return s

def axes(cx, cy, pal):
    x0, y0 = cx - 28, cy + 24
    return (f'<line x1="{x0}" y1="{y0}" x2="{cx+30}" y2="{y0}" stroke="{pal["muted"]}" stroke-width="1.6"/>'
            f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{cy-28}" stroke="{pal["muted"]}" stroke-width="1.6"/>')

def icon_regress(cx, cy, col, pal):
    pts = [(-20, 6), (-14, 12), (-8, -2), (-2, 4), (4, -8), (10, -4), (16, -14), (22, -10)]
    s = axes(cx, cy, pal)
    s += f'<line x1="{cx-24}" y1="{cy+12}" x2="{cx+26}" y2="{cy-18}" stroke="{col}" stroke-width="3"/>'
    for dx, dy in pts:
        s += f'<circle cx="{cx+dx}" cy="{cy+dy}" r="3.2" fill="{col}" opacity="0.8"/>'
    return s

def icon_search(cx, cy, col, pal):
    pts = [(-20, -12, 0), (-12, -18, 0), (-16, -4, 0), (10, 8, 1), (18, 14, 1), (12, 16, 1), (-4, 16, 2), (2, 20, 2)]
    s = ""
    for dx, dy, g in pts:
        s += f'<circle cx="{cx+dx}" cy="{cy+dy}" r="3.4" fill="{col}" opacity="{0.95 - g*0.25}"/>'
    s += f'<circle cx="{cx+2}" cy="{cy-2}" r="14" fill="none" stroke="{pal["text"]}" stroke-width="3.2"/>'
    s += f'<line x1="{cx+12}" y1="{cy+8}" x2="{cx+24}" y2="{cy+21}" stroke="{pal["text"]}" stroke-width="4.2" stroke-linecap="round"/>'
    return s

def icon_clusters(cx, cy, col, pal):
    groups = [((-16, -12), [(-4, 2), (3, -3), (0, 5), (6, 3)]), ((16, -8), [(-3, -4), (4, 2), (-1, 4)]), ((0, 16), [(-5, -2), (4, -3), (0, 4)])]
    s = ""
    for (gx, gy), pts in groups:
        s += f'<ellipse cx="{cx+gx}" cy="{cy+gy}" rx="16" ry="13" fill="{col}" opacity="0.16" stroke="{col}" stroke-dasharray="3 3" stroke-width="1.4"/>'
        for dx, dy in pts:
            s += f'<circle cx="{cx+gx+dx}" cy="{cy+gy+dy}" r="3.2" fill="{col}"/>'
    return s

def icon_boundary(cx, cy, col, pal):
    s = axes(cx, cy, pal)
    s += f'<path d="M{cx-26},{cy+18} C{cx-10},{cy+10} {cx-2},{cy-6} {cx+26},{cy-20} L{cx+26},{cy+24} L{cx-26},{cy+24} z" fill="{col}" opacity="0.14"/>'
    s += f'<path d="M{cx-26},{cy+18} C{cx-10},{cy+10} {cx-2},{cy-6} {cx+26},{cy-20}" stroke="{col}" stroke-width="2.6" fill="none"/>'
    for dx, dy in [(-18, -14), (-10, -20), (-6, -8), (4, -18), (14, -24)]:
        s += f'<circle cx="{cx+dx}" cy="{cy+dy}" r="3.2" fill="{col}"/>'
    for dx, dy in [(-16, 14), (-4, 12), (6, 16), (14, 6), (20, 16)]:
        s += f'<rect x="{cx+dx-3}" y="{cy+dy-3}" width="6" height="6" fill="{pal["muted"]}"/>'
    return s

def icon_globe(cx, cy, col, pal):
    s = f'<circle cx="{cx}" cy="{cy}" r="27" fill="{col}" opacity="0.14" stroke="{col}" stroke-width="2.4"/>'
    s += f'<ellipse cx="{cx}" cy="{cy}" rx="12" ry="27" fill="none" stroke="{col}" stroke-width="1.8"/>'
    s += f'<line x1="{cx-27}" y1="{cy}" x2="{cx+27}" y2="{cy}" stroke="{col}" stroke-width="1.8"/>'
    s += f'<path d="M{cx-23},{cy-13} Q{cx},{cy-7} {cx+23},{cy-13} M{cx-23},{cy+13} Q{cx},{cy+7} {cx+23},{cy+13}" stroke="{col}" stroke-width="1.8" fill="none"/>'
    return s

def icon_robot(cx, cy, col, pal):
    s = f'<line x1="{cx}" y1="{cy-28}" x2="{cx}" y2="{cy-20}" stroke="{col}" stroke-width="2.4"/>'
    s += f'<circle cx="{cx}" cy="{cy-29}" r="3" fill="{col}"/>'
    s += f'<rect x="{cx-22}" y="{cy-20}" width="44" height="32" rx="8" fill="{col}"/>'
    s += f'<circle cx="{cx-9}" cy="{cy-6}" r="4.5" fill="{pal["card"]}"/><circle cx="{cx+9}" cy="{cy-6}" r="4.5" fill="{pal["card"]}"/>'
    s += f'<rect x="{cx-9}" y="{cy+4}" width="18" height="3" rx="1.5" fill="{pal["card"]}"/>'
    s += f'<rect x="{cx-15}" y="{cy+14}" width="30" height="12" rx="4" fill="{col}" opacity="0.75"/>'
    return s

def icon_move(cx, cy, col, pal):
    s = f'<circle cx="{cx}" cy="{cy}" r="6" fill="{col}"/>'
    for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
        ex, ey = cx + dx * 26, cy + dy * 26
        s += f'<line x1="{cx+dx*7}" y1="{cy+dy*7}" x2="{ex-dx*6}" y2="{ey-dy*6}" stroke="{col}" stroke-width="3"/>'
        if dx:
            s += f'<path d="M{ex},{ey} L{ex-dx*9},{ey-6} L{ex-dx*9},{ey+6} z" fill="{col}"/>'
        else:
            s += f'<path d="M{ex},{ey} L{ex-6},{ey-dy*9} L{ex+6},{ey-dy*9} z" fill="{col}"/>'
    return s

def icon_gift(cx, cy, col, pal):
    s = f'<rect x="{cx-22}" y="{cy-8}" width="44" height="30" rx="3" fill="{col}"/>'
    s += f'<rect x="{cx-25}" y="{cy-16}" width="50" height="10" rx="2" fill="{col}" opacity="0.8"/>'
    s += f'<rect x="{cx-4}" y="{cy-16}" width="8" height="38" fill="{pal["card"]}" opacity="0.85"/>'
    s += f'<path d="M{cx},{cy-16} C{cx-16},{cy-30} {cx-22},{cy-16} {cx},{cy-16} C{cx+22},{cy-16} {cx+16},{cy-30} {cx},{cy-16} z" fill="{col}"/>'
    return s

def icon_puzzle(cx, cy, col, pal):
    s = (f'<path d="M{cx-22},{cy-18} h16 a6,6 0 1 1 12,0 h16 v16 a6,6 0 1 0 0,12 v16 h-16 a6,6 0 1 1 -12,0 h-16 v-16 '
         f'a6,6 0 1 0 0,-12 z" fill="{col}" opacity="0.88"/>')
    return s

def icon_bars(cx, cy, col, pal):
    s = axes(cx, cy, pal)
    for i, h in enumerate([16, 26, 36, 46]):
        s += f'<rect x="{cx-20+i*12}" y="{cy+23-h}" width="8" height="{h}" rx="1.5" fill="{col}" opacity="{0.55+i*0.15:.2f}"/>'
    return s

def icon_bulb(cx, cy, col):
    s = f'<circle cx="{cx}" cy="{cy-3}" r="12" fill="{col}" opacity="0.9"/>'
    s += f'<rect x="{cx-6}" y="{cy+8}" width="12" height="6" rx="2" fill="{col}"/>'
    s += f'<path d="M{cx-4},{cy-2} q4,-8 8,0" stroke="#ffffff" stroke-width="1.8" fill="none"/>'
    return s

ROWS = [
 dict(name="SUPERVISED LEARNING",
      bullets=[["Learns from labeled data (input", "with correct output)"],
               ["Finds patterns to make predictions", "on new data"],
               ["Used for classification and", "regression problems"]],
      steps=[("Labeled Data", ["Features + Labels"], lambda cx, cy, col, pal: icon_data(cx, cy, col, pal, True)),
             ("Train the Model", ["Learning Algorithm"], icon_brain),
             ("Make Predictions", ["Predicted Output"], icon_regress)],
      example=["Predict house prices", "based on size, location,", "number of rooms."]),
 dict(name="UNSUPERVISED LEARNING",
      bullets=[["Learns from unlabeled data", "(no correct output given)"],
               ["Finds hidden patterns or", "structures in data"],
               ["Used for clustering, association,", "and dimensionality reduction"]],
      steps=[("Unlabeled Data", ["Input Only"], lambda cx, cy, col, pal: icon_data(cx, cy, col, pal, False)),
             ("Find Patterns", ["Algorithm"], icon_search),
             ("Groups / Structure", ["Clusters / Insights"], icon_clusters)],
      example=["Group customers based on", "buying behavior without", "knowing their categories."]),
 dict(name="SEMI-SUPERVISED LEARNING",
      bullets=[["Learns from a small amount of", "labeled data and a large amount", "of unlabeled data"],
               ["Can improve model performance", "when labeled data is limited"],
               ["Used in real-world scenarios", "where labeling is expensive"]],
      steps=[("Few Labeled +", ["Many Unlabeled Data"], None),
             ("Train the Model", ["Learning Algorithm"], icon_brain),
             ("Make Predictions", ["Better Predictions"], icon_boundary)],
      example=["Classify emails as spam", "or not spam with few", "labeled examples."]),
 dict(name="REINFORCEMENT LEARNING",
      bullets=[["Learns by interacting with", "an environment"],
               ["Learns from rewards and penalties", "received through interaction", "with an environment"],
               ["Goal is to learn the best strategy", "(policy) to maximize", "cumulative reward"]],
      steps=[("Environment", ["Real-world Interaction"], icon_globe),
             ("Agent", ["Learns Policy"], icon_robot),
             ("Action", ["Takes Action"], icon_move),
             ("Reward", ["Receives Reward"], icon_gift)],
      example=["Train a robot to walk,", "or an AI to play games", "like chess or Atari."]),
 dict(name="SELF-SUPERVISED LEARNING",
      bullets=[["Learns from unlabeled data by", "creating its own supervisory", "signals through pretext tasks"],
               ["Useful for representation", "learning on large datasets"],
               ["Forms the base for many", "modern AI models"]],
      steps=[("Unlabeled Data", ["Input Only"], lambda cx, cy, col, pal: icon_data(cx, cy, col, pal, False)),
             (["Create a", "Pretext Task"], ["Learning Objective"], icon_puzzle),
             (["Learn", "Representations"], ["Model Learns Patterns"], icon_brain),
                          ("Downstream Task", ["Use for Specific Tasks"], icon_bars)],
      example=["Used for pretraining models", "such as BERT and GPT", "on large text datasets."]),
]

LEGEND = [("Supervised", "Works with labeled data to predict outputs."),
          ("Unsupervised", "Finds hidden patterns in unlabeled data."),
          ("Semi-Supervised", "Uses a mix of labeled and unlabeled data."),
          ("Reinforcement", "Learns by trial and error using rewards."),
          ("Self-Supervised", "Creates supervisory signals from unlabeled data.")]

W = 1400
TOP = 128
RH = 236
GAP = 14

def build(pal):
    H = TOP + 5 * RH + 4 * GAP + 18 + 206 + 20
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}" role="img" aria-label="Types of Machine Learning: supervised, unsupervised, semi-supervised, reinforcement and self-supervised learning, each with its idea, its flow and an example.">']
    s.append(f'<rect width="{W}" height="{H}" fill="{pal["bg"]}"/>')
    s.append(T(W/2, 58, "TYPES OF MACHINE LEARNING", 46, pal["text"], "800", "middle", 'letter-spacing="1.5"'))
    s.append(T(W/2, 94, "Different types of machine learning help computers learn from data, make predictions, and solve real-world problems.", 19, pal["muted"], "400", "middle", 'font-style="italic"'))

    LX, LW = 22, 372          # left bullets
    FX, FW = 408, 700         # flow
    EX, EW = 1122, 256        # example
    for i, row in enumerate(ROWS):
        col, tint = pal["c"][i], pal["tint"][i]
        y = TOP + i * (RH + GAP)
        # card
        s.append(f'<rect x="14" y="{y}" width="{W-28}" height="{RH}" rx="18" fill="{pal["card"]}" stroke="{pal["edge"]}" stroke-width="1.5"/>')
        s.append(f'<rect x="14" y="{y}" width="8" height="{RH}" rx="4" fill="{col}"/>')
        # left tint panel
        s.append(f'<path d="M22,{y+1} h{LX+LW-22} v{RH-2} h-{LX+LW-22-18} a18,18 0 0 1 -18,-18 z" fill="{tint}"/>')
        # number + pill
        s.append(f'<circle cx="56" cy="{y+36}" r="20" fill="{col}"/>')
        s.append(T(56, y+44, str(i+1), 22, "#ffffff", "800", "middle"))
        s.append(f'<rect x="84" y="{y+17}" width="{LW-74}" height="38" rx="19" fill="{col}"/>')
        s.append(T(84 + (LW-74)/2, y+42, row["name"], 19 if len(row["name"]) < 24 else 17.5, "#ffffff", "800", "middle", 'letter-spacing="0.6"'))
        by = y + 86
        for b in row["bullets"]:
            s.append(f'<circle cx="44" cy="{by-5}" r="3.6" fill="{col}"/>')
            s.append(lines(56, by, b, 15.5, pal["text"], 19))
            by += 19 * len(b) + 9
        # flow
        steps = row["steps"]
        n = len(steps)
        slot = FW / n
        icy = y + 92
        for k, (title, sub, fn) in enumerate(steps):
            cx = FX + slot * k + slot / 2
            if fn is None:  # semi-supervised: few labeled + many unlabeled
                s.append(f'<g transform="translate({cx-34},{icy}) scale(0.78) translate({-cx+34},{-icy})">' + icon_data(cx - 34, icy + 4, col, pal, True) + '</g>')
                s.append(f'<g transform="translate({cx+26},{icy}) scale(0.95) translate({-cx-26},{-icy})">' + icon_data(cx + 26, icy, pal["muted"], pal, False, pale=True) + '</g>')
                s.append(T(cx - 34, icy + 40, "Labeled", 11.5, col, "600", "middle"))
                s.append(T(cx + 28, icy + 46, "Unlabeled", 11.5, pal["muted"], "600", "middle"))
            else:
                s.append(fn(cx, icy, col, pal))
            tl = title if isinstance(title, list) else [title]
            s.append(lines(cx, y + 176, tl, 16.5, col, 19, "700", "middle"))
            s.append(lines(cx, y + 196 + 19 * (len(tl) - 1), sub, 13.5, pal["muted"], 16, anchor="middle"))
            if k < n - 1:
                ax1 = cx + (46 if fn is not None else 62)
                ax2 = FX + slot * (k + 1) + slot / 2 - 40
                s.append(arrow(ax1, icy, ax2, pal["arrow"]))
        if i == 3:  # feedback loop Reward -> Environment
            x_env = FX + slot * 0 + slot / 2
            x_rew = FX + slot * 3 + slot / 2
            fy = y + 230
            xr = x_env - 80
            s.append(f'<path d="M{x_rew},{y+214} L{x_rew},{fy} L{xr},{fy} L{xr},{icy+8} L{x_env-36},{icy+8}" fill="none" stroke="{col}" stroke-width="2" stroke-dasharray="6 4"/>')
            s.append(f'<path d="M{x_env-38},{icy+2} L{x_env-29},{icy+8} L{x_env-38},{icy+14} z" fill="{col}"/>')
            s.append(f'<rect x="{(x_env+x_rew)/2-40}" y="{fy-10}" width="80" height="20" rx="10" fill="{tint}"/>')
            s.append(T((x_env+x_rew)/2, fy+4.5, "Feedback", 13, col, "700", "middle"))
        # example card
        s.append(f'<rect x="{EX}" y="{y+22}" width="{EW}" height="{RH-44}" rx="14" fill="{tint}" stroke="{col}" stroke-opacity="0.35"/>')
        s.append(T(EX + EW/2, y + 62, "Example", 18, col, "800", "middle"))
        s.append(f'<line x1="{EX+EW/2-28}" y1="{y+74}" x2="{EX+EW/2+28}" y2="{y+74}" stroke="{col}" stroke-width="2"/>')
        s.append(lines(EX + EW/2, y + 108, row["example"], 15.5, pal["text"], 22, anchor="middle"))

    # footer
    fy = TOP + 5 * RH + 4 * GAP + 18
    s.append(f'<rect x="14" y="{fy}" width="{W-28}" height="206" rx="18" fill="{pal["footer"]}" stroke="{pal["edge"]}" stroke-width="1.5"/>')
    s.append(icon_bulb(64, fy + 52, "#e0a21a"))
    s.append(T(92, fy + 46, "KEY TAKEAWAYS", 21, pal["text"], "800", "start", 'letter-spacing="1"'))
    s.append(lines(92, fy + 78, ["Each type of machine learning has a unique purpose and", "works with data in different ways. Choosing the right", "type depends on the problem, data availability, and the", "goal you want to achieve."], 15, pal["muted"], 21))
    s.append(f'<line x1="500" y1="{fy+22}" x2="500" y2="{fy+184}" stroke="{pal["edge"]}" stroke-width="1.5"/>')
    for k, (nm, desc) in enumerate(LEGEND):
        ly = fy + 42 + k * 31
        s.append(f'<circle cx="532" cy="{ly-5}" r="8" fill="{pal["c"][k]}"/>')
        s.append(T(550, ly, nm, 16, pal["c"][k], "700"))
        s.append(T(700, ly, "→", 16, pal["muted"], "700"))
        s.append(T(726, ly, desc, 16, pal["text"]))
    s.append("</svg>")
    return "".join(s)

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "types-of-machine-learning-light.svg").write_text(build(LIGHT), encoding="utf-8")
(OUT / "types-of-machine-learning-dark.svg").write_text(build(DARK), encoding="utf-8")
print("ok")
