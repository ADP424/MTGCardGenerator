import re

from constants import (
    BURNING_REVELATIONS,
    BURNING_REVELATIONS_RULES_DIVIDING_LINE,
    BURNING_REVELATIONS_SYMBOL_PLACEHOLDER_KEY,
    CARD_FRAMES,
    CARD_SUBTYPES,
    CARD_SUPERTYPES,
    CARD_TITLE,
    CARD_TYPES,
)
from model.Layer import Layer
from model.regular.RegularCard import RegularCard

INK = (158, 38, 52)

# Frame color determines text color
FRAME_COLORS = {
    "white": (INK, (214, 120, 138)),
    "blue": ((255, 255, 255), (84, 140, 212)),
    "black": ((255, 255, 255), (112, 100, 124)),
    "red": ((255, 255, 255), (226, 44, 44)),
    "green": ((255, 255, 255), (70, 146, 88)),
    "multicolor": (INK, (200, 140, 30)),
    "artifact": (INK, (146, 156, 190)),
    "colorless": (INK, (150, 138, 132)),
    "land": ((255, 255, 255), (140, 100, 70)),
}
# Matches the color frame line, with crimson (default) or the original CardConjurer black borders
FRAME_COLOR_PATTERN = re.compile(r"showcase/burning_revelations/(?:black_border/)?(\w+)\s*(?:\{|$)", re.MULTILINE)

BRACES_PATTERN = re.compile(r"(\{[^{}]*\})")


class BurningRevelations(RegularCard):
    """
    A layered image representing a card with the Secret Lair Burning Revelations showcase frame (art by Ricardo
    Cavolo) and all the collection info on it, with all relevant card metadata.

    The text is hand-lettered in all caps, spaces in the title and type line become interpuncts
    ("INSPIRING·OVERSEER"), flavor text is upright and colored to match the frame, and the mana symbols are
    hand-inked crimson pips.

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

        heading_color, self.FLAVOR_TEXT_COLOR = FRAME_COLORS.get(self._get_frame_color(), FRAME_COLORS["white"])

        # Symbols
        self.MANA_SYMBOL_KEY = BURNING_REVELATIONS_SYMBOL_PLACEHOLDER_KEY

        # Title Box
        self.TITLE_BOX_Y = 125

        # Mana Cost
        self.MANA_COST_SYMBOL_SIZE = 136
        self.MANA_COST_SYMBOL_SPACING = 8
        self.MANA_COST_SYMBOL_SHADOW_OFFSET = (0, 0)
        self.MANA_COST_TEXT_FONT = BURNING_REVELATIONS
        self.MANA_COST_TEXT_COLOR = INK

        # Title Text
        self.TITLE_X = 180
        self.TITLE_BOTTOM_Y = 194
        self.TITLE_WIDTH = 1680
        self.TITLE_MAX_FONT_SIZE = 150
        self.TITLE_FONT = BURNING_REVELATIONS
        self.TITLE_FONT_COLOR = heading_color

        # Type Text
        self.TYPE_X = 180
        self.TYPE_BOTTOM_Y = 1700
        self.TYPE_WIDTH = 1540
        self.TYPE_MAX_FONT_SIZE = 114
        self.TYPE_FONT = BURNING_REVELATIONS
        self.TYPE_FONT_COLOR = heading_color

        # Rules Text
        self.RULES_TEXT_X = 170
        self.RULES_TEXT_Y = 1785
        self.RULES_TEXT_WIDTH = 1680
        self.RULES_TEXT_HEIGHT = 790
        self.RULES_TEXT_FONT = BURNING_REVELATIONS
        self.RULES_TEXT_FONT_ITALICS = BURNING_REVELATIONS
        self.RULES_TEXT_MAX_FONT_SIZE = 110
        self.RULES_TEXT_FONT_COLOR = INK
        self.RULES_TEXT_BOLD_RELATIVE_SIZE = 0.03
        self.RULES_TEXT_MANA_SYMBOL_SCALE = 0.72
        self.RULES_TEXT_DIVIDER = BURNING_REVELATIONS_RULES_DIVIDING_LINE

        # Power & Toughness Text
        self.POWER_TOUGHNESS_X = 1597
        self.POWER_TOUGHNESS_Y = 2472
        self.POWER_TOUGHNESS_WIDTH = 294
        self.POWER_TOUGHNESS_HEIGHT = 136
        self.POWER_TOUGHNESS_FONT = BURNING_REVELATIONS
        self.POWER_TOUGHNESS_FONT_SIZE = 120
        self.POWER_TOUGHNESS_FONT_COLOR = INK

        # Footer
        self.FOOTER_FONT_OUTLINE_SIZE = 0

    def _get_frame_color(self) -> str:
        """
        The color of the first Burning Revelations color frame in the Frame(s) cell (e.g. "red"), or "" if none.
        """

        for match in FRAME_COLOR_PATTERN.finditer(self.get_metadata(CARD_FRAMES, "")):
            if match.group(1) in FRAME_COLORS:
                return match.group(1)
        return ""

    @staticmethod
    def _interpunct(text: str) -> str:
        """
        Replace the spaces between words with interpuncts ("·"), as the printed cards' titles and type lines do,
        leaving `{...}` directives and color tags untouched.
        """

        parts = BRACES_PATTERN.split(text)
        for i in range(0, len(parts), 2):
            parts[i] = re.sub(r"(?<=\S) +(?=\S)", "·", parts[i])
        return "".join(parts)

    def _create_title_layer(self):
        original = self.get_metadata(CARD_TITLE)
        self.set_metadata(CARD_TITLE, self._interpunct(original))
        try:
            super()._create_title_layer()
        finally:
            self.set_metadata(CARD_TITLE, original)

    def _create_type_layer(self):
        supertypes = self.get_metadata(CARD_SUPERTYPES)
        types = self.get_metadata(CARD_TYPES)
        subtypes = self.get_metadata(CARD_SUBTYPES)
        # Supertypes and types are joined with a plain space by the base class, so merge them first
        self.set_metadata(CARD_SUPERTYPES, "")
        self.set_metadata(CARD_TYPES, self._interpunct(f"{supertypes} {types}".strip()))
        self.set_metadata(CARD_SUBTYPES, self._interpunct(subtypes))
        try:
            super()._create_type_layer()
        finally:
            self.set_metadata(CARD_SUPERTYPES, supertypes)
            self.set_metadata(CARD_TYPES, types)
            self.set_metadata(CARD_SUBTYPES, subtypes)

    def _replace_text_placeholders(self, text: str) -> str:
        """
        Color flavor text (everything after `{flavor}`, up to a `{divider}`) to match the frame, since the
        lettering has no italics.
        """

        text = super()._replace_text_placeholders(text)
        r, g, b = self.FLAVOR_TEXT_COLOR
        sections = re.split(r"(\{flavor\}|\{divider\})", text, flags=re.IGNORECASE)
        in_flavor = False
        for i, section in enumerate(sections):
            if section.lower() == "{flavor}":
                in_flavor = True
            elif section.lower() == "{divider}":
                in_flavor = False
            elif in_flavor:
                sections[i] = "\n".join(
                    f"{{color({r},{g},{b})}}{line}{{/color}}" if line.strip() else line for line in section.split("\n")
                )
        return "".join(sections)
