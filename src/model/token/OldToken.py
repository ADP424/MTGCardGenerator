from constants import MPLANTIN
from model.Layer import Layer
from model.old.OriginalCard import OriginalCard
from model.regular.RegularCard import RegularCard


class OldToken(OriginalCard):
    """
    A token in the original, pre-Eighth Edition bordered style (`old/token/`): white drop-shadowed
    MPlantin title and type, black rules text on a parchment scroll, and a centered artist credit.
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
        self.TITLE_BOX_X = 228
        self.TITLE_BOX_Y = 130
        self.TITLE_BOX_WIDTH = 1555
        self.TITLE_BOX_HEIGHT = 160

        # Title Text
        self.TITLE_X = 228
        self.TITLE_BOTTOM_Y = 260
        self.TITLE_WIDTH = 1555
        self.TITLE_MAX_FONT_SIZE = 134
        self.TITLE_FONT = MPLANTIN
        self.TITLE_TEXT_ALIGN = "center"

        # Type Box
        self.TYPE_BOX_Y = 1835

        # Type Text
        self.TYPE_X = 314
        self.TYPE_BOTTOM_Y = 1962
        self.TYPE_WIDTH = 1383

        # Rules Text Box
        self.RULES_BOX_X = 362
        self.RULES_BOX_Y = 2005
        self.RULES_BOX_WIDTH = 1286
        self.RULES_BOX_HEIGHT = 394

        # Rules Text
        self.RULES_TEXT_X = 362
        self.RULES_TEXT_Y = 2005
        self.RULES_TEXT_WIDTH = 1286
        self.RULES_TEXT_HEIGHT = 394
        self.RULES_TEXT_MAX_FONT_SIZE = 101

        # Power & Toughness Text
        self.POWER_TOUGHNESS_X = 1508
        self.POWER_TOUGHNESS_Y = 2440
        self.POWER_TOUGHNESS_WIDTH = 275
        self.POWER_TOUGHNESS_HEIGHT = 160
        self.POWER_TOUGHNESS_FONT_SIZE = 121

        # Set / Rarity Symbol
        self.SET_SYMBOL_WIDTH = 100
        self.SET_SYMBOL_X = 1607
        self.SET_SYMBOL_Y = 1858

        # Footer
        self.FOOTER_Y = 2430
        self.FOOTER_FONT_SIZE = 66

    def _create_footer_layer(self):
        """
        Draw the artist credit like any original-frame card, then center it horizontally.
        """

        footer_count = len(self.text_layers)
        super()._create_footer_layer()
        if len(self.text_layers) == footer_count:
            return

        layer = self.text_layers[-1]
        bbox = layer.image.getbbox()
        if bbox is None:
            return
        layer.image = layer.image.crop((bbox[0], 0, bbox[2], layer.image.height))
        layer.position = ((self.CARD_WIDTH - layer.image.width) // 2, layer.position[1])
