from constants import BELEREN_BOLD
from model.Layer import Layer
from model.regular.RegularCard import RegularCard
from model.token.MarkerToken import MarkerToken


class InitiativeToken(MarkerToken):
    """
    The Initiative card (`token/initiative`): a marker card with a tall token's text box, and a title
    in regular (not small caps) Beleren.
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
        self.TITLE_BOX_Y = 1591

        # Title Text
        self.TITLE_BOTTOM_Y = 1715
        self.TITLE_FONT = BELEREN_BOLD

        # Rules Text Box
        self.RULES_BOX_Y = 1762
        self.RULES_BOX_HEIGHT = 835

        # Rules Text
        self.RULES_TEXT_Y = 1762
        self.RULES_TEXT_HEIGHT = 835

        # Set / Rarity Symbol
        self.SET_SYMBOL_Y = 1605
