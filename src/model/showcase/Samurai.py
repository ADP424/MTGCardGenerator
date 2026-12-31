from constants import LIGHT_RULES_DIVIDING_LINE
from model.Layer import Layer
from model.regular.RegularCard import RegularCard


class Samurai(RegularCard):
    """
    A layered image representing a card with the Kamigawa: Neon Dynasty Samurai showcase frame and all the collection
    info on it, with all relevant card metadata.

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
    RULES_TEXT_DIVIDER = LIGHT_RULES_DIVIDING_LINE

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

        # Title Box (the crown's ornaments push the title bar ~48px below the regular one)
        self.TITLE_BOX_Y = 189

        # Title Text
        self.TITLE_BOTTOM_Y = 316
        self.TITLE_FONT_COLOR = (255, 255, 255)

        # Type Text
        self.TYPE_FONT_COLOR = (255, 255, 255)

        # Rules Text (the tassels hang down both sides of the text box)
        self.RULES_BOX_X = 155
        self.RULES_BOX_Y = 1790
        self.RULES_BOX_WIDTH = 1700
        self.RULES_BOX_HEIGHT = 761
        self.RULES_TEXT_X = 155
        self.RULES_TEXT_Y = 1790
        self.RULES_TEXT_WIDTH = 1700
        self.RULES_TEXT_HEIGHT = 761
        self.RULES_TEXT_MAX_FONT_SIZE = 100
        self.RULES_TEXT_FONT_COLOR = (255, 255, 255)

        # Power & Toughness Text
        self.POWER_TOUGHNESS_Y = 2513
        self.POWER_TOUGHNESS_FONT_COLOR = (255, 255, 255)

        # Set / Rarity Symbol (clear of the rope knot on the right end of the type bar)
        self.SET_SYMBOL_X = 1709

        # Other
        self.HOLO_STAMP_X = 875
        self.HOLO_STAMP_Y = 2553
