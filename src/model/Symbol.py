from functools import lru_cache
from typing import Callable

from PIL import Image

from utils import LazyImage

# Formatted symbols with more pixels than this aren't cached, to keep memory use down
MAX_CACHED_SYMBOL_AREA = 256 * 256


class Symbol:
    """
    A single image of a symbol that can show up on a card.

    Attributes
    ----------
    image: Image | LazyImage | None
        The image of the symbol. A `LazyImage` is opened the first time `image` is read.

    size_ratio: float | tuple[float, float] | Callable[[Image | None], float], default: 1.0
        The ratio of the size of this symbol to the regular size the symbol would appear as.
        If given as a tuple of (width, height), width and height ratios are computed separately.
        If given as a function, it's called with the image the first time the ratio is needed.

    recolorable: bool, default: False
        Whether this symbol is a flat-colored glyph that should be tinted to match surrounding
        text color, rather than a full-color icon (e.g. mana symbols) that should never be recolored.

    resample: int, default: Image.LANCZOS
        The Pillow resampling filter used to resize the image. Use Image.NEAREST for low-resolution
        pixel-art symbols, so scaling them up keeps their hard pixel edges instead of blurring them.
    """

    def __init__(
        self,
        image: Image.Image | LazyImage | None,
        size_ratio: float | tuple[float, float] | Callable[[Image.Image | None], float] = 1.0,
        recolorable: bool = False,
        resample: int = Image.LANCZOS,
    ):
        self.source = image
        self._size_ratio = size_ratio
        self.recolorable = recolorable
        self.resample = resample

    @property
    def image(self) -> Image.Image | None:
        return self.source.get() if isinstance(self.source, LazyImage) else self.source

    @property
    def size_ratio(self) -> tuple[float, float]:
        if callable(self._size_ratio):
            self._size_ratio = self._size_ratio(self.image)
        if not isinstance(self._size_ratio, tuple):
            self._size_ratio = (self._size_ratio, self._size_ratio)
        return self._size_ratio

    def get_formatted_size(self, new_width: int, new_height: int, outline_size: int = 0) -> tuple[int, int]:
        """
        Get the size `get_formatted_image` would return an image at, without making the image.

        Parameters
        ----------
        new_width: int
            The width the image would be resized to.

        new_height: int
            The height the image would be resized to.

        outline_size: int, default: 0
            The size of the outline that would be drawn around the image.

        Returns
        -------
        tuple[int, int]
            The (width, height) of the formatted image.
        """

        width_ratio, height_ratio = self.size_ratio
        return int(new_width * width_ratio) + 2 * outline_size, int(new_height * height_ratio) + 2 * outline_size

    def get_formatted_image(
        self,
        new_width: int = -1,
        new_height: int = -1,
        outline_size: int = 0,
        outline_color: tuple[int, int, int] = (0, 0, 0),
        ignore_size_ratio: bool = False,
        tint_color: str | tuple[int, int, int] | None = None,
    ) -> Image.Image:
        """
        Returns a resized, formatted version of the image based on the options passed into the constructor.

        Parameters
        ----------
        new_width: int, optional
            The width to resize the image to. Keeps its original width if left blank.

        new_height: int, optional
            The height to resize the image to. Keeps its original height if left blank.

        outline_size: int, default: 0
            The size of the outline to draw around the image.

        outline_color: tuple[int, int, int]: default: (0, 0, 0)
            The color of the outline to draw around the image.

        ignore_size_ratio: bool, default: False
            Whether to ignore the size ratio passed into the constructor and just render the image at its normal size.

        tint_color: str | tuple[int, int, int] | None, default: None
            The color to tint this symbol to. Ignored unless `recolorable` was set on the constructor.

        Returns
        -------
        Image
            The newly formatted image.
        """

        if new_width < 0:
            new_width = self.image.width

        if new_height < 0:
            new_height = self.image.height

        options = (new_width, new_height, outline_size, outline_color, ignore_size_ratio, tint_color)
        if new_width * new_height <= MAX_CACHED_SYMBOL_AREA:
            return self._get_cached_formatted_image(*options).copy()
        return self._make_formatted_image(*options)

    @lru_cache(maxsize=256)
    def _get_cached_formatted_image(self, *options) -> Image.Image:
        """
        A cached `_make_formatted_image`. Copy the result before giving it to anything that may modify it.
        """

        return self._make_formatted_image(*options)

    def _make_formatted_image(
        self,
        new_width: int,
        new_height: int,
        outline_size: int,
        outline_color: tuple[int, int, int],
        ignore_size_ratio: bool,
        tint_color: str | tuple[int, int, int] | None,
    ) -> Image.Image:
        """
        Make the image for `get_formatted_image`, which describes the parameters.
        """

        size_ratio = self.size_ratio if not ignore_size_ratio else (1, 1)

        # resize
        resized_image = self.image.resize(
            (int(new_width * size_ratio[0]), int(new_height * size_ratio[1])),
            self.resample,
        )

        # tint
        if self.recolorable and tint_color is not None:
            tinted_image = Image.new("RGBA", resized_image.size, tint_color)
            tinted_image.putalpha(resized_image.getchannel("A"))
            resized_image = tinted_image

        # add outline
        alpha = resized_image.getchannel("A")
        outlined_image = Image.new(
            "RGBA",
            (
                resized_image.width + 2 * outline_size,
                resized_image.height + 2 * outline_size,
            ),
            (0, 0, 0, 0),
        )
        for dx in range(-outline_size, outline_size + 1):
            for dy in range(-outline_size, outline_size + 1):
                if dx**2 + dy**2 <= outline_size**2:
                    outlined_image.paste(
                        outline_color,
                        (dx + outline_size, dy + outline_size),
                        mask=alpha,
                    )
        outlined_image.paste(resized_image, (outline_size, outline_size), mask=alpha)

        return outlined_image
