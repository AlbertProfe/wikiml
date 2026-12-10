#!/usr/bin/env python3
"""Six-step flow of our by-hand Transformer block, for the margin of
Transformer by hand. One vertical column, top to bottom:

  1 Input X (grey)  2 Attention weights A, 3 Z = A · X (green, attention)
  4 Z · W1 + b1, 5 H = ReLU(...) (purple, FFN)  6 Y = H · W2 + b2 (grey, output)

Writes a light and a dark version (same layout, swapped colours):
  images/transformer-by-hand-sheet/flow-steps-light.png
  images/transformer-by-hand-sheet/flow-steps-dark.png

Usage (from the repo root):  python3 generative/make_transformer_by_hand_flow.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

S = 2
W, H = 896, 1030
BOX_X0, BOX_X1 = 38, 839
TOP, BOX_H, GAP = 40, 114, 46
RADIUS = 18

INTER = "/usr/share/fonts/truetype/sand-box/google/Inter/Inter-VariableFont_opsz,wght.ttf"

STEPS = [
    ("grey",   "1. Input X",            "3 words \u00d7 3 features"),
    ("green",  "2. Attention weights A", "Who looks at whom, rows sum 1"),
    ("green",  "3. Z = A \u00b7 X",         "Mix across words \u00b7 3\u00d73"),
    ("purple", "4. Z \u00b7 W1 + b1",        "Mix across features \u00b7 3\u00d74"),
    ("purple", "5. H = ReLU(...)",       "Negatives become 0 \u00b7 3\u00d74"),
    ("grey",   "6. Y = H \u00b7 W2 + b2",    "Back to 3\u00d73 \u00b7 next block"),
]

THEMES = {
    "dark": {
        "bg": (21, 21, 21),
        "arrow": (125, 125, 125),
        "grey":   {"fill": (68, 68, 65),  "border": (124, 123, 118), "title": (214, 212, 203), "sub": (181, 179, 171)},
        "green":  {"fill": (34, 79, 66),  "border": (77, 139, 116),  "title": (214, 212, 203), "sub": (122, 200, 167)},
        "purple": {"fill": (59, 52, 132), "border": (116, 110, 181), "title": (225, 223, 240), "sub": (205, 203, 243)},
    },
    "light": {
        "bg": (255, 255, 255),
        "arrow": (120, 120, 120),
        "grey":   {"fill": (236, 236, 233), "border": (150, 149, 143), "title": (40, 40, 38),  "sub": (85, 84, 80)},
        "green":  {"fill": (214, 238, 228), "border": (46, 125, 98),   "title": (18, 70, 54),  "sub": (30, 105, 82)},
        "purple": {"fill": (228, 226, 248), "border": (92, 84, 170),   "title": (45, 38, 115), "sub": (75, 66, 150)},
    },
}


def font(px, weight="SemiBold"):
    f = ImageFont.truetype(INTER, px * S)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def draw(theme):
    t = THEMES[theme]
    im = Image.new("RGB", (W * S, H * S), t["bg"])
    d = ImageDraw.Draw(im)
    ft, fs = font(36, "SemiBold"), font(32, "Regular")
    cx = (BOX_X0 + BOX_X1) / 2
    for i, (kind, title, sub) in enumerate(STEPS):
        c = t[kind]
        y0 = TOP + i * (BOX_H + GAP)
        y1 = y0 + BOX_H
        d.rounded_rectangle([BOX_X0 * S, y0 * S, BOX_X1 * S, y1 * S], radius=RADIUS * S,
                            fill=c["fill"], outline=c["border"], width=2 * S)
        d.text((cx * S, (y0 + 36) * S), title, font=ft, fill=c["title"], anchor="mm")
        d.text((cx * S, (y0 + 80) * S), sub, font=fs, fill=c["sub"], anchor="mm")
        if i < len(STEPS) - 1:
            a0 = (y1 + 8) * S
            a1 = (y1 + GAP - 8) * S
            d.line([(cx * S, a0), (cx * S, a1 - 8 * S)], fill=t["arrow"], width=3 * S)
            d.polygon([(cx * S - 9 * S, a1 - 12 * S), (cx * S + 9 * S, a1 - 12 * S), (cx * S, a1)], fill=t["arrow"])
    return im


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "images" / "transformer-by-hand-sheet"
    for theme in ("light", "dark"):
        p = out / f"flow-steps-{theme}.png"
        draw(theme).save(p)
        print(p)
