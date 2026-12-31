from constants import MANA_SYMBOLS_PATH
from model.Layer import Layer
from model.regular.RegularCard import RegularCard
from model.Symbol import Symbol
from utils import LazyImage

# Mana Symbols
NEON_WHITE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/white.png")
NEON_BLUE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/blue.png")
NEON_BLACK_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/black.png")
NEON_RED_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/red.png")
NEON_GREEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/green.png")
NEON_COLORLESS_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/colorless.png")

NEON_ZERO_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/0.png")
NEON_ONE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/1.png")
NEON_TWO_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/2.png")
NEON_THREE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/3.png")
NEON_FOUR_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/4.png")
NEON_FIVE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/5.png")
NEON_SIX_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/6.png")
NEON_SEVEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/7.png")
NEON_EIGHT_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/8.png")
NEON_NINE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/9.png")

NEON_X_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/custom/neon/variable/x.png")

NEON_TAP = LazyImage(f"{MANA_SYMBOLS_PATH}/custom/neon/tap/tap.png")

NEON_SYMBOL_PLACEHOLDER_KEY = {
    # Mono-Colored Mana
    "w": Symbol(NEON_WHITE_MANA),
    "u": Symbol(NEON_BLUE_MANA),
    "b": Symbol(NEON_BLACK_MANA),
    "r": Symbol(NEON_RED_MANA),
    "g": Symbol(NEON_GREEN_MANA),
    "c": Symbol(NEON_COLORLESS_MANA),
    # Numbered Mana
    "0": Symbol(NEON_ZERO_MANA),
    "1": Symbol(NEON_ONE_MANA),
    "2": Symbol(NEON_TWO_MANA),
    "3": Symbol(NEON_THREE_MANA),
    "4": Symbol(NEON_FOUR_MANA),
    "5": Symbol(NEON_FIVE_MANA),
    "6": Symbol(NEON_SIX_MANA),
    "7": Symbol(NEON_SEVEN_MANA),
    "8": Symbol(NEON_EIGHT_MANA),
    "9": Symbol(NEON_NINE_MANA),
    # Tapping
    "t": Symbol(NEON_TAP),
    # Variable Mana
    "x": Symbol(NEON_X_MANA),
}


class Neon(RegularCard):
    """
    A layered image representing a card with a custom neon frame and all the collection info on
    it, with all relevant card metadata. Every text element is positioned exactly as it would be
    on a regular card, but rendered in white to match the frame's neon glow, and mana symbols are
    drawn from a dedicated neon symbol set.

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
    MANA_SYMBOL_KEY = NEON_SYMBOL_PLACEHOLDER_KEY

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

        # Mana Cost
        self.MANA_COST_TEXT_COLOR = (255, 255, 255)
        self.MANA_COST_SYMBOL_SHADOW_OFFSET = (0, 0)

        # Title Text
        self.TITLE_FONT_COLOR = (255, 255, 255)

        # Type Text
        self.TYPE_FONT_COLOR = (255, 255, 255)

        # Rules Text
        self.RULES_TEXT_FONT_COLOR = (255, 255, 255)

        # Power & Toughness Text
        self.POWER_TOUGHNESS_FONT_COLOR = (255, 255, 255)
