from model.Layer import Layer
from model.regular.RegularCard import RegularCard
from model.token.MarkerToken import MarkerToken


class MonarchToken(MarkerToken):
    """
    The Monarch card (`token/monarch/`): a marker card with an ornate gold frame, a gold title, and
    black rules text on a light text box.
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

        # Title Box
        self.TITLE_BOX_Y = 1771

        # Title Text
        self.TITLE_BOTTOM_Y = 1898
        self.TITLE_FONT_COLOR = (244, 206, 128)

        # Rules Text Box
        self.RULES_BOX_Y = 1952
        self.RULES_BOX_HEIGHT = 640

        # Rules Text
        self.RULES_TEXT_Y = 1952
        self.RULES_TEXT_HEIGHT = 640
        self.RULES_TEXT_FONT_COLOR = (0, 0, 0)

        # Set / Rarity Symbol
        self.SET_SYMBOL_Y = 1787
