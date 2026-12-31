from constants import (
    DF_MARU_GOTHIC,
    HYBRID_MANA_SYMBOL_SIZE_MULT,
    KLEE_ONE,
    MANA_SYMBOLS_PATH,
    NUD_MOTOYA_EX_APORO,
)
from model.Layer import Layer
from model.regular.RegularCard import RegularCard
from model.Symbol import Symbol
from utils import LazyImage

# Mana Symbols
MYSTICAL_ARCHIVE_WHITE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/white.png")
MYSTICAL_ARCHIVE_BLUE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/blue.png")
MYSTICAL_ARCHIVE_BLACK_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/black.png")
MYSTICAL_ARCHIVE_RED_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/red.png")
MYSTICAL_ARCHIVE_GREEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/green.png")
MYSTICAL_ARCHIVE_COLORLESS_MANA = LazyImage(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/colorless.png"
)

MYSTICAL_ARCHIVE_ZERO_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/0.png")
MYSTICAL_ARCHIVE_ONE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/1.png")
MYSTICAL_ARCHIVE_TWO_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/2.png")
MYSTICAL_ARCHIVE_THREE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/3.png")
MYSTICAL_ARCHIVE_FOUR_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/4.png")
MYSTICAL_ARCHIVE_FIVE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/5.png")
MYSTICAL_ARCHIVE_SIX_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/6.png")
MYSTICAL_ARCHIVE_SEVEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/7.png")
MYSTICAL_ARCHIVE_EIGHT_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/8.png")
MYSTICAL_ARCHIVE_NINE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/9.png")

MYSTICAL_ARCHIVE_TAP = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/tap/tap.png")

MYSTICAL_ARCHIVE_X_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/variable/x.png")

MYSTICAL_ARCHIVE_WHITE_BLUE_MANA = LazyImage(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/white_blue.png"
)
MYSTICAL_ARCHIVE_WHITE_BLACK_MANA = LazyImage(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/white_black.png"
)
MYSTICAL_ARCHIVE_BLUE_BLACK_MANA = LazyImage(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/blue_black.png"
)
MYSTICAL_ARCHIVE_BLUE_RED_MANA = LazyImage(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/blue_red.png"
)
MYSTICAL_ARCHIVE_BLACK_RED_MANA = LazyImage(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/black_red.png"
)
MYSTICAL_ARCHIVE_BLACK_GREEN_MANA = LazyImage(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/black_green.png"
)
MYSTICAL_ARCHIVE_RED_GREEN_MANA = LazyImage(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/red_green.png"
)
MYSTICAL_ARCHIVE_RED_WHITE_MANA = LazyImage(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/red_white.png"
)
MYSTICAL_ARCHIVE_GREEN_WHITE_MANA = LazyImage(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/green_white.png"
)
MYSTICAL_ARCHIVE_GREEN_BLUE_MANA = LazyImage(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/green_blue.png"
)

MYSTICAL_ARCHIVE_COLORLESS_WHITE_MANA = LazyImage(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/colorless_white.png"
)
MYSTICAL_ARCHIVE_COLORLESS_BLUE_MANA = LazyImage(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/colorless_blue.png"
)
MYSTICAL_ARCHIVE_COLORLESS_BLACK_MANA = LazyImage(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/colorless_black.png"
)
MYSTICAL_ARCHIVE_COLORLESS_RED_MANA = LazyImage(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/colorless_red.png"
)
MYSTICAL_ARCHIVE_COLORLESS_GREEN_MANA = LazyImage(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/colorless_green.png"
)

MYSTICAL_ARCHIVE_TWO_WHITE_MANA = LazyImage(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/generic/white.png"
)
MYSTICAL_ARCHIVE_TWO_BLUE_MANA = LazyImage(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/generic/blue.png"
)
MYSTICAL_ARCHIVE_TWO_BLACK_MANA = LazyImage(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/generic/black.png"
)
MYSTICAL_ARCHIVE_TWO_RED_MANA = LazyImage(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/generic/red.png"
)
MYSTICAL_ARCHIVE_TWO_GREEN_MANA = LazyImage(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/generic/green.png"
)
MYSTICAL_ARCHIVE_TWO_COLORLESS_MANA = LazyImage(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/generic/colorless.png"
)

MYSTICAL_ARCHIVE_SYMBOL_PLACEHOLDER_KEY = {
    # Mono-Colored Mana
    "w": Symbol(MYSTICAL_ARCHIVE_WHITE_MANA),
    "u": Symbol(MYSTICAL_ARCHIVE_BLUE_MANA),
    "b": Symbol(MYSTICAL_ARCHIVE_BLACK_MANA),
    "r": Symbol(MYSTICAL_ARCHIVE_RED_MANA),
    "g": Symbol(MYSTICAL_ARCHIVE_GREEN_MANA),
    "c": Symbol(MYSTICAL_ARCHIVE_COLORLESS_MANA),
    # Numbered Mana
    "0": Symbol(MYSTICAL_ARCHIVE_ZERO_MANA),
    "1": Symbol(MYSTICAL_ARCHIVE_ONE_MANA),
    "2": Symbol(MYSTICAL_ARCHIVE_TWO_MANA),
    "3": Symbol(MYSTICAL_ARCHIVE_THREE_MANA),
    "4": Symbol(MYSTICAL_ARCHIVE_FOUR_MANA),
    "5": Symbol(MYSTICAL_ARCHIVE_FIVE_MANA),
    "6": Symbol(MYSTICAL_ARCHIVE_SIX_MANA),
    "7": Symbol(MYSTICAL_ARCHIVE_SEVEN_MANA),
    "8": Symbol(MYSTICAL_ARCHIVE_EIGHT_MANA),
    "9": Symbol(MYSTICAL_ARCHIVE_NINE_MANA),
    # Tapping
    "t": Symbol(MYSTICAL_ARCHIVE_TAP),
    # Variable Mana
    "x": Symbol(MYSTICAL_ARCHIVE_X_MANA),
    # Standard Hybrid Mana
    "w/u": Symbol(MYSTICAL_ARCHIVE_WHITE_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/w": Symbol(MYSTICAL_ARCHIVE_WHITE_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/b": Symbol(MYSTICAL_ARCHIVE_WHITE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/w": Symbol(MYSTICAL_ARCHIVE_WHITE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/b": Symbol(MYSTICAL_ARCHIVE_BLUE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/u": Symbol(MYSTICAL_ARCHIVE_BLUE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/r": Symbol(MYSTICAL_ARCHIVE_BLUE_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/u": Symbol(MYSTICAL_ARCHIVE_BLUE_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/r": Symbol(MYSTICAL_ARCHIVE_BLACK_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/b": Symbol(MYSTICAL_ARCHIVE_BLACK_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/g": Symbol(MYSTICAL_ARCHIVE_BLACK_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/b": Symbol(MYSTICAL_ARCHIVE_BLACK_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/g": Symbol(MYSTICAL_ARCHIVE_RED_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/r": Symbol(MYSTICAL_ARCHIVE_RED_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/w": Symbol(MYSTICAL_ARCHIVE_RED_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/r": Symbol(MYSTICAL_ARCHIVE_RED_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/w": Symbol(MYSTICAL_ARCHIVE_GREEN_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/g": Symbol(MYSTICAL_ARCHIVE_GREEN_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/u": Symbol(MYSTICAL_ARCHIVE_GREEN_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/g": Symbol(MYSTICAL_ARCHIVE_GREEN_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/w": Symbol(MYSTICAL_ARCHIVE_COLORLESS_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/c": Symbol(MYSTICAL_ARCHIVE_COLORLESS_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/u": Symbol(MYSTICAL_ARCHIVE_COLORLESS_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/c": Symbol(MYSTICAL_ARCHIVE_COLORLESS_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/b": Symbol(MYSTICAL_ARCHIVE_COLORLESS_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/c": Symbol(MYSTICAL_ARCHIVE_COLORLESS_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/r": Symbol(MYSTICAL_ARCHIVE_COLORLESS_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/c": Symbol(MYSTICAL_ARCHIVE_COLORLESS_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/g": Symbol(MYSTICAL_ARCHIVE_COLORLESS_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/c": Symbol(MYSTICAL_ARCHIVE_COLORLESS_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    # Hybrid Generic Mana
    "2/w": Symbol(MYSTICAL_ARCHIVE_TWO_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/2": Symbol(MYSTICAL_ARCHIVE_TWO_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/u": Symbol(MYSTICAL_ARCHIVE_TWO_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/2": Symbol(MYSTICAL_ARCHIVE_TWO_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/b": Symbol(MYSTICAL_ARCHIVE_TWO_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/2": Symbol(MYSTICAL_ARCHIVE_TWO_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/r": Symbol(MYSTICAL_ARCHIVE_TWO_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/2": Symbol(MYSTICAL_ARCHIVE_TWO_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/g": Symbol(MYSTICAL_ARCHIVE_TWO_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/2": Symbol(MYSTICAL_ARCHIVE_TWO_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/c": Symbol(MYSTICAL_ARCHIVE_TWO_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/2": Symbol(MYSTICAL_ARCHIVE_TWO_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
}


class JapaneseMysticalArchiveHorizontal(RegularCard):
    """
    A layered image representing a Japanese Mystical Archive frame with a horizontal
    title box (unlike JapaneseMysticalArchive's vertical, expanding title box).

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
    MANA_SYMBOL_KEY = MYSTICAL_ARCHIVE_SYMBOL_PLACEHOLDER_KEY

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

        # Fonts
        self.TITLE_FONT = NUD_MOTOYA_EX_APORO
        self.TYPE_FONT = NUD_MOTOYA_EX_APORO
        self.RULES_TEXT_FONT = DF_MARU_GOTHIC
        self.RULES_TEXT_FONT_ITALICS = KLEE_ONE

        # Title Box
        self.TITLE_BOX_X = 138
        self.TITLE_BOX_Y = 113
        self.TITLE_BOX_WIDTH = 1731
        self.TITLE_BOX_HEIGHT = 162

        # Mana Cost
        self.MANA_COST_SYMBOL_SHADOW_OFFSET = (0, 0)

        # Title Text
        self.TITLE_X = 170
        self.TITLE_BOTTOM_Y = 256
        self.TITLE_WIDTH = 1688
        self.TITLE_FONT_COLOR = (255, 255, 255)

        # Type Box
        self.TYPE_BOX_Y = 1573
        self.TYPE_BOX_HEIGHT = 124

        # Type Text
        self.TYPE_X = 171
        self.TYPE_BOTTOM_Y = 1682
        self.TYPE_WIDTH = 1667

        # Rules Text Box
        self.RULES_BOX_X = 158
        self.RULES_BOX_Y = 1734
        self.RULES_BOX_WIDTH = 1696
        self.RULES_BOX_HEIGHT = 854

        # Rules Text
        self.RULES_TEXT_X = 170
        self.RULES_TEXT_Y = 1746
        self.RULES_TEXT_WIDTH = 1672
        self.RULES_TEXT_HEIGHT = 830

        # Set / Rarity Symbol
        self.SET_SYMBOL_X = 1721
        self.SET_SYMBOL_Y = 1576
