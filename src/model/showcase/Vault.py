from model.Layer import Layer
from model.regular.RegularCard import RegularCard


class Vault(RegularCard):
    """
    A layered image representing a card with the Vault showcase frame and all the collection info on it,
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

        # Title Box (the mana cost sits lower and further in than on a regular frame)
        self.TITLE_BOX_Y = 155
        self.TITLE_BOX_WIDTH = 1743

        # Title Text
        self.TITLE_X = 173
        self.TITLE_BOTTOM_Y = 274

        # Rules Text Box (matches showcase/vault/mask/rules)
        self.RULES_BOX_X = 163
        self.RULES_BOX_Y = 1763
        self.RULES_BOX_WIDTH = 1685
        self.RULES_BOX_HEIGHT = 813

        # Rules Text
        self.RULES_TEXT_X = 163
        self.RULES_TEXT_Y = 1763
        self.RULES_TEXT_WIDTH = 1685
        self.RULES_TEXT_HEIGHT = 813

        # Power & Toughness Text
        self.POWER_TOUGHNESS_X = 1561
        self.POWER_TOUGHNESS_Y = 2491
