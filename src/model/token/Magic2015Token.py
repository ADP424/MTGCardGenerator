from constants import CARD_FRAME_LAYOUT_EXTRAS
from model.Layer import Layer
from model.regular.RegularCard import RegularCard
from model.token.Token import Token

MAGIC_2015_TITLE_COLOR = (253, 227, 103)


class Magic2015Token(Token):
    """
    A token in the bordered Magic 2015-era frame (`token/magic_2015/regular/`): a regular token's text
    layout, but the art sits inside an arched window and the title is gold.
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

        # Title Text
        extras = self.get_metadata(CARD_FRAME_LAYOUT_EXTRAS, [])
        self.TITLE_FONT_COLOR = MAGIC_2015_TITLE_COLOR if "white" not in extras and "light" not in extras else (0, 0, 0)
