from model.Layer import Layer
from model.regular.RegularCard import RegularCard


class Storybook(RegularCard):
    """
    A layered image representing a storybook showcase (Multiverse Legends) non-adventure card and all the
    collection info on it, with all relevant card metadata. Uses the frames in `showcase/storybook/`: the regular
    title and type line, the P/T and set symbol of `StorybookAdventureMultiverseLegends`, and rules text that
    spans both pages of the open book.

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

        # Rules Text Box (both pages of the open book)
        self.RULES_BOX_X = 150
        self.RULES_BOX_Y = 1800
        self.RULES_BOX_WIDTH = 1680
        self.RULES_BOX_HEIGHT = 700

        # Rules Text
        self.RULES_TEXT_X = 160
        self.RULES_TEXT_Y = 1800
        self.RULES_TEXT_WIDTH = 1660
        self.RULES_TEXT_HEIGHT = 700

        # Power & Toughness Text
        self.POWER_TOUGHNESS_X = 1562
        self.POWER_TOUGHNESS_Y = 2500
        self.POWER_TOUGHNESS_WIDTH = 354
        self.POWER_TOUGHNESS_HEIGHT = 169

        # Set / Rarity Symbol
        self.SET_SYMBOL_X = 1732
        self.SET_SYMBOL_Y = 1620
        self.SET_SYMBOL_WIDTH = 99
