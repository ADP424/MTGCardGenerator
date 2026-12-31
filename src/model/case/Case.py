from constants import CARD_RULES_TEXT
from model.Layer import Layer
from model.regular.RegularCard import RegularCard


class Case(RegularCard):
    """
    A layered image representing an enchantment case and all the collection info on it,
    with all relevant card metadata.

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

        # Type Box
        self.TYPE_BOX_Y = 2384

        # Type Text
        self.TYPE_BOTTOM_Y = 2508

        # Rules Text Box
        self.RULES_BOX_X = 1007
        self.RULES_BOX_Y = 319
        self.RULES_BOX_WIDTH = 849
        self.RULES_BOX_HEIGHT = 2039

        # Rules Text
        self.RULES_TEXT_X = 1007
        self.RULES_TEXT_Y = 319
        self.RULES_TEXT_WIDTH = 849
        self.RULES_TEXT_HEIGHT = 2039
        self.RULES_TEXT_MAX_FONT_SIZE = 97

        # Watermark
        self.WATERMARK_HEIGHT_TO_RULES_TEXT_HEIGHT_SCALE = 0.315

        # Set / Rarity Symbol
        self.SET_SYMBOL_X = 1749
        self.SET_SYMBOL_Y = 2405
        self.SET_SYMBOL_WIDTH = 107

    def _create_rules_text_layer(self):
        """
        Process MTG rules text in the rules text box, exchanging placeholders for symbols and text formatting,
        and append it to `self.text_layers`.
        """

        full_rules_text = self.get_metadata(CARD_RULES_TEXT)

        sections = [section.strip() for section in full_rules_text.split("{end}")]
        self.set_metadata(CARD_RULES_TEXT, "{divider}".join(sections))
        super()._create_rules_text_layer()

        self.set_metadata(CARD_RULES_TEXT, full_rules_text)
