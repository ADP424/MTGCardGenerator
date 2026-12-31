import re

from PIL import Image

from constants import (
    BELEREN_BOLD_SMALL_CAPS,
    CABIN_CONDENSED,
    CABIN_CONDENSED_BOLD,
    CABIN_CONDENSED_BOLD_ITALICS,
    CABIN_CONDENSED_ITALICS,
    CARD_FRAMES,
    CARD_MANA_COST,
    CARD_POWER_TOUGHNESS,
    CARD_TITLE,
    FRAMES_PATH,
)
from log import log
from model.Layer import Layer
from model.regular.RegularCard import RegularCard
from model.showcase.WantedPoster import WantedPoster
from model.Symbol import Symbol
from utils import LazyImage, load_font

LORCANA_MANA_COST_MEDALLION = Symbol(LazyImage(f"{FRAMES_PATH}/the_one_set/showcase/lorcana/mana_cost/medallion.png"))
LORCANA_MANA_COST_HEXAGON = Symbol(LazyImage(f"{FRAMES_PATH}/the_one_set/showcase/lorcana/mana_cost/hexagon.png"))

LORCANA_RULES_DIVIDING_LINE = Symbol(LazyImage("images/other/lorcana_divider.png"))

TITLE_FLAGS = ("{last}", "{center}")


class Lorcana(RegularCard):
    """
    A layered image representing a card styled after Disney Lorcana's frames and all the collection info on it, with
    all relevant card metadata.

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

    # Symbols
    RULES_TEXT_DIVIDER = LORCANA_RULES_DIVIDING_LINE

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

        # White is the only frame pale enough to need dark title text. A frame that mixes white with another color is
        # both pale and dark, so there the text is white with a dark outline
        colors = set(
            re.findall(
                r"the_one_set/showcase/lorcana/([a-z_]+)\s*(?:\{|$)", self.get_metadata(CARD_FRAMES).lower(), re.M
            )
        )
        white_only = colors == {"white"}
        mixed_white = "white" in colors and not white_only

        # Mana Cost (the first symbol goes in the medallion, the rest hang below it in small hexagons)
        self.MANA_COST_X = 201
        self.MANA_COST_Y = 216
        self.MANA_COST_SYMBOL_SIZE = 146
        self.MANA_COST_SMALL_Y = 458
        self.MANA_COST_SMALL_SYMBOL_SIZE = 94
        self.MANA_COST_SMALL_STEP = 140
        self.MANA_COST_SMALL_MAX_Y = 1400

        # Title Text (the large name line on the painted band)
        self.TITLE_BOX_X = 135
        self.TITLE_BOX_Y = 1480
        self.TITLE_BOX_HEIGHT = 210
        self.TITLE_X = 135
        self.TITLE_BOTTOM_Y = 1660
        # Stops before the power/toughness icons
        self.TITLE_WIDTH = 1262 if len(self.get_metadata(CARD_POWER_TOUGHNESS)) > 0 else 1740
        self.TITLE_MAX_FONT_SIZE = 150
        self.TITLE_FONT = CABIN_CONDENSED_BOLD
        self.TITLE_FONT_COLOR = (61, 46, 30) if white_only else (255, 255, 255)
        self.TITLE_TEXT_OUTLINE_RELATIVE_SIZE = 0.045 if mixed_white else 0
        self.TITLE_TEXT_OUTLINE_COLOR = (52, 38, 26)
        # How far the name moves down when there's no subtitle under it
        self.TITLE_ALONE_SHIFT = 42

        # Subtitle Text (the version line under the name)
        self.SUBTITLE_BOX_Y = 1645
        self.SUBTITLE_BOX_HEIGHT = 120
        self.SUBTITLE_BOTTOM_Y = 1723
        self.SUBTITLE_MAX_FONT_SIZE = 80
        self.SUBTITLE_FONT = CABIN_CONDENSED

        # Type Text (centered between the color badge and the set symbol)
        self.TYPE_BOX_Y = 1774
        self.TYPE_BOX_HEIGHT = 110
        self.TYPE_X = 215
        self.TYPE_BOTTOM_Y = 1862
        self.TYPE_WIDTH = 1580
        self.TYPE_MAX_FONT_SIZE = 72
        self.TYPE_FONT = CABIN_CONDENSED_BOLD_ITALICS
        self.TYPE_FONT_COLOR = (226, 226, 226)
        self.TYPE_TEXT_ALIGN = "center"
        self.TYPE_SUBTYPE_SEPARATOR = " • "

        # Rules Text Box
        self.RULES_BOX_X = 125
        self.RULES_BOX_Y = 1892
        self.RULES_BOX_WIDTH = 1760
        self.RULES_BOX_HEIGHT = 712

        # Rules Text
        self.RULES_TEXT_X = 125
        self.RULES_TEXT_Y = 1892
        self.RULES_TEXT_WIDTH = 1760
        self.RULES_TEXT_HEIGHT = 712
        self.RULES_TEXT_FONT = CABIN_CONDENSED
        self.RULES_TEXT_FONT_ITALICS = CABIN_CONDENSED_ITALICS
        self.RULES_TEXT_MAX_FONT_SIZE = 92
        self.RULES_TEXT_FONT_COLOR = (35, 27, 22)

        # Power & Toughness Text. Each number has its own icon on the painted band; nothing in the text box needs to
        # avoid them, so the regular area (which rules text wraps around) is off the card
        self.POWER_TOUGHNESS_X = float("inf")
        self.POWER_TOUGHNESS_Y = float("inf")
        self.POWER_TOUGHNESS_WIDTH = 140
        self.POWER_TOUGHNESS_HEIGHT = 160
        self.POWER_TOUGHNESS_FONT = BELEREN_BOLD_SMALL_CAPS
        self.POWER_TOUGHNESS_FONT_SIZE = 146
        self.POWER_CENTER = (1566, 1641)
        self.POWER_FONT_COLOR = (30, 24, 24)
        self.TOUGHNESS_CENTER = (1803, 1641)
        self.TOUGHNESS_FONT_COLOR = (255, 255, 255)

        # Set / Rarity Symbol (right-aligned and vertically centered on the type bar)
        self.SET_SYMBOL_X = 1790
        self.SET_SYMBOL_WIDTH = 105
        self.SET_SYMBOL_RIGHT_X = 1898
        self.SET_SYMBOL_CENTER_Y = 1826
        self.SET_SYMBOL_MAX_HEIGHT = 66
        self.SET_SYMBOL_TYPE_GAP = 20

        # Other
        self.HOLO_STAMP_X = 885
        self.HOLO_STAMP_Y = 2545

    @staticmethod
    def _split_title(title: str) -> tuple[str, str]:
        """
        Split a (directive-free) title into the name and the subtitle, at a line break or else the first comma.
        The comma is dropped, like on Lorcana's "Robin Hood" / "Unrivaled Archer".

        Parameters
        ----------
        title: str
            The card title, with `{directive:value}` blocks already stripped out.

        Returns
        -------
        tuple[str, str]
            The name and the subtitle (which may be empty).
        """

        for separator in ("\n", ", "):
            if separator in title:
                name, subtitle = title.split(separator, 1)
                subtitle = subtitle.replace("\n", " ").strip()
                return name.strip().rstrip(","), subtitle[:1].upper() + subtitle[1:]

        return title.strip(), ""

    def _create_title_layer(self):
        """
        Process the title into the all-caps name and the subtitle under it, and append them to `self.text_layers`.
        """

        raw_title = self.get_metadata(CARD_TITLE)
        if len(raw_title) == 0 or "{skip}" in raw_title:
            return

        # Pull out {offset:...} etc. first so the comma inside "(x, y)" can't be mistaken for the split point,
        # then hand the same directives/flags to both lines so they move together
        title, directives = self._extract_directives(raw_title)
        flags = "".join(flag for flag in TITLE_FLAGS if flag in title)
        for flag in TITLE_FLAGS:
            title = title.replace(flag, "")
        suffix = flags + "".join(f"{{{name}:{value}}}" for name, value in directives.items())

        name, subtitle = self._split_title(title)

        constants = ("TITLE_BOX_Y", "TITLE_BOX_HEIGHT", "TITLE_BOTTOM_Y", "TITLE_MAX_FONT_SIZE", "TITLE_FONT")
        originals = {constant: getattr(self, constant) for constant in constants}
        try:
            if len(subtitle) == 0:
                self.TITLE_BOX_Y += self.TITLE_ALONE_SHIFT
                self.TITLE_BOTTOM_Y += self.TITLE_ALONE_SHIFT

            self.set_metadata(CARD_TITLE, f"{WantedPoster._upper_outside_braces(name)}{suffix}")
            super()._create_title_layer()

            if len(subtitle) > 0:
                for constant in constants:
                    setattr(self, constant, getattr(self, constant.replace("TITLE", "SUBTITLE")))
                self.set_metadata(CARD_TITLE, f"{subtitle}{suffix}")
                super()._create_title_layer()
        finally:
            for constant, value in originals.items():
                setattr(self, constant, value)
            self.set_metadata(CARD_TITLE, raw_title)

    def _create_rarity_symbol_layer(self):
        """
        Process the set symbol, fit it within the right end of the type bar, and append it to `self.collector_layers`.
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
        Process the mana cost into the top-left medallion (first symbol) and a column of small hexagons below it
        (the rest), and append it to `self.text_layers`. The medallion is only drawn for cards that have a mana cost.
        """

        text = self.get_metadata(CARD_MANA_COST)
        if len(text) == 0 or "{skip}" in text:
            return

        text, directives = self._extract_directives(text)
        offset = self._get_directive_offset(directives)
        overlay = "{last}" in text
        text = text.replace("{last}", "").replace("{center}", "")
        text = self._preprocess_mana_cost_text(text)

        symbols = []
        for token in re.sub(r"[{}]+", " ", text).split():
            if token.startswith(self._MANA_COST_TEXT_SENTINEL):
                log("Lorcana frames do not support text in the mana cost; skipping it.")
                continue
            symbol = self._lookup_symbol(token)
            if symbol is None:
                log(f"Unknown mana symbol placeholder: '{{{token.lower()}}}'.")
                continue
            symbols.append(symbol)
        if len(symbols) == 0:
            return

        image = LORCANA_MANA_COST_MEDALLION.get_formatted_image(self.CARD_WIDTH, self.CARD_HEIGHT)

        def draw_centered(symbol_image: Image.Image, center_y: int):
            image.alpha_composite(
                symbol_image, (self.MANA_COST_X - symbol_image.width // 2, center_y - symbol_image.height // 2)
            )

        # Long costs squeeze together (overlapping, if need be) so they never run into the title
        step = self.MANA_COST_SMALL_STEP
        if len(symbols) > 2:
            step = min(step, (self.MANA_COST_SMALL_MAX_Y - self.MANA_COST_SMALL_Y) // (len(symbols) - 2))

        for i, symbol in enumerate(symbols):
            size = self.MANA_COST_SYMBOL_SIZE if i == 0 else self.MANA_COST_SMALL_SYMBOL_SIZE
            center_y = self.MANA_COST_Y if i == 0 else self.MANA_COST_SMALL_Y + (i - 1) * step
            if i > 0:
                draw_centered(LORCANA_MANA_COST_HEXAGON.get_formatted_image(), center_y)
            width = int(symbol.image.width * size / symbol.image.height)
            draw_centered(symbol.get_formatted_image(width, size), center_y)

        layers = self.text_layers if not overlay else self.overlay_layers
        layers.append(Layer(image, offset))

    def _create_power_toughness_layer(self):
        """
        Process power into the sun icon and toughness into the shield icon, and append them to `self.text_layers`.
        """

        raw_text = self.get_metadata(CARD_POWER_TOUGHNESS)
        text, directives = self._extract_directives(raw_text)
        if len(text.strip()) == 0 or "{skip}" in text:
            return

        suffix = "{last}" if "{last}" in text else ""
        suffix += "".join(f"{{{name}:{value}}}" for name, value in directives.items())
        power, _, toughness = text.replace("{last}", "").partition("/")

        constants = (
            "POWER_TOUGHNESS_X",
            "POWER_TOUGHNESS_Y",
            "POWER_TOUGHNESS_FONT_SIZE",
            "POWER_TOUGHNESS_FONT_COLOR",
        )
        originals = {constant: getattr(self, constant) for constant in constants}
        try:
            for value, center, color in (
                (power.strip(), self.POWER_CENTER, self.POWER_FONT_COLOR),
                (toughness.strip(), self.TOUGHNESS_CENTER, self.TOUGHNESS_FONT_COLOR),
            ):
                if len(value) == 0:
                    continue

                self.POWER_TOUGHNESS_X = center[0] - self.POWER_TOUGHNESS_WIDTH // 2
                self.POWER_TOUGHNESS_Y = center[1] - self.POWER_TOUGHNESS_HEIGHT // 2
                self.POWER_TOUGHNESS_FONT_COLOR = color

                # Shrink values like "10" or "1+*" to fit inside their icon
                font_size = originals["POWER_TOUGHNESS_FONT_SIZE"]
                shown = value.replace("*", "★")
                width = load_font(self.POWER_TOUGHNESS_FONT, font_size).getlength(shown)
                self.POWER_TOUGHNESS_FONT_SIZE = int(font_size * min(1, self.POWER_TOUGHNESS_WIDTH / width))

                self.set_metadata(CARD_POWER_TOUGHNESS, f"{value}{suffix}")
                super()._create_power_toughness_layer()
        finally:
            for constant, value in originals.items():
                setattr(self, constant, value)
            self.set_metadata(CARD_POWER_TOUGHNESS, raw_text)
