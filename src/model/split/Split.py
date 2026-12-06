from constants import (
    CARD_ADDITIONAL_TITLES,
    CARD_MANA_COST,
    CARD_RULES_TEXT,
    CARD_SUBTYPES,
    CARD_SUPERTYPES,
    CARD_TITLE,
    CARD_TYPES,
    CARD_WATERMARK,
    CARD_WATERMARK_COLOR,
)
from model.Layer import Layer
from model.regular.RegularCard import RegularCard


class Split(RegularCard):
    """
    A layered image representing a split card and all the collection info on it,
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

        # Overall Card
        self.CARD_WIDTH = 2814
        self.CARD_HEIGHT = 2010

        # First Title Box
        self.FIRST_TITLE_BOX_X = 259
        self.FIRST_TITLE_BOX_Y = self.TITLE_BOX_Y
        self.FIRST_TITLE_BOX_WIDTH = 1126
        self.FIRST_TITLE_BOX_HEIGHT = self.TITLE_BOX_HEIGHT

        # Second Title Box
        self.SECOND_TITLE_BOX_X = 1542
        self.SECOND_TITLE_BOX_Y = self.TITLE_BOX_Y
        self.SECOND_TITLE_BOX_WIDTH = 1126
        self.SECOND_TITLE_BOX_HEIGHT = self.TITLE_BOX_HEIGHT

        # First Title Text
        self.FIRST_TITLE_X = 299
        self.FIRST_TITLE_BOTTOM_Y = 265
        self.FIRST_TITLE_WIDTH = 1151

        # Second Title Text
        self.SECOND_TITLE_X = 1583
        self.SECOND_TITLE_BOTTOM_Y = 265
        self.SECOND_TITLE_WIDTH = 1151

        # Type Box
        self.TYPE_BOX_Y = 1092
        self.TYPE_BOX_HEIGHT = 103

        # Type Text
        self.TYPE_MAX_FONT_SIZE = 60
        self.TYPE_MIN_FONT_SIZE = 6

        # First Type Text
        self.FIRST_TYPE_X = 297
        self.FIRST_TYPE_BOTTOM_Y = 1168
        self.FIRST_TYPE_WIDTH = 1143

        # Second Type Text
        self.SECOND_TYPE_X = 1580
        self.SECOND_TYPE_BOTTOM_Y = 1168
        self.SECOND_TYPE_WIDTH = 1143

        # First Rules Text Box
        self.FIRST_RULES_BOX_X = 284
        self.FIRST_RULES_BOX_Y = 1215
        self.FIRST_RULES_BOX_WIDTH = 1100
        self.FIRST_RULES_BOX_HEIGHT = 705

        # Second Rules Text Box
        self.SECOND_RULES_BOX_X = 1568
        self.SECOND_RULES_BOX_Y = 1215
        self.SECOND_RULES_BOX_WIDTH = 1100
        self.SECOND_RULES_BOX_HEIGHT = 705

        # First Rules Text
        self.FIRST_RULES_TEXT_X = 284
        self.FIRST_RULES_TEXT_Y = 1215
        self.FIRST_RULES_TEXT_WIDTH = 1100
        self.FIRST_RULES_TEXT_HEIGHT = 705

        # Second Rules Text
        self.SECOND_RULES_TEXT_X = 1568
        self.SECOND_RULES_TEXT_Y = 1215
        self.SECOND_RULES_TEXT_WIDTH = 1100
        self.SECOND_RULES_TEXT_HEIGHT = 705

        # First Set / Rarity Symbol
        self.FIRST_SET_SYMBOL_X = 1300
        self.FIRST_SET_SYMBOL_Y = 1103
        self.FIRST_SET_SYMBOL_WIDTH = 80

        # Second Set / Rarity Symbol
        self.SECOND_SET_SYMBOL_X = 2581
        self.SECOND_SET_SYMBOL_Y = 1103
        self.SECOND_SET_SYMBOL_WIDTH = 80

        # Footer
        # All RELATIVE values assume 0 degree rotation, the way the text would be read
        # This means width, height, tab length, etc. but NOT x or y coordinates
        self.FOOTER_ROTATION = 270
        self.FOOTER_X = 0
        self.FOOTER_Y = 126
        self.FOOTER_WIDTH = 1747
        self.FOOTER_HEIGHT = 182

        # Other
        self.HOLO_STAMP_X = float("inf")
        self.HOLO_STAMP_Y = float("inf")

        self.first_mana_cost_x = float("inf")
        self.second_mana_cost_x = float("inf")

    def _create_watermark_layer(self):
        """
        Process two watermark images and append them to `self.collector_layers`
        (one for each rules text box because it's a room). Assumes the image is in RGBA format.
        """

        full_watermark = self.get_metadata(CARD_WATERMARK)
        full_watermark_colors = self.get_metadata(CARD_WATERMARK_COLOR)
        (first_watermark, first_watermark_colors), (second_watermark, second_watermark_colors) = (
            self._get_watermark_entries(2)
        )

        self.RULES_BOX_X = self.FIRST_RULES_BOX_X
        self.RULES_BOX_Y = self.FIRST_RULES_BOX_Y
        self.RULES_BOX_WIDTH = self.FIRST_RULES_BOX_WIDTH
        self.RULES_BOX_HEIGHT = self.FIRST_RULES_BOX_HEIGHT
        self.set_metadata(CARD_WATERMARK, first_watermark)
        self.set_metadata(CARD_WATERMARK_COLOR, first_watermark_colors)
        super()._create_watermark_layer()

        self.RULES_BOX_X = self.SECOND_RULES_BOX_X
        self.RULES_BOX_Y = self.SECOND_RULES_BOX_Y
        self.RULES_BOX_WIDTH = self.SECOND_RULES_BOX_WIDTH
        self.RULES_BOX_HEIGHT = self.SECOND_RULES_BOX_HEIGHT
        self.set_metadata(CARD_WATERMARK, second_watermark)
        self.set_metadata(CARD_WATERMARK_COLOR, second_watermark_colors)
        super()._create_watermark_layer()

        self.set_metadata(CARD_WATERMARK, full_watermark)
        self.set_metadata(CARD_WATERMARK_COLOR, full_watermark_colors)

    def _create_mana_cost_layer(self):
        """
        Process MTG mana cost into the mana cost headers, exchanging mana placeholders for symbols,
        and append it to `self.text_layers`, one for each door of the room.
        """

        full_mana_cost = self.get_metadata(CARD_MANA_COST)

        mana_costs = full_mana_cost.split("\n")
        first_mana_cost = mana_costs[0]
        second_mana_cost = mana_costs[1] if len(mana_costs) > 1 else ""

        self.TITLE_BOX_X = self.FIRST_TITLE_BOX_X
        self.TITLE_BOX_Y = self.FIRST_TITLE_BOX_Y
        self.TITLE_BOX_WIDTH = self.FIRST_TITLE_BOX_WIDTH
        self.TITLE_BOX_HEIGHT = self.FIRST_TITLE_BOX_HEIGHT
        self.set_metadata(CARD_MANA_COST, first_mana_cost)
        super()._create_mana_cost_layer()
        self.first_mana_cost_x = self.mana_cost_x

        self.TITLE_BOX_X = self.SECOND_TITLE_BOX_X
        self.TITLE_BOX_Y = self.SECOND_TITLE_BOX_Y
        self.TITLE_BOX_WIDTH = self.SECOND_TITLE_BOX_WIDTH
        self.TITLE_BOX_HEIGHT = self.SECOND_TITLE_BOX_HEIGHT
        self.set_metadata(CARD_MANA_COST, second_mana_cost)
        super()._create_mana_cost_layer()
        self.second_mana_cost_x = self.mana_cost_x

        self.set_metadata(CARD_MANA_COST, full_mana_cost)

    def _create_title_layer(self):
        """
        Process title text into the titles for each door of the room and append them to `self.text_layers`.
        """

        first_title = self.get_metadata(CARD_TITLE)
        second_title = self.get_metadata(CARD_ADDITIONAL_TITLES).split("\n")[0]

        self.TITLE_X = self.FIRST_TITLE_X
        self.TITLE_BOTTOM_Y = self.FIRST_TITLE_BOTTOM_Y
        self.TITLE_WIDTH = self.FIRST_TITLE_WIDTH
        self.TITLE_BOX_HEIGHT = self.FIRST_TITLE_BOX_HEIGHT
        self.mana_cost_x = self.first_mana_cost_x
        super()._create_title_layer()

        self.TITLE_X = self.SECOND_TITLE_X
        self.TITLE_BOTTOM_Y = self.SECOND_TITLE_BOTTOM_Y
        self.TITLE_WIDTH = self.SECOND_TITLE_WIDTH
        self.TITLE_BOX_HEIGHT = self.SECOND_TITLE_BOX_HEIGHT
        self.set_metadata(CARD_TITLE, second_title)
        self.mana_cost_x = self.second_mana_cost_x
        super()._create_title_layer()

        self.set_metadata(CARD_TITLE, first_title)

    def _create_type_layer(self):
        """
        Process title text into the titles for each door of the room and append them to `self.text_layers`.
        """

        supertypes = self.get_metadata(CARD_SUPERTYPES)
        types = self.get_metadata(CARD_TYPES)
        subtypes = self.get_metadata(CARD_SUBTYPES)

        def line(cell: str, index: int) -> str:
            lines = cell.split("\n")
            return lines[index].strip() if index < len(lines) else ""

        first_supertype = line(supertypes, 0)
        first_type = line(types, 0)
        first_subtype = line(subtypes, 0)

        second_supertype = line(supertypes, 1)
        second_type = line(types, 1)
        second_subtype = line(subtypes, 1)

        self.TYPE_X = self.FIRST_TYPE_X
        self.TYPE_BOTTOM_Y = self.FIRST_TYPE_BOTTOM_Y
        self.TYPE_WIDTH = self.FIRST_TYPE_WIDTH
        self.SET_SYMBOL_X = self.FIRST_SET_SYMBOL_X
        self.set_metadata(CARD_SUPERTYPES, first_supertype)
        self.set_metadata(CARD_TYPES, first_type)
        self.set_metadata(CARD_SUBTYPES, first_subtype)
        super()._create_type_layer()

        self.TYPE_X = self.SECOND_TYPE_X
        self.TYPE_BOTTOM_Y = self.SECOND_TYPE_BOTTOM_Y
        self.TYPE_WIDTH = self.SECOND_TYPE_WIDTH
        self.SET_SYMBOL_X = self.SECOND_SET_SYMBOL_X
        self.set_metadata(CARD_SUPERTYPES, second_supertype)
        self.set_metadata(CARD_TYPES, second_type)
        self.set_metadata(CARD_SUBTYPES, second_subtype)
        super()._create_type_layer()

        self.set_metadata(CARD_SUPERTYPES, supertypes)
        self.set_metadata(CARD_TYPES, types)
        self.set_metadata(CARD_SUBTYPES, subtypes)

    def _create_rules_text_layer(self):
        """
        Process MTG rules text in the rules text boxes, exchanging placeholders for symbols and text formatting,
        and append them to `self.text_layers`.
        """

        full_rules_text = self.get_metadata(CARD_RULES_TEXT)

        rules_texts = full_rules_text.split("{end}")
        first_rules_text = rules_texts[0].strip()
        second_rules_text = rules_texts[1].strip() if len(rules_texts) > 1 else ""

        # Do titles correctly so that {cardname} placeholder works as expected
        first_title = self.get_metadata(CARD_TITLE)
        second_title = self.get_metadata(CARD_ADDITIONAL_TITLES).split("\n")[0]

        self.RULES_TEXT_X = self.FIRST_RULES_TEXT_X
        self.RULES_TEXT_Y = self.FIRST_RULES_TEXT_Y
        self.RULES_TEXT_WIDTH = self.FIRST_RULES_TEXT_WIDTH
        self.RULES_TEXT_HEIGHT = self.FIRST_RULES_TEXT_HEIGHT
        self.set_metadata(CARD_RULES_TEXT, first_rules_text)
        self.set_metadata(CARD_TITLE, first_title)
        super()._create_rules_text_layer()

        self.RULES_TEXT_X = self.SECOND_RULES_TEXT_X
        self.RULES_TEXT_Y = self.SECOND_RULES_TEXT_Y
        self.RULES_TEXT_WIDTH = self.SECOND_RULES_TEXT_WIDTH
        self.RULES_TEXT_HEIGHT = self.SECOND_RULES_TEXT_HEIGHT
        self.set_metadata(CARD_RULES_TEXT, second_rules_text)
        self.set_metadata(CARD_TITLE, second_title)
        super()._create_rules_text_layer()

        self.set_metadata(CARD_RULES_TEXT, full_rules_text)
        self.set_metadata(CARD_TITLE, first_title)

    def _create_rarity_symbol_layer(self):
        """
        Process MTG mana cost into the mana cost header, exchanging mana placeholders for symbols,
        and append it to `self.text_layers`.
        """

        self.SET_SYMBOL_X = self.FIRST_SET_SYMBOL_X
        self.SET_SYMBOL_Y = self.FIRST_SET_SYMBOL_Y
        self.SET_SYMBOL_WIDTH = self.FIRST_SET_SYMBOL_WIDTH
        super()._create_rarity_symbol_layer()

        self.SET_SYMBOL_X = self.SECOND_SET_SYMBOL_X
        self.SET_SYMBOL_Y = self.SECOND_SET_SYMBOL_Y
        self.SET_SYMBOL_WIDTH = self.SECOND_SET_SYMBOL_WIDTH
        super()._create_rarity_symbol_layer()
