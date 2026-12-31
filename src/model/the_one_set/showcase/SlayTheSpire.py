import re

from PIL import Image, ImageDraw

from constants import (
    BITTER_ITALICS,
    CARD_FRAMES,
    CARD_MANA_COST,
    CARD_POWER_TOUGHNESS,
    CARD_RARITY,
    CARD_SUBTYPES,
    CARD_SUPERTYPES,
    CARD_TRANSFORM_HINT,
    CARD_TYPES,
    KREON,
    KREON_BOLD,
    SLAY_THE_SPIRE_MANA_COST_ORBS,
    SLAY_THE_SPIRE_SYMBOL_PLACEHOLDER_KEY,
    SLAY_THE_SPIRE_TYPE_PLAQUES,
)
from log import log
from model.Layer import Layer
from model.regular.RegularCard import RegularCard
from model.transform.TransformFrontside import TransformFrontside
from utils import draw_text, load_font

CREAM = (255, 246, 226)

SHAPE_PATTERN = re.compile(r"slay_the_spire/(attack|skill|power|quest)/", re.IGNORECASE)
TRIM_PATTERN = re.compile(r"slay_the_spire/\w+/trim/(\w+)", re.IGNORECASE)
POWER_TOUGHNESS_PATTERN = re.compile(r"slay_the_spire/power_toughness/(\w+)", re.IGNORECASE)

# The type and power/toughness text is black at 75% opacity in Slay the Spire, so color depends on the plaque
PLAQUE_TEXT_COLORS = {
    "common": (42, 42, 42),
    "uncommon": (30, 54, 55),
    "rare": (61, 42, 16),
    "mythic": (64, 30, 19),
    "lato": (48, 28, 62),
}

# The type plaque images
PLAQUE_MARGIN = 35
PLAQUE_FACE_HEIGHT = 151
PLAQUE_CAP = 75

# The mana cost orb for each color (a number or X on a card of one color is on that color's orb, else on colorless)
MANA_COLORS = {"w": "white", "u": "blue", "b": "black", "r": "red", "g": "green"}


class SlayTheSpire(RegularCard):
    """
    A layered image representing a card styled after Slay the Spire 2's cards and all the collection info on it, with
    all relevant card metadata.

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

    # "attack", "skill", "power" or "quest"
    SHAPE: str | None = None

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

        self.shape = self.SHAPE or self._get_frame_shape()
        self.trim = self._get_trim()
        plaque_text_color = PLAQUE_TEXT_COLORS[self.trim]
        power_toughness_match = POWER_TOUGHNESS_PATTERN.search(self.get_metadata(CARD_FRAMES, ""))
        power_toughness_trim = power_toughness_match.group(1).lower() if power_toughness_match else self.trim

        # Symbols
        self.MANA_SYMBOL_KEY = SLAY_THE_SPIRE_SYMBOL_PLACEHOLDER_KEY

        # Mana Cost
        self.MANA_COST_ORB_CENTER = (225, 202)
        self.MANA_COST_ORB_SIZE = 372
        self.MANA_COST_NUMBER_HEIGHT = 0.4  # of the orb's size
        self.MANA_COST_NUMBER_MAX_WIDTH = 0.6
        self.MANA_COST_NUMBER_OUTLINE_RELATIVE_SIZE = 0.09
        self.MANA_COST_FIRST_GEM_SIZE = 270  # the first symbol, when it isn't a number or X
        # The gems run down the left side in a column under the orb
        self.MANA_COST_GEM_SIZE = 125  # the symbols scale themselves up ~7%
        self.MANA_COST_GEM_X = 225
        self.MANA_COST_GEM_FIRST_Y = 452
        self.MANA_COST_GEM_STEP = 142
        self.MANA_COST_GEM_MAX_Y = 1250

        # Title Text
        self.TITLE_FONT = KREON_BOLD
        self.TITLE_MAX_FONT_SIZE = 140
        title_shift = cap_center_shift(self.TITLE_FONT, self.TITLE_MAX_FONT_SIZE)
        self.TITLE_BOX_X = 395
        self.TITLE_BOX_Y = 189 - title_shift
        self.TITLE_BOX_HEIGHT = 230
        self.TITLE_X = 395
        self.TITLE_BOTTOM_Y = 401 - title_shift
        self.TITLE_WIDTH = 1220
        self.TITLE_FONT_COLOR = CREAM
        self.TITLE_TEXT_ALIGN = "center"
        self.TITLE_TEXT_OUTLINE_RELATIVE_SIZE = 0.07
        self.TITLE_TEXT_OUTLINE_COLOR = (77, 75, 64)

        # Type Text
        self.TYPE_PLAQUE_CENTER = (1005, 1452)
        self.TYPE_PLAQUE_MIN_WIDTH = 311
        self.TYPE_PLAQUE_MAX_WIDTH = 1560
        self.TYPE_PLAQUE_PADDING = 56
        self.TYPE_BOX_HEIGHT = PLAQUE_FACE_HEIGHT
        self.TYPE_MAX_FONT_SIZE = 80
        self.TYPE_FONT = KREON_BOLD
        self.TYPE_FONT_COLOR = plaque_text_color

        # Set / Rarity Symbol
        self.SET_SYMBOL_HEIGHT = 84
        self.SET_SYMBOL_MAX_WIDTH = 150
        self.SET_SYMBOL_TYPE_GAP = 64
        self._type_plaque_laid_out = False

        # Rules Text
        if self.shape == "quest":
            box = (290, 1540, 1430, 820)
        else:
            box = (300, 1552, 1410, 790)
        self.RULES_BOX_X, self.RULES_BOX_Y, self.RULES_BOX_WIDTH, self.RULES_BOX_HEIGHT = box
        self.RULES_TEXT_X, self.RULES_TEXT_Y, self.RULES_TEXT_WIDTH, self.RULES_TEXT_HEIGHT = box
        self.RULES_TEXT_FONT = KREON
        self.RULES_TEXT_FONT_ITALICS = BITTER_ITALICS
        self.RULES_TEXT_MAX_FONT_SIZE = 104
        self.RULES_TEXT_FONT_COLOR = CREAM
        self.RULES_TEXT_DIVIDER = None  # no line between the rules text and the flavor text

        # Power & Toughness Text
        self.POWER_TOUGHNESS_FONT = KREON_BOLD
        self.POWER_TOUGHNESS_FONT_SIZE = 112
        self.POWER_TOUGHNESS_MIN_FONT_SIZE = 60
        self.POWER_TOUGHNESS_FONT_COLOR = PLAQUE_TEXT_COLORS.get(power_toughness_trim, plaque_text_color)
        self.POWER_TOUGHNESS_PADDING = 52
        self.POWER_TOUGHNESS_X = 1380
        self.POWER_TOUGHNESS_Y = 2318
        self.POWER_TOUGHNESS_WIDTH = 372
        self.POWER_TOUGHNESS_HEIGHT = PLAQUE_FACE_HEIGHT

        # Reverse Power & Toughness Text
        self.REVERSE_POWER_TOUGHNESS_X = float("inf")
        self.REVERSE_POWER_TOUGHNESS_Y = float("inf")
        self.REVERSE_POWER_TOUGHNESS_WIDTH = 372
        self.REVERSE_POWER_TOUGHNESS_HEIGHT = 90
        self.REVERSE_POWER_TOUGHNESS_FONT_SIZE = 72
        self.REVERSE_POWER_TOUGHNESS_FONT_COLOR = (178, 170, 152)

        # Other
        self.HOLO_STAMP_X = 882
        self.HOLO_STAMP_Y = 2585

    def _get_frame_shape(self) -> str:
        """
        The shape of the first Slay the Spire card body in the Frame(s) cell, or "skill" if there's none.
        """

        match = SHAPE_PATTERN.search(self.get_metadata(CARD_FRAMES, ""))
        return match.group(1).lower() if match is not None else "skill"

    def _get_trim(self) -> str:
        """
        The rarity of the first Slay the Spire trim in the Frame(s) cell, or else of the card, so the plaques match.
        """

        match = TRIM_PATTERN.search(self.get_metadata(CARD_FRAMES, ""))
        trim = match.group(1).lower() if match is not None else ""
        if trim not in SLAY_THE_SPIRE_TYPE_PLAQUES:
            trim = self._extract_directives(self.get_metadata(CARD_RARITY).lower())[0].split(" ")[0].strip()
        return trim if trim in SLAY_THE_SPIRE_TYPE_PLAQUES else "common"

    def _plaque(self, face_width: int) -> Image.Image:
        """
        The trim's plaque, stretched so its face is `face_width` wide. Its middle is flat, so only that is stretched.
        """

        source = SLAY_THE_SPIRE_TYPE_PLAQUES[self.trim].get()
        width = max(face_width + 2 * PLAQUE_MARGIN, 2 * PLAQUE_CAP + 1)
        plaque = Image.new("RGBA", (width, source.height))
        plaque.paste(source.crop((0, 0, PLAQUE_CAP, source.height)), (0, 0))
        middle = source.crop((source.width // 2, 0, source.width // 2 + 1, source.height))
        plaque.paste(middle.resize((width - 2 * PLAQUE_CAP, source.height)), (PLAQUE_CAP, 0))
        plaque.paste(source.crop((source.width - PLAQUE_CAP, 0, source.width, source.height)), (width - PLAQUE_CAP, 0))
        return plaque

    def _create_mana_cost_layer(self):
        """
        Process the mana cost into the first symbol, big in the top-left corner, with the rest as gems in a column under
        it, and append it to `self.text_layers`. A number or X as the first symbol is drawn as the game draws an energy
        cost, on an energy orb in the cost's color (if it has just one); anything else is drawn as its own gem.
        """

        text = self.get_metadata(CARD_MANA_COST)
        if len(text) == 0 or "{skip}" in text:
            return

        text, directives = self._extract_directives(text)
        offset = self._get_directive_offset(directives)
        overlay = "{last}" in text
        text = text.replace("{last}", "").replace("{center}", "")
        text = self._preprocess_mana_cost_text(text)

        tokens = []
        for token in re.sub(r"[{}]+", " ", text).lower().split():
            if token.startswith(self._MANA_COST_TEXT_SENTINEL):
                log("Slay the Spire frames do not support text in the mana cost; skipping it.")
            elif self._lookup_symbol(token) is None:
                log(f"Unknown mana symbol placeholder: '{{{token}}}'.")
            else:
                tokens.append(token)
        if len(tokens) == 0:
            return

        image = Image.new("RGBA", (self.CARD_WIDTH, self.CARD_HEIGHT))
        center_x, center_y = self.MANA_COST_ORB_CENTER

        def draw_symbol(token: str, size: int, center: tuple[float, float]):
            symbol = self._lookup_symbol(token)
            width, height = round(size * symbol.size_ratio[0]), round(size * symbol.size_ratio[1])
            symbol_image = symbol.get_formatted_image(width, height, ignore_size_ratio=True)
            image.alpha_composite(symbol_image, (round(center[0] - width / 2), round(center[1] - height / 2)))

        first, rest = tokens[0], tokens[1:]
        if first.isdigit() or first in ("x", "y", "z"):
            colors = {color for token in tokens for color in token.split("/") if color in MANA_COLORS}
            orb_color = MANA_COLORS[colors.pop()] if len(colors) == 1 else "colorless"
            orb = SLAY_THE_SPIRE_MANA_COST_ORBS[orb_color].get_formatted_image(
                self.MANA_COST_ORB_SIZE, self.MANA_COST_ORB_SIZE
            )
            corner = (center_x - orb.width // 2, center_y - orb.height // 2)
            image.alpha_composite(orb, corner)
            image.alpha_composite(self._mana_value_image(first.upper(), orb), corner)
        else:
            draw_symbol(first, self.MANA_COST_FIRST_GEM_SIZE, self.MANA_COST_ORB_CENTER)

        # The gems go down in a column under it, squeezing together (overlapping, if need be) when there are many
        step = self.MANA_COST_GEM_STEP
        if len(rest) > 1:
            step = min(step, (self.MANA_COST_GEM_MAX_Y - self.MANA_COST_GEM_FIRST_Y) / (len(rest) - 1))
        for i, token in enumerate(rest):
            draw_symbol(token, self.MANA_COST_GEM_SIZE, (self.MANA_COST_GEM_X, self.MANA_COST_GEM_FIRST_Y + i * step))

        layers = self.text_layers if not overlay else self.overlay_layers
        layers.append(Layer(image, offset))

    def _mana_value_image(self, value: str, orb: Image.Image) -> Image.Image:
        """
        The mana value as the game draws an energy cost: cream Kreon Bold with an outline in a dark shade of the orb,
        centered on (and fit inside) the orb. Returns an image the size of the orb.
        """

        pixels = orb.convert("RGBA").resize((32, 32))
        visible = [p for p in pixels.getdata() if p[3] > 200]
        average = [sum(p[channel] for p in visible) / max(len(visible), 1) for channel in range(3)]
        outline_color = tuple(int(c * 0.3) for c in average)

        size = orb.width
        font_size = round(self.MANA_COST_NUMBER_HEIGHT * size * 1.4)
        while font_size > 8:
            font = load_font(KREON_BOLD, font_size)
            left, top, right, bottom = font.getbbox(value)
            if bottom - top <= self.MANA_COST_NUMBER_HEIGHT * size and right - left <= (
                self.MANA_COST_NUMBER_MAX_WIDTH * size
            ):
                break
            font_size -= 2

        image = Image.new("RGBA", (size, size))
        draw = ImageDraw.Draw(image)
        x = (size - (right - left)) / 2 - left
        y = (size - (bottom - top)) / 2 - top
        draw_text(
            draw,
            (x, y),
            value,
            font=font,
            fill=CREAM,
            stroke_width=self.MANA_COST_NUMBER_OUTLINE_RELATIVE_SIZE * (bottom - top),
            stroke_fill=outline_color,
        )
        return image

    def _get_type_text(self) -> str:
        parts = [self._extract_directives(self.get_metadata(key))[0] for key in (CARD_SUPERTYPES, CARD_TYPES)]
        first_part = " ".join(part for part in parts if len(part) > 0)
        subtypes = self._extract_directives(self.get_metadata(CARD_SUBTYPES))[0]
        text = self.TYPE_SUBTYPE_SEPARATOR.join(part for part in (first_part, subtypes) if len(part) > 0)
        return re.sub(r"\{[^{}]*\}", "", text).strip()

    def _create_rarity_symbol_layer(self):
        """
        Size the type plaque to fit the type line and the set symbol, and append both to `self.collector_layers`.
        """

        collector_count = len(self.collector_layers)
        overlay_count = len(self.overlay_layers)
        super()._create_rarity_symbol_layer()
        symbol_layers = self.collector_layers[collector_count:] + self.overlay_layers[overlay_count:]
        symbol = symbol_layers[0] if len(symbol_layers) > 0 else None

        symbol_width = 0
        if symbol is not None:
            scale = min(self.SET_SYMBOL_HEIGHT / symbol.image.height, self.SET_SYMBOL_MAX_WIDTH / symbol.image.width)
            symbol.image = symbol.image.resize(
                (max(1, round(symbol.image.width * scale)), max(1, round(symbol.image.height * scale))),
                resample=Image.Resampling.LANCZOS,
            )
            symbol_width = symbol.image.width + self.SET_SYMBOL_TYPE_GAP

        self._type_plaque_laid_out = True
        type_text = self._get_type_text()
        type_skipped = "{skip}" in "".join(
            self.get_metadata(key) for key in (CARD_SUPERTYPES, CARD_TYPES, CARD_SUBTYPES)
        )
        if (len(type_text) == 0 or type_skipped) and symbol is None:
            return

        # The largest font that fits the type line and the symbol on the widest plaque
        font_size = self.TYPE_MAX_FONT_SIZE
        available = self.TYPE_PLAQUE_MAX_WIDTH - 2 * self.TYPE_PLAQUE_PADDING - symbol_width
        text_width = 0
        if len(type_text) > 0 and not type_skipped:
            while font_size > self.TYPE_MIN_FONT_SIZE:
                text_width = round(load_font(self.TYPE_FONT, font_size).getlength(type_text))
                if text_width <= available:
                    break
                font_size -= 1
        self.TYPE_MAX_FONT_SIZE = font_size

        face_width = max(self.TYPE_PLAQUE_MIN_WIDTH, text_width + symbol_width + 2 * self.TYPE_PLAQUE_PADDING)
        plaque = self._plaque(face_width)
        plaque_x = self.TYPE_PLAQUE_CENTER[0] - plaque.width // 2
        face_top = self.TYPE_PLAQUE_CENTER[1] - PLAQUE_FACE_HEIGHT // 2
        self.collector_layers.insert(collector_count, Layer(plaque, (plaque_x, face_top - PLAQUE_MARGIN)))

        # The type line and the symbol
        content_left = self.TYPE_PLAQUE_CENTER[0] - (text_width + symbol_width) // 2
        self.TYPE_X = content_left
        self.TYPE_WIDTH = text_width + 10
        type_shift = cap_center_shift(self.TYPE_FONT, font_size)
        self.TYPE_BOX_Y = face_top - type_shift
        self.TYPE_BOTTOM_Y = face_top + PLAQUE_FACE_HEIGHT - type_shift
        self.SET_SYMBOL_X = float("inf")
        if symbol is not None:
            symbol.position = (
                content_left + text_width + (self.SET_SYMBOL_TYPE_GAP if text_width > 0 else 0),
                self.TYPE_PLAQUE_CENTER[1] - symbol.image.height // 2,
            )

    def _create_type_layer(self):
        """
        Process the type line onto the plaque (sized by `_create_rarity_symbol_layer`) and append it to
        `self.text_layers`.
        """

        if not self._type_plaque_laid_out:
            # The set symbol layer was turned off, so the plaque hasn't been laid out yet
            self._create_rarity_symbol_layer()
        super()._create_type_layer()

    def _create_power_toughness_layer(self):
        """
        Process power & toughness onto the plaque's face (shrinking the font to fit) and append it to
        `self.text_layers`.
        """

        raw_text = self.get_metadata(CARD_POWER_TOUGHNESS)
        text = self._extract_directives(raw_text)[0].replace("{last}", "").replace("*", "★").strip()
        if len(text) == 0 or "{skip}" in text:
            return

        available = self.POWER_TOUGHNESS_WIDTH - 2 * self.POWER_TOUGHNESS_PADDING
        while (
            self.POWER_TOUGHNESS_FONT_SIZE > self.POWER_TOUGHNESS_MIN_FONT_SIZE
            and load_font(self.POWER_TOUGHNESS_FONT, self.POWER_TOUGHNESS_FONT_SIZE).getlength(text) > available
        ):
            self.POWER_TOUGHNESS_FONT_SIZE -= 2

        # Kreon has no star, so draw "*" as a star from the fallback font
        self.set_metadata(CARD_POWER_TOUGHNESS, star_fallback(raw_text))
        try:
            super()._create_power_toughness_layer()
        finally:
            self.set_metadata(CARD_POWER_TOUGHNESS, raw_text)


def cap_center_shift(font_path: str, font_size: int) -> int:
    """
    Compensates for empty space above the capital letters in the font.
    """

    return round(load_font(font_path, font_size).getbbox("H")[1] / 2)


def star_fallback(text: str) -> str:
    """
    `text` with every "*" drawn as a star from the symbols fallback font (Kreon has no star).
    """

    return text.replace("*", "{sym2}★{/sym2}")


class SlayTheSpireAttack(SlayTheSpire):
    """
    A Slay the Spire card laid out for the attack frame.
    """

    SHAPE = "attack"


class SlayTheSpireSkill(SlayTheSpire):
    """
    A Slay the Spire card laid out for the skill frame.
    """

    SHAPE = "skill"


class SlayTheSpirePower(SlayTheSpire):
    """
    A Slay the Spire card laid out for the power frame.
    """

    SHAPE = "power"


class SlayTheSpireQuest(SlayTheSpire):
    """
    A Slay the Spire card laid out for the stone quest frame.
    """

    SHAPE = "quest"


class SlayTheSpireTransformFrontside(SlayTheSpire, TransformFrontside):
    """
    The front of a transforming Slay the Spire card.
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

        self.REVERSE_POWER_TOUGHNESS_X = self.POWER_TOUGHNESS_X
        self.REVERSE_POWER_TOUGHNESS_Y = self.POWER_TOUGHNESS_Y - self.REVERSE_POWER_TOUGHNESS_HEIGHT - 30

    def _create_reverse_power_toughness_layer(self):
        raw_text = self.get_metadata(CARD_TRANSFORM_HINT)
        self.set_metadata(CARD_TRANSFORM_HINT, star_fallback(raw_text))
        try:
            super()._create_reverse_power_toughness_layer()
        finally:
            self.set_metadata(CARD_TRANSFORM_HINT, raw_text)


class SlayTheSpireAttackTransformFrontside(SlayTheSpireTransformFrontside):
    SHAPE = "attack"


class SlayTheSpireSkillTransformFrontside(SlayTheSpireTransformFrontside):
    SHAPE = "skill"


class SlayTheSpirePowerTransformFrontside(SlayTheSpireTransformFrontside):
    SHAPE = "power"


class SlayTheSpireQuestTransformFrontside(SlayTheSpireTransformFrontside):
    SHAPE = "quest"
