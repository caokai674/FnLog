#!/usr/bin/env python3
"""Generate the MathLab launcher icons from one vector-like drawing routine."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf"
DARK = (8, 13, 18, 255)
DARK_GLOW = (14, 31, 33, 255)
MINT = (124, 240, 208, 255)
MINT_BRIGHT = (171, 255, 235, 255)
INK = (5, 19, 15, 255)

DENSITIES = {
    "mdpi": (48, 108),
    "hdpi": (72, 162),
    "xhdpi": (96, 216),
    "xxhdpi": (144, 324),
    "xxxhdpi": (192, 432),
}


def linear_background(size, top, bottom):
    image = Image.new("RGBA", (size, size), top)
    draw = ImageDraw.Draw(image)
    for y in range(size):
        t = y / max(1, size - 1)
        color = tuple(round(top[i] * (1 - t) + bottom[i] * t) for i in range(3)) + (255,)
        draw.line([(0, y), (size, y)], fill=color)
    return image


def draw_mark(image, box, radius, font_size):
    draw = ImageDraw.Draw(image)
    # subtle outer halo
    halo = Image.new("RGBA", image.size, (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    for i in range(20):
        inset = int(box[0] - i * 1.1)
        hd.rounded_rectangle(
            [inset, int(box[1] - i * 1.1), int(box[2] + i * 1.1), int(box[3] + i * 1.1)],
            radius=radius + i,
            fill=(90, 230, 195, 3),
        )
    image.alpha_composite(halo)

    # flat mint rounded tile
    draw.rounded_rectangle(box, radius=radius, fill=MINT)

    font = ImageFont.truetype(FONT, font_size)
    text = "ƒ"
    bounds = draw.textbbox((0, 0), text, font=font)
    tw, th = bounds[2] - bounds[0], bounds[3] - bounds[1]
    cx = (box[0] + box[2]) / 2
    cy = (box[1] + box[3]) / 2
    draw.text((cx - tw / 2 - bounds[0], cy - th / 2 - bounds[1]), text, font=font, fill=INK)


def make_legacy(size):
    scale = 4
    s = size * scale
    image = linear_background(s, (14, 29, 31, 255), DARK)
    # very slight vignette/border accent
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle([0, 0, s - 1, s - 1], radius=int(s * 0.22), outline=(124, 240, 208, 30), width=max(1, scale))
    tile = int(s * 0.16)
    draw_mark(image, [tile, tile, s - tile, s - tile], int(s * 0.17), int(s * 0.47))
    return image.resize((size, size), Image.LANCZOS)


def make_foreground(size):
    scale = 4
    s = size * scale
    image = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    tile = int(s * 0.22)
    draw_mark(image, [tile, tile, s - tile, s - tile], int(s * 0.105), int(s * 0.30))
    return image.resize((size, size), Image.LANCZOS)


for density, (legacy_size, foreground_size) in DENSITIES.items():
    folder = ROOT / "res" / f"mipmap-{density}"
    folder.mkdir(parents=True, exist_ok=True)
    make_legacy(legacy_size).save(folder / "ic_launcher.png")
    make_foreground(foreground_size).save(folder / "ic_launcher_foreground.png")

# A larger standalone version for docs / store staging.
make_legacy(512).save(ROOT / "output" / "app-icon-512.png")
print("icons generated")
