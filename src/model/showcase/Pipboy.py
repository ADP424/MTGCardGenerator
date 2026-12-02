from constants import NEO_SANS, NEO_SANS_ITALICS, OCR_A
from model.Layer import Layer
from model.regular.RegularCard import RegularCard


class Pipboy(RegularCard):
    """
    A layered image representing a card with the Fallout Pip-Boy showcase frame and all the collection info
    on it, with all relevant card metadata.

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

        # Title Text
        self.TITLE_X = 180
        self.TITLE_BOTTOM_Y = 286
        self.TITLE_MAX_FONT_SIZE = 89
        self.TITLE_FONT = OCR_A
        self.TITLE_FONT_COLOR = (255, 255, 255)

        # Type Text
        self.TYPE_X = 173
        self.TYPE_BOTTOM_Y = 1730
        self.TYPE_MAX_FONT_SIZE = 82
        self.TYPE_FONT = NEO_SANS
        self.TYPE_FONT_COLOR = (255, 255, 255)

        # Rules Text Box
        self.RULES_BOX_X = 207
        self.RULES_BOX_Y = 1815
        self.RULES_BOX_WIDTH = 1596
        self.RULES_BOX_HEIGHT = 729

        # Rules Text
        self.RULES_TEXT_X = 207
        self.RULES_TEXT_Y = 1815
        self.RULES_TEXT_WIDTH = 1596
        self.RULES_TEXT_HEIGHT = 729
        self.RULES_TEXT_FONT = NEO_SANS
        self.RULES_TEXT_FONT_ITALICS = NEO_SANS_ITALICS
        self.RULES_TEXT_MAX_FONT_SIZE = 76
        self.RULES_TEXT_FONT_COLOR = (255, 255, 255)

        # Power & Toughness Text
        self.POWER_TOUGHNESS_X = 1593
        self.POWER_TOUGHNESS_Y = 2514
        self.POWER_TOUGHNESS_WIDTH = 276
        self.POWER_TOUGHNESS_HEIGHT = 130
        self.POWER_TOUGHNESS_FONT = OCR_A
        self.POWER_TOUGHNESS_FONT_SIZE = 105
        self.POWER_TOUGHNESS_FONT_COLOR = (255, 255, 255)

        # Set Symbol
        self.SET_SYMBOL_WIDTH = 116

        # Other
        self.HOLO_STAMP_X = 896
        self.HOLO_STAMP_Y = 2548
