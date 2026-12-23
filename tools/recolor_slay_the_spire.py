"""
Recolor an image exactly like Slay the Spire 2 recolors its card parts (a port of the game's `shaders/hsv.gdshader`).

The game ships each card part in one color (red frames, cyan banners/borders/plaques) and shifts it with three numbers:
hue (0-1, a full turn), saturation and value (multipliers). The numbers for each Magic color are in
`images/frames/the_one_set/showcase/slay_the_spire/original/GUIDE.md`.

Usage (from the repo root):
    python tools/recolor_slay_the_spire.py <input.png> <output.png> <hue> <saturation> <value>
"""

import argparse

import numpy as np
from PIL import Image

RGB_TO_YIQ = np.array([[0.2989, 0.5870, 0.1140], [0.5959, -0.2774, -0.3216], [0.2115, -0.5229, 0.3114]])


def color_matrix(hue: float, saturation: float, value: float) -> np.ndarray:
    """
    The whole recolor as one 3x3 matrix (new RGB = matrix @ old RGB), as a channel mixer would take it.
    """

    angle = (1 - hue) * 2 * np.pi
    cos, sin = np.cos(angle) * saturation, np.sin(angle) * saturation
    shift = np.array([[1, 0, 0], [0, cos, -sin], [0, sin, cos]]) * value
    return np.linalg.inv(RGB_TO_YIQ) @ shift @ RGB_TO_YIQ


def recolor(image: Image.Image, hue: float, saturation: float, value: float) -> Image.Image:
    pixels = np.asarray(image.convert("RGBA")).astype(np.float64)
    rgb = pixels[..., :3] @ color_matrix(hue, saturation, value).T
    return Image.fromarray(np.dstack([rgb, pixels[..., 3]]).clip(0, 255).round().astype(np.uint8), "RGBA")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input")
    parser.add_argument("output")
    parser.add_argument("hue", type=float)
    parser.add_argument("saturation", type=float)
    parser.add_argument("value", type=float)
    args = parser.parse_args()
    recolor(Image.open(args.input), args.hue, args.saturation, args.value).save(args.output)


if __name__ == "__main__":
    main()
