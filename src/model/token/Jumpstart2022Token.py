from constants import BELEREN_BOLD_SMALL_CAPS, GOTHAM_BOLD
from model.Layer import Layer
from model.regular.RegularCard import RegularCard
from model.token.Token import Token


class Jumpstart2022Token(Token):
    """
    A Jumpstart 2022 pack front card (`showcase/token/jumpstart_2022`): full art fading to black at the bottom,
    with a large centered title, a small-caps subtitle (the type line cells) under it, and the pack's
    colors (the mana cost cell) centered under that. There's no rules text box.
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
        self.TITLE_BOX_X = 95
        self.TITLE_BOX_Y = 2010
        self.TITLE_BOX_WIDTH = 1820
        self.TITLE_BOX_HEIGHT = 200

        # Title Text
        self.TITLE_X = 95
        self.TITLE_BOTTOM_Y = 2185
        self.TITLE_WIDTH = 1820
        self.TITLE_MAX_FONT_SIZE = 150
        self.TITLE_FONT = GOTHAM_BOLD
        self.TITLE_FONT_COLOR = (255, 255, 255)

        # Mana Cost (the pack's color identity, centered under the subtitle)
        self.MANA_COST_BOX_Y = 2281
        self.MANA_COST_SYMBOL_SIZE = 134
        self.MANA_COST_SYMBOL_SHADOW_OFFSET = (0, 0)
        self.MANA_COST_ALIGN = "center"

        # Type Box (the subtitle)
        self.TYPE_BOX_Y = 2170

        # Type Text
        self.TYPE_X = 95
        self.TYPE_BOTTOM_Y = 2260
        self.TYPE_WIDTH = 1820
        self.TYPE_MAX_FONT_SIZE = 84
        self.TYPE_FONT = BELEREN_BOLD_SMALL_CAPS
        self.TYPE_FONT_COLOR = (255, 255, 255)
        self.TYPE_TEXT_ALIGN = "center"

        # Set / Rarity Symbol (centered under the colors, above the footer)
        self.SET_SYMBOL_X = (self.CARD_WIDTH - self.SET_SYMBOL_WIDTH) // 2
        self.SET_SYMBOL_Y = 2470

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
            Whether to put the watermark on the card or not. Ignored; a Jumpstart front card has no text box
            for a watermark.

        create_rarity_symbol_layer: bool, default: True
            Whether to put the rarity/set symbol on the card or not.

        create_footer_layer: bool, default: True
            Whether to put the footer collector info on the bottom of the card or not.

        create_mana_cost_layer: bool, default: True
            Whether to put the mana cost of the card on it or not.

        create_title_layer: bool, default: True
            Whether to put the title of the card on it or not.

        create_type_layer: bool, default: True
            Whether to put the type line of the card on it or not.

        create_rules_text_layer: bool, default: True
            Whether to put the rules text of the card on it or not. Ignored; a Jumpstart front card never
            has rules text.

        create_power_toughness_layer: bool, default: True
            Whether to put the power & toughness of the card on it or not. Ignored; a Jumpstart front card
            never has a power/toughness.

        create_overlay_layers: bool, default: True
            Whether to put the overlays on top of the card after everything else or not.
        """

        super().create_layers(
            create_art_layer,
            create_frame_layers,
            False,  # a Jumpstart front card has no text box for a watermark
            create_rarity_symbol_layer,
            create_footer_layer,
            create_mana_cost_layer,
            create_title_layer,
            create_type_layer,
            False,  # a Jumpstart front card never has rules text
            False,  # a Jumpstart front card never has a power/toughness
            create_overlay_layers,
        )

    def _create_mana_cost_layer(self):
        """
        Draw the mana cost on its own row under the subtitle, rather than in the title box, so the
        title is centered across the full width instead of shrinking around it.
        """

        title_box_y = self.TITLE_BOX_Y
        self.TITLE_BOX_Y = self.MANA_COST_BOX_Y
        try:
            super()._create_mana_cost_layer()
        finally:
            self.TITLE_BOX_Y = title_box_y
            self.mana_cost_x = float("inf")

    def _create_type_layer(self):
        """
        Draw the subtitle across the full width: the set symbol isn't on its row, so it mustn't
        limit the subtitle's width the way it does a regular type line.
        """

        set_symbol_x = self.SET_SYMBOL_X
        self.SET_SYMBOL_X = float("inf")
        try:
            super()._create_type_layer()
        finally:
            self.SET_SYMBOL_X = set_symbol_x
