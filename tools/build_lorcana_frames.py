"""
Rebuild the Lorcana showcase frames in `images/frames/the_one_set/showcase/lorcana/` (plus the mana cost pieces and the
rules text divider that go with them) from the 860x1200 blanks in
https://github.com/johnuberbacher/react-card-builder.

The blanks are upscaled 4x with a Real-ESRGAN anime network (flat, hard-edged art, so it keeps the paint shapes crisp)
and then reworked for Magic:
- the strength/willpower icons are lifted into their own `power_toughness/` pieces and painted out of the frame
- the lore column on the right of the text box is removed, and paper grain is added back
- the ink badge on the type bar gets the matching Magic symbol
- the corner cut out for the ink cost is closed; the medallion is its own piece, so cards without a cost don't get one
- the Floodborn blanks' brushed type bar and stained text box become the `legendary_crown/` pieces
- white, black and land are recolored from the amber, amethyst and steel art (multicolor is amber as is)

Not part of the render pipeline. Run from the repo root. `--source` is a folder with that repository's
`public/lorcana/cards/*.png` and `public/lorcana/icons/{inkable,divider}.png`; `--model` is an ONNX export of
RealESRGAN_x4plus_anime_6B (e.g. https://huggingface.co/RekluzLabs/realesrgan_anime6b.onnx). `--cache` keeps the
upscaled images between runs, since upscaling is nearly all of the run time (~5 minutes).

    python tools/build_lorcana_frames.py --source <folder> --model <file.onnx> --cache <folder>
"""

import argparse
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

OUTPUT_PATH = Path("images/frames/the_one_set/showcase/lorcana")
SYMBOLS_PATH = Path("images/mana_symbols")
DIVIDER_PATH = Path("images/other/lorcana_divider.png")
HOLO_SOURCE_PATH = Path("images/frames/showcase/frameless/holo")

CARD_SIZE = (2010, 2814)
SOURCE_SIZE = (860, 1200)
S = 4  # upscale factor; everything below is in source pixels times this

# Source geometry, in 860x1200 pixels
BAND_TOP = 520  # nothing but art above this line
STRIP_TOP, STRIP_BOTTOM = 758.5, 800
BOX_LEFT, BOX_RIGHT, BOX_BOTTOM = 34, 826, 1117
CORNER = 176  # size of the square cut out of the top-left corner for the ink cost
BADGE_CENTER, BADGE_RADIUS = (69, 780), 26.0

# Text box columns past LORE_LEFT (the lore column) are replaced by stretching the ones between these two
STRETCH_LEFT, LORE_LEFT = 150, 732

GRAIN = 2.2
INK_BLACK = (0, 0, 0)

# frame name: (source ink, luminance ramp, stain color of the legendary text box, badge symbol)
# A ramp maps the source art's luminance to new colors; None keeps the original colors.
FRAMES = {
    "white": (
        "amber",
        [
            (0, (20, 14, 8)),
            (62, (84, 70, 50)),
            (90, (104, 88, 64)),
            (112, (150, 132, 100)),
            (140, (205, 190, 156)),
            (165, (232, 221, 192)),
            (180, (240, 231, 206)),
            (225, (255, 251, 238)),
            (255, (255, 255, 250)),
        ],
        (238, 226, 196),
        "white",
    ),
    "blue": ("sapphire", None, None, "blue"),
    "black": (
        "amethyst",
        [
            (0, (0, 0, 0)),
            (40, (24, 20, 28)),
            (60, (40, 34, 45)),
            (75, (55, 47, 61)),
            (95, (80, 70, 87)),
            (140, (140, 131, 146)),
            (205, (214, 208, 218)),
            (255, (255, 255, 255)),
        ],
        (150, 136, 150),
        "black",
    ),
    "red": ("ruby", None, None, "red"),
    "green": ("emerald", None, None, "green"),
    "multicolor": ("amber", None, None, None),
    "colorless": ("steel", None, None, None),
    "land": (
        "steel",
        [
            (0, (8, 4, 0)),
            (60, (58, 40, 26)),
            (80, (78, 55, 37)),
            (110, (112, 81, 54)),
            (135, (139, 103, 70)),
            (165, (172, 134, 95)),
            (225, (240, 224, 198)),
            (255, (255, 250, 240)),
        ],
        (186, 150, 106),
        None,
    ),
}


################
# Upscaling    #
################


class Upscaler:
    """
    4x upscales images with an ONNX super-resolution network, caching the results on disk.
    """

    def __init__(self, model: Path, cache: Path):
        self.model = model
        self.cache = cache
        self.net = None
        cache.mkdir(parents=True, exist_ok=True)

    def __call__(self, image: np.ndarray, key: str, tile: int = 200, pad: int = 16) -> np.ndarray:
        path = self.cache / f"{key}.png"
        if path.exists():
            return cv2.imread(str(path)).astype(np.float32)

        if self.net is None:
            self.net = cv2.dnn.readNetFromONNX(str(self.model))
        height, width = image.shape[:2]
        result = np.zeros((height * S, width * S, 3), np.float32)
        padded = cv2.copyMakeBorder(image, pad, pad + tile, pad, pad + tile, cv2.BORDER_REFLECT_101)
        for y in range(0, height, tile):
            for x in range(0, width, tile):
                blob = cv2.dnn.blobFromImage(
                    padded[y : y + tile + 2 * pad, x : x + tile + 2 * pad], 1 / 255, swapRB=True
                )
                self.net.setInput(blob)
                out = self.net.forward()[0].transpose(1, 2, 0)[:, :, ::-1] * 255
                out = out[pad * S : (pad + tile) * S, pad * S : (pad + tile) * S]
                h, w = min(tile, height - y) * S, min(tile, width - x) * S
                result[y * S : y * S + h, x * S : x * S + w] = out[:h, :w]
        cv2.imwrite(str(path), np.clip(result, 0, 255).astype(np.uint8))
        return cv2.imread(str(path)).astype(np.float32)


def read(path: Path) -> np.ndarray:
    image = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if image is None:
        raise FileNotFoundError(path)
    return image


def bleed(image: np.ndarray, vertical_only: bool) -> np.ndarray:
    """
    Color of an RGBA image with the transparent pixels filled in, so the upscaler doesn't smear junk into edges.
    """

    color, alpha = image[:, :, :3].copy(), image[:, :, 3]
    if vertical_only:
        for x in range(color.shape[1]):
            first = int(np.argmax(alpha[:, x] > 60))
            color[:first, x] = color[first, x]
        return color
    return cv2.inpaint(color, (alpha < 60).astype(np.uint8), 5, cv2.INPAINT_TELEA)


################
# Image pieces #
################


def luminance(image: np.ndarray) -> np.ndarray:
    return image @ np.array([0.114, 0.587, 0.299], np.float32)


def recolor(image: np.ndarray, ramp: list | None) -> np.ndarray:
    """
    Map an image's luminance through a color ramp.
    """

    if ramp is None:
        return image
    values = luminance(image)
    stops = [stop for stop, _ in ramp]
    # ramps are RGB, images are BGR
    return np.dstack([np.interp(values, stops, [color[i] for _, color in ramp]) for i in (2, 1, 0)]).astype(np.float32)


def feather(mask: np.ndarray, grow: float = 0, blur: float = 1.2) -> np.ndarray:
    """
    Grow a boolean mask by some pixels and soften its edge. Returns 0-1 floats.
    """

    distance = cv2.distanceTransform((~mask).astype(np.uint8), cv2.DIST_L2, 5)
    return cv2.GaussianBlur((distance <= grow).astype(np.float32), (0, 0), blur)


def polygon_mask(shape: tuple[int, int], center: tuple[float, float], radius: float) -> np.ndarray:
    """
    Antialiased pointy-top hexagon, 0-1 floats.
    """

    angles = np.deg2rad(np.arange(6) * 60 - 90)
    points = np.stack([center[0] + radius * np.cos(angles), center[1] + radius * np.sin(angles)], 1)
    mask = np.zeros(shape, np.uint8)
    cv2.fillPoly(mask, [np.round(points * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    return mask.astype(np.float32) / 255


def blend(image: np.ndarray, color, alpha: np.ndarray) -> np.ndarray:
    return image * (1 - alpha[..., None]) + np.asarray(color, np.float32) * alpha[..., None]


def save(color: np.ndarray, alpha: np.ndarray, path: Path, size: tuple[int, int] = CARD_SIZE):
    """
    Downscale (alpha-premultiplied, so edges don't pick up hidden colors) and save an image.
    """

    alpha = np.clip(alpha, 0, 1).astype(np.float32)
    small_alpha = cv2.resize(alpha, size, interpolation=cv2.INTER_AREA)
    small = cv2.resize(color.astype(np.float32) * alpha[..., None], size, interpolation=cv2.INTER_AREA)
    small = small / np.maximum(small_alpha, 1e-4)[..., None]
    small[small_alpha < 1 / 255] = 0
    result = np.dstack([small[:, :, ::-1], small_alpha * 255])
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.clip(np.round(result), 0, 255).astype(np.uint8), "RGBA").save(path, optimize=True)
    print(path)


def full(image: np.ndarray, fill: float = 0) -> np.ndarray:
    """
    Pad an image that starts at BAND_TOP to the whole card.
    """

    pad = [(BAND_TOP * S, 0), (0, 0)] + [(0, 0)] * (image.ndim - 2)
    return np.pad(image, pad, constant_values=fill)


################
# Frame steps  #
################


def border_mask(source: Path, upscale: Upscaler) -> np.ndarray:
    """
    The rough-edged black card border, 0-1 floats over the whole card, with the ink cost corner closed.
    """

    image = read(source / "amber-character.png")
    alpha = image[:, :, 3].copy()
    dark = (luminance(image[:, :, :3].astype(np.float32)) < 40).astype(np.uint8) * 255
    height, width = alpha.shape
    # Below the art, the border is whatever is black near the edges (the inside is never that dark there)
    border = np.where(np.arange(height)[:, None] < BAND_TOP, alpha, np.minimum(alpha, dark))
    inside = np.zeros_like(border)
    inside[45 : BOX_BOTTOM - 8, BOX_LEFT + 10 : BOX_RIGHT - 10] = 1
    border[inside == 1] = 0
    border[:20], border[BOX_BOTTOM + 8 :], border[:, :20], border[:, -20:] = 255, 255, 255, 255

    # The lore column leaves a notch in the bottom edge; cover it with the stretch of edge next to it
    border[BOX_BOTTOM - 20 :, 736:772] = border[BOX_BOTTOM - 20 :, 700:736]

    # Close the corner by mirroring the edges next to it
    border[:45, 45:CORNER] = border[:45, CORNER : 2 * CORNER - 45][:, ::-1]
    border[45:CORNER, :45] = border[CORNER : 2 * CORNER - 45, :45][::-1]
    border[:45, :45] = np.maximum(border[:45, 90:45:-1], border[90:45:-1, :45])

    big = upscale(cv2.cvtColor(border, cv2.COLOR_GRAY2BGR), "border")[:, :, 0] / 255
    return np.clip((big - 0.25) * 2, 0, 1)


def icon_mask(amber: np.ndarray) -> np.ndarray:
    """
    Silhouette of the strength and willpower icons, found in the amber art, where they stand out the most.
    """

    region = np.zeros(amber.shape[:2], bool)
    region[int((620 - BAND_TOP) * S) : int((773 - BAND_TOP) * S), 602 * S : 824 * S] = True
    # Only the shield's tip hangs over the type bar, whose color is close to the icons'
    ys, xs = np.mgrid[0 : region.shape[0], 0 : region.shape[1]] / S
    ys += BAND_TOP
    region &= (ys < STRIP_TOP - 0.5) | (np.abs(xs - 771.6) < (768.5 - ys) * 1.15 + 1)
    outline = np.zeros_like(region)
    for bgr in ((27, 70, 143), (150, 224, 255), (160, 217, 255)):
        outline |= np.abs(amber - np.array(bgr, np.float32)).max(axis=2) < 32
    outline = cv2.morphologyEx((outline & region).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    contours, _ = cv2.findContours(outline, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    mask = np.zeros_like(outline)
    cv2.drawContours(mask, [c for c in contours if cv2.contourArea(c) > 20000], -1, 1, cv2.FILLED)
    return mask.astype(bool)


def paint_out(image: np.ndarray, hole: np.ndarray, valid: np.ndarray) -> np.ndarray:
    """
    Fill a hole with the piece of the same rows (possibly mirrored) that best continues the art around it.
    Rows are kept so the type bar's edges and the painted top edge still line up.
    """

    step = 4
    small, small_hole, small_valid = image[::step, ::step], hole[::step, ::step], valid[::step, ::step]
    ring = cv2.dilate(small_hole.astype(np.uint8), np.ones((13, 13), np.uint8)).astype(bool) & ~small_hole & small_valid
    ys, xs = np.nonzero(ring)
    hole_ys, hole_xs = np.nonzero(small_hole)
    width = small.shape[1]
    usable = small_valid & ~small_hole
    best = None
    for mirrored in (False, True):
        for shift in range(-width, 2 * width):

            def source_x(x):
                return shift - x if mirrored else x + shift

            sx, shx = source_x(xs), source_x(hole_xs)
            if min(sx.min(), shx.min()) < 0 or max(sx.max(), shx.max()) >= width:
                continue
            if not usable[hole_ys, shx].all():
                continue
            cost = np.abs(small[ys, xs] - small[ys, sx]).mean()
            if best is None or cost < best[0]:
                best = (cost, mirrored, shift)
    if best is None:
        raise ValueError("No clean stretch of frame is wide enough to cover the icons.")

    _, mirrored, shift = best
    columns = np.arange(image.shape[1])
    source = np.clip(shift * step - columns if mirrored else columns + shift * step, 0, image.shape[1] - 1)
    patch = image[:, source]

    # Spread the mismatch along the hole's edge smoothly into the patch (a cheap seamless clone)
    outside = (cv2.dilate(hole.astype(np.uint8), np.ones((25, 25), np.uint8)).astype(bool) & ~hole & valid).astype(
        np.float32
    )
    difference = cv2.resize((image - patch) * outside[..., None], None, fx=1 / step, fy=1 / step)
    weight = cv2.resize(outside, None, fx=1 / step, fy=1 / step)
    difference = cv2.GaussianBlur(difference, (0, 0), 14) / (cv2.GaussianBlur(weight, (0, 0), 14)[..., None] + 1e-3)
    difference = cv2.resize(difference, (image.shape[1], image.shape[0]))
    alpha = feather(hole, 2, 2)[..., None]
    return image * (1 - alpha) + (patch + 0.6 * difference) * alpha


def widen_text_box(image: np.ndarray, first_row: float) -> np.ndarray:
    """
    Remove the lore column by stretching the rest of the text box over it, from the given (source) row down.
    """

    row = int((first_row - BAND_TOP) * S)
    columns = np.arange(image.shape[1], dtype=np.float32)
    left, right, lore = STRETCH_LEFT * S, (BOX_RIGHT + 4) * S, LORE_LEFT * S
    source = np.where(columns < left, columns, left + (columns - left) * (lore - left) / (right - left))
    lines = np.arange(image.shape[0] - row, dtype=np.float32) + row
    map_x, map_y = np.meshgrid(source.astype(np.float32), lines)
    result = image.copy()
    result[row:] = cv2.remap(image, map_x, map_y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return result


def add_grain(image: np.ndarray, first_row: float) -> np.ndarray:
    """
    Give the text box back the paper grain that upscaling smooths out.
    """

    row = int((first_row - BAND_TOP) * S)
    height, width = image.shape[0] - row, image.shape[1]
    noise = np.random.default_rng(1).normal(size=(height // 2 + 1, width // 2 + 1)).astype(np.float32)
    noise = cv2.resize(cv2.GaussianBlur(noise, (0, 0), 1.0), (width, height), interpolation=cv2.INTER_CUBIC)
    result = image.copy()
    result[row:] += (noise / noise.std() * GRAIN)[..., None]
    return result


def symbol_glyph(name: str, height: int) -> np.ndarray:
    """
    The dark glyph of a mono-colored mana symbol without its disc, 0-1 floats.
    """

    symbol = Image.open(SYMBOLS_PATH / "mono" / f"{name}.png").convert("RGBA")
    pixels = np.asarray(symbol).astype(np.float32)
    values = pixels[:, :, :3] @ np.array([0.299, 0.587, 0.114], np.float32)
    disc = np.percentile(values[pixels[:, :, 3] > 200], 80)
    glyph = np.clip((disc - values) / (disc - values[pixels[:, :, 3] > 200].min()), 0, 1) * (pixels[:, :, 3] > 200)
    ys, xs = np.nonzero(glyph > 0.5)
    glyph = glyph[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]
    scale = height / max(glyph.shape)
    return cv2.resize(glyph, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)


def star_glyph(size: int) -> np.ndarray:
    """
    Lorcana's four-pointed lore diamond, for frames without a mana symbol of their own. 0-1 floats.
    """

    grid = (np.arange(size * 4) + 0.5) / (size * 2) - 1
    x, y = np.meshgrid(np.abs(grid), np.abs(grid))
    outer = (x / 0.72) ** 0.72 + y**0.72 <= 1
    inner = (x / 0.72) ** 0.9 + y**0.9 <= 0.36
    return cv2.resize((outer & ~inner).astype(np.float32), (size, size), interpolation=cv2.INTER_AREA)


def draw_badge(image: np.ndarray, symbol: str | None, ring, dark, light) -> np.ndarray:
    """
    Draw the hexagonal badge at the left end of the type bar over the source's ink badge.
    """

    center = (BADGE_CENTER[0] * S, (BADGE_CENTER[1] - BAND_TOP) * S)
    shape = image.shape[:2]
    if ring is not None:
        image = blend(image, ring, polygon_mask(shape, center, (BADGE_RADIUS + 0.8) * S))
    image = blend(image, dark, polygon_mask(shape, center, (BADGE_RADIUS - 2) * S))
    glyph = symbol_glyph(symbol, int(28 * S)) if symbol else star_glyph(int(36 * S))
    alpha = np.zeros(shape, np.float32)
    top, left = round(center[1] - glyph.shape[0] / 2), round(center[0] - glyph.shape[1] / 2)
    alpha[top : top + glyph.shape[0], left : left + glyph.shape[1]] = glyph
    return blend(image, light, alpha)


def build(source: Path, upscale: Upscaler):
    border = border_mask(source, upscale)
    card_edge = border[BAND_TOP * S :]
    rows = np.arange(card_edge.shape[0])[:, None] / S + BAND_TOP
    icons = None
    inks = {}
    for ink in ("amber", "amethyst", "emerald", "ruby", "sapphire", "steel"):
        normal = read(source / f"{ink}-character.png")[BAND_TOP:]
        flood = read(source / f"{ink}-character-floodborn.png")[BAND_TOP:]
        color = upscale(bleed(normal, True), f"{ink}")
        flood_color = upscale(bleed(flood, True), f"{ink}-floodborn")
        alpha = upscale(cv2.cvtColor(normal[:, :, 3], cv2.COLOR_GRAY2BGR), f"{ink}-alpha")[:, :, 0] / 255
        alpha = np.where(rows > 660, 1, alpha)
        if icons is None:
            icons = icon_mask(color)
        if ink == "amber":
            # The blank's palette left a pink patch in the top-left of the paint
            patch = color[: (665 - BAND_TOP) * S, : 600 * S]
            patch[:, :, 1] = np.maximum(patch[:, :, 1], patch[:, :, 2] * 0.66)
            patch[:, :, 0] = np.minimum(patch[:, :, 0], 24)
        inks[ink] = (color, alpha, flood_color)

    valid = np.zeros_like(icons)
    valid[:, (BOX_LEFT + 6) * S : (BOX_RIGHT - 5) * S] = True
    icon_alpha = feather(icons, 1, 1.0)
    # The sun's top point smears upward when the transparent art area above it is filled in, so paint that out too
    hole = cv2.dilate(icons.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
    tip = int(np.argmax(icons[:, 650 * S : 720 * S].any(axis=1)))
    tip_x = 650 * S + int(np.nonzero(icons[tip, 650 * S : 720 * S])[0].mean())
    hole[max(tip - 40 * S, 0) : tip + 8, tip_x - 5 * S : tip_x + 5 * S] = True

    for name, (ink, ramp, stain, symbol) in FRAMES.items():
        original, alpha, flood = inks[ink]

        # Frame
        band = recolor(original, ramp)
        painted = paint_out(np.where(rows[..., None] < STRIP_BOTTOM, band, 0), hole & (rows < STRIP_BOTTOM), valid)
        frame = np.where(rows[..., None] < STRIP_BOTTOM - 0.5, painted, original)
        frame = widen_text_box(frame, STRIP_BOTTOM - 0.5)
        frame = add_grain(frame, STRIP_BOTTOM + 1)

        # The badge takes the source badge's own colors
        x, y = int(BADGE_CENTER[0] * S), int((BADGE_CENTER[1] - BAND_TOP) * S)
        around = band[y - 14 * S : y + 14 * S, x - 14 * S : x + 14 * S].reshape(-1, 3)
        order = np.argsort(luminance(around))
        dark = np.median(around[order[: len(order) // 10]], axis=0)
        light = np.median(around[order[-len(order) // 10 :]], axis=0)
        if luminance(light) < 130:
            light = light + (255 - light) * 0.6
        ring = np.median(band[: int(200 * S), 60 * S : 500 * S].reshape(-1, 3), axis=0)
        frame = draw_badge(frame, symbol, ring, dark, light)

        shown = np.maximum(alpha, card_edge)
        save(
            full(blend(frame, INK_BLACK, card_edge)),
            np.maximum(full(shown), border),
            OUTPUT_PATH / f"{name}.png",
        )

        # Power/toughness icons
        save(full(band), full(icon_alpha * (1 - card_edge)), OUTPUT_PATH / "power_toughness" / f"{name}.png")

        # Legendary: the ink brushed over the type bar, and the stained text box below it
        middle = (STRIP_TOP + STRIP_BOTTOM) / 2
        if stain is not None:
            # Keep the stain's shape but not its color
            clean = np.maximum(widen_text_box(original, STRIP_BOTTOM + 6), 1)
            stained = widen_text_box(flood, middle)
            amount = np.clip(np.abs(stained / clean - 1).max(axis=2) * 2.2, 0, 1) * (luminance(stained) > 95)
            amount = cv2.GaussianBlur(amount.astype(np.float32), (0, 0), 6)
            tinted = blend(clean, stain[::-1], amount * 0.6)
            ink_shade = np.clip(luminance(stained) / np.maximum(luminance(clean), 1), 0, 1)
            brushed = np.clip((ink_shade - 0.25) / 0.45, 0, 1)
            box = np.where(rows[..., None] > STRIP_BOTTOM + 7, tinted * brushed[..., None], stained)
            # Right under the bar, use the brush alone over clean paper
            paper = clean[int((STRIP_BOTTOM + 8 - BAND_TOP) * S)][None]
            shade = np.clip((luminance(stained) / luminance(paper) - 0.2) / 0.5, 0, 1)
            box = np.where(rows[..., None] > STRIP_BOTTOM + 7, box, paper * shade[..., None])
        else:
            box = widen_text_box(flood, middle)
        box = add_grain(box, STRIP_BOTTOM + 10)

        ratio = (luminance(flood) + 4) / (luminance(original) + 4)
        brush = np.clip((0.8 - ratio) / 0.45, 0, 1) * (rows > STRIP_TOP - 25)
        brush = np.where((rows > STRIP_TOP + 1.5), 1, np.where(hole, 0, brush))
        crown = np.where(rows[..., None] > middle, box, 0)
        crown = np.where((rows[..., None] > middle) | (brush[..., None] > 0), crown, 0)
        crown = draw_badge(crown, symbol, None, INK_BLACK, np.maximum(light, ring))
        center = (BADGE_CENTER[0] * S, (BADGE_CENTER[1] - BAND_TOP) * S)
        brush = np.maximum(brush, polygon_mask(brush.shape, center, (BADGE_RADIUS + 1.5) * S))
        save(full(crown), full(brush * (1 - card_edge)), OUTPUT_PATH / "legendary_crown" / f"{name}.png")

    build_pieces(source, upscale)


def build_pieces(source: Path, upscale: Upscaler):
    """
    The mana cost medallion and small hexagon, the rules text divider, the holo stamps, and the color-mixing mask.
    """

    medallion = read(source / "inkable.png")[:200, :200]
    alpha = upscale(cv2.cvtColor(medallion[:, :, 3], cv2.COLOR_GRAY2BGR), "medallion-alpha")[:, :, 0] / 255
    alpha = np.clip((alpha - 0.3) * 2, 0, 1)
    color = upscale(bleed(medallion, False), "medallion")
    # Two flat colors: snap to them, so the leftover compression noise goes away
    gold = np.array((132, 187, 211), np.float32)
    mix = np.clip((luminance(color) / luminance(gold) - 0.2) / 0.6, 0, 1)
    # The crop's border is part of the frame already, so only keep the medallion itself and the brush marks around it
    ys, xs = np.mgrid[0 : 200 * S, 0 : 200 * S] / S
    near = np.clip(82 - np.hypot(xs - 86, ys - 92), 0, 1)
    canvas = np.zeros((SOURCE_SIZE[1] * S, SOURCE_SIZE[0] * S, 3), np.float32)
    canvas_alpha = np.zeros(canvas.shape[:2], np.float32)
    canvas[: 200 * S, : 200 * S] = gold * mix[..., None]
    canvas_alpha[: 200 * S, : 200 * S] = alpha * near
    save(canvas, canvas_alpha, OUTPUT_PATH / "mana_cost" / "medallion.png")

    size, scale = 150, 4
    shape, center = (size * scale, size * scale), (size * scale / 2, size * scale / 2)
    outer, ring, inner = (polygon_mask(shape, center, radius * scale) for radius in (75, 68, 60))
    hexagon = np.zeros((*shape, 3), np.float32)
    hexagon = blend(blend(hexagon, gold, ring), INK_BLACK, inner)
    save(hexagon, outer, OUTPUT_PATH / "mana_cost" / "hexagon.png", (size, size))

    # Kept at the height it's drawn at, since the renderer only stretches dividers sideways
    divider = read(source / "divider.png")
    line = cv2.resize(divider[:, :, 3].astype(np.float32) / 255, (6840, 184), interpolation=cv2.INTER_CUBIC)
    save(np.full((*line.shape, 3), (28, 46, 74), np.float32), line, DIVIDER_PATH, (1710, 46))

    for name in ("round", "triangle"):
        path = OUTPUT_PATH / "holo" / f"{name}.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((HOLO_SOURCE_PATH / f"{name}.png").read_bytes())
        print(path)

    # Left half with a soft vertical edge, like the ink blend on Lorcana's dual-ink cards
    x = np.linspace(0, 1, CARD_SIZE[0], dtype=np.float32)
    fade = np.clip((0.56 - x) / 0.12, 0, 1)
    fade = fade * fade * (3 - 2 * fade)
    half = np.tile(fade, (CARD_SIZE[1], 1))
    save(np.zeros((*half.shape, 3), np.float32), half, OUTPUT_PATH / "mask" / "left_half.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--source", type=Path, required=True, help="Folder with the source blanks and icons.")
    parser.add_argument("--model", type=Path, required=True, help="Real-ESRGAN anime 6B ONNX file.")
    parser.add_argument("--cache", type=Path, required=True, help="Folder to keep upscaled images in.")
    args = parser.parse_args()
    build(args.source, Upscaler(args.model, args.cache))
