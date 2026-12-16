"""Build the CRCOCA wordmark: the ICAI "CA" (tricolour tick and "INDIA" removed), preceded by
"CRCO" in the same style (ICAI 'C' reused, 'R' and 'O' drawn at the same weight), then generate
every icon the site uses.

    python tools/make_icons.py

Source: assets/crco-logo.png (the firm's letterhead logo, which contains the ICAI CA logo at the left).
Steps: crop the CA letters (above "INDIA"), upscale, keep only the blue letter pixels (drops the
saffron / white / green tick), then close the short gaps in the A's legs where the tick crossed them
by extending each leg's own edges. Outputs in assets/: crco-mark.png (header), favicon.ico,
favicon-32.png, apple-touch-icon.png, icon-192.png, icon-512.png, icon-maskable-512.png.
"""
from pathlib import Path
from PIL import Image, ImageDraw

ASSETS = Path(__file__).resolve().parent.parent / "assets"
BLUE = (10, 76, 127)          # sampled from the logo
CROP = (33, 17, 131, 74)      # CA letters only; "INDIA" starts at row 75
SCALE = 8                     # work at 8x for smooth edges
# Rows (in logo pixels) where the A's legs are clean, used to fit each leg's edges
CLEAN_ROWS = list(range(30, 38)) + list(range(57, 63))
GAP_ROWS = (38.0, 57.0)       # rows rebuilt from the fitted leg edges (tick area)


def is_blue(p):
    r, g, b, a = p
    return a > 60 and b > r + 35 and b > g


def leg_runs(px, y, x_min):
    """Return (start, end) runs of blue pixels at row y, right of x_min (the A region)."""
    runs, x, W = [], x_min, CROP[2]
    while x < W:
        if is_blue(px[x, y]):
            s = x
            while x < W and is_blue(px[x, y]):
                x += 1
            runs.append((s, x - 1))
        x += 1
    return [r for r in runs if r[1] - r[0] >= 2]


def fit(points):
    """Least-squares x = a + b*y."""
    n = len(points); sy = sum(p[1] for p in points); sx = sum(p[0] for p in points)
    syy = sum(p[1] ** 2 for p in points); sxy = sum(p[0] * p[1] for p in points)
    b = (n * sxy - sx * sy) / (n * syy - sy * sy); a = (sx - b * sy) / n
    return lambda y: a + b * y


def build_mark():
    logo = Image.open(ASSETS / "crco-logo.png").convert("RGBA")
    px = logo.load()

    # Fit the left and right edges of both legs of the A from rows the tick does not touch.
    left_leg, right_leg = {"l": [], "r": []}, {"l": [], "r": []}
    for y in CLEAN_ROWS:
        runs = leg_runs(px, y, 70)
        if len(runs) >= 2:
            left_leg["l"].append((runs[0][0], y)); left_leg["r"].append((runs[0][1] + 1, y))
            right_leg["l"].append((runs[-1][0], y)); right_leg["r"].append((runs[-1][1] + 1, y))

    # Upscale the letters and convert "blueness" into an alpha mask (tick colours and white -> 0).
    crop = logo.crop(CROP)
    big = crop.resize((crop.width * SCALE, crop.height * SCALE), Image.LANCZOS)
    alpha = Image.new("L", big.size, 0)
    bp, ap = big.load(), alpha.load()
    for y in range(big.height):
        for x in range(big.width):
            r, g, b, a = bp[x, y]
            blueness = (b - r - 40) / 77            # 0 for white / saffron / green, 1 for the letter blue
            darkness = (235 - (r + g + b) / 3) / 120
            v = max(0.0, min(1.0, blueness, darkness)) * (a / 255)
            v = max(0.0, min(1.0, (v - 0.22) / 0.40))   # solid letter cores, crisp anti-aliased edges
            ap[x, y] = int(v * 255)

    # Measure both legs of the A on the enlarged letters, in rows the tick does not touch,
    # then redraw the legs straight through the tick's rows with matching width and soft edges.
    W, H = alpha.size
    x_min = (70 - CROP[0]) * SCALE
    def runs_big(y):
        out, x = [], x_min
        while x < W:
            if ap[x, y] >= 128:
                s = x
                while x < W and ap[x, y] >= 128:
                    x += 1
                out.append((s, x))
            x += 1
        return [r for r in out if r[1] - r[0] >= SCALE * 2]
    legs = [{"l": [], "r": []}, {"l": [], "r": []}]
    for y in CLEAN_ROWS:
        yb = (y - CROP[1]) * SCALE + SCALE // 2
        rr = runs_big(yb)
        if len(rr) >= 2:
            for leg, run in ((legs[0], rr[0]), (legs[1], rr[-1])):
                leg["l"].append((run[0], yb)); leg["r"].append((run[1], yb))
    fits = [(fit(l["l"]), fit(l["r"])) for l in legs if len(l["l"]) >= 4]
    g0, g1 = int((GAP_ROWS[0] - CROP[1]) * SCALE), int((GAP_ROWS[1] - CROP[1]) * SCALE)
    if len(fits) == 2:
        (L0, R0), (L1, R1) = fits
        for y in range(max(0, g0), min(H, g1)):
            for x in range(x_min, W):
                cov = 0.0
                for L, R in fits:   # coverage of this pixel by either leg (anti-aliased edges)
                    cov = max(cov, max(0.0, min(1.0, x + 1 - L(y), R(y) - x)))
                ap[x, y] = int(cov * 255)

    mark = Image.new("RGBA", big.size, BLUE + (0,))
    mark.putalpha(alpha)
    bbox = mark.getbbox()
    L0 = fits[0][0] if len(fits) == 2 else (lambda y: big.width * 0.62)
    a_left_edge = lambda y: L0(y + bbox[1]) - bbox[0]   # A's left-leg left edge, in cropped coordinates
    return mark.crop(bbox), a_left_edge


def glyph_c(ca, a_left_edge):
    """The ICAI 'C' alone: everything left of the A's left leg."""
    alpha = ca.getchannel("A").copy(); ap = alpha.load()
    for y in range(alpha.height):
        cut = int(a_left_edge(y)) - 2
        for x in range(max(0, cut), alpha.width):
            ap[x, y] = 0
    alpha = alpha.crop(alpha.getbbox())
    # In the logo the C's lower stroke runs into the A. For a standalone C, mirror the C's top
    # half (curve + flat top terminal) to make the bottom half: same curve, weight and terminals.
    W, H = alpha.size
    top = alpha.crop((0, 0, W, H // 2 + 1))
    out = Image.new("L", (W, H), 0)
    out.paste(top, (0, 0))
    bottom = top.transpose(Image.FLIP_TOP_BOTTOM)
    out.paste(bottom, (0, H - bottom.height), bottom)
    alpha = out
    return alpha.crop(alpha.getbbox())


def stroke_width(c_alpha):
    """Thickness of the C's left side at mid-height."""
    ap, y = c_alpha.load(), c_alpha.height // 2
    xs = [x for x in range(c_alpha.width // 2) if ap[x, y] >= 128]
    return (xs[-1] - xs[0] + 1) if xs else max(4, c_alpha.height // 9)


def draw_glyph(kind, H, w):
    """Draw R or O in the same weight as the ICAI letters (round ends, cap height H, stroke w)."""
    ss = 2
    Hs, ws = H * ss, w * ss
    Wd = int(H * (0.62 if kind == "R" else 0.80)) * ss
    img = Image.new("L", (Wd, Hs), 0); d = ImageDraw.Draw(img)
    def seg(a, b):
        d.line([a, b], fill=255, width=int(ws))
        for (x, y) in (a, b):
            d.ellipse((x - ws / 2, y - ws / 2, x + ws / 2, y + ws / 2), fill=255)
    if kind == "O":
        d.ellipse((ws / 2, ws / 2, Wd - ws / 2, Hs - ws / 2), outline=255, width=int(ws))
        d.ellipse((0, 0, Wd - 1, Hs - 1), outline=255, width=int(ws))
        d.ellipse((ws, ws, Wd - ws, Hs - ws), fill=0)
    else:
        x0, yt, yb = ws / 2, ws / 2, Hs - ws / 2
        ym = Hs * 0.54
        rb = (ym - yt) / 2
        xb = Wd - ws / 2 - rb
        seg((x0, yt), (x0, yb))                        # stem
        seg((x0, yt), (xb, yt))                        # top of bowl
        seg((x0, ym), (xb, ym))                        # bottom of bowl
        d.arc((xb - rb - ws / 2, yt - ws / 2, xb + rb + ws / 2, ym + ws / 2), -90, 90, fill=255, width=int(ws))
        seg((xb - rb * 0.35, ym), (Wd - ws / 2, yb))   # leg
    return img.resize((Wd // ss, H), Image.LANCZOS)


def build_wordmark():
    """CRCOCA: ICAI 'C' + drawn 'R' + ICAI 'C' + drawn 'O' + the original ICAI 'CA'."""
    ca, edge = build_mark()  # the ICAI CA (tick and INDIA removed)
    c = glyph_c(ca, edge)
    H, w = ca.height, int(stroke_width(c) * 1.08)
    c = c.resize((int(c.width * H / c.height), H), Image.LANCZOS)
    r, o = draw_glyph("R", H, w), draw_glyph("O", H, w)
    gap = int(H * 0.08)
    def row(parts):
        W = sum(p.width for p in parts) + gap * (len(parts) - 1)
        alpha = Image.new("L", (W, H), 0); x = 0
        for p in parts:
            alpha.paste(p, (x, 0), p); x += p.width + gap
        return alpha
    def rgba(alpha):
        out = Image.new("RGBA", alpha.size, BLUE + (0,)); out.putalpha(alpha); return out
    line = row([c, r, c, o, ca.getchannel("A")])
    # Stacked version for square icons: CRCO over CA, both centred.
    top, bot = row([c, r, c, o]), ca.getchannel("A")
    lead = int(H * 0.22)
    SW = max(top.width, bot.width)
    stack = Image.new("L", (SW, 2 * H + lead), 0)
    stack.paste(top, ((SW - top.width) // 2, 0), top)
    stack.paste(bot, ((SW - bot.width) // 2, H + lead), bot)
    return rgba(line), rgba(stack)


def tile(mark, size, frac, radius_frac, full_bleed=False):
    out = Image.new("RGBA", (size, size), (255, 255, 255, 255) if full_bleed else (0, 0, 0, 0))
    if not full_bleed:
        m = Image.new("L", (size, size), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, size - 1, size - 1), radius=int(size * radius_frac), fill=255)
        out.paste(Image.new("RGBA", (size, size), (255, 255, 255, 255)), (0, 0), m)
    w = int(size * frac); h = int(mark.height * w / mark.width)
    if h > size * frac:
        h = int(size * frac); w = int(mark.width * h / mark.height)
    out.alpha_composite(mark.resize((w, h), Image.LANCZOS), ((size - w) // 2, (size - h) // 2))
    return out


def main():
    line, mark = build_wordmark()
    header = line.resize((int(line.width * 120 / line.height), 120), Image.LANCZOS)
    header.save(ASSETS / "crco-mark.png")
    tile(mark, 192, 0.80, 0.18).save(ASSETS / "icon-192.png")
    tile(mark, 512, 0.80, 0.18).save(ASSETS / "icon-512.png")
    tile(mark, 512, 0.60, 0, full_bleed=True).save(ASSETS / "icon-maskable-512.png")
    tile(mark, 180, 0.80, 0, full_bleed=True).convert("RGB").save(ASSETS / "apple-touch-icon.png")
    tile(mark, 32, 0.92, 0.14).save(ASSETS / "favicon-32.png")
    tile(mark, 256, 0.90, 0.14).save(ASSETS / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (256, 256)])
    for old in ("ca-mark.svg", "ca-mark.png"):
        if (ASSETS / old).exists():
            (ASSETS / old).unlink()
    print("Icons written to", ASSETS)


if __name__ == "__main__":
    main()
