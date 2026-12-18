from model.Layer import Layer
from model.regular.RegularCard import RegularCard


class Draconic(RegularCard):
    """
    A layered image representing a draconic showcase card and all the collection info on it,
    with all relevant card metadata.

    Attributes
    ----------
    metadata : dict[str, str | list], optional
        Information about the card (title, mana cost, rules text, frame, etc.)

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

        # Title Box (the draconic title bar sits ~19px lower than the regular one)
        self.TITLE_BOX_Y = 160
        self.TITLE_BOTTOM_Y = 287

        # Rules Text (the dragons' tails bulge into both sides of the text box)
        self.RULES_BOX_X = 172
        self.RULES_BOX_Y = 1765
        self.RULES_BOX_WIDTH = 1666
        self.RULES_BOX_HEIGHT = 812
        self.RULES_TEXT_X = 172
        self.RULES_TEXT_Y = 1765
        self.RULES_TEXT_WIDTH = 1666
        self.RULES_TEXT_HEIGHT = 812

        # Power & Toughness Text (the draconic P/T box sits a little higher than the regular one)
        self.POWER_TOUGHNESS_Y = 2481
