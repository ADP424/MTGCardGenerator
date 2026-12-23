"""
Build the Slay the Spire showcase mana symbols and mana cost orbs from the Slay the Spire 2 energy gems and orbs in
`images/frames/the_one_set/showcase/slay_the_spire/original/upscaled_4x/`.

Mana symbols (512x512, into `images/mana_symbols/the_one_set/showcase/slay_the_spire/`), each one a character's
energy gem:
- `mono/`: white (the Fool), blue (the Defect), black (the Necrobinder), red (the Ironclad), green (the Silent) and
  colorless {C} (the quest gem), each with its standard symbol's mark (sun, drop, skull, fire, tree, diamond, taken from
  `images/mana_symbols/mono/`) drawn on it like the numbers; and generic 0-20 (the colorless gem with the number in
  Kreon Bold, the game's font)
- `variable/`: X, Y and Z on the colorless gem
- `tap/tap.png`: the standard tap arrow (taken from `images/mana_symbols/tap/tap.png`) on the colorless gem, drawn like
  the numbers
- `hybrid/`: the two gems of a hybrid symbol, overlapping, organized like the standard symbols: `<first>_<second>.png`
  for two colors, `colorless_<color>.png` for {C/W} and so on, and `generic/<color>.png` for {2/W} and so on (the 2 gem
  behind the color's; `generic/colorless.png` is {2/C})
- `energy.png`: the Regent's star gem, for {E}

Mana cost orbs (into `images/frames/the_one_set/showcase/slay_the_spire/mana_cost/`): the in-combat energy orbs, layered
as the game layers them, one per Magic color. Colorless is the Fool's orb in silver. The card model draws a number or X
on them.

Not part of the render pipeline. Run from the repo root:
    python tools/build_slay_the_spire_mana_symbols.py

Note:
    100% AI-Generated
"""

import glob
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from recolor_slay_the_spire import recolor

SOURCE = "images/frames/the_one_set/showcase/slay_the_spire/original/upscaled_4x"
SYMBOLS_OUTPUT = "images/mana_symbols/the_one_set/showcase/slay_the_spire"
ORBS_OUTPUT = "images/frames/the_one_set/showcase/slay_the_spire/mana_cost"
FONT = "fonts/kreon/kreon_bold.ttf"
STANDARD_SYMBOLS = "images/mana_symbols"

SIZE = 512
MARGIN = 6
SUPERSAMPLE = 2

# The game's energy numbers: cream with an outline in a dark shade of the gem
CREAM = (255, 246, 226)
OUTLINE_SHADE = 0.32
OUTLINE_RELATIVE_SIZE = 0.085  # of the glyphs' height

# Magic color: energy gem
GEMS = {
    "white": "fool",
    "blue": "defect",
    "black": "necrobinder",
    "red": "ironclad",
    "green": "silent",
    "colorless": "quest",
}
GENERIC_GEM = "colorless"
ENERGY_GEM = "regent"

# The generic number has to sit inside the colorless gem's face: its bounding box (outline included) must fit in a
# circle of this radius, and be no taller than this, both as fractions of the symbol's size
GLYPH_MAX_RADIUS = 0.33
GLYPH_MAX_HEIGHT = 0.46

COLORS = ("white", "blue", "black", "red", "green")
HYBRIDS = (
    ("white", "blue"),
    ("white", "black"),
    ("blue", "black"),
    ("blue", "red"),
    ("black", "red"),
    ("black", "green"),
    ("red", "green"),
    ("red", "white"),
    ("green", "white"),
    ("green", "blue"),
)
HYBRID_GEM_SCALE = 0.66

# Mana cost orbs: Magic color -> (energy orb, recolor (hue, saturation, value) or None)
ORBS = {
    "white": ("fool", None),
    "blue": ("defect", None),
    "black": ("necrobinder", None),
    "red": ("ironclad", None),
    "green": ("silent", None),
    "colorless": ("fool", (1.0, 0.0, 1.15)),
}
ORB_SIZE = 512


def fit_square(image: Image.Image, size: int = SIZE, margin: int = MARGIN) -> Image.Image:
    """
    Crop an image to its visible pixels and center it, as large as it fits, in a transparent square.
    """

    image = image.crop(image.getchannel("A").getbbox())
    scale = (size - 2 * margin) / max(image.size)
    image = image.resize(
        (max(1, round(image.width * scale)), max(1, round(image.height * scale))), Image.Resampling.LANCZOS
    )
    square = Image.new("RGBA", (size, size))
    square.alpha_composite(image, ((size - image.width) // 2, (size - image.height) // 2))
    return square


def load_gem(name: str) -> Image.Image:
    return fit_square(Image.open(f"{SOURCE}/energy_gem/{name}.png").convert("RGBA"))


def outline_color(gem: Image.Image) -> tuple[int, int, int]:
    """
    A dark shade of the gem's average color, for the outline of the glyph drawn on it.
    """

    pixels = np.asarray(gem).astype(np.float64)
    alpha = pixels[..., 3:] / 255
    mean = (pixels[..., :3] * alpha).sum(axis=(0, 1)) / alpha.sum()
    return tuple(int(c * OUTLINE_SHADE) for c in mean)


def glyph(gem: Image.Image, text: str) -> Image.Image:
    """
    Draw text on a gem like the game draws an energy cost: cream Kreon Bold with an outline, centered on the gem and
    scaled to fit inside its face.
    """

    font = ImageFont.truetype(FONT, SIZE * SUPERSAMPLE)
    left, top, right, bottom = font.getbbox(text)
    mask = Image.new("L", (right - left, bottom - top))
    ImageDraw.Draw(mask).text((-left, -top), text, font=font, fill=255)
    return mark(gem, mask)


def standard_mark(name: str) -> Image.Image:
    """
    The mark of a standard symbol (`images/mana_symbols/<name>.png`, e.g. `mono/red` or `tap/tap`) as a mask, cropped
    to it: the symbol is a dark mark on a light disc, so how dark each pixel is (from the disc's color to the mark's) is
    how much of the mark it holds.
    """

    symbol = np.asarray(Image.open(f"{STANDARD_SYMBOLS}/{name}.png").convert("RGBA")).astype(np.float32)
    lightness = symbol[..., :3].mean(axis=2)
    opaque = symbol[..., 3] > 250
    disc, arrow = np.percentile(lightness[opaque], (90, 1))
    coverage = np.clip((disc - lightness) / (disc - arrow), 0, 1) * symbol[..., 3] / 255
    mask = Image.fromarray((coverage * 255).round().astype(np.uint8), "L")
    mask = mask.crop(mask.point(lambda value: 255 if value > 8 else 0).getbbox())
    # The symbols are 512 pixels; draw the mark at the size the glyphs are drawn at
    return mask.resize((mask.width * SUPERSAMPLE, mask.height * SUPERSAMPLE), Image.Resampling.LANCZOS)


def mark(gem: Image.Image, mask: Image.Image) -> Image.Image:
    """
    Draw a mask (a glyph or the tap arrow, cropped to it) on a gem like the game draws an energy cost: in cream with an
    outline in a dark shade of the gem, centered on the gem and scaled to fit inside its face.
    """

    big = SIZE * SUPERSAMPLE

    # Scale the glyph, with room for its outline, into the gem's face
    pad_ratio = 2 * OUTLINE_RELATIVE_SIZE
    width, height = mask.width + pad_ratio * mask.height, mask.height * (1 + pad_ratio)
    scale = min(
        GLYPH_MAX_HEIGHT * big / height,
        GLYPH_MAX_RADIUS * big / (0.5 * np.hypot(width, height)),
    )
    mask = mask.resize((round(mask.width * scale), round(mask.height * scale)), Image.Resampling.LANCZOS)

    fill = Image.new("L", (big, big))
    fill.paste(mask, ((big - mask.width) // 2, (big - mask.height) // 2))
    radius = max(1, round(OUTLINE_RELATIVE_SIZE * mask.height))
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * radius + 1, 2 * radius + 1))
    outline = Image.fromarray(cv2.dilate(np.asarray(fill), kernel))

    layer = Image.new("RGBA", (big, big))
    layer.paste(Image.new("RGBA", (big, big), outline_color(gem) + (255,)), mask=outline)
    layer.paste(Image.new("RGBA", (big, big), CREAM + (255,)), mask=fill)

    result = gem.copy()
    result.alpha_composite(layer.resize((SIZE, SIZE), Image.Resampling.LANCZOS))
    return result


def hybrid(first: Image.Image, second: Image.Image) -> Image.Image:
    """
    Two gems overlapping on a diagonal, the first behind at the top left and the second in front at the bottom right.
    """

    size = round(SIZE * HYBRID_GEM_SCALE)
    result = Image.new("RGBA", (SIZE, SIZE))
    result.alpha_composite(first.resize((size, size), Image.Resampling.LANCZOS), (0, 0))
    result.alpha_composite(second.resize((size, size), Image.Resampling.LANCZOS), (SIZE - size, SIZE - size))
    return result


def save_hybrids(gems: dict[str, Image.Image], two: Image.Image):
    """
    Save every hybrid symbol: two colors, colorless and a color, and generic 2 and a color (or colorless).
    """

    for first, second in HYBRIDS:
        save(hybrid(gems[first], gems[second]), f"{SYMBOLS_OUTPUT}/hybrid/{first}_{second}.png")
    for color in COLORS:
        save(hybrid(gems["colorless"], gems[color]), f"{SYMBOLS_OUTPUT}/hybrid/colorless_{color}.png")
    for color in (*COLORS, "colorless"):
        save(hybrid(two, gems[color]), f"{SYMBOLS_OUTPUT}/hybrid/generic/{color}.png")


def orb(name: str, hsv: tuple[float, float, float] | None) -> Image.Image:
    """
    Stack a character's energy orb layers (layer 1 at the bottom) and recolor the result if asked to.
    """

    result = None
    for path in sorted(glob.glob(f"{SOURCE}/energy_orb/{name}/layer_*.png")):
        layer = Image.open(path).convert("RGBA")
        if hsv is not None:
            layer = recolor(layer, *hsv)
        result = layer if result is None else Image.alpha_composite(result, layer)
    return fit_square(result, ORB_SIZE, 0)


def save(image: Image.Image, path: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    image.save(path)
    print(f"Wrote {path}")


def main():
    gems = {color: mark(load_gem(name), standard_mark(f"mono/{color}")) for color, name in GEMS.items()}
    for color, gem in gems.items():
        save(gem, f"{SYMBOLS_OUTPUT}/mono/{color}.png")

    generic = load_gem(GENERIC_GEM)
    for number in range(21):
        save(glyph(generic, str(number)), f"{SYMBOLS_OUTPUT}/mono/{number}.png")
    for letter in "xyz":
        save(glyph(generic, letter.upper()), f"{SYMBOLS_OUTPUT}/variable/{letter}.png")
    save(mark(generic, standard_mark("tap/tap")), f"{SYMBOLS_OUTPUT}/tap/tap.png")

    save_hybrids(gems, glyph(generic, "2"))

    save(load_gem(ENERGY_GEM), f"{SYMBOLS_OUTPUT}/energy.png")

    for color, (name, hsv) in ORBS.items():
        save(orb(name, hsv), f"{ORBS_OUTPUT}/{color}.png")


if __name__ == "__main__":
    main()
