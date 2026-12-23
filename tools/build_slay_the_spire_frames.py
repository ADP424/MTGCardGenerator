"""
Build the Slay the Spire showcase frames (2010x2814) in `images/frames/the_one_set/showcase/slay_the_spire/` from the
Slay the Spire 2 card parts in its `original/` folder (see `original/GUIDE.md`).

Output:
- `<shape>/<color>.png`: the card body (text panel and beveled rim) in each Magic color, on a black border. The shapes
  are the game's `attack` (V-shaped art window), `skill` (square), `power` (rounded) and `quest` (a stone frame).
- `<shape>/trim/<rarity>.png`: the title banner and (except on `quest`, whose stone rim frames the art itself) the art
  border, in each rarity's trim color.
- `transform/front.png`, `transform/back.png`: a transform badge (Magic's up or down arrow on a medallion) for the
  top-right corner of a transforming card's two faces; `transform/sun_moon/front.png` and `back.png` are a sun and a
  moon instead. Every shape's rim corner is in the same place, so these fit all of them.
- `power_toughness/<rarity>.png`: a power/toughness plaque over the text panel's bottom-right corner.
- `type_plaque/<rarity>.png`: a type plaque (not a frame), which the card model stretches to fit the type line.

How the edges are kept neat:
- Colors and texture come from the 4x upscales, scaled down to the canvas (so they are sharp, not blurry).
- Shapes come from the game's own pixels: the native alpha is scaled up smoothly and every edge is snapped to a crisp,
  anti-aliased step, which removes the upscaler's wobble and halos while keeping soft areas (like inner shadows) soft.
- Colors are extended a few pixels past each part's edge, so the snapped edges never show a fringe.
- The art border's painted drop shadow, which upscales into blotches, is redrawn as a smooth shadow.
- The type plaque, a flat shape in the game, is redrawn from rounded rectangles so it can be stretched to any width.
- The transform badges aren't in the game; they're drawn from circles (and Magic's rounded arrows) in the title's cream
  and outline colors.

Colors use the game's own recolor shader (`tools/recolor_slay_the_spire.py`) with the numbers in `GUIDE.md`. The stone
quest frame is gray, so it is tinted instead: its shades are mapped onto the rim tones of the same color.

Not part of the render pipeline. Run from the repo root:
    python tools/build_slay_the_spire_frames.py

Note:
    100% AI-Generated
"""

import os

import cv2
import numpy as np
from PIL import Image
from recolor_slay_the_spire import color_matrix

ROOT = "images/frames/the_one_set/showcase/slay_the_spire"
NATIVE = f"{ROOT}/original/native"
UPSCALED = f"{ROOT}/original/upscaled_4x"
UPSCALE = 4

CANVAS = (2010, 2814)

# Canvas pixels per native pixel, and where the native frame's top-left corner sits on the canvas. This is the layout
# in GUIDE.md: it leaves room for the banner's tails at the sides and the collector info at the bottom.
K = 2.905
ORIGIN = (136, 110)

# Where each part sits, in native pixels from the frame's top-left corner, and its scale relative to the frame's
# (the game's scene stretches the banner slightly)
BORDER_POSITION = (23.5, 94)
BANNER_POSITION, BANNER_SCALE = (-26, 8), (654 / 655, 166 / 170)
PLAQUE_CENTER = (299, 462)

SHAPES = ("attack", "skill", "power", "quest")
BORDERED_SHAPES = ("attack", "skill", "power")

# Recolor shader numbers (hue, saturation, value) for the rim and the panel, from GUIDE.md. Artifact isn't in the game:
# it's a cool steel gray, kept apart from colorless's neutral gray.
FRAME_COLORS = {
    "white": ((0.11, 0.17, 2.2), (0.11, 0.3, 1.3)),
    "blue": ((0.55, 0.9, 1.0), (0.55, 0.9, 1.0)),
    "black": ((0.85, 0.05, 0.55), (0.85, 0.05, 0.55)),
    "red": ((0.01, 1.0, 1.12), (0.025, 0.85, 1.0)),
    "green": ((0.32, 0.45, 1.2), (0.32, 0.45, 1.2)),
    "multicolor": ((0.145, 1.2, 1.65), (0.145, 0.9, 1.2)),
    "colorless": ((1.0, 0.0, 1.2), (1.0, 0.0, 1.2)),
    "artifact": ((0.6, 0.16, 1.3), (0.6, 0.12, 1.05)),
    "land": ((0.07, 0.5, 0.85), (0.07, 0.5, 0.85)),
}

# Trim (banner, art border, plaque) by rarity, from the game's banner materials. "lato" is the game's Curse purple.
TRIM_COLORS = {
    "common": (1.0, 0.0, 0.85),
    "uncommon": (1.0, 1.0, 1.0),
    "rare": (0.563, 1.198, 1.14),
    "mythic": (0.515, 1.727, 0.9),
    "lato": (0.27, 1.1, 0.9),
}

# The red rim's own tones (darkest to lightest), sampled from the native frame. The stone quest frame's shades are
# mapped onto these after they're recolored, so a quest frame matches the other shapes of its color.
RIM_TONES = ((40, 10, 14), (127, 35, 41), (151, 44, 50), (166, 56, 62), (198, 76, 83))
STONE_TONE_PERCENTILES = (1, 20, 50, 80, 99.5)
PANEL_TONE = (68, 55, 54)  # the red frame's text panel

# The native type plaque, in native pixels: face (with its darker lip below it), lip height and corner radius
PLAQUE_FACE = (115 - 8, 67 - 7)
PLAQUE_LIP = 8
PLAQUE_RADIUS = 7
PLAQUE_COLORS = {
    "face": (118, 215, 221),
    "highlight": (133, 230, 236),
    "lip": (46, 143, 149),
    "lip_line": (125, 222, 228),
    "edge": (1, 72, 76),
}
PLAQUE_MARGIN = 12  # native pixels of room around the face for the shadow

# The power/toughness plaque's face on the canvas: right edge, top and width (it fits "10/10" in the card model's font;
# see POWER_TOUGHNESS_* in src/model/the_one_set/showcase/SlayTheSpire.py)
POWER_TOUGHNESS_RIGHT, POWER_TOUGHNESS_TOP, POWER_TOUGHNESS_WIDTH = 1752, 2318, 372

# The transform badge: center on the canvas (over the rim's top-right corner, mirroring the mana cost orb) and radius,
# in canvas pixels
TRANSFORM_CENTER = (1782, 205)
TRANSFORM_RADIUS = 112
BADGE_COLORS = {
    "outline": (77, 75, 64),  # the title's outline
    "ring": (255, 246, 226),  # the title's cream
    "ring_shade": (205, 192, 165),
    "face": (56, 48, 46),
    "icon": (255, 246, 226),
}


# ---------------------------------------------------------------------------------------------------------------------
# Image helpers. Images are float32 arrays in [0, 1], RGBA with straight (not premultiplied) alpha.
# ---------------------------------------------------------------------------------------------------------------------


def load(path: str) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGBA")).astype(np.float32) / 255


def to_image(array: np.ndarray) -> Image.Image:
    return Image.fromarray((array.clip(0, 1) * 255).round().astype(np.uint8), "RGBA")


def smoothstep(edge0: float, edge1, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - edge0) / np.maximum(edge1 - edge0, 1e-6), 0, 1)
    return t * t * (3 - 2 * t)


def disk(radius: int) -> np.ndarray:
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * radius + 1, 2 * radius + 1))


def resize_premultiplied(image: np.ndarray, size: tuple[int, int], interpolation: int) -> np.ndarray:
    """
    Resize with premultiplied alpha, so transparent pixels' colors don't bleed into the visible ones.
    """

    premultiplied = image.copy()
    premultiplied[..., :3] *= premultiplied[..., 3:]
    result = cv2.resize(premultiplied, size, interpolation=interpolation)
    result[..., 3] = result[..., 3].clip(0, 1)
    alpha = result[..., 3:]
    result[..., :3] = np.where(alpha > 1e-4, result[..., :3] / np.maximum(alpha, 1e-4), 0).clip(0, 1)
    return result


def snap_edges(alpha: np.ndarray, radius: int, threshold: float = 0.06, softness: float = 0.2) -> np.ndarray:
    """
    Turn every blurry edge into a crisp, anti-aliased step at its midpoint (a soft toggle-mapping filter).

    Each pixel is pushed toward the darkest or the lightest value within `radius`, whichever it's closer to. Only
    edges with more than `threshold` of contrast are snapped, so gentle gradients (soft shadows) are left alone, and
    an edge between opaque and half-transparent stays at that half-transparent level.
    """

    low = cv2.erode(alpha, disk(radius))
    high = cv2.dilate(alpha, disk(radius))
    contrast = high - low
    position = (alpha - low) / np.maximum(contrast, 1e-6)
    snapped = low + contrast * smoothstep(0.5 - softness, 0.5 + softness, position)
    weight = smoothstep(threshold, 2 * threshold, contrast)
    return alpha * (1 - weight) + snapped * weight


def extend_colors(rgb: np.ndarray, confidence: np.ndarray) -> np.ndarray:
    """
    Replace the colors of (nearly) transparent pixels with those of the nearest visible ones, so an edge that moves
    outward a little never reveals a fringe.
    """

    result = rgb.copy()
    filled = confidence.copy()
    for sigma in (1.5, 4, 12):
        numerator = cv2.GaussianBlur(rgb * confidence[..., None], (0, 0), sigma)
        denominator = cv2.GaussianBlur(confidence, (0, 0), sigma)
        spread = numerator / np.maximum(denominator, 1e-6)[..., None]
        weight = (1 - filled)[..., None] * (denominator > 1e-3)[..., None]
        result = result * (1 - weight) + spread * weight
        filled = np.maximum(filled, (denominator > 1e-3).astype(np.float32))
    return result


def recolor(rgba: np.ndarray, hsv: tuple[float, float, float]) -> np.ndarray:
    """
    The game's HSV shader (see `tools/recolor_slay_the_spire.py`).
    """

    result = rgba.copy()
    result[..., :3] = (rgba[..., :3] @ color_matrix(*hsv).T.astype(np.float32)).clip(0, 1)
    return result


def luminance(rgb: np.ndarray) -> np.ndarray:
    return rgb[..., 0] * 0.2989 + rgb[..., 1] * 0.5870 + rgb[..., 2] * 0.1140


def recolor_tone(color: tuple[int, int, int], hsv: tuple[float, float, float]) -> np.ndarray:
    return (np.array(color, np.float32) / 255 @ color_matrix(*hsv).T).clip(0, 1)


class Layer:
    """
    A part of the card on the canvas: an RGBA array and the canvas position of its top-left corner.
    """

    def __init__(self, image: np.ndarray, x: int, y: int):
        self.image, self.x, self.y = image, x, y

    def recolored(self, hsv: tuple[float, float, float]) -> "Layer":
        return Layer(recolor(self.image, hsv), self.x, self.y)

    def paste_on(self, canvas: Image.Image):
        canvas.alpha_composite(to_image(self.image), (self.x, self.y))


def place(position: tuple[float, float], scale: tuple[float, float] = (1, 1)) -> tuple[int, int, float, float]:
    """
    Canvas position and canvas-pixels-per-native-pixel of a part at `position` (native pixels from the frame's corner).
    """

    return round(ORIGIN[0] + position[0] * K), round(ORIGIN[1] + position[1] * K), K * scale[0], K * scale[1]


def build_part(name: str, position=(0, 0), scale=(1, 1), solid_only: bool = False) -> Layer:
    """
    Scale a card part onto the canvas with clean edges: the upscale's colors and the native image's snapped shape.

    Parameters
    ----------
    name: str
        The part's path under `native/` and `upscaled_4x/`, without the extension.

    position, scale:
        Where the part goes (see `place`).

    solid_only: bool, default: False
        Drop the part's painted (pure black, half-transparent) shadow, so it can be redrawn.
    """

    native = load(f"{NATIVE}/{name}.png")
    upscaled = load(f"{UPSCALED}/{name}.png")
    x, y, scale_x, scale_y = place(position, scale)
    size = (round(native.shape[1] * scale_x), round(native.shape[0] * scale_y))

    color = resize_premultiplied(upscaled, size, cv2.INTER_AREA)
    confidence = smoothstep(0.05, 0.25, color[..., 3])
    rgb = extend_colors(color[..., :3], confidence)

    alpha = native[..., 3]
    if solid_only:
        # A shadow pixel is black; an edge pixel of the part blends the part's color over the shadow
        alpha = alpha * smoothstep(0.04, 0.2, native[..., :3].max(axis=2))
    alpha = cv2.resize(alpha, size, interpolation=cv2.INTER_CUBIC).clip(0, 1)
    alpha = cv2.GaussianBlur(alpha, (0, 0), 0.3 * K)
    alpha = snap_edges(alpha, int(np.ceil(1.2 * K)))

    return Layer(np.dstack([rgb, alpha]), x, y)


def drop_shadow(layer: Layer, offset: float, blur: float, opacity: float, spread_blur: float, spread_opacity: float):
    """
    Redraw a painted drop shadow under a layer: one shadow cast downward plus a faint one all around it.
    Sizes are in native pixels. Returns a new, larger layer.
    """

    pad = int(np.ceil((offset + 3 * max(blur, spread_blur)) * K))
    height, width = layer.image.shape[:2]
    alpha = np.zeros((height + 2 * pad, width + 2 * pad), np.float32)
    alpha[pad : pad + height, pad : pad + width] = layer.image[..., 3]

    cast = np.roll(alpha, round(offset * K), axis=0)
    shadow = np.maximum(
        cv2.GaussianBlur(cast, (0, 0), blur * K) * opacity,
        cv2.GaussianBlur(alpha, (0, 0), spread_blur * K) * spread_opacity,
    )

    result = np.zeros((height + 2 * pad, width + 2 * pad, 4), np.float32)
    result[..., 3] = shadow
    result[pad : pad + height, pad : pad + width] = composite(
        result[pad : pad + height, pad : pad + width], layer.image
    )
    return Layer(result, layer.x - pad, layer.y - pad)


def composite(bottom: np.ndarray, top: np.ndarray) -> np.ndarray:
    """
    `top` over `bottom` (straight alpha arrays of the same size).
    """

    top_alpha, bottom_alpha = top[..., 3:], bottom[..., 3:]
    alpha = top_alpha + bottom_alpha * (1 - top_alpha)
    rgb = top[..., :3] * top_alpha + bottom[..., :3] * bottom_alpha * (1 - top_alpha)
    rgb = np.where(alpha > 1e-6, rgb / np.maximum(alpha, 1e-6), 0)
    return np.dstack([rgb, alpha[..., 0]])


def black_border(rim: Layer) -> Image.Image:
    """
    Opaque black everywhere outside the rim's outer edge (the card's black border), on a transparent canvas.
    """

    canvas_alpha = np.zeros((CANVAS[1], CANVAS[0]), np.float32)
    height, width = rim.image.shape[:2]
    canvas_alpha[rim.y : rim.y + height, rim.x : rim.x + width] = rim.image[..., 3]

    # Everything connected to the canvas corner without crossing the rim is outside
    outside = (canvas_alpha < 0.5).astype(np.uint8)
    mask = np.zeros((CANVAS[1] + 2, CANVAS[0] + 2), np.uint8)
    cv2.floodFill(outside, mask, (0, 0), 2)
    border = (outside == 2).astype(np.uint8)
    # Reach under the rim's anti-aliased edge, so no seam shows between the two
    border = cv2.dilate(border, disk(3)).astype(np.float32)

    black = np.zeros((CANVAS[1], CANVAS[0], 4), np.float32)
    black[..., 3] = border
    return to_image(black)


def tint_stone(layer: Layer, tones: np.ndarray) -> Layer:
    """
    Map the stone's shades (by luminance percentile) onto a dark-to-light list of tones, keeping its texture.
    """

    rgb, alpha = layer.image[..., :3], layer.image[..., 3]
    value = luminance(rgb)
    stops = np.percentile(value[alpha > 0.9], STONE_TONE_PERCENTILES).astype(np.float32)
    stops = np.maximum.accumulate(stops + np.arange(len(stops), dtype=np.float32) * 1e-4)
    tinted = np.dstack([np.interp(value, stops, tones[:, channel]) for channel in range(3)]).astype(np.float32)
    return Layer(np.dstack([tinted, alpha]), layer.x, layer.y)


def tint_panel(layer: Layer, tone: np.ndarray) -> Layer:
    """
    Recolor a panel to a tone, scaling each pixel by its brightness relative to the panel's typical brightness.
    """

    rgb, alpha = layer.image[..., :3], layer.image[..., 3]
    value = luminance(rgb)
    relative = value / max(float(np.median(value[alpha > 0.9])), 1e-3)
    return Layer(np.dstack([(tone[None, None, :] * relative[..., None]).clip(0, 1), alpha]), layer.x, layer.y)


def rounded_rect_mask(
    size: tuple[int, int], box: tuple[float, float, float, float], radius: float, supersample: int = 4
) -> np.ndarray:
    """
    An anti-aliased mask (height x width) of a rounded rectangle `box` = (left, top, right, bottom).
    """

    width, height = size
    ys, xs = np.mgrid[0 : height * supersample, 0 : width * supersample].astype(np.float32)
    xs, ys = (xs + 0.5) / supersample, (ys + 0.5) / supersample
    left, top, right, bottom = box
    dx = np.maximum(np.maximum(left + radius - xs, xs - (right - radius)), 0)
    dy = np.maximum(np.maximum(top + radius - ys, ys - (bottom - radius)), 0)
    inside = (np.hypot(dx, dy) <= radius) & (xs >= left) & (xs <= right) & (ys >= top) & (ys <= bottom)
    return cv2.resize(inside.astype(np.float32), size, interpolation=cv2.INTER_AREA)


def build_plaque(face_width: float = PLAQUE_FACE[0] * K) -> np.ndarray:
    """
    The type plaque in the game's cyan: a rounded face with a light inner edge, a darker lip below it, and a soft
    shadow. It's flat along its length, so the card model can stretch its middle column to any width. `face_width` is
    in canvas pixels; the face starts `PLAQUE_MARGIN * K` in from the left and the top.
    """

    margin = PLAQUE_MARGIN * K
    face_height = PLAQUE_FACE[1] * K
    size = (round(face_width + 2 * margin), round(face_height + 2 * margin))
    box = (margin, margin, margin + face_width, margin + face_height)
    radius = PLAQUE_RADIUS * K
    lip = PLAQUE_LIP * K
    line = 1.2 * K

    body = rounded_rect_mask(size, box, radius)
    top = rounded_rect_mask(size, (box[0], box[1], box[2], box[3] - lip), radius)
    face = rounded_rect_mask(size, (box[0] + line, box[1] + line, box[2] - line, box[3] - lip), radius - line)
    # The game darkens only the bottom of the lip
    edge = body - rounded_rect_mask(size, (box[0], box[1], box[2], box[3] - 0.7 * line), radius)
    lip_line = np.clip(top - rounded_rect_mask(size, (box[0], box[1], box[2], box[3] - lip - line), radius), 0, 1)

    def solid(color):
        return np.broadcast_to(np.array(color, np.float32) / 255, (size[1], size[0], 3))

    rgb = solid(PLAQUE_COLORS["lip"])
    for mask, color in (
        (top, PLAQUE_COLORS["highlight"]),
        (face, PLAQUE_COLORS["face"]),
        (lip_line * (1 - face), PLAQUE_COLORS["lip_line"]),
        (np.clip(edge, 0, 1), PLAQUE_COLORS["edge"]),
    ):
        rgb = rgb * (1 - mask[..., None]) + solid(color) * mask[..., None]

    plaque = np.dstack([rgb, body])
    shadow = np.zeros_like(plaque)
    cast = np.roll(body, round(2 * K), axis=0)
    shadow[..., 3] = np.maximum(
        cv2.GaussianBlur(cast, (0, 0), 2.5 * K) * 0.55, cv2.GaussianBlur(body, (0, 0), 2 * K) * 0.3
    )
    return composite(shadow, plaque)


def supersampled_mask(size: int, draw, supersample: int = 4) -> np.ndarray:
    """
    An anti-aliased square mask, drawn by `draw(canvas, scale)` with OpenCV on a canvas `supersample` times larger.
    """

    canvas = np.zeros((size * supersample, size * supersample), np.uint8)
    draw(canvas, supersample)
    return cv2.resize(canvas.astype(np.float32) / 255, (size, size), interpolation=cv2.INTER_AREA)


def circle_mask(size: int, center: tuple[float, float], radius: float) -> np.ndarray:
    return supersampled_mask(
        size, lambda c, s: cv2.circle(c, (round(center[0] * s), round(center[1] * s)), round(radius * s), 255, -1)
    )


def sun_mask(size: int, radius: float) -> np.ndarray:
    """
    A sun (a disk with eight pointed rays) of `radius`, centered in a square of `size`.
    """

    middle = size / 2

    def draw(canvas, scale):
        cv2.circle(canvas, (round(middle * scale),) * 2, round(0.46 * radius * scale), 255, -1)
        for ray in range(8):
            angle = ray * np.pi / 4 - np.pi / 2
            direction = np.array([np.cos(angle), np.sin(angle)])
            side = np.array([-direction[1], direction[0]])
            base, half_width = 0.58 * radius, 0.17 * radius
            points = [
                middle + direction * base + side * half_width,
                middle + direction * radius,
                middle + direction * base - side * half_width,
            ]
            cv2.fillPoly(canvas, [np.round(np.array(points) * scale).astype(np.int32)], 255)

    return supersampled_mask(size, draw)


def moon_mask(size: int, radius: float) -> np.ndarray:
    """
    A crescent moon of `radius`, opening to the upper right, centered in a square of `size`.
    """

    middle = size / 2
    outer = circle_mask(size, (middle, middle), radius)
    inner = circle_mask(size, (middle + 0.42 * radius, middle - 0.3 * radius), 0.86 * radius)
    return np.clip(outer - inner, 0, 1)


def arrow_mask(size: int, radius: float, up: bool, rounding: float) -> np.ndarray:
    """
    Magic's transform arrow: an equilateral triangle with rounded corners, pointing up or down, whose corners are
    `radius` from its center (the center of a square of `size`).
    """

    middle = size / 2
    inset = radius - 2 * rounding  # the corners' circles are `rounding` in from the corners, along the bisectors
    angles = np.radians([-90, 30, 150] if up else [90, -30, -150])
    corners = np.stack([middle + inset * np.cos(angles), middle + inset * np.sin(angles)], axis=1)

    def draw(canvas, scale):
        points = np.round(corners * scale).astype(np.int32)
        thickness = round(rounding * scale)
        cv2.fillPoly(canvas, [points], 255)
        cv2.polylines(canvas, [points], True, 255, 2 * thickness, lineType=cv2.LINE_8)
        for point in points:
            cv2.circle(canvas, tuple(int(v) for v in point), thickness, 255, -1)

    return supersampled_mask(size, draw)


def build_badge(icon: str) -> np.ndarray:
    """
    The transform badge: a cream ring with a dark outline around a dark face, with a cream icon ("up" or "down" arrow,
    "sun" or "moon"), and a soft shadow. Returns a square RGBA array centered on the badge.
    """

    radius = TRANSFORM_RADIUS
    size = int(2 * radius + 60)
    middle = size / 2

    outline = circle_mask(size, (middle, middle), radius)
    ring = circle_mask(size, (middle, middle), radius - 7)
    face = circle_mask(size, (middle, middle), radius - 27)
    face_line = circle_mask(size, (middle, middle), radius - 22) - face
    face_radius = radius - 27
    shape = {
        "up": lambda: arrow_mask(size, 0.66 * face_radius, True, 0.08 * face_radius),
        "down": lambda: arrow_mask(size, 0.66 * face_radius, False, 0.08 * face_radius),
        "sun": lambda: sun_mask(size, 0.62 * face_radius),
        "moon": lambda: moon_mask(size, 0.58 * face_radius),
    }[icon]()

    def solid(color):
        return np.broadcast_to(np.array(color, np.float32) / 255, (size, size, 3))

    # The ring is lit from above
    light = smoothstep(middle + radius, middle - radius, np.arange(size, dtype=np.float32))[:, None, None]
    ring_color = solid(BADGE_COLORS["ring_shade"]) * (1 - light) + solid(BADGE_COLORS["ring"]) * light

    rgb = solid(BADGE_COLORS["outline"])
    for mask, color in (
        (ring, ring_color),
        (face_line, solid(BADGE_COLORS["outline"])),
        (face, solid(BADGE_COLORS["face"])),
        (shape * face, solid(BADGE_COLORS["icon"])),
    ):
        rgb = rgb * (1 - mask[..., None]) + color * mask[..., None]

    badge = np.dstack([rgb, outline])
    shadow = np.zeros_like(badge)
    cast = np.roll(outline, 8, axis=0)
    shadow[..., 3] = np.maximum(cv2.GaussianBlur(cast, (0, 0), 7) * 0.55, cv2.GaussianBlur(outline, (0, 0), 6) * 0.3)
    return composite(shadow, badge)


def save(image: Image.Image, path: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    image.save(path)
    print(f"Wrote {path}")


def main():
    # Card bodies
    for shape in SHAPES:
        rim = build_part(f"frame/{shape}_rim")
        panel = build_part(f"frame/{shape}_panel")
        border = black_border(rim)

        if shape == "quest":
            stone_rim, stone_panel = rim, panel

        for color, (rim_hsv, panel_hsv) in FRAME_COLORS.items():
            if shape == "quest":
                tones = np.array([recolor_tone(tone, rim_hsv) for tone in RIM_TONES], np.float32)
                tones[0] = tones[1] * 0.35  # the cracks and outline stay dark
                colored_rim = tint_stone(stone_rim, tones)
                colored_panel = tint_panel(stone_panel, recolor_tone(PANEL_TONE, panel_hsv))
            else:
                colored_rim, colored_panel = rim.recolored(rim_hsv), panel.recolored(panel_hsv)

            canvas = border.copy()
            colored_panel.paste_on(canvas)
            colored_rim.paste_on(canvas)
            save(canvas, f"{ROOT}/{shape}/{color}.png")

    # Trims
    banner = build_part("banner/banner", BANNER_POSITION, BANNER_SCALE)
    for shape in SHAPES:
        parts = [banner]
        if shape in BORDERED_SHAPES:
            border = build_part(f"portrait_border/{shape}", BORDER_POSITION, solid_only=True)
            parts.insert(0, drop_shadow(border, offset=16, blur=3, opacity=0.36, spread_blur=2.5, spread_opacity=0.22))

        for rarity, hsv in TRIM_COLORS.items():
            canvas = Image.new("RGBA", CANVAS)
            for part in parts:
                # Recolor only the part itself; the shadow is black and stays black
                part.recolored(hsv).paste_on(canvas)
            save(canvas, f"{ROOT}/{shape}/trim/{rarity}.png")

    # Transform badges
    for icon, path in (
        ("up", "transform/front"),
        ("down", "transform/back"),
        ("sun", "transform/sun_moon/front"),
        ("moon", "transform/sun_moon/back"),
    ):
        badge = build_badge(icon)
        canvas = Image.new("RGBA", CANVAS)
        canvas.alpha_composite(
            to_image(badge),
            (round(TRANSFORM_CENTER[0] - badge.shape[1] / 2), round(TRANSFORM_CENTER[1] - badge.shape[0] / 2)),
        )
        save(canvas, f"{ROOT}/{path}.png")

    # Type plaques (stretched by the card model) and power/toughness plaques (frames)
    type_plaque = build_plaque()
    power_toughness_plaque = build_plaque(POWER_TOUGHNESS_WIDTH)
    margin = PLAQUE_MARGIN * K
    for rarity, hsv in TRIM_COLORS.items():
        save(to_image(recolor(type_plaque, hsv)), f"{ROOT}/type_plaque/{rarity}.png")
        canvas = Image.new("RGBA", CANVAS)
        canvas.alpha_composite(
            to_image(recolor(power_toughness_plaque, hsv)),
            (round(POWER_TOUGHNESS_RIGHT - POWER_TOUGHNESS_WIDTH - margin), round(POWER_TOUGHNESS_TOP - margin)),
        )
        save(canvas, f"{ROOT}/power_toughness/{rarity}.png")


if __name__ == "__main__":
    main()
