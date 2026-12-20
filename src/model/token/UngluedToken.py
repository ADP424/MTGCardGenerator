from model.Layer import Layer
from model.regular.RegularCard import RegularCard
from model.token.OldToken import OldToken


class UngluedToken(OldToken):
    """
    An Unglued-style token (`showcase/token/unglued/`): art in an oval window, with no title, type line, or
    rules text. Only the power/toughness, set symbol, and a centered artist credit are drawn.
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

        # Power & Toughness Text
        self.POWER_TOUGHNESS_X = 1623
        self.POWER_TOUGHNESS_Y = 2520

        # Set / Rarity Symbol (bottom left, mirroring the power/toughness)
        self.SET_SYMBOL_X = 218
        self.SET_SYMBOL_Y = 2546

        # Footer
        self.FOOTER_Y = 2484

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
            Whether to put the watermark on the card or not. Ignored; an Unglued token has no text box for a watermark.

        create_rarity_symbol_layer: bool, default: True
            Whether to put the rarity/set symbol on the card or not.

        create_footer_layer: bool, default: True
            Whether to put the footer collector info on the bottom of the card or not.

        create_mana_cost_layer: bool, default: True
            Whether to put the mana cost of the card on it or not. Ignored; an Unglued token never has a mana cost.

        create_title_layer: bool, default: True
            Whether to put the title of the card on it or not. Ignored; an Unglued token never has a title.

        create_type_layer: bool, default: True
            Whether to put the type line of the card on it or not. Ignored; an Unglued token never has a type line.

        create_rules_text_layer: bool, default: True
            Whether to put the rules text of the card on it or not. Ignored; an Unglued token never has rules text.

        create_power_toughness_layer: bool, default: True
            Whether to put the power & toughness of the card on it or not.

        create_overlay_layers: bool, default: True
            Whether to put the overlays on top of the card after everything else or not.
        """

        super().create_layers(
            create_art_layer,
            create_frame_layers,
            False,  # an Unglued token has no text box for a watermark
            create_rarity_symbol_layer,
            create_footer_layer,
            False,  # an Unglued token never has a mana cost
            False,  # an Unglued token never has a title
            False,  # an Unglued token never has a type line
            False,  # an Unglued token never has rules text
            create_power_toughness_layer,
            create_overlay_layers,
        )
