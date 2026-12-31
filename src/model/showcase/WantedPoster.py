import re

from PIL import Image

from constants import (
    ARIAL_BLACK,
    ARTIST_BRUSH,
    CARD_MANA_COST,
    CARD_SUBTYPES,
    CARD_SUPERTYPES,
    CARD_TITLE,
    CARD_TYPES,
    DAVISON_AMERICANA,
    DECOUR_CONDENSED,
    DECOUR_CONDENSED_ITALICS,
    MANA_SYMBOLS_PATH,
    OFFICINA_SERIF_BLACK,
)
from log import log
from model.Layer import Layer
from model.regular.RegularCard import RegularCard
from model.Symbol import Symbol
from utils import LazyImage

# Mana Symbols
WANTED_POSTER_WHITE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/white.png")
WANTED_POSTER_BLUE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/blue.png")
WANTED_POSTER_BLACK_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/black.png")
WANTED_POSTER_RED_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/red.png")
WANTED_POSTER_GREEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/green.png")
WANTED_POSTER_COLORLESS_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/colorless.png")

WANTED_POSTER_ZERO_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/0.png")
WANTED_POSTER_ONE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/1.png")
WANTED_POSTER_TWO_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/2.png")
WANTED_POSTER_THREE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/3.png")
WANTED_POSTER_FOUR_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/4.png")
WANTED_POSTER_FIVE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/5.png")
WANTED_POSTER_SIX_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/6.png")
WANTED_POSTER_SEVEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/7.png")
WANTED_POSTER_EIGHT_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/8.png")
WANTED_POSTER_NINE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/9.png")

WANTED_POSTER_X_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/variable/x.png")

# Anything missing here (hybrid, phyrexian, tap, etc.) falls back to SYMBOL_PLACEHOLDER_KEY
WANTED_POSTER_SYMBOL_PLACEHOLDER_KEY = {
    # Mono-Colored Mana
    "w": Symbol(WANTED_POSTER_WHITE_MANA),
    "u": Symbol(WANTED_POSTER_BLUE_MANA),
    "b": Symbol(WANTED_POSTER_BLACK_MANA),
    "r": Symbol(WANTED_POSTER_RED_MANA),
    "g": Symbol(WANTED_POSTER_GREEN_MANA),
    "c": Symbol(WANTED_POSTER_COLORLESS_MANA),
    # Numbered Mana
    "0": Symbol(WANTED_POSTER_ZERO_MANA),
    "1": Symbol(WANTED_POSTER_ONE_MANA),
    "2": Symbol(WANTED_POSTER_TWO_MANA),
    "3": Symbol(WANTED_POSTER_THREE_MANA),
    "4": Symbol(WANTED_POSTER_FOUR_MANA),
    "5": Symbol(WANTED_POSTER_FIVE_MANA),
    "6": Symbol(WANTED_POSTER_SIX_MANA),
    "7": Symbol(WANTED_POSTER_SEVEN_MANA),
    "8": Symbol(WANTED_POSTER_EIGHT_MANA),
    "9": Symbol(WANTED_POSTER_NINE_MANA),
    # Variable Mana
    "x": Symbol(WANTED_POSTER_X_MANA),
}

WANTED_POSTER_TEXT_COLOR = (82, 60, 41)  # #523c29

# The default artist brush, but tintable so it can be drawn in the dark footer color
WANTED_POSTER_ARTIST_BRUSH = Symbol(ARTIST_BRUSH.source, ARTIST_BRUSH.size_ratio, recolorable=True)

# Block directives that apply to the whole title, so they're copied onto both the title and subtitle lines
WANTED_POSTER_TITLE_FLAGS = ("{last}", "{center}")


class WantedPoster(RegularCard):
    """
    A layered image representing a card with the Outlaws of Thunder Junction "Wanted Poster" showcase frame
    and all the collection info on it, with all relevant card metadata.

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

    # Symbols
    MANA_SYMBOL_KEY = WANTED_POSTER_SYMBOL_PLACEHOLDER_KEY
    FOOTER_ARTIST_BRUSH = WANTED_POSTER_ARTIST_BRUSH
    RULES_TEXT_DIVIDER = None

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
        self.MANA_COST_X = 1813
        self.MANA_COST_Y = 625
        self.MANA_COST_SYMBOL_SIZE = 95
        self.MANA_COST_SYMBOL_STEP = 107
        self.MANA_COST_MAX_SYMBOLS = 6

        # Title Text
        self.TITLE_BOX_X = 61
        self.TITLE_BOX_Y = 219
        self.TITLE_BOX_HEIGHT = 210
        self.TITLE_X = 61
        self.TITLE_BOTTOM_Y = 429
        self.TITLE_WIDTH = 1889
        self.TITLE_MAX_FONT_SIZE = 218
        self.TITLE_FONT = DAVISON_AMERICANA
        self.TITLE_FONT_COLOR = WANTED_POSTER_TEXT_COLOR
        self.TITLE_TEXT_ALIGN = "center"

        # Subtitle Text
        self.SUBTITLE_BOX_Y = 408
        self.SUBTITLE_BOX_HEIGHT = 130
        self.SUBTITLE_BOTTOM_Y = 538
        self.SUBTITLE_MAX_FONT_SIZE = 120

        # Type Text
        self.TYPE_BOX_Y = 1725
        self.TYPE_BOX_HEIGHT = 100
        self.TYPE_X = 151
        self.TYPE_BOTTOM_Y = 1825
        self.TYPE_WIDTH = 1709
        self.TYPE_MAX_FONT_SIZE = 76
        self.TYPE_FONT = OFFICINA_SERIF_BLACK
        self.TYPE_FONT_COLOR = WANTED_POSTER_TEXT_COLOR

        # Rules Text Box
        self.RULES_BOX_X = 125
        self.RULES_BOX_Y = 1855
        self.RULES_BOX_WIDTH = 1733
        self.RULES_BOX_HEIGHT = 677

        # Rules Text
        self.RULES_TEXT_X = 125
        self.RULES_TEXT_Y = 1855
        self.RULES_TEXT_WIDTH = 1733
        self.RULES_TEXT_HEIGHT = 677
        self.RULES_TEXT_FONT = DECOUR_CONDENSED
        self.RULES_TEXT_FONT_ITALICS = DECOUR_CONDENSED_ITALICS
        self.RULES_TEXT_MAX_FONT_SIZE = 95
        self.RULES_TEXT_LINE_HEIGHT_TO_GAP_RATIO = 3

        # Power & Toughness Text
        self.POWER_TOUGHNESS_X = 1593
        self.POWER_TOUGHNESS_Y = 2527
        self.POWER_TOUGHNESS_WIDTH = 275
        self.POWER_TOUGHNESS_HEIGHT = 105
        self.POWER_TOUGHNESS_FONT = ARIAL_BLACK
        self.POWER_TOUGHNESS_FONT_SIZE = 100
        self.POWER_TOUGHNESS_FONT_COLOR = WANTED_POSTER_TEXT_COLOR

        # Watermark
        self.WATERMARK_HEIGHT_TO_RULES_TEXT_HEIGHT_SCALE = 0.95

        # Set / Rarity Symbol
        self.SET_SYMBOL_X = 1860
        self.SET_SYMBOL_WIDTH = 241
        self.SET_SYMBOL_RIGHT_X = 1860
        self.SET_SYMBOL_CENTER_Y = 1780
        self.SET_SYMBOL_MAX_HEIGHT = 115
        self.SET_SYMBOL_TYPE_GAP = 20

        # Footer
        self.FOOTER_FONT_OUTLINE_SIZE = 0
        self.FOOTER_FONT_COLOR = (0, 0, 0)

        # Other
        self.HOLO_STAMP_X = 860
        self.HOLO_STAMP_Y = 2560

    def _split_title(self, title: str) -> tuple[str, str]:
        """
        Split a (directive-free) title into the name line and the subtitle line.

        Parameters
        ----------
        title: str
            The card title, with `{directive:value}` blocks already stripped out.

        Returns
        -------
        tuple[str, str]
            The name line and the subtitle line (which may be empty).
        """

        if "\n" in title:
            name, subtitle = title.split("\n", 1)
            return name.strip(), subtitle.replace("\n", " ").strip()

        if ", " in title:
            index = title.index(", ")
            return title[: index + 1].strip(), title[index + 2 :].strip()

        return title.strip(), ""

    @staticmethod
    def _upper_outside_braces(text: str) -> str:
        """
        Uppercase `text`, leaving every `{...}` block (flags, color tags, fallback-font spans) untouched.
        """

        return re.sub(r"(\{[^{}]*\})|([^{}]+)", lambda m: m.group(1) or m.group(2).upper(), text)

    def _create_title_layer(self):
        """
        Process the title into the all-caps name line and subtitle line, and append them to `self.text_layers`.
        """

        raw_title = self.get_metadata(CARD_TITLE)
        if len(raw_title) == 0 or "{skip}" in raw_title:
            return

        # Pull out {offset:...} etc. first so the comma inside "(x, y)" can't be mistaken for the split point
        title, directives = self._extract_directives(raw_title)
        flags = "".join(flag for flag in WANTED_POSTER_TITLE_FLAGS if flag in title)
        for flag in WANTED_POSTER_TITLE_FLAGS:
            title = title.replace(flag, "")
        directive_text = "".join(f"{{{name}:{value}}}" for name, value in directives.items())

        name, subtitle = self._split_title(title)

        title_constants = (
            self.TITLE_BOX_Y,
            self.TITLE_BOX_HEIGHT,
            self.TITLE_BOTTOM_Y,
            self.TITLE_MAX_FONT_SIZE,
        )
        try:
            if len(subtitle) == 0:
                # With no subtitle line, center the name across both lines' space instead of leaving a gap under it
                shift = (self.SUBTITLE_BOTTOM_Y - self.TITLE_BOTTOM_Y) // 2
                self.TITLE_BOX_Y += shift
                self.TITLE_BOTTOM_Y += shift

            self.set_metadata(CARD_TITLE, f"{self._upper_outside_braces(name)}{flags}{directive_text}")
            super()._create_title_layer()

            if len(subtitle) > 0:
                self.TITLE_BOX_Y = self.SUBTITLE_BOX_Y
                self.TITLE_BOX_HEIGHT = self.SUBTITLE_BOX_HEIGHT
                self.TITLE_BOTTOM_Y = self.SUBTITLE_BOTTOM_Y
                self.TITLE_MAX_FONT_SIZE = self.SUBTITLE_MAX_FONT_SIZE
                self.set_metadata(CARD_TITLE, f"{self._upper_outside_braces(subtitle)}{flags}{directive_text}")
                super()._create_title_layer()
        finally:
            (
                self.TITLE_BOX_Y,
                self.TITLE_BOX_HEIGHT,
                self.TITLE_BOTTOM_Y,
                self.TITLE_MAX_FONT_SIZE,
            ) = title_constants
            self.set_metadata(CARD_TITLE, raw_title)

    def _create_type_layer(self):
        """
        Process the type line into the type box in all caps, and append it to `self.text_layers`.
        """

        originals = {key: self.get_metadata(key) for key in (CARD_SUPERTYPES, CARD_TYPES, CARD_SUBTYPES)}
        try:
            for key, value in originals.items():
                self.set_metadata(key, self._upper_outside_braces(value))
            super()._create_type_layer()
        finally:
            for key, value in originals.items():
                self.set_metadata(key, value)

    def _create_rarity_symbol_layer(self):
        """
        Process the set symbol, fit it within the wanted poster's set symbol area (right-aligned and vertically
        centered on the type line), and append it to `self.collector_layers`.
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

    def _create_mana_cost_layer(self):
        """
        Process the mana cost into a vertical column of symbols down the right side of the art, top to bottom,
        and append it to `self.text_layers`.
        """

        text = self.get_metadata(CARD_MANA_COST)
        if len(text) == 0 or "{skip}" in text:
            return

        text, directives = self._extract_directives(text)
        offset_x, offset_y = self._get_directive_offset(directives)

        overlay = False
        if "{last}" in text:
            text = text.replace("{last}", "")
            overlay = True
        text = text.replace("{center}", "")

        text = self._preprocess_mana_cost_text(text)
        text = re.sub(r"{+|}+", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        if len(text) == 0:
            return

        image = Image.new("RGBA", (self.CARD_WIDTH, self.CARD_HEIGHT), (0, 0, 0, 0))

        num = 0
        sentinel = self._MANA_COST_TEXT_SENTINEL
        for sym in text.split(" "):
            if sym.startswith(sentinel):
                log(f"Wanted poster frames do not support text in the mana cost; skipping '{sym[len(sentinel):]}'.")
                continue

            if num >= self.MANA_COST_MAX_SYMBOLS:
                log(
                    f"Wanted poster frames only have room for {self.MANA_COST_MAX_SYMBOLS} mana symbols. "
                    f"Skipping '{{{sym}}}'..."
                )
                continue

            symbol = self._lookup_symbol(sym)
            if symbol is None:
                log(f"Unknown mana symbol placeholder: '{{{sym.lower()}}}'.")
                continue

            scale = self.MANA_COST_SYMBOL_SIZE / symbol.image.height
            width = int(symbol.image.width * scale)
            symbol_image = symbol.get_formatted_image(width, self.MANA_COST_SYMBOL_SIZE)

            x = self.MANA_COST_X + (self.MANA_COST_SYMBOL_SIZE - symbol_image.width) // 2
            y = (
                self.MANA_COST_Y
                + num * self.MANA_COST_SYMBOL_STEP
                + (self.MANA_COST_SYMBOL_SIZE - symbol_image.height) // 2
            )
            image.alpha_composite(symbol_image, (x, y))
            num += 1

        layers = self.text_layers if not overlay else self.overlay_layers
        layers.append(Layer(image, (offset_x, offset_y)))
