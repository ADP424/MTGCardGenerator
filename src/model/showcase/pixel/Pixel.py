import re

from PIL import Image

from constants import (
    CARD_SUBTYPES,
    CARD_SUPERTYPES,
    CARD_TITLE,
    CARD_TYPES,
    MANA_SYMBOLS_PATH,
    PIXEL,
)
from model.Layer import Layer
from model.regular.RegularCard import RegularCard
from model.Symbol import Symbol
from utils import LazyImage

# Mana Symbols
PIXEL_WHITE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/white.png")
PIXEL_BLUE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/blue.png")
PIXEL_BLACK_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/black.png")
PIXEL_RED_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/red.png")
PIXEL_GREEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/green.png")
PIXEL_COLORLESS_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/colorless.png")

PIXEL_ZERO_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/0.png")
PIXEL_ONE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/1.png")
PIXEL_TWO_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/2.png")
PIXEL_THREE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/3.png")
PIXEL_FOUR_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/4.png")
PIXEL_FIVE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/5.png")
PIXEL_SIX_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/6.png")
PIXEL_SEVEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/7.png")
PIXEL_EIGHT_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/8.png")
PIXEL_NINE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/9.png")
PIXEL_TEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/10.png")
PIXEL_ELEVEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/11.png")
PIXEL_TWELVE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/12.png")
PIXEL_THIRTEEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/13.png")
PIXEL_FOURTEEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/14.png")
PIXEL_FIFTEEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/15.png")
PIXEL_SIXTEEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/16.png")
PIXEL_TWENTY_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/20.png")

PIXEL_SNOW_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/snow.png")

PIXEL_TAP = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/tap/tap.png")

PIXEL_WHITE_BLUE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/white_blue.png")
PIXEL_WHITE_BLACK_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/white_black.png")
PIXEL_BLUE_BLACK_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/blue_black.png")
PIXEL_BLUE_RED_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/blue_red.png")
PIXEL_BLACK_RED_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/black_red.png")
PIXEL_BLACK_GREEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/black_green.png")
PIXEL_RED_GREEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/red_green.png")
PIXEL_RED_WHITE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/red_white.png")
PIXEL_GREEN_WHITE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/green_white.png")
PIXEL_GREEN_BLUE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/green_blue.png")
PIXEL_COLORLESS_WHITE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/colorless_white.png")
PIXEL_COLORLESS_BLUE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/colorless_blue.png")
PIXEL_COLORLESS_BLACK_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/colorless_black.png")
PIXEL_COLORLESS_RED_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/colorless_red.png")
PIXEL_COLORLESS_GREEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/colorless_green.png")

PIXEL_WHITE_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/phyrexian/white.png")
PIXEL_BLUE_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/phyrexian/blue.png")
PIXEL_BLACK_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/phyrexian/black.png")
PIXEL_RED_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/phyrexian/red.png")
PIXEL_GREEN_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/phyrexian/green.png")
PIXEL_COLORLESS_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/phyrexian/colorless.png")

PIXEL_TWO_WHITE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/generic/white.png")
PIXEL_TWO_BLUE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/generic/blue.png")
PIXEL_TWO_BLACK_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/generic/black.png")
PIXEL_TWO_RED_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/generic/red.png")
PIXEL_TWO_GREEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/generic/green.png")

PIXEL_X_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/variable/x.png")
PIXEL_Y_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/variable/y.png")

PIXEL_ENERGY = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/pixel/energy.png")

PIXEL_SYMBOL_RESAMPLE = Image.NEAREST

PIXEL_SYMBOL_PLACEHOLDER_KEY = {
    # Mono-Colored Mana
    "w": Symbol(PIXEL_WHITE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "u": Symbol(PIXEL_BLUE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "b": Symbol(PIXEL_BLACK_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "r": Symbol(PIXEL_RED_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "g": Symbol(PIXEL_GREEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "c": Symbol(PIXEL_COLORLESS_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    # Numbered Mana
    "0": Symbol(PIXEL_ZERO_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "1": Symbol(PIXEL_ONE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "2": Symbol(PIXEL_TWO_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "3": Symbol(PIXEL_THREE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "4": Symbol(PIXEL_FOUR_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "5": Symbol(PIXEL_FIVE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "6": Symbol(PIXEL_SIX_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "7": Symbol(PIXEL_SEVEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "8": Symbol(PIXEL_EIGHT_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "9": Symbol(PIXEL_NINE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "10": Symbol(PIXEL_TEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "11": Symbol(PIXEL_ELEVEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "12": Symbol(PIXEL_TWELVE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "13": Symbol(PIXEL_THIRTEEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "14": Symbol(PIXEL_FOURTEEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "15": Symbol(PIXEL_FIFTEEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "16": Symbol(PIXEL_SIXTEEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "20": Symbol(PIXEL_TWENTY_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    # Other Mono Mana
    "s": Symbol(PIXEL_SNOW_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    # Tapping
    "t": Symbol(PIXEL_TAP, resample=PIXEL_SYMBOL_RESAMPLE),
    # Standard Hybrid Mana
    "w/u": Symbol(PIXEL_WHITE_BLUE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "u/w": Symbol(PIXEL_WHITE_BLUE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "w/b": Symbol(PIXEL_WHITE_BLACK_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "b/w": Symbol(PIXEL_WHITE_BLACK_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "u/b": Symbol(PIXEL_BLUE_BLACK_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "b/u": Symbol(PIXEL_BLUE_BLACK_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "u/r": Symbol(PIXEL_BLUE_RED_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "r/u": Symbol(PIXEL_BLUE_RED_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "b/r": Symbol(PIXEL_BLACK_RED_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "r/b": Symbol(PIXEL_BLACK_RED_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "b/g": Symbol(PIXEL_BLACK_GREEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "g/b": Symbol(PIXEL_BLACK_GREEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "r/g": Symbol(PIXEL_RED_GREEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "g/r": Symbol(PIXEL_RED_GREEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "r/w": Symbol(PIXEL_RED_WHITE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "w/r": Symbol(PIXEL_RED_WHITE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "g/w": Symbol(PIXEL_GREEN_WHITE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "w/g": Symbol(PIXEL_GREEN_WHITE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "g/u": Symbol(PIXEL_GREEN_BLUE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "u/g": Symbol(PIXEL_GREEN_BLUE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "c/w": Symbol(PIXEL_COLORLESS_WHITE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "w/c": Symbol(PIXEL_COLORLESS_WHITE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "c/u": Symbol(PIXEL_COLORLESS_BLUE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "u/c": Symbol(PIXEL_COLORLESS_BLUE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "c/b": Symbol(PIXEL_COLORLESS_BLACK_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "b/c": Symbol(PIXEL_COLORLESS_BLACK_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "c/r": Symbol(PIXEL_COLORLESS_RED_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "r/c": Symbol(PIXEL_COLORLESS_RED_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "c/g": Symbol(PIXEL_COLORLESS_GREEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "g/c": Symbol(PIXEL_COLORLESS_GREEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    # Phyrexian Mana
    "wp": Symbol(PIXEL_WHITE_PHYREXIAN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "pw": Symbol(PIXEL_WHITE_PHYREXIAN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "up": Symbol(PIXEL_BLUE_PHYREXIAN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "pu": Symbol(PIXEL_BLUE_PHYREXIAN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "bp": Symbol(PIXEL_BLACK_PHYREXIAN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "pb": Symbol(PIXEL_BLACK_PHYREXIAN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "rp": Symbol(PIXEL_RED_PHYREXIAN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "pr": Symbol(PIXEL_RED_PHYREXIAN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "gp": Symbol(PIXEL_GREEN_PHYREXIAN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "pg": Symbol(PIXEL_GREEN_PHYREXIAN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "cp": Symbol(PIXEL_COLORLESS_PHYREXIAN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "pc": Symbol(PIXEL_COLORLESS_PHYREXIAN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    # Hybrid Generic Mana
    "2/w": Symbol(PIXEL_TWO_WHITE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "w/2": Symbol(PIXEL_TWO_WHITE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "2/u": Symbol(PIXEL_TWO_BLUE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "u/2": Symbol(PIXEL_TWO_BLUE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "2/b": Symbol(PIXEL_TWO_BLACK_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "b/2": Symbol(PIXEL_TWO_BLACK_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "2/r": Symbol(PIXEL_TWO_RED_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "r/2": Symbol(PIXEL_TWO_RED_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "2/g": Symbol(PIXEL_TWO_GREEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "g/2": Symbol(PIXEL_TWO_GREEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    # Variable Mana
    "x": Symbol(PIXEL_X_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "y": Symbol(PIXEL_Y_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    # Other
    "e": Symbol(PIXEL_ENERGY, recolorable=True, resample=PIXEL_SYMBOL_RESAMPLE),
}


class Pixel(RegularCard):
    """
    A layered image representing a card with a pixel-art showcase frame
    and all the collection info on it, with all relevant card metadata.

    Attributes
    ----------
    metadata : dict[str, str | list], optional
        Information about the card (title, mana cost, rules text, frame, etc.)

    base_width : int, optional
        The width of the root image. Determined by the frame layout in the metadata if not given.

    base_height : int, optional
        The height of the root image. Determined by the frame layout in the metadata if not given.

    art_layer : Layer, optional
        The art to use in the art slot of the frame. Renders first, before the frame layers.

    frame_layers : list[Layer], optional
        The layers of card frames. Lower-index layers are rendered first. Renders after art, before collector info.

    collector_layers : list[Layer], optional
        The layers of collector info. Lower-index layers are rendered first. Renders after frames, before text.

    text_layers : list[Layer], optional
        The layers of card text. Lower-index layers are rendered first. Renders after collector info and frames.

    overlay_layers : list[Layer], optional
        Any additional layers to render above everything else on the card. Rendered absolutely last.
    """

    # Symbols
    MANA_SYMBOL_KEY = PIXEL_SYMBOL_PLACEHOLDER_KEY
    RULES_TEXT_DIVIDER = None

    def __init__(
        self,
        metadata: dict[str, str | list["RegularCard"]] = None,
        art_layer: Layer = None,
        frame_layers: list[Layer] = None,
        collector_layers: list[Layer] = None,
        text_layers: list[Layer] = None,
        overlay_layers: list[Layer] = None,
    ):
        super().__init__(
            metadata,
            art_layer,
            frame_layers,
            collector_layers,
            text_layers,
            overlay_layers,
        )

        # Title Box
        self.TITLE_BOX_X = 123
        self.TITLE_BOX_Y = 140
        self.TITLE_BOX_WIDTH = 1762
        self.TITLE_BOX_HEIGHT = 184

        # Mana Cost
        self.MANA_COST_SYMBOL_SIZE = 98
        self.MANA_COST_SYMBOL_SPACING = 10
        self.MANA_COST_SYMBOL_SHADOW_OFFSET = (0, 0)
        self.MANA_COST_TEXT_FONT = PIXEL

        # Title Text
        self.TITLE_X = 155
        self.TITLE_BOTTOM_Y = 296
        self.TITLE_WIDTH = 1670
        self.TITLE_MAX_FONT_SIZE = 135
        self.TITLE_FONT = PIXEL
        self.TITLE_FONT_COLOR = (255, 255, 255)

        # Type Box
        self.TYPE_BOX_Y = 1587
        self.TYPE_BOX_HEIGHT = 166

        # Type Text
        self.TYPE_X = 155
        self.TYPE_BOTTOM_Y = 1725
        self.TYPE_WIDTH = 1600
        self.TYPE_MAX_FONT_SIZE = 112
        self.TYPE_FONT = PIXEL
        self.TYPE_FONT_COLOR = (255, 255, 255)

        # Rules Text Box
        self.RULES_BOX_X = 123
        self.RULES_BOX_Y = 1798
        self.RULES_BOX_WIDTH = 1762
        self.RULES_BOX_HEIGHT = 709

        # Rules Text
        self.RULES_TEXT_X = 135
        self.RULES_TEXT_Y = 1776
        self.RULES_TEXT_WIDTH = 1698
        self.RULES_TEXT_HEIGHT = 709
        self.RULES_TEXT_FONT = PIXEL
        self.RULES_TEXT_FONT_ITALICS = PIXEL
        self.RULES_TEXT_MAX_FONT_SIZE = 110
        self.RULES_TEXT_FONT_COLOR = (255, 255, 255)

        # Power & Toughness Text
        self.POWER_TOUGHNESS_X = 1600
        self.POWER_TOUGHNESS_Y = 2418
        self.POWER_TOUGHNESS_WIDTH = 360
        self.POWER_TOUGHNESS_HEIGHT = 180
        self.POWER_TOUGHNESS_FONT = PIXEL
        self.POWER_TOUGHNESS_FONT_SIZE = 128
        self.POWER_TOUGHNESS_FONT_COLOR = (255, 255, 255)

        # Set / Rarity Symbol
        self.SET_SYMBOL_WIDTH = 130
        self.SET_SYMBOL_X = 1722
        self.SET_SYMBOL_Y = 1598

        # Footer
        card_scale = self.CARD_HEIGHT / 2100
        self.FOOTER_X = round(96 * card_scale)
        self.FOOTER_Y = round(1968 * card_scale)
        self.FOOTER_WIDTH = round(1304 * card_scale)
        self.FOOTER_HEIGHT = round(152 * card_scale)
        self.FOOTER_FONT_SIZE = round(35 * card_scale)
        self.FOOTER_FONT_OUTLINE_SIZE = round(3 * card_scale)
        self.FOOTER_TAB_LENGTH = round(25 * card_scale)
        self.FOOTER_ARTIST_GAP_LENGTH = round(5 * card_scale)

        # Other
        self.HOLO_STAMP_X = float("inf")
        self.HOLO_STAMP_Y = float("inf")

    def _upper_outside_directives(self, text: str) -> str:
        """
        Uppercase `text`, leaving any `{directive}`/`{directive:value}` blocks untouched.
        """

        _DIRECTIVE_BLOCK_PATTERN = re.compile(r"\{[^{}]*\}")

        parts = _DIRECTIVE_BLOCK_PATTERN.split(text)
        directives = _DIRECTIVE_BLOCK_PATTERN.findall(text)
        upper_parts = [part.upper() for part in parts]
        result = upper_parts[0]
        for directive, part in zip(directives, upper_parts[1:]):
            result += directive + part
        return result

    def _create_title_layer(self):
        """
        Uppercase the title, matching the all-caps look of the pixel showcase frame, then defer to
        `RegularCard`'s title rendering.
        """

        full_title = self.get_metadata(CARD_TITLE)
        self.set_metadata(CARD_TITLE, self._upper_outside_directives(full_title))
        super()._create_title_layer()
        self.set_metadata(CARD_TITLE, full_title)

    def _create_type_layer(self):
        """
        Uppercase the type line, matching the all-caps look of the pixel showcase frame, then defer
        to `RegularCard`'s type line rendering.
        """

        full_supertypes = self.get_metadata(CARD_SUPERTYPES)
        full_types = self.get_metadata(CARD_TYPES)
        full_subtypes = self.get_metadata(CARD_SUBTYPES)
        self.set_metadata(CARD_SUPERTYPES, self._upper_outside_directives(full_supertypes))
        self.set_metadata(CARD_TYPES, self._upper_outside_directives(full_types))
        self.set_metadata(CARD_SUBTYPES, self._upper_outside_directives(full_subtypes))
        super()._create_type_layer()
        self.set_metadata(CARD_SUPERTYPES, full_supertypes)
        self.set_metadata(CARD_TYPES, full_types)
        self.set_metadata(CARD_SUBTYPES, full_subtypes)
