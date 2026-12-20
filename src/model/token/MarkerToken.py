from model.Layer import Layer
from model.regular.RegularCard import RegularCard
from model.token.Token import Token


class MarkerToken(Token):
    """
    A marker/reminder card (`token/marker`), e.g. for a designation like the city's blessing: there's
    no type line or mana cost, the title sits in the bar a short token would use for its type line,
    and the rules text is white on the dark text box. Base class for the other marker-style tokens.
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
        self.TITLE_BOX_Y = 1903

        # Title Text
        self.TITLE_BOTTOM_Y = 2030

        # Rules Text Box
        self.RULES_BOX_Y = 2084
        self.RULES_BOX_HEIGHT = 505

        # Rules Text
        self.RULES_TEXT_Y = 2084
        self.RULES_TEXT_HEIGHT = 505
        self.RULES_TEXT_FONT_COLOR = (255, 255, 255)

        # Set / Rarity Symbol
        self.SET_SYMBOL_Y = 1919

    def create_layers(
        self,
        create_art_layer: bool = True,
        create_frame_layers: bool = True,
        create_watermark_layer: bool = True,
        create_rarity_symbol_layer: bool = True,
        create_footer_layer: bool = True,
        create_mana_cost_layer: bool = True,
        create_title_layer: bool = True,
        create_type_layer: bool = True,
        create_rules_text_layer: bool = True,
        create_power_toughness_layer: bool = True,
        create_overlay_layers: bool = True,
    ):
        """
        Append every frame, text, and collector layer to the card based on `self.metadata`.

        Parameters
        ----------
        create_art_layer: bool, default: True
            Whether to put the card's art in or not.

        create_frame_layers: bool, default: True
            Whether to put the card's frames on or not.

        create_watermark_layer: bool, default: True
            Whether to put the watermark on the card or not.

        create_rarity_symbol_layer: bool, default: True
            Whether to put the rarity/set symbol on the card or not.

        create_footer_layer: bool, default: True
            Whether to put the footer collector info on the bottom of the card or not.

        create_mana_cost_layer: bool, default: True
            Whether to put the mana cost of the card on it or not. Ignored; a marker card never has a mana cost.

        create_title_layer: bool, default: True
            Whether to put the title of the card on it or not.

        create_type_layer: bool, default: True
            Whether to put the type line of the card on it or not. Ignored; a marker card never has a type line.

        create_rules_text_layer: bool, default: True
            Whether to put the rules text of the card on it or not.

        create_power_toughness_layer: bool, default: True
            Whether to put the power & toughness of the card on it or not. Ignored; a marker card never has
            a power/toughness.

        create_overlay_layers: bool, default: True
            Whether to put the overlays on top of the card after everything else or not.
        """

        super().create_layers(
            create_art_layer,
            create_frame_layers,
            create_watermark_layer,
            create_rarity_symbol_layer,
            create_footer_layer,
            False,  # a marker card never has a mana cost
            create_title_layer,
            False,  # a marker card never has a type line
            create_rules_text_layer,
            False,  # a marker card never has a power/toughness
            create_overlay_layers,
        )
