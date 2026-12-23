from constants import CARD_FRAME_LAYOUT_EXTRAS
from model.Layer import Layer
from model.regular.RegularCard import RegularCard
from model.showcase.storybook.StorybookAdventure import StorybookAdventure


class StorybookAdventureMultiverseLegends(StorybookAdventure):
    """
    A layered image representing a Multiverse Legends storybook showcase adventure card (the frames in
    `showcase/storybook/adventure/`) and all the collection info on it, with all relevant card metadata.
    Unlike the Throne of Eldraine frames `StorybookAdventure` is laid out for, these have no leaf ornaments
    on the title and type bars, so the title and the left-aligned type line take the regular positions.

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

        has_pip = "pip" in self.get_metadata(CARD_FRAME_LAYOUT_EXTRAS, [])

        # Title Box (RegularCard's)
        self.TITLE_BOX_X = 121
        self.TITLE_BOX_Y = 141
        self.TITLE_BOX_WIDTH = 1759

        # Title Text (RegularCard's)
        self.TITLE_X = 172

        # Type Text (RegularCard's)
        self.TYPE_X = 172 if not has_pip else 267
        self.TYPE_WIDTH = 1667 if not has_pip else 1572
        self.PRIMARY_TYPE_TEXT_ALIGN = "left"

        # Adventure Rules Text Box (the left page's parchment starts a little lower than on the Eldraine frames)
        self.ADVENTURE_RULES_BOX_Y = 2080
        self.ADVENTURE_RULES_BOX_HEIGHT = 420

        # Adventure Rules Text
        self.ADVENTURE_RULES_TEXT_Y = 2083
        self.ADVENTURE_RULES_TEXT_HEIGHT = 420
