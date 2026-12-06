from constants import (
    PLANESWALKER_ABILITY_BODY_SOLID_EVEN,
    PLANESWALKER_ABILITY_BODY_SOLID_ODD,
    PLANESWALKER_ABILITY_TOP_SOLID_EVEN,
    PLANESWALKER_ABILITY_TOP_SOLID_ODD,
)
from model.Layer import Layer
from model.planeswalker.Planeswalker import Planeswalker
from model.regular.RegularCard import RegularCard


class DoubleFeaturePlaneswalker(Planeswalker):
    """
    A layered image representing a planeswalker with a Double Feature frame and all the collection info on it,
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

        # Mana Cost
        self.MANA_COST_TEXT_COLOR = (255, 255, 255)

        # Title Text
        self.TITLE_FONT_COLOR = (255, 255, 255)

        # Type Text
        self.TYPE_FONT_COLOR = (255, 255, 255)

        # Planeswalker Ability Backgrounds
        self.ABILITY_BODY_EVEN = PLANESWALKER_ABILITY_BODY_SOLID_EVEN
        self.ABILITY_BODY_ODD = PLANESWALKER_ABILITY_BODY_SOLID_ODD
        self.ABILITY_TOP_EVEN = PLANESWALKER_ABILITY_TOP_SOLID_EVEN
        self.ABILITY_TOP_ODD = PLANESWALKER_ABILITY_TOP_SOLID_ODD
