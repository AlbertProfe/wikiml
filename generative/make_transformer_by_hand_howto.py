#!/usr/bin/env python3
"""'How to read this sheet' guide for Transformer by hand.

Takes Albert's crop of Prof. Tom Yeh's by-hand Transformer sheet
(default: the copy in the team inbox) and draws a reading guide on top:

  * blue rounded outlines   = given numbers (printed on the sheet)
  * purple dashed outlines  = the orange numbers you compute and write in
  * numbered badges 1..6    = the order to work, top to bottom
  * bold arrows             = where the numbers flow (left to right in a
                              row; Z and the row of 1s go down into the FFN)
  * a legend band           = reading direction, colours, no Run button

Nothing in the source picture is changed: outlines sit outside the cell
borders, badges and labels sit on empty grid. Output is 2x.

Usage (from the repo root):
  python3 generative/make_transformer_by_hand_howto.py \
      --src /workspace/wiki-team/inbox/transformer-by-hand-annot/source.png \
      --out images/transformer-by-hand-sheet/00-overview-howto.png
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

S = 2  # output scale

# Colour-blind-safe pair (Okabe-Ito blue and reddish purple).
GIVEN = (0, 114, 178)        # #0072B2
WRITE = (170, 68, 153)       # #AA4499
FLOW = (51, 34, 136)         # #332288 indigo, arrows between stages
BADGE = (34, 34, 34)
INK = (26, 26, 26)
WHITE = (255, 255, 255)
LEGEND_BG = (250, 250, 250)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_FALLBACK = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(px: int, weight: str = "Bold"):
    try:
        f = ImageFont.truetype(FONT, px * S)
        try:
            f.set_variation_by_name(weight)
        except Exception:
            pass
        return f
    except OSError:
        return ImageFont.truetype(FONT_FALLBACK, px * S)


def P(*xy):
    return tuple(v * S for v in xy)


def outline(d, box, colour, dashed=False, pad=3, width=3, radius=4, skip_right=False):
    x0, y0, x1, y1 = box
    x0, y0, x1, y1 = x0 - pad, y0 - pad, x1 + pad, y1 + pad
    if not dashed:
        d.rounded_rectangle([*P(x0, y0), *P(x1, y1)], radius=radius * S,
                            outline=colour, width=int(width * S))
        return
    # dashed rounded rectangle: draw dashes along the straight sides
    w = width * S
    dash, gap = 9 * S, 6 * S
    r = radius * S
    X0, Y0, X1, Y1 = (v * S for v in (x0, y0, x1, y1))

    def dashes(a, b, fixed, horizontal):
        t = a + r
        end = b - r
        while t < end:
            t2 = min(t + dash, end)
            if horizontal:
                d.line([(t, fixed), (t2, fixed)], fill=colour, width=int(w))
            else:
                d.line([(fixed, t), (fixed, t2)], fill=colour, width=int(w))
            t = t2 + gap
    dashes(X0, X1, Y0, True)
    dashes(X0, X1, Y1, True)
    dashes(Y0, Y1, X0, False)
    if not skip_right:
        dashes(Y0, Y1, X1, False)
    corners = [(X0 + r, Y0 + r, 180), (X0 + r, Y1 - r, 90)]
    if not skip_right:
        corners += [(X1 - r, Y0 + r, 270), (X1 - r, Y1 - r, 0)]
    for cx, cy, a0 in corners:
        d.arc([cx - r, cy - r, cx + r, cy + r], a0, a0 + 90, fill=colour, width=int(w))


def arrow(d, pts, colour, width=3.5, head=11):
    """Polyline arrow through pts (source px); head at the last point."""
    sp = [P(*p) for p in pts]
    w = int(width * S)
    d.line(sp, fill=colour, width=w, joint="curve")
    (x1, y1), (x2, y2) = sp[-2], sp[-1]
    ang = math.atan2(y2 - y1, x2 - x1)
    h = head * S
    a1 = ang + math.radians(150)
    a2 = ang - math.radians(150)
    d.polygon([(x2, y2),
               (x2 + h * math.cos(a1), y2 + h * math.sin(a1)),
               (x2 + h * math.cos(a2), y2 + h * math.sin(a2))], fill=colour)


def badge(d, cx, cy, n, r=15):
    d.ellipse([*P(cx - r - 2, cy - r - 2), *P(cx + r + 2, cy + r + 2)], fill=WHITE)
    d.ellipse([*P(cx - r, cy - r), *P(cx + r, cy + r)], fill=BADGE)
    f = font(int(r * 1.25), "Bold")
    d.text(P(cx, cy + 0.5), str(n), font=f, fill=WHITE, anchor="mm")


def label(d, xy, text, colour, px=20, anchor="mm", halo=3):
    f = font(px, "Bold")
    d.text(P(*xy), text, font=f, fill=colour, anchor=anchor,
           stroke_width=halo * S // 2, stroke_fill=WHITE)


# Matrix boxes in source pixels (outer cell borders), read off the sheet.
QK = (167, 25, 192, 130)
A = (217, 25, 342, 130)
X = (42, 151, 167, 235)
Z = (217, 151, 342, 235)
ONES_Z = (217, 238, 342, 254)
W1 = (41, 276, 167, 340)
F1 = (217, 277, 342, 340)
R1 = (367, 277, 492, 340)
ONES_R1 = (367, 343, 492, 359)
W2 = (241, 381, 342, 466)
F2 = (367, 382, 492, 466)
R2 = (517, 382, 642, 466)

LEGEND_H = 160  # source px added under the sheet


def mini_arrow(d, cx, cy, direction, colour, size=9, width=3):
    """Small drawn arrow (down or right) centred at (cx, cy), source px."""
    s = size
    if direction == "down":
        d.line([P(cx, cy - s), P(cx, cy + s * 0.3)], fill=colour, width=int(width * S))
        d.polygon([P(cx - s * 0.7, cy + s * 0.1), P(cx + s * 0.7, cy + s * 0.1), P(cx, cy + s)], fill=colour)
    else:
        d.line([P(cx - s, cy), P(cx + s * 0.3, cy)], fill=colour, width=int(width * S))
        d.polygon([P(cx + s * 0.1, cy - s * 0.7), P(cx + s * 0.1, cy + s * 0.7), P(cx + s, cy)], fill=colour)


def build(src: Path, out: Path):
    base = Image.open(src).convert("RGB")
    W, H = base.size
    big = base.resize((W * S, H * S), Image.NEAREST)
    canvas = Image.new("RGB", (W * S, (H + LEGEND_H) * S), WHITE)
    canvas.paste(big, (0, 0))
    d = ImageDraw.Draw(canvas)

    # --- given vs you write ---------------------------------------------
    for b in (QK, A, X, W1, W2):
        outline(d, b, GIVEN, pad=3, width=3)
    for b in (ONES_Z, ONES_R1):
        outline(d, b, GIVEN, pad=1.5, width=2.5, radius=3)
    # Z: the sheet's own label starts 4 px right of the box, so no right edge.
    outline(d, Z, WRITE, dashed=True, pad=2, width=3, skip_right=True)
    for b in (F1, R1, F2, R2):
        outline(d, b, WRITE, dashed=True, pad=2, width=3)

    # --- flow down between stages (empty grid right of the Z label) -------
    arrow(d, [(414, 206), (414, 261), (282, 261), (282, 273)], FLOW, width=4.5, head=13)
    # after ReLU 1 + its row of 1s, down into layer 2 (right of the ReLU block)
    arrow(d, [(504, 326), (504, 366), (430, 366), (430, 378)], FLOW, width=4.5, head=13)

    # --- numbered steps ---------------------------------------------------
    badge(d, 30, 34, 1)
    label(d, (52, 34), "Start", INK, px=24, anchor="lm")

    badge(d, 470, 182, 2)
    label(d, (492, 182), "Z = X \u00b7 A", INK, px=24, anchor="lm")

    badge(d, 444, 236, 3)
    label(d, (466, 236), "add 1s", FLOW, px=22, anchor="lm")

    badge(d, 530, 306, 4)
    label(d, (552, 306), "ReLU", INK, px=24, anchor="lm")

    badge(d, 536, 356, 5)
    label(d, (558, 356), "add 1s", FLOW, px=22, anchor="lm")

    badge(d, 36, 466, 6)
    label(d, (58, 466), "output", INK, px=22, anchor="lm")

    # --- legend band ------------------------------------------------------
    top = H + 2
    d.rectangle([0, top * S, W * S, (H + LEGEND_H) * S], fill=LEGEND_BG)
    d.line([(0, top * S), (W * S, top * S)], fill=(120, 120, 120), width=2 * S)

    LPX = 26
    y = top + 24
    badge(d, 28, y, "", r=15)
    mini_arrow(d, 28, y, "down", WHITE, size=9, width=3)
    label(d, (54, y), "Top to bottom: attention, then the FFN.", INK, px=LPX, anchor="lm", halo=0)

    y += 38
    badge(d, 28, y, "", r=15)
    mini_arrow(d, 28, y, "right", WHITE, size=9, width=3)
    label(d, (54, y), "Left to right: inputs, then \u00d7, then result.", INK, px=LPX, anchor="lm", halo=0)

    y += 38
    d.rounded_rectangle([*P(13, y - 12), *P(43, y + 12)], radius=4 * S, outline=GIVEN, width=3 * S)
    label(d, (54, y), "Given", GIVEN, px=LPX, anchor="lm", halo=0)
    xw = 150
    outline(d, (xw, y - 12, xw + 30, y + 12), WRITE, dashed=True, pad=0, width=3, radius=4)
    label(d, (xw + 42, y), "You write, with a pencil", WRITE, px=LPX, anchor="lm", halo=0)

    y += 38
    label(d, (14, y), "No Run button: pencil and paper.", INK, px=LPX, anchor="lm", halo=0)

    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, optimize=True)
    print("wrote", out, canvas.size)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="/workspace/wiki-team/inbox/transformer-by-hand-annot/source.png")
    ap.add_argument("--out", default="images/transformer-by-hand-sheet/00-overview-howto.png")
    a = ap.parse_args()
    build(Path(a.src), Path(a.out))


if __name__ == "__main__":
    main()
