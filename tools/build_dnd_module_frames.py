"""
Rebuild the D&D "Dungeon Module" showcase frames in images/frames/showcase/dnd/module/ on the 2010x2814 canvas.

The geometry and colors come from CardConjurer's img/frames/dndModule/<color>.svg (a 1500x2100 viewBox): a solid
cover with the art window punched out, the yellow corner stripe, a white divider above the rules text that fades out
at both ends, and the black border along the bottom. The divider is moved up 18px from where the SVGs have it to
match the printed cards (Treasure Vault and Temple of the Dragon Queen).

`holo.png` is the black tab the holo stamp sits in on rares and mythics: the regular holo stamp
(images/frames/regular/holo/black.png) with its rim and highlight filled in solid black, made symmetric.

Run from the repo root:
    python tools/build_dnd_module_frames.py
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

WIDTH, HEIGHT = 2010, 2814
SCALE = WIDTH / 1500  # SVG units to canvas pixels
OUTPUT_PATH = "images/frames/showcase/dnd/module"
HOLO_SOURCE_PATH = "images/frames/regular/holo/black.png"

# Each SVG's background fill
COLORS = {
    "white": (215, 115, 43),
    "blue": (70, 155, 189),
    "black": (117, 65, 135),
    "red": (197, 35, 49),
    "green": (0, 139, 69),
    "multicolor": (159, 122, 34),
    "artifact": (121, 134, 124),
    "colorless": (153, 87, 129),
    "land": (131, 93, 41),
}
STRIPE_COLOR = (236, 219, 45)

ART_WINDOW = (60, 406, 1440, 1268)  # left, top, right, bottom in SVG units
STRIPE_POLYGON = [(-1, 179), (179.958, -1.958), (377, -1.958), (-0.566, 375.608)]
DIVIDER_X = (137.5, 1362.5)
DIVIDER_Y = (1388, 1392)
DIVIDER_CENTER_X, DIVIDER_RADIUS = 750, 612.5
DIVIDER_OPACITY_STOPS = ([0, 0.6, 0.81, 1], [1, 0.82, 0.42, 0])
DIVIDER_RAISE = 18  # canvas pixels
BORDER_TOP = 1948


def coverage_rows(top: float, bottom: float) -> np.ndarray:
    """
    Return a per-row opacity column (0-1) for a horizontal band from `top` to `bottom` canvas pixels, anti-aliased.
    """

    rows = np.arange(HEIGHT, dtype=np.float32)
    return np.clip(np.minimum(rows + 1, bottom) - np.maximum(rows, top), 0, 1)


def build_stripe_mask() -> Image.Image:
    """
    Return the corner stripe's alpha mask, supersampled for clean diagonal edges.
    """

    supersample = 4
    mask = Image.new("L", (600 * supersample, 600 * supersample), 0)
    ImageDraw.Draw(mask).polygon(
        [(x * SCALE * supersample, y * SCALE * supersample) for x, y in STRIPE_POLYGON], fill=255
    )
    stripe = Image.new("L", (WIDTH, HEIGHT), 0)
    stripe.paste(mask.resize((600, 600), Image.Resampling.LANCZOS), (0, 0))
    return stripe


def build_divider_mask() -> Image.Image:
    """
    Return the divider's alpha mask: a thin bar whose opacity fades out radially toward both ends.
    """

    x = np.arange(WIDTH) / SCALE
    opacity = np.interp(np.abs(x - DIVIDER_CENTER_X) / DIVIDER_RADIUS, *DIVIDER_OPACITY_STOPS)
    opacity[(x < DIVIDER_X[0]) | (x > DIVIDER_X[1])] = 0
    rows = coverage_rows(DIVIDER_Y[0] * SCALE - DIVIDER_RAISE, DIVIDER_Y[1] * SCALE - DIVIDER_RAISE)
    return Image.fromarray((np.outer(rows, opacity) * 255).round().astype(np.uint8))


def build_frame(color: tuple[int, int, int], stripe: Image.Image, divider: Image.Image) -> Image.Image:
    """
    Return one color's frame.
    """

    frame = Image.new("RGBA", (WIDTH, HEIGHT), color + (255,))
    for fill, mask in (
        ((255, 255, 255), divider),
        (STRIPE_COLOR, stripe),
        (
            (0, 0, 0),
            Image.fromarray(
                (np.tile(coverage_rows(BORDER_TOP * SCALE, HEIGHT)[:, None], (1, WIDTH)) * 255).round().astype(np.uint8)
            ),
        ),
    ):
        layer = Image.new("RGBA", (WIDTH, HEIGHT), fill + (255,))
        layer.putalpha(mask)
        frame.alpha_composite(layer)

    pixels = np.array(frame)
    left, top, right, bottom = (round(value * SCALE) for value in ART_WINDOW)
    pixels[top:bottom, left:right, 3] = 0
    return Image.fromarray(pixels)


def build_holo() -> Image.Image:
    """
    Return the holo stamp frame: a solid black tab rising out of the border with the holo stamp oval in it.
    """

    source = Image.open(HOLO_SOURCE_PATH).convert("RGBA")
    pixels = np.array(source).astype(np.int32)
    alpha = pixels[..., 3]

    # Fill each row of the stamp's silhouette solid
    tab_mask = np.zeros(alpha.shape, dtype=np.uint8)
    for y in range(alpha.shape[0]):
        xs = np.where(alpha[y] > 200)[0]
        if len(xs) > 0:
            tab_mask[y, xs.min() : xs.max() + 1] = 255

    # The source's right shoulder is uneven, so mirror the left half around the stamp's center
    xs = np.where(alpha.max(axis=0) > 200)[0]
    left, right = xs.min(), xs.max()
    center = (left + right) // 2
    tab_mask[:, center + 1 : right + 1] = tab_mask[:, center - (right - center) : center][:, ::-1]

    tab = Image.new("RGBA", source.size, (0, 0, 0, 255))
    tab.putalpha(Image.fromarray(tab_mask).filter(ImageFilter.GaussianBlur(0.8)))

    # Keep only the stamp itself (opaque, non-dark pixels), dropping the source's grey rim and white highlight
    luminance = pixels[..., :3].mean(axis=2)
    stamp_mask = np.where((alpha == 255) & (luminance >= 60), 255, 0).astype(np.uint8)
    stamp = source.copy()
    stamp.putalpha(Image.fromarray(stamp_mask).filter(ImageFilter.GaussianBlur(0.5)))
    tab.alpha_composite(stamp)
    return tab


def main():
    stripe = build_stripe_mask()
    divider = build_divider_mask()
    for name, color in COLORS.items():
        build_frame(color, stripe, divider).save(f"{OUTPUT_PATH}/{name}.png", optimize=True)
        print(f"Wrote {OUTPUT_PATH}/{name}.png")
    build_holo().save(f"{OUTPUT_PATH}/holo.png", optimize=True)
    print(f"Wrote {OUTPUT_PATH}/holo.png")


if __name__ == "__main__":
    main()
