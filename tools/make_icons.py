"""Draw the "CA" mark (ICAI-logo style letters, without the tricolour tick or "INDIA")
and generate every icon the site uses.

    python tools/make_icons.py

Outputs in assets/: ca-mark.svg (header), favicon.ico, favicon-32.png, apple-touch-icon.png,
icon-192.png, icon-512.png, icon-maskable-512.png.
"""
from pathlib import Path
from PIL import Image, ImageDraw

ASSETS = Path(__file__).resolve().parent.parent / "assets"
BLUE = "#0a4c7f"          # sampled from the current ICAI logo
VB_W, VB_H = 120, 100     # design grid

# Geometry on the 120 x 100 grid
C_CENTRE, C_RADIUS, C_STROKE = (40, 50), 33, 10
C_GAP_START, C_GAP_END = 318, 42             # degrees, clockwise from 3 o'clock: opening on the right
A_APEX, A_LEFT, A_RIGHT, A_STROKE = (84, 13), (60, 88), (108, 88), 10
A_BAR = ((70, 62), (98, 62)); A_BAR_STROKE = 8


def svg():
    import math
    cx, cy = C_CENTRE
    def pt(deg):
        r = math.radians(deg)
        return cx + C_RADIUS * math.cos(r), cy + C_RADIUS * math.sin(r)
    (x1, y1), (x2, y2) = pt(C_GAP_END), pt(C_GAP_START)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VB_W} {VB_H}" role="img" aria-label="CA">
  <g fill="none" stroke="{BLUE}" stroke-linecap="round" stroke-linejoin="round">
    <path d="M {x1:.2f} {y1:.2f} A {C_RADIUS} {C_RADIUS} 0 1 1 {x2:.2f} {y2:.2f}" stroke-width="{C_STROKE}"/>
    <path d="M {A_LEFT[0]} {A_LEFT[1]} L {A_APEX[0]} {A_APEX[1]} L {A_RIGHT[0]} {A_RIGHT[1]}" stroke-width="{A_STROKE}"/>
    <path d="M {A_BAR[0][0]} {A_BAR[0][1]} L {A_BAR[1][0]} {A_BAR[1][1]}" stroke-width="{A_BAR_STROKE}"/>
  </g>
</svg>
'''


def draw_mark(width):
    """Render the mark at `width` px wide (transparent background), supersampled for smooth edges."""
    ss = 4
    s = width * ss / VB_W
    W, H = int(VB_W * s), int(VB_H * s)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    P = lambda p: (p[0] * s, p[1] * s)

    def round_line(a, b, w):
        d.line([P(a), P(b)], fill=BLUE, width=int(w * s))
        for q in (a, b):
            x, y = P(q); r = w * s / 2
            d.ellipse((x - r, y - r, x + r, y + r), fill=BLUE)

    cx, cy = P(C_CENTRE); r = C_RADIUS * s; w = C_STROKE * s
    box = (cx - r - w / 2, cy - r - w / 2, cx + r + w / 2, cy + r + w / 2)
    d.arc(box, C_GAP_END, C_GAP_START, fill=BLUE, width=int(w))
    import math
    for deg in (C_GAP_END, C_GAP_START):  # round caps on the C
        x, y = cx + r * math.cos(math.radians(deg)), cy + r * math.sin(math.radians(deg))
        d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=BLUE)
    round_line(A_LEFT, A_APEX, A_STROKE)
    round_line(A_APEX, A_RIGHT, A_STROKE)
    round_line(*A_BAR, A_BAR_STROKE)
    return img.resize((width, int(width * VB_H / VB_W)), Image.LANCZOS)


def tile(size, frac, radius_frac, full_bleed=False):
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    bg = Image.new("RGBA", (size, size), (255, 255, 255, 255))
    if full_bleed:
        out = bg
    else:
        m = Image.new("L", (size, size), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, size - 1, size - 1), radius=int(size * radius_frac), fill=255)
        out.paste(bg, (0, 0), m)
    mark = draw_mark(int(size * frac))
    out.alpha_composite(mark, ((size - mark.width) // 2, (size - mark.height) // 2))
    return out


def main():
    (ASSETS / "ca-mark.svg").write_text(svg(), encoding="utf-8")
    tile(192, 0.78, 0.18).save(ASSETS / "icon-192.png")
    tile(512, 0.78, 0.18).save(ASSETS / "icon-512.png")
    tile(512, 0.58, 0, full_bleed=True).save(ASSETS / "icon-maskable-512.png")
    tile(180, 0.78, 0, full_bleed=True).convert("RGB").save(ASSETS / "apple-touch-icon.png")
    tile(32, 0.9, 0.14).save(ASSETS / "favicon-32.png")
    tile(256, 0.9, 0.14).save(ASSETS / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (256, 256)])
    old = ASSETS / "ca-mark.png"
    if old.exists():
        old.unlink()
    print("Icons written to", ASSETS)


if __name__ == "__main__":
    main()
