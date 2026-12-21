import re

from PIL import Image

from constants import (
    BREAKING_NEWS_SYMBOL_PLACEHOLDER_KEY,
    CARD_MANA_COST,
    CARD_POWER_TOUGHNESS,
    CARD_SUBTYPES,
    CARD_SUPERTYPES,
    CARD_TITLE,
    CARD_TYPES,
    SALOON_GIRL,
)
from model.Layer import Layer
from model.regular.RegularCard import RegularCard

BREAKING_NEWS_TEXT_COLOR = (51, 46, 46)


def _upper_outside_braces(text: str) -> str:
    """
    Uppercase `text`, leaving every `{...}` block (flags, color tags, fallback-font spans) untouched.
    """

    return re.sub(r"(\{[^{}]*\})|([^{}]+)", lambda m: m.group(1) or m.group(2).upper(), text)


class BreakingNews(RegularCard):
    """
    A layered image representing a card with the Outlaws of Thunder Junction "Breaking News" showcase frame
    (the "Prosperity Post" newspaper) and all the collection info on it, with all relevant card metadata.

    Not to be confused with `model.the_one_set.showcase.news.TVNews`, the landscape TV-broadcast layout.

    The mana cost sits in the newspaper's masthead in the top right, and both it and the rules text use the
    breaking news pips (falling back to the standard pips for symbols without breaking news art). The title is
    centered in all-caps Saloon Girl in the headline bar under the masthead, and the type line and power/toughness
    use the same font.

    Attributes
    ----------
    metadata : dict[str, str | list], optional
        Information about the card (title, mana cost, rules text, frame, etc.)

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

        # Symbols
        self.MANA_SYMBOL_KEY = BREAKING_NEWS_SYMBOL_PLACEHOLDER_KEY

        # Mana Cost
        self.MANA_COST_BOX_X = 1460
        self.MANA_COST_BOX_Y = 92
        self.MANA_COST_BOX_WIDTH = 441
        self.MANA_COST_BOX_HEIGHT = 130
        self.MANA_COST_SYMBOL_SIZE = 92  # shrinks for long costs
        self.MANA_COST_SYMBOL_SPACING = 6
        self.MANA_COST_SYMBOL_SHADOW_OFFSET = (0, 0)
        self.MANA_COST_TEXT_COLOR = BREAKING_NEWS_TEXT_COLOR

        # Title Box
        self.TITLE_BOX_Y = 240
        self.TITLE_BOX_HEIGHT = 210

        # Title Text
        self.TITLE_X = 245
        self.TITLE_BOTTOM_Y = 423
        self.TITLE_WIDTH = 1520
        self.TITLE_MAX_FONT_SIZE = 175
        self.TITLE_FONT = SALOON_GIRL
        self.TITLE_FONT_COLOR = BREAKING_NEWS_TEXT_COLOR
        self.TITLE_TEXT_ALIGN = "center"

        # Type Text
        self.TYPE_BOX_Y = 1660
        self.TYPE_BOX_HEIGHT = 140
        self.TYPE_X = 180
        self.TYPE_BOTTOM_Y = 1796
        self.TYPE_WIDTH = 1670
        self.TYPE_MAX_FONT_SIZE = 123
        self.TYPE_FONT = SALOON_GIRL
        self.TYPE_FONT_COLOR = BREAKING_NEWS_TEXT_COLOR

        # Rules Text Box
        self.RULES_BOX_X = 160
        self.RULES_BOX_Y = 1830
        self.RULES_BOX_WIDTH = 1690
        self.RULES_BOX_HEIGHT = 720

        # Rules Text
        self.RULES_TEXT_X = 160
        self.RULES_TEXT_Y = 1830
        self.RULES_TEXT_WIDTH = 1680
        self.RULES_TEXT_HEIGHT = 720

        # Power & Toughness Text
        self.POWER_TOUGHNESS_X = 1592
        self.POWER_TOUGHNESS_Y = 2513
        self.POWER_TOUGHNESS_WIDTH = 276
        self.POWER_TOUGHNESS_HEIGHT = 130
        self.POWER_TOUGHNESS_FONT = SALOON_GIRL
        self.POWER_TOUGHNESS_FONT_SIZE = 105
        self.POWER_TOUGHNESS_FONT_COLOR = BREAKING_NEWS_TEXT_COLOR

        # Set / Rarity Symbol
        self.SET_SYMBOL_X = 1850
        self.SET_SYMBOL_WIDTH = 140
        self.SET_SYMBOL_RIGHT_X = 1850
        self.SET_SYMBOL_CENTER_Y = 1735
        self.SET_SYMBOL_MAX_HEIGHT = 115
        self.SET_SYMBOL_TYPE_GAP = 20

        # Other
        self.RULES_TEXT_DIVIDER = None
        self.HOLO_STAMP_X = 781
        self.HOLO_STAMP_Y = 2555

    def _create_mana_cost_layer(self):
        """
        Process the mana cost into the masthead in the top right, and append it to
        `self.text_layers`. The title sits on its own bar below, so it never has to shrink around the cost.
        """

        title_box = (self.TITLE_BOX_X, self.TITLE_BOX_Y, self.TITLE_BOX_WIDTH, self.TITLE_BOX_HEIGHT)
        symbol_size = self.MANA_COST_SYMBOL_SIZE

        # Split the cost the same way the base layer does, then shrink every symbol uniformly if needed
        text, _ = self._extract_directives(self.get_metadata(CARD_MANA_COST))
        text = self._preprocess_mana_cost_text(text.replace("{last}", "").replace("{center}", ""))
        tokens = re.sub(r"{+|}+", " ", text).split()
        if tokens:
            widths, heights = [], []
            for token in tokens:
                symbol = self._lookup_symbol(token)
                if symbol is None:
                    widths.append(1.0)
                    heights.append(1.0)
                else:
                    widths.append(symbol.image.width / symbol.image.height * symbol.size_ratio[0])
                    heights.append(symbol.size_ratio[1])
            spacing = (len(tokens) + 1) * self.MANA_COST_SYMBOL_SPACING
            fit_width = (self.MANA_COST_BOX_WIDTH - spacing) / sum(widths)
            fit_height = self.MANA_COST_BOX_HEIGHT / max(heights)
            self.MANA_COST_SYMBOL_SIZE = max(1, int(min(symbol_size, fit_width, fit_height)))

        try:
            self.TITLE_BOX_X, self.TITLE_BOX_Y, self.TITLE_BOX_WIDTH, self.TITLE_BOX_HEIGHT = (
                self.MANA_COST_BOX_X,
                self.MANA_COST_BOX_Y,
                self.MANA_COST_BOX_WIDTH,
                self.MANA_COST_BOX_HEIGHT,
            )
            super()._create_mana_cost_layer()
        finally:
            self.TITLE_BOX_X, self.TITLE_BOX_Y, self.TITLE_BOX_WIDTH, self.TITLE_BOX_HEIGHT = title_box
            self.MANA_COST_SYMBOL_SIZE = symbol_size
            self.mana_cost_x = float("inf")

    def _create_title_layer(self):
        """
        Process the title into the headline bar, centered and in all caps, and append it to `self.text_layers`.
        """

        raw_title = self.get_metadata(CARD_TITLE)
        try:
            self.set_metadata(CARD_TITLE, _upper_outside_braces(raw_title))
            super()._create_title_layer()
        finally:
            self.set_metadata(CARD_TITLE, raw_title)

    def _create_type_layer(self):
        """
        Process the type line into the type box in all caps, and append it to `self.text_layers`.
        """

        originals = {key: self.get_metadata(key) for key in (CARD_SUPERTYPES, CARD_TYPES, CARD_SUBTYPES)}
        try:
            for key, value in originals.items():
                self.set_metadata(key, _upper_outside_braces(value))
            super()._create_type_layer()
        finally:
            for key, value in originals.items():
                self.set_metadata(key, value)

    def _create_power_toughness_layer(self):
        """
        Process the power & toughness into the P/T box and append it to `self.text_layers`. Saloon Girl has no "★",
        so "*" is drawn with the symbols fallback font instead.
        """

        raw_power_toughness = self.get_metadata(CARD_POWER_TOUGHNESS)
        text_count = len(self.text_layers)
        overlay_count = len(self.overlay_layers)
        try:
            self.set_metadata(
                CARD_POWER_TOUGHNESS,
                re.sub(r"[*★]", "{sym2}★{/sym2}", raw_power_toughness),
            )
            super()._create_power_toughness_layer()
        finally:
            self.set_metadata(CARD_POWER_TOUGHNESS, raw_power_toughness)

        new_layers = self.text_layers[text_count:] + self.overlay_layers[overlay_count:]
        if len(new_layers) == 0:
            return

        # The base layer centers on font metrics, which the mixed fonts throw off, so center on the actual ink
        layer = new_layers[0]
        ink = layer.image.getchannel("A").getbbox()
        if ink is None:
            return
        _, directives = self._extract_directives(raw_power_toughness)
        offset_x, offset_y = self._get_directive_offset(directives)
        layer.position = (
            self.POWER_TOUGHNESS_X + offset_x + (self.POWER_TOUGHNESS_WIDTH - (ink[0] + ink[2])) // 2,
            self.POWER_TOUGHNESS_Y + offset_y + (self.POWER_TOUGHNESS_HEIGHT - (ink[1] + ink[3])) // 2,
        )

    def _create_rarity_symbol_layer(self):
        """
        Process the set symbol, fit it within the set symbol area (right-aligned and vertically centered on the
        type line), and append it to `self.collector_layers`.
        """

        collector_count = len(self.collector_layers)
        overlay_count = len(self.overlay_layers)
        super()._create_rarity_symbol_layer()

        new_layers = self.collector_layers[collector_count:] + self.overlay_layers[overlay_count:]
        if len(new_layers) == 0:
            return

        layer = new_layers[0]
        if layer.image.height > self.SET_SYMBOL_MAX_HEIGHT:
            scale = self.SET_SYMBOL_MAX_HEIGHT / layer.image.height
            layer.image = layer.image.resize(
                (max(1, round(layer.image.width * scale)), self.SET_SYMBOL_MAX_HEIGHT),
                resample=Image.Resampling.LANCZOS,
            )

        layer.position = (
            self.SET_SYMBOL_RIGHT_X - layer.image.width,
            self.SET_SYMBOL_CENTER_Y - layer.image.height // 2,
        )

        # Keep the type line from running into the symbol
        self.SET_SYMBOL_X = layer.position[0] - self.SET_SYMBOL_TYPE_GAP
