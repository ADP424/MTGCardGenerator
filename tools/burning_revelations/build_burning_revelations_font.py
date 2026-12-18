"""
Build `fonts/burning_revelations/burning_revelations.ttf`.

Usage:
    python tools/build_burning_revelations_font.py

Note:
    98% AI-generated.
"""

import math
import os
import random

import cv2
import numpy as np
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GLYPHS_DIR = os.path.join(ROOT, "fonts", "burning_revelations", "glyphs")
OUTPUT = os.path.join(ROOT, "fonts", "burning_revelations", "burning_revelations.ttf")

# Bitmap geometry, shared with the source glyph PNGs
CAP = 400
TOP = 560
BOTTOM = 160
HEIGHT = TOP + BOTTOM
STROKE = 0.15 * CAP

# Font geometry
UPM = 1000
CAP_UNITS = 700
SCALE = CAP_UNITS / CAP
SIDE_BEARING = int(0.03 * CAP_UNITS)
SPACE_WIDTH = int(0.42 * CAP_UNITS)

random.seed(1527)


#############
# SYNTHESIS #
#############


def _catmull_rom(points: list[tuple[float, float]], samples: int = 24) -> list[tuple[float, float]]:
    """
    Smooth a polyline through every point with a Catmull-Rom spline.
    """

    if len(points) < 3:
        return points
    pts = [points[0]] + points + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for s in range(samples):
            t = s / samples
            t2, t3 = t * t, t * t * t
            out.append(
                tuple(
                    0.5
                    * (
                        2 * p1[k]
                        + (-p0[k] + p2[k]) * t
                        + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                        + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3
                    )
                    for k in range(2)
                )
            )
    out.append(points[-1])
    return out


def _densify(points: list[tuple[float, float]], step: float) -> list[tuple[float, float]]:
    """
    Resample a polyline so consecutive points are at most `step` apart.
    """

    out = [points[0]]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        out += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(1, n + 1)]
    return out


def draw_strokes(strokes: list[tuple[str, list[tuple[float, float]]]], width: float) -> np.ndarray:
    """
    Render marker strokes into a glyph bitmap. Each stroke is ("line" | "curve", [(x, y), ...]) in cap units,
    x to the right and y up from the baseline. "curve" strokes are smoothed through their points, "line" strokes
    keep sharp corners. A little low-frequency wobble in position and width imitates a hand-held marker.
    """

    pad = int(STROKE)
    image = Image.new("L", (int(width * CAP) + 2 * pad, HEIGHT), 0)
    draw = ImageDraw.Draw(image)
    for kind, points in strokes:
        px = [(pad + x * CAP, TOP - y * CAP) for x, y in points]
        if kind == "curve":
            px = _catmull_rom(px)
        px = _densify(px, 1.5)
        phase = [random.uniform(0, 2 * math.pi) for _ in range(3)]
        for i, (x, y) in enumerate(px):
            t = i / max(1, len(px) - 1)
            wobble_x = 0.006 * CAP * math.sin(2 * math.pi * 1.3 * t + phase[0])
            wobble_y = 0.006 * CAP * math.sin(2 * math.pi * 1.7 * t + phase[1])
            r = STROKE / 2 * (1 + 0.06 * math.sin(2 * math.pi * 0.9 * t + phase[2]))
            draw.ellipse((x + wobble_x - r, y + wobble_y - r, x + wobble_x + r, y + wobble_y + r), fill=255)
    return np.asarray(image) > 127


SYNTHESIZED = {
    "J": ([("curve", [(0.6, 1.0), (0.59, 0.6), (0.57, 0.22), (0.45, 0.03), (0.25, 0.0), (0.06, 0.12)])], 0.66),
    "X": ([("line", [(0.03, 1.0), (0.62, 0.0)]), ("line", [(0.6, 1.0), (0.02, 0.0)])], 0.64),
    "Z": (
        [
            ("line", [(0.04, 0.97), (0.62, 1.0), (0.04, 0.02), (0.66, 0.02)]),
        ],
        0.7,
    ),
    "4": ([("line", [(0.44, 1.0), (0.03, 0.34), (0.62, 0.36)]), ("line", [(0.46, 0.68), (0.45, 0.0)])], 0.66),
    "5": (
        [
            ("line", [(0.58, 1.0), (0.12, 0.98), (0.08, 0.57)]),
            ("curve", [(0.08, 0.57), (0.32, 0.63), (0.53, 0.55), (0.6, 0.32), (0.5, 0.08), (0.28, 0.0), (0.04, 0.08)]),
        ],
        0.64,
    ),
    "6": (
        [
            (
                "curve",
                [
                    (0.52, 1.0),
                    (0.28, 0.8),
                    (0.1, 0.5),
                    (0.06, 0.22),
                    (0.2, 0.03),
                    (0.4, 0.0),
                    (0.56, 0.15),
                    (0.56, 0.36),
                    (0.4, 0.5),
                    (0.2, 0.47),
                    (0.08, 0.3),
                ],
            )
        ],
        0.62,
    ),
    "7": ([("line", [(0.02, 0.98), (0.64, 1.0), (0.22, 0.0)])], 0.66),
    "8": (
        [
            (
                "curve",
                [
                    (0.32, 1.0),
                    (0.12, 0.9),
                    (0.13, 0.68),
                    (0.32, 0.55),
                    (0.55, 0.42),
                    (0.6, 0.18),
                    (0.42, 0.0),
                    (0.2, 0.0),
                    (0.05, 0.18),
                    (0.1, 0.42),
                    (0.32, 0.55),
                    (0.51, 0.68),
                    (0.52, 0.9),
                    (0.32, 1.0),
                ],
            )
        ],
        0.65,
    ),
    "9": (
        [
            (
                "curve",
                [
                    (0.56, 0.72),
                    (0.46, 0.52),
                    (0.25, 0.46),
                    (0.08, 0.6),
                    (0.1, 0.88),
                    (0.3, 1.0),
                    (0.5, 0.95),
                    (0.57, 0.72),
                    (0.5, 0.3),
                    (0.42, 0.0),
                ],
            )
        ],
        0.62,
    ),
    "?": (
        [("curve", [(0.05, 0.78), (0.15, 0.96), (0.35, 1.0), (0.52, 0.9), (0.52, 0.68), (0.32, 0.5), (0.28, 0.3)])],
        0.6,
    ),
    "(": ([("curve", [(0.3, 1.1), (0.1, 0.78), (0.04, 0.42), (0.1, 0.06), (0.3, -0.2)])], 0.34),
    ")": ([("curve", [(0.04, 1.1), (0.24, 0.78), (0.3, 0.42), (0.24, 0.06), (0.04, -0.2)])], 0.34),
    "+": ([("line", [(0.04, 0.46), (0.62, 0.48)]), ("line", [(0.34, 0.76), (0.32, 0.16)])], 0.66),
    "=": ([("line", [(0.04, 0.62), (0.6, 0.64)]), ("line", [(0.04, 0.3), (0.62, 0.31)])], 0.66),
    "*": (
        [
            ("line", [(0.3, 1.0), (0.31, 0.55)]),
            ("line", [(0.1, 0.9), (0.5, 0.65)]),
            ("line", [(0.5, 0.9), (0.1, 0.66)]),
        ],
        0.6,
    ),
    "&": (
        [
            (
                "curve",
                [
                    (0.7, 0.0),
                    (0.4, 0.3),
                    (0.2, 0.55),
                    (0.18, 0.85),
                    (0.32, 1.0),
                    (0.48, 0.88),
                    (0.42, 0.65),
                    (0.15, 0.42),
                    (0.06, 0.18),
                    (0.2, 0.0),
                    (0.42, 0.02),
                    (0.66, 0.3),
                ],
            )
        ],
        0.74,
    ),
}


############
# GLYPHING #
############


def load_glyph(char: str) -> np.ndarray | None:
    """
    Load a traced glyph bitmap, or None if the cards don't show this character.
    """

    path = os.path.join(GLYPHS_DIR, f"{ord(char):04x}.png")
    if not os.path.exists(path):
        return None
    return np.asarray(Image.open(path).convert("L")) > 127


def hstack(*parts: np.ndarray, gap: float = 0.0) -> np.ndarray:
    """
    Place glyph bitmaps side by side, `gap` cap heights apart.
    """

    spacer = np.zeros((HEIGHT, int(gap * CAP)), bool)
    out = [parts[0]]
    for part in parts[1:]:
        out += [spacer, part]
    return np.concatenate(out, axis=1)


def shift_up(mask: np.ndarray, amount: float) -> np.ndarray:
    """
    Move a glyph bitmap up by `amount` cap heights.
    """

    return np.roll(mask, -int(amount * CAP), axis=0)


def scale_x(mask: np.ndarray, factor: float) -> np.ndarray:
    """
    Squash or stretch a glyph bitmap horizontally.
    """

    width = max(1, int(mask.shape[1] * factor))
    return np.asarray(Image.fromarray(mask.astype(np.uint8) * 255).resize((width, HEIGHT), Image.BICUBIC)) > 127


def build_bitmaps() -> dict[str, np.ndarray]:
    """
    Gather a bitmap for every supported character: traced, synthesized, or composed.
    """

    bitmaps: dict[str, np.ndarray] = {}
    for name in os.listdir(GLYPHS_DIR):
        if name.endswith(".png"):
            bitmaps[chr(int(name[:-4], 16))] = load_glyph(chr(int(name[:-4], 16)))

    for char, (strokes, width) in SYNTHESIZED.items():
        if char not in bitmaps:
            bitmaps[char] = draw_strokes(strokes, width)

    period, comma, apostrophe = bitmaps["."], bitmaps[","], bitmaps["'"]
    # Curly closing quotes are drawn like raised commas ("99") on the cards
    raised_comma = align_rows(comma, apostrophe)
    close_quote = hstack(raised_comma, raised_comma, gap=0.03)
    bitmaps["”"] = close_quote

    # Characters built from others
    bitmaps["0"] = scale_x(bitmaps["O"], 0.88)
    q = bitmaps["O"].copy()
    tail = draw_strokes([("line", [(0.0, 0.0), (0.38, -0.2)])], 0.4)
    o_width = q.shape[1]
    canvas = np.zeros((HEIGHT, o_width + int(0.2 * CAP)), bool)
    canvas[:, :o_width] |= q
    x0 = int(o_width * 0.45)
    canvas[:, x0 : x0 + tail.shape[1]] |= tail[:, : canvas.shape[1] - x0]
    bitmaps["Q"] = canvas
    # The synthesized hook of "?" ends at x = 0.28 cap (after the stroke padding); hang a traced period under it
    question = bitmaps["?"].copy()
    dot_x = int(STROKE + 0.28 * CAP - period.shape[1] / 2)
    question[:, dot_x : dot_x + period.shape[1]] |= period[:, : question.shape[1] - dot_x]
    bitmaps["?"] = question
    bitmaps[":"] = period | shift_up(period, 0.55)
    colon_period = shift_up(period, 0.55)
    semi = np.zeros((HEIGHT, max(comma.shape[1], period.shape[1])), bool)
    semi[:, : comma.shape[1]] |= comma
    semi[:, : colon_period.shape[1]] |= colon_period
    bitmaps[";"] = semi
    bitmaps['"'] = hstack(apostrophe, apostrophe, gap=0.06)
    bitmaps["’"] = apostrophe
    # Opening quotes are the closing ones turned upside down ("66" from "99"), kept at the same height
    bitmaps["‘"] = align_rows(np.rot90(apostrophe, 2), apostrophe)
    bitmaps["“"] = align_rows(np.rot90(close_quote, 2), close_quote)
    bitmaps["–"] = bitmaps["-"]
    bitmaps["—"] = scale_x(bitmaps["-"], 1.4)
    bitmaps["−"] = bitmaps["-"]
    bitmaps["•"] = shift_up(scale_x(period, 1.0), 0.32)
    return bitmaps


def align_rows(mask: np.ndarray, reference: np.ndarray) -> np.ndarray:
    """
    Vertically re-align a glyph rotated by 180 degrees so its ink spans the same rows as `reference`.
    """

    ref_rows = np.nonzero(reference.any(axis=1))[0]
    rows = np.nonzero(mask.any(axis=1))[0]
    return np.roll(mask, ref_rows[0] - rows[0], axis=0)


###########
# TRACING #
###########


def trace(mask: np.ndarray) -> list[list[tuple[int, int]]]:
    """
    Trace a glyph bitmap into TrueType contours in font units, outer contours clockwise and holes
    counter-clockwise.
    """

    mask = mask.astype(np.uint8)
    # Drop specks and pinholes left over from the scans
    n, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    for k in range(1, n):
        if stats[k, cv2.CC_STAT_AREA] < 150:
            mask[labels == k] = 0
    inv = 1 - mask
    n, labels, stats, _ = cv2.connectedComponentsWithStats(inv, connectivity=4)
    for k in range(1, n):
        if stats[k, cv2.CC_STAT_AREA] < 150:
            mask[labels == k] = 1

    contours, _ = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    result = []
    for contour in contours:
        pts = contour[:, 0, :].astype(float)
        if len(pts) < 8:
            continue
        # Circular moving average to smooth out the scan's pixel steps
        k = 9
        padded = np.concatenate([pts[-k:], pts, pts[:k]])
        kernel = np.ones(2 * k + 1) / (2 * k + 1)
        smooth = np.stack([np.convolve(padded[:, i], kernel, mode="same")[k:-k] for i in range(2)], axis=1)
        approx = cv2.approxPolyDP(smooth.astype(np.float32).reshape(-1, 1, 2), 0.9, True)[:, 0, :]
        if len(approx) < 3:
            continue
        font_pts = [(int(round(x * SCALE)), int(round((TOP - y) * SCALE))) for x, y in approx]
        area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(font_pts, font_pts[1:] + font_pts[:1]))
        result.append((font_pts, area))

    # The largest-magnitude contours are outer shapes; decide outer vs. hole by containment depth
    contours_out = []
    polys = [np.array(p, np.float32) for p, _ in result]
    for i, (pts, area) in enumerate(result):
        depth = sum(
            1
            for j, other in enumerate(polys)
            if j != i and cv2.pointPolygonTest(other.reshape(-1, 1, 2), (float(pts[0][0]), float(pts[0][1])), False) > 0
        )
        is_hole = depth % 2 == 1
        clockwise = area < 0
        if is_hole == clockwise:
            pts = pts[::-1]
        contours_out.append(pts)
    return contours_out


def glyph_name(char: str) -> str:
    """
    A unique, valid PostScript glyph name for a character.
    """

    return f"uni{ord(char):04X}"


def main():
    bitmaps = build_bitmaps()

    glyph_order = [".notdef", "space"]
    glyphs = {}
    metrics = {}

    # .notdef is a hollow box
    pen = TTGlyphPen(None)
    pen.moveTo((50, 0))
    pen.lineTo((50, CAP_UNITS))
    pen.lineTo((450, CAP_UNITS))
    pen.lineTo((450, 0))
    pen.closePath()
    pen.moveTo((110, 60))
    pen.lineTo((390, 60))
    pen.lineTo((390, CAP_UNITS - 60))
    pen.lineTo((110, CAP_UNITS - 60))
    pen.closePath()
    glyphs[".notdef"] = pen.glyph()
    metrics[".notdef"] = (500, 50)
    glyphs["space"] = TTGlyphPen(None).glyph()
    metrics["space"] = (SPACE_WIDTH, 0)

    cmap = {0x20: "space", 0xA0: "space"}
    for char in sorted(bitmaps):
        mask = bitmaps[char]
        cols = np.nonzero(mask.any(axis=0))[0]
        if len(cols) == 0:
            continue
        mask = mask[:, cols[0] : cols[-1] + 1]
        contours = trace(mask)
        pen = TTGlyphPen(None)
        for contour in contours:
            pen.moveTo(contour[0])
            for pt in contour[1:]:
                pen.lineTo(pt)
            pen.closePath()
        name = glyph_name(char)
        glyph_order.append(name)
        glyphs[name] = pen.glyph()
        width = int(mask.shape[1] * SCALE)
        # The interpuncts between words in titles and type lines get extra room, like a narrow space
        bearing = SIDE_BEARING * (3.5 if char == "·" else 1)
        metrics[name] = (int(width + 2 * bearing), int(bearing))
        cmap[ord(char)] = name

    # The lettering is all caps: lowercase letters reuse the capitals
    for code in range(ord("a"), ord("z") + 1):
        upper = glyph_name(chr(code).upper())
        if upper in glyphs:
            cmap[code] = upper

    # Glyph positions: TTGlyphPen output has coordinates starting at x=0, so shift them by the left side bearing
    for name, glyph in glyphs.items():
        if name in (".notdef", "space") or glyph.numberOfContours == 0:
            continue
        lsb = metrics[name][1]
        glyph.coordinates.translate((lsb, 0))

    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    ascent, descent = 1000, -300
    fb.setupHorizontalHeader(ascent=ascent, descent=descent)
    fb.setupNameTable(
        {
            "familyName": "Burning Revelations",
            "styleName": "Regular",
            "uniqueFontIdentifier": "BurningRevelations-Regular",
            "fullName": "Burning Revelations Regular",
            "psName": "BurningRevelations-Regular",
            "version": "Version 1.0",
        }
    )
    fb.setupOS2(
        sTypoAscender=ascent,
        sTypoDescender=descent,
        sTypoLineGap=0,
        usWinAscent=ascent,
        usWinDescent=-descent,
        sCapHeight=CAP_UNITS,
        sxHeight=CAP_UNITS,
    )
    fb.setupPost()
    fb.save(OUTPUT)
    print(f"Wrote {OUTPUT} with {len(glyph_order)} glyphs and {len(cmap)} mapped characters.")


if __name__ == "__main__":
    main()
