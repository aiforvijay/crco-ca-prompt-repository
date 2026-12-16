"""Build the "CA" mark from the current ICAI logo with the tricolour tick and "INDIA" removed,
then generate every icon the site uses.

    python tools/make_icons.py

Source: assets/crco-logo.png (the firm's letterhead logo, which contains the ICAI CA logo at the left).
Steps: crop the CA letters (above "INDIA"), upscale, keep only the blue letter pixels (drops the
saffron / white / green tick), then close the short gaps in the A's legs where the tick crossed them
by extending each leg's own edges. Outputs in assets/: ca-mark.png (header), favicon.ico,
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
    return mark.crop(mark.getbbox())


def tile(mark, size, frac, radius_frac, full_bleed=False):
    out = Image.new("RGBA", (size, size), (255, 255, 255, 255) if full_bleed else (0, 0, 0, 0))
    if not full_bleed:
        m = Image.new("L", (size, size), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, size - 1, size - 1), radius=int(size * radius_frac), fill=255)
        out.paste(Image.new("RGBA", (size, size), (255, 255, 255, 255)), (0, 0), m)
    w = int(size * frac); h = int(mark.height * w / mark.width)
    out.alpha_composite(mark.resize((w, h), Image.LANCZOS), ((size - w) // 2, (size - h) // 2))
    return out


def main():
    mark = build_mark()
    header = mark.resize((240, int(mark.height * 240 / mark.width)), Image.LANCZOS)
    header.save(ASSETS / "ca-mark.png")
    tile(mark, 192, 0.80, 0.18).save(ASSETS / "icon-192.png")
    tile(mark, 512, 0.80, 0.18).save(ASSETS / "icon-512.png")
    tile(mark, 512, 0.60, 0, full_bleed=True).save(ASSETS / "icon-maskable-512.png")
    tile(mark, 180, 0.80, 0, full_bleed=True).convert("RGB").save(ASSETS / "apple-touch-icon.png")
    tile(mark, 32, 0.92, 0.14).save(ASSETS / "favicon-32.png")
    tile(mark, 256, 0.90, 0.14).save(ASSETS / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (256, 256)])
    svg = ASSETS / "ca-mark.svg"
    if svg.exists():
        svg.unlink()
    print("Icons written to", ASSETS)


if __name__ == "__main__":
    main()
