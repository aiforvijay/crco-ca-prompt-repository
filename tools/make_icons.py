"""Build the site logo and every icon from the CRCOCA | HYDERABAD logo.

    python tools/make_icons.py

Source: assets/crcoca-hyderabad-source.webp (the logo as supplied: black "CRCOCA", a grey rule,
grey "HYDERABAD", on a white background with a faint pattern).

Steps: crop to the lettering, turn the white background transparent (keeping the black / grey
shades as levels of opacity, so it sits cleanly on any light background), then write:
  assets/crco-mark.png        header logo (full lockup)
  icon-192.png, icon-512.png, icon-maskable-512.png, apple-touch-icon.png   full lockup on white
  favicon.ico, favicon-32.png "CRCO" over "CA" (the logo's own letters): at 16-32 px a single
                              line or "HYDERABAD" would be unreadable
"""
from pathlib import Path
from PIL import Image, ImageDraw

ASSETS = Path(__file__).resolve().parent.parent / "assets"
SRC = ASSETS / "crcoca-hyderabad-source.webp"
INK = (17, 17, 17)


def to_alpha(gray):
    """White and the faint background pattern -> transparent; black -> opaque; grey -> partly opaque."""
    lut = [max(0, min(255, int((232 - v) * 255 / (232 - 18)))) for v in range(256)]
    return gray.point(lut)


def lockup():
    g = Image.open(SRC).convert("L")
    a = to_alpha(g)
    a = a.crop(a.point(lambda v: 255 if v > 60 else 0).getbbox())
    pad = int(a.height * 0.04)
    out = Image.new("L", (a.width + 2 * pad, a.height + 2 * pad), 0)
    out.paste(a, (pad, pad))
    return out


def word_only(full):
    """Just the CRCOCA line (above the rule)."""
    px = full.load(); W, H = full.size
    rows = [any(px[x, y] > 100 for x in range(0, W, 2)) for y in range(H)]
    y0 = rows.index(True); y = y0
    while y < H and rows[y]:
        y += 1
    line = full.crop((0, y0, W, y))
    return line.crop(line.getbbox())


def stacked(word):
    """CRCO over CA for the favicon, cut from the logo's own letters (split at the gap before the 5th letter)."""
    px = word.load(); W, H = word.size
    cols = [any(px[x, y] > 60 for y in range(H)) for x in range(W)]
    gaps, x = [], 0
    while x < W:
        if not cols[x]:
            s0 = x
            while x < W and not cols[x]:
                x += 1
            gaps.append((s0, x))
        x += 1
    cut = (gaps[3][0] + gaps[3][1]) // 2 if len(gaps) >= 5 else int(W * 0.66)
    top, bot = word.crop((0, 0, cut, H)), word.crop((cut, 0, W, H))
    top, bot = top.crop(top.getbbox()), bot.crop(bot.getbbox())
    lead = int(H * 0.18); SW = max(top.width, bot.width)
    out = Image.new("L", (SW, top.height + lead + bot.height), 0)
    out.paste(top, ((SW - top.width) // 2, 0)); out.paste(bot, ((SW - bot.width) // 2, top.height + lead))
    return out


def rgba(alpha):
    im = Image.new("RGBA", alpha.size, INK + (0,)); im.putalpha(alpha); return im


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
    full = lockup()
    mark, word = rgba(full), rgba(stacked(word_only(full)))
    mark.resize((int(mark.width * 160 / mark.height), 160), Image.LANCZOS).save(ASSETS / "crco-mark.png")
    tile(mark, 192, 0.86, 0.18).save(ASSETS / "icon-192.png")
    tile(mark, 512, 0.86, 0.18).save(ASSETS / "icon-512.png")
    tile(mark, 512, 0.66, 0, full_bleed=True).save(ASSETS / "icon-maskable-512.png")
    tile(mark, 180, 0.86, 0, full_bleed=True).convert("RGB").save(ASSETS / "apple-touch-icon.png")
    tile(word, 32, 0.92, 0.14).save(ASSETS / "favicon-32.png")
    tile(word, 256, 0.90, 0.14).save(ASSETS / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (256, 256)])
    print("Logo and icons written to", ASSETS)


if __name__ == "__main__":
    main()
