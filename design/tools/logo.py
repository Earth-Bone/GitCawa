"""Build the GitCawa logo PNGs in design/logo/.

icon.png  square badge: chiikawa on a little patch of meadow
logo.png  icon + pixel wordmark, transparent background
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "logo"
FONT = ROOT / "fonts" / "Galmuri11-Bold.ttf"

SKY = (255, 244, 214)
GRASS = (159, 209, 127)
GRASS_DARK = (120, 180, 96)
INK = (76, 46, 40)
PINK = (242, 150, 160)
GREEN = (98, 160, 74)


def icon(size: int = 512) -> Image.Image:
    s = size / 512
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    bg = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(bg)
    d.rectangle((0, 0, size, size), fill=SKY)
    d.ellipse((-80 * s, 360 * s, 592 * s, 700 * s), fill=GRASS)
    # pixel tufts on the hill
    for x, y in [(70, 392), (150, 372), (360, 372), (440, 392)]:
        for dx, dy in [(0, 0), (12, -12), (24, 0)]:
            px, py = (x + dx) * s, (y + dy) * s
            d.rectangle((px, py, px + 10 * s, py + 14 * s), fill=GRASS_DARK)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), radius=int(112 * s), fill=255)
    im.paste(bg, (0, 0), mask)

    sprite = Image.open(ROOT / "sprites" / "chiikawa.png").convert("RGBA")
    sprite = sprite.crop(sprite.getbbox())
    h = int(330 * s)
    w = round(sprite.width * h / sprite.height)
    sprite = sprite.resize((w, h), Image.LANCZOS)
    im.alpha_composite(sprite, ((size - w) // 2, int(448 * s) - h))
    return im


def wordmark(scale: int) -> Image.Image:
    """'Git' in leaf green, 'Cawa' in pink, drawn at the font's 12px grid and blown up."""
    font = ImageFont.truetype(str(FONT), 12)
    chars = [(c, GREEN) for c in "Git"] + [(c, PINK) for c in "Cawa"]
    spacing = 2  # keep the ink outlines of neighbours apart
    w = int(sum(font.getlength(c) + spacing for c, _ in chars)) + 4
    small = Image.new("RGBA", (w, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(small)
    d.fontmode = "1"  # no anti-aliasing: keep the pixels crisp
    x = 1
    for c, color in chars:
        # 1px ink outline with a drop shadow for contrast on any background
        for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1), (1, 1), (0, 2), (1, 2), (-1, 1)]:
            d.text((x + ox, 1 + oy), c, font=font, fill=INK)
        d.text((x, 1), c, font=font, fill=color)
        x += font.getlength(c) + spacing
    small = small.crop(small.getbbox())
    return small.resize((small.width * scale, small.height * scale), Image.NEAREST)


def logo() -> Image.Image:
    ic = icon(256)
    word = wordmark(12)
    gap = 40
    im = Image.new("RGBA", (ic.width + gap + word.width, ic.height), (0, 0, 0, 0))
    im.alpha_composite(ic, (0, 0))
    im.alpha_composite(word, (ic.width + gap, (ic.height - word.height) // 2))
    return im


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    icon(512).save(OUT / "icon.png", optimize=True)
    logo().save(OUT / "logo.png", optimize=True)
    print("wrote", *sorted(p.name for p in OUT.glob("*.png")))
