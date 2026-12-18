"""
Generate the Burning Revelations mana symbols into `images/mana_symbols/showcase/burning_revelations/`.

Usage (from the repo root):
    python tools/build_burning_revelations_mana_symbols.py

Note:
    100% AI-Generated
"""

import math
import os
import random

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SYMBOLS = os.path.join(ROOT, "images", "mana_symbols")
OUTPUT = os.path.join(SYMBOLS, "showcase", "burning_revelations")
FONT = os.path.join(ROOT, "fonts", "burning_revelations", "burning_revelations.ttf")

SIZE = 512
SUPERSAMPLE = 2
S = SIZE * SUPERSAMPLE

INK = (158, 38, 52)
FILLS = {
    "white": (250, 240, 178),
    "blue": (176, 215, 238),
    "black": (204, 194, 214),
    "red": (246, 162, 160),
    "green": (190, 224, 182),
    "colorless": (218, 210, 208),
    "generic": (200, 207, 236),
}
ICONS = {
    "white": "mono/white.png",
    "blue": "mono/blue.png",
    "black": "mono/black.png",
    "red": "mono/red.png",
    "green": "mono/green.png",
    "colorless": "mono/colorless.png",
}
HYBRIDS = [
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
]

RING_RADIUS = 0.43 * S
RING_WIDTH = 0.075 * S


def wobbly_polygon(radius: float, rng: random.Random, amount: float = 0.012) -> list[tuple[float, float]]:
    """
    A closed, slightly irregular circle around the center, like a hand-drawn ring.
    """

    phases = [rng.uniform(0, 2 * math.pi) for _ in range(3)]
    cx, cy = S / 2 + rng.uniform(-0.005, 0.005) * S, S / 2 + rng.uniform(-0.005, 0.005) * S
    points = []
    for i in range(360):
        t = math.radians(i)
        r = radius * (
            1
            + amount * math.sin(2 * t + phases[0])
            + amount * 0.7 * math.sin(3 * t + phases[1])
            + amount * 0.4 * math.sin(5 * t + phases[2])
        )
        points.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return points


def hand_warp(mask: np.ndarray, rng: random.Random, amplitude: float = 0.006) -> np.ndarray:
    """
    Displace a mask with a smooth random field so straight machine edges wobble like ink.
    """

    h, w = mask.shape
    grid = 6
    fields = []
    for _ in range(2):
        coarse = np.array([[rng.uniform(-1, 1) for _ in range(grid)] for _ in range(grid)], np.float32)
        fields.append(cv2.resize(coarse, (w, h), interpolation=cv2.INTER_CUBIC) * amplitude * S)
    xs, ys = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    warped = cv2.remap(mask.astype(np.float32), xs + fields[0], ys + fields[1], cv2.INTER_LINEAR)
    warped = cv2.GaussianBlur(warped, (0, 0), 0.004 * S)
    return warped > 0.5


def icon_mask(path: str) -> np.ndarray:
    """
    The dark icon silhouette of a standard mana symbol, cropped to its bounding box.
    """

    image = np.asarray(Image.open(os.path.join(SYMBOLS, path)).convert("RGBA")).astype(float)
    luminance = image[..., :3].mean(axis=2)
    mask = (luminance < 110) & (image[..., 3] > 128)
    # Ignore anything touching the outer edge (e.g. outline rings)
    n, labels, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
    h, w = mask.shape
    for k in range(1, n):
        x, y, bw, bh, _ = stats[k]
        if x == 0 or y == 0 or x + bw >= w or y + bh >= h:
            mask[labels == k] = False
    ys, xs = np.nonzero(mask)
    return mask[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]


def text_mask(text: str) -> np.ndarray:
    """
    Text in the Burning Revelations font, cropped to its bounding box.
    """

    font = ImageFont.truetype(FONT, 600)
    left, top, right, bottom = font.getbbox(text)
    image = Image.new("L", (right - left + 20, bottom - top + 20), 0)
    ImageDraw.Draw(image).text((10 - left, 10 - top), text, font=font, fill=255)
    mask = np.asarray(image) > 127
    ys, xs = np.nonzero(mask)
    return mask[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]


def fit(mask: np.ndarray, box_w: float, box_h: float) -> np.ndarray:
    """
    Scale a mask to fit inside box_w x box_h pixels, keeping its aspect ratio.
    """

    scale = min(box_w / mask.shape[1], box_h / mask.shape[0])
    size = (max(1, int(mask.shape[1] * scale)), max(1, int(mask.shape[0] * scale)))
    return np.asarray(Image.fromarray(mask.astype(np.uint8) * 255).resize(size, Image.LANCZOS)) > 127


def paste_center(canvas: np.ndarray, mask: np.ndarray, cx: float, cy: float):
    """
    OR a mask into the canvas, centered on (cx, cy).
    """

    h, w = mask.shape
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    canvas[y0 : y0 + h, x0 : x0 + w] |= mask


def render(fills: list[tuple[int, int, int]], glyphs: list[np.ndarray], seed: int) -> Image.Image:
    """
    Draw a pip. One fill/glyph makes a regular symbol; two make a hybrid split from bottom-left to top-right,
    the first color top-left.
    """

    rng = random.Random(seed)
    image = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    outer = wobbly_polygon(RING_RADIUS + RING_WIDTH / 2, rng)
    inner = wobbly_polygon(RING_RADIUS - RING_WIDTH / 2, rng)
    draw.polygon(outer, fill=INK)
    if len(fills) == 1:
        draw.polygon(inner, fill=fills[0])
    else:
        disc = Image.new("L", (S, S), 0)
        ImageDraw.Draw(disc).polygon(inner, fill=255)
        halves = Image.new("RGBA", (S, S), fills[1])
        ImageDraw.Draw(halves).polygon([(0, 0), (S, 0), (0, S)], fill=fills[0])
        image.paste(halves, (0, 0), disc)
        # The dividing stroke
        divider = np.zeros((S, S), bool)
        line = Image.new("L", (S, S), 0)
        ImageDraw.Draw(line).line([(S * 0.12, S * 0.88), (S * 0.88, S * 0.12)], fill=255, width=int(RING_WIDTH * 0.7))
        divider |= hand_warp(np.asarray(line) > 127, rng, 0.004)
        divider &= np.asarray(disc) > 127
        image.paste(INK, (0, 0), Image.fromarray(divider.astype(np.uint8) * 255))

    ink = np.zeros((S, S), bool)
    if len(glyphs) == 1:
        box = 2 * (RING_RADIUS - RING_WIDTH / 2) * 0.66
        paste_center(ink, fit(glyphs[0], box, box), S / 2, S / 2)
    else:
        box = 2 * (RING_RADIUS - RING_WIDTH / 2) * 0.36
        paste_center(ink, fit(glyphs[0], box, box), S * 0.36, S * 0.36)
        paste_center(ink, fit(glyphs[1], box, box), S * 0.64, S * 0.64)
    ink = hand_warp(ink, rng)
    image.paste(INK, (0, 0), Image.fromarray(ink.astype(np.uint8) * 255))
    return image.resize((SIZE, SIZE), Image.LANCZOS)


def save(image: Image.Image, *parts: str):
    path = os.path.join(OUTPUT, *parts)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    image.save(path)


def main():
    icons = {color: icon_mask(path) for color, path in ICONS.items()}
    seed = 1527

    for color, glyph in icons.items():
        save(render([FILLS[color]], [glyph], seed), "mono", f"{color}.png")
        seed += 1

    for number in range(21):
        save(render([FILLS["generic"]], [text_mask(str(number))], seed), "mono", f"{number}.png")
        seed += 1

    for letter in "xyz":
        save(render([FILLS["generic"]], [text_mask(letter.upper())], seed), "variable", f"{letter}.png")
        seed += 1

    save(render([FILLS["generic"]], [icon_mask("tap/tap.png")], seed), "tap", "tap.png")
    seed += 1

    for first, second in HYBRIDS:
        image = render([FILLS[first], FILLS[second]], [icons[first], icons[second]], seed)
        save(image, "hybrid", f"{first}_{second}.png")
        seed += 1

    print(f"Wrote mana symbols to {OUTPUT}")


if __name__ == "__main__":
    main()
