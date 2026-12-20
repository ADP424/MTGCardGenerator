from PIL import Image, ImageDraw, ImageFont

from constants import CARD_ADDITIONAL_TITLES, CARD_TITLE, SOUVENIR_BOLD, SOUVENIR_MEDIUM
from model.Layer import Layer
from model.regular.RegularCard import RegularCard
from utils import add_drop_shadow, load_font, replace_ticks

DND_MODULE_YELLOW = (236, 219, 45)
DND_MODULE_WHITE = (250, 247, 235)
DND_MODULE_BLACK = (20, 20, 20)

# What each Additional Title(s) line defaults to when it's blank (or "{default}"), from Treasure Vault (AFR 358)
DND_MODULE_DEFAULT_SUPERTITLE = "Dungeon Module R17"
DND_MODULE_DEFAULT_SUBTITLE = "AN ADVENTURE FOR CHARACTER LEVELS 11-16"
DND_MODULE_DEFAULT_MODULE_CODE = "R17"
DND_MODULE_DEFAULT_BANNER = "DUNGEONS & DRAGONS"


class DndModule(RegularCard):
    """
    A layered image representing a card with the Adventures in the Forgotten Realms "Dungeon Module" showcase frame
    (the classic D&D module cover) and all the collection info on it, with all relevant card metadata.

    The header is centered text over a solid cover: a white supertitle ("Dungeon Module R17"), the yellow title
    (wrapping to two smaller lines when it's too long for one), and a white all-caps subtitle ("AN ADVENTURE FOR
    CHARACTER LEVELS 11-16"). The module code ("R17") sits in yellow in the very top-left corner, and the yellow corner
    stripe holds the black, diagonal "DUNGEONS & DRAGONS" banner. Those four texts are the card's Additional
    Title(s), one per line in that order; a missing or blank line (or one that is just `{default}`) uses the text from
    Treasure Vault, and `{skip}` leaves that text off.

    The printed cards are all lands, so a mana cost has no spot of its own: it goes in the top-right corner, level with
    the supertitle, which moves left (as little as possible) and then shrinks to make room for it.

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

        # Every header text is centered on this x
        self.HEADER_CENTER_X = 1005

        # Supertitle ("Dungeon Module R17"): centered on HEADER_CENTER_X between SUPERTITLE_LEFT_X (clear of the corner
        # stripe) and its mirror image, or, next to a long mana cost, as close to centered as it can get between
        # SUPERTITLE_LEFT_X and the cost
        self.SUPERTITLE_BASELINE_Y = 131
        self.SUPERTITLE_LEFT_X = 460
        self.SUPERTITLE_MANA_COST_GAP = 30
        self.SUPERTITLE_FONT = SOUVENIR_MEDIUM
        self.SUPERTITLE_FONT_SIZE = 82
        self.SUPERTITLE_FONT_COLOR = DND_MODULE_WHITE

        # Title Text: one line at TITLE_MAX_FONT_SIZE if it fits, otherwise two lines at no more than
        # TITLE_TWO_LINE_MAX_FONT_SIZE. Either way, the block's capitals are vertically centered on TITLE_CENTER_Y.
        # It's centered on HEADER_CENTER_X between TITLE_LEFT_X (clear of the corner stripe) and its mirror image.
        self.TITLE_CENTER_Y = 270
        self.TITLE_LEFT_X = 360
        self.TITLE_MAX_FONT_SIZE = 160
        self.TITLE_TWO_LINE_MAX_FONT_SIZE = 141
        self.TITLE_LINE_HEIGHT_RATIO = 0.89  # baseline to baseline, relative to the font size
        self.TITLE_FONT = SOUVENIR_BOLD
        self.TITLE_FONT_COLOR = DND_MODULE_YELLOW

        # Subtitle ("AN ADVENTURE FOR CHARACTER LEVELS 11-16")
        self.SUBTITLE_BASELINE_Y = 486
        self.SUBTITLE_WIDTH = 1780
        self.SUBTITLE_FONT = SOUVENIR_MEDIUM
        self.SUBTITLE_FONT_SIZE = 70
        self.SUBTITLE_FONT_COLOR = DND_MODULE_WHITE

        # "DUNGEONS & DRAGONS" banner on the corner stripe, two lines rotated 45 degrees counter-clockwise
        self.BANNER_CENTER = (194, 188)
        self.BANNER_ROTATION = 45
        self.BANNER_LINE_SPACING = 57
        self.BANNER_LINE_WIDTHS = (360, 400)  # the stripe gets longer further from the corner
        self.BANNER_FONT = SOUVENIR_BOLD
        self.BANNER_FONT_SIZE = 61
        self.BANNER_FONT_COLOR = DND_MODULE_BLACK

        # Module code ("R17") in the top-left corner
        self.MODULE_CODE_CENTER_X = 79
        self.MODULE_CODE_BASELINE_Y = 84
        self.MODULE_CODE_WIDTH = 140
        self.MODULE_CODE_FONT = SOUVENIR_MEDIUM
        self.MODULE_CODE_FONT_SIZE = 48
        self.MODULE_CODE_FONT_COLOR = DND_MODULE_YELLOW

        # Mana Cost: right-aligned to MANA_COST_RIGHT_X in the top-right corner, vertically centered on the
        # supertitle's capitals. No drop shadow (unlike the regular frame), so the symbols are a bit larger.
        self.MANA_COST_RIGHT_X = 1920
        self.MANA_COST_CENTER_Y = 102
        self.MANA_COST_SYMBOL_SIZE = 96
        self.MANA_COST_SYMBOL_SHADOW_OFFSET = (0, 0)

        # Set by `_create_mana_cost_layer`: the left edge of the mana cost, which the supertitle stays clear of
        self.supertitle_right_limit_x = float("inf")

        # Type Text
        self.TYPE_BOX_Y = 1713
        self.TYPE_BOX_HEIGHT = 140
        self.TYPE_X = 172
        self.TYPE_BOTTOM_Y = 1806
        self.TYPE_WIDTH = 1667
        self.TYPE_MAX_FONT_SIZE = 92
        self.TYPE_FONT = SOUVENIR_MEDIUM
        self.TYPE_FONT_COLOR = DND_MODULE_WHITE

        # Rules Text Box
        self.RULES_BOX_X = 160
        self.RULES_BOX_Y = 1872
        self.RULES_BOX_WIDTH = 1690
        self.RULES_BOX_HEIGHT = 710

        # Rules Text (top-aligned, like the printed cards)
        self.RULES_TEXT_X = 160
        self.RULES_TEXT_Y = 1872
        self.RULES_TEXT_WIDTH = 1690
        self.RULES_TEXT_HEIGHT = 710
        self.RULES_TEXT_FONT = SOUVENIR_MEDIUM
        self.RULES_TEXT_FONT_ITALICS = SOUVENIR_MEDIUM  # Souvenir has no italic cut here; flavor text stays upright
        self.RULES_TEXT_MAX_FONT_SIZE = 102
        self.RULES_TEXT_FONT_COLOR = DND_MODULE_WHITE
        self.RULES_TEXT_VERTICAL_ALIGNMENT = "top"

        # Power & Toughness Text (no P/T plate; drawn straight onto the cover)
        self.POWER_TOUGHNESS_X = 1600
        self.POWER_TOUGHNESS_Y = 2470
        self.POWER_TOUGHNESS_WIDTH = 276
        self.POWER_TOUGHNESS_HEIGHT = 130
        self.POWER_TOUGHNESS_FONT = SOUVENIR_BOLD
        self.POWER_TOUGHNESS_FONT_SIZE = 105
        self.POWER_TOUGHNESS_FONT_COLOR = DND_MODULE_WHITE

        # Set / Rarity Symbol (right-aligned, vertically centered on the type line's capitals)
        self.SET_SYMBOL_X = 1734
        self.SET_SYMBOL_Y = 1700
        self.SET_SYMBOL_WIDTH = 100
        self.SET_SYMBOL_RIGHT_X = 1834
        self.SET_SYMBOL_CENTER_Y = 1760
        self.SET_SYMBOL_MAX_HEIGHT = 92
        self.SET_SYMBOL_TYPE_GAP = 20

        # Other
        self.HOLO_STAMP_X = 875
        self.HOLO_STAMP_Y = 2542

    def _create_header_layers(self):
        """
        Draw the module cover's supertitle, subtitle, module code, and "DUNGEONS & DRAGONS" banner from the
        Additional Title(s), and append them to `self.text_layers`.
        """

        supertitle, subtitle, module_code, banner = self._get_header_texts()
        self._create_centered_line_layer(
            supertitle,
            self.SUPERTITLE_FONT,
            self.SUPERTITLE_FONT_SIZE,
            self.SUPERTITLE_FONT_COLOR,
            self.HEADER_CENTER_X,
            self.SUPERTITLE_BASELINE_Y,
            2 * (self.HEADER_CENTER_X - self.SUPERTITLE_LEFT_X),
            right_limit_x=self.supertitle_right_limit_x,
        )
        self._create_centered_line_layer(
            subtitle,
            self.SUBTITLE_FONT,
            self.SUBTITLE_FONT_SIZE,
            self.SUBTITLE_FONT_COLOR,
            self.HEADER_CENTER_X,
            self.SUBTITLE_BASELINE_Y,
            self.SUBTITLE_WIDTH,
        )
        self._create_banner_layer(banner)
        self._create_centered_line_layer(
            module_code,
            self.MODULE_CODE_FONT,
            self.MODULE_CODE_FONT_SIZE,
            self.MODULE_CODE_FONT_COLOR,
            self.MODULE_CODE_CENTER_X,
            self.MODULE_CODE_BASELINE_Y,
            self.MODULE_CODE_WIDTH,
        )

    def _create_mana_cost_layer(self):
        """
        Process the mana cost into the top-right corner, level with the supertitle, and append it to
        `self.text_layers`. The supertitle then makes room for it (unless an `{offset}` moves the cost down off the
        supertitle's line), and the title never has to.
        """

        saved = (self.TITLE_BOX_X, self.TITLE_BOX_Y, self.TITLE_BOX_WIDTH, self.TITLE_BOX_HEIGHT)
        box_height = 2 * self.MANA_COST_SYMBOL_SIZE
        try:
            # The base layer right-aligns the cost two symbol gaps in from the right of the title box
            self.TITLE_BOX_X = self.SUPERTITLE_LEFT_X
            self.TITLE_BOX_Y = self.MANA_COST_CENTER_Y - box_height // 2
            self.TITLE_BOX_WIDTH = self.MANA_COST_RIGHT_X + 2 * self.MANA_COST_SYMBOL_SPACING - self.SUPERTITLE_LEFT_X
            self.TITLE_BOX_HEIGHT = box_height
            super()._create_mana_cost_layer()
        finally:
            self.TITLE_BOX_X, self.TITLE_BOX_Y, self.TITLE_BOX_WIDTH, self.TITLE_BOX_HEIGHT = saved
            self.supertitle_right_limit_x = self.mana_cost_x - self.SUPERTITLE_MANA_COST_GAP
            self.mana_cost_x = float("inf")

    def _get_header_texts(self) -> list[str]:
        """
        Get the supertitle, subtitle, module code, and banner from the Additional Title(s), one per line, with
        directives left in. A missing, blank, or `{default}` line falls back to the text from Treasure Vault.
        """

        defaults = (
            DND_MODULE_DEFAULT_SUPERTITLE,
            DND_MODULE_DEFAULT_SUBTITLE,
            DND_MODULE_DEFAULT_MODULE_CODE,
            DND_MODULE_DEFAULT_BANNER,
        )
        lines = self.get_metadata(CARD_ADDITIONAL_TITLES).split("\n")
        texts = []
        for i, default in enumerate(defaults):
            line = lines[i].strip() if i < len(lines) else ""
            if len(line) == 0 or line.lower() == "{default}":
                line = default
            texts.append(line)
        return texts

    def _fit_font(
        self, text: str, font_path: str, font_size: int, max_width: int
    ) -> tuple[ImageFont.FreeTypeFont, dict[str, ImageFont.FreeTypeFont], int, int]:
        """
        Shrink the font from `font_size` until `text` is no wider than `max_width`.

        Returns
        -------
        tuple[FreeTypeFont, dict[str, FreeTypeFont], int, int]
            The font, its fallback fonts, the font size, and the text's width in that font.
        """

        while True:
            font = load_font(font_path, font_size)
            fallback_fonts = self._load_fallback_fonts(font_path, font_size)
            length = self._get_ucs_chunks_length(text, font, fallback_fonts)
            if length <= max_width or font_size <= self.TITLE_MIN_FONT_SIZE:
                return font, fallback_fonts, font_size, length
            font_size -= 1

    def _create_centered_line_layer(
        self,
        raw_text: str,
        font_path: str,
        font_size: int,
        color: tuple[int, int, int],
        center_x: int,
        baseline_y: int,
        max_width: int,
        right_limit_x: float = float("inf"),
    ):
        """
        Draw one line of text centered on `center_x` with its baseline at `baseline_y`, shrunk to fit `max_width`,
        and append it to `self.text_layers` (or `self.overlay_layers` with `{last}`). Honors `{skip}` and `{offset}`.

        If `right_limit_x` cuts into that space, the text moves left (as little as possible, keeping its left edge
        within `max_width`) and then shrinks to stay left of it.
        """

        text, directives = self._extract_directives(raw_text)
        offset_x, offset_y = self._get_directive_offset(directives)
        text = replace_ticks(text)
        if "{skip}" in text:
            return

        overlay = "{last}" in text
        text = text.replace("{last}", "").replace("{center}", "").strip()
        if len(text) == 0:
            return

        left_x = center_x - max_width // 2
        right_x = int(min(center_x + max_width // 2, right_limit_x))
        font, fallback_fonts, font_size, length = self._fit_font(text, font_path, font_size, right_x - left_x)
        center_x = max(left_x + length // 2, min(center_x, right_x - length // 2))
        ascent, descent = font.getmetrics()
        padding = font_size // 2
        image = Image.new("RGBA", (length + 2 * padding, ascent + descent + 2 * padding), (0, 0, 0, 0))
        self._draw_ucs_chunks(
            ImageDraw.Draw(image),
            (padding, padding),
            text,
            font,
            fallback_fonts,
            primary_font_path=font_path,
            font_size=font_size,
            fill=color,
        )

        layers = self.overlay_layers if overlay else self.text_layers
        layers.append(
            Layer(
                image,
                (
                    center_x - length // 2 - padding + offset_x,
                    baseline_y - ascent - padding + offset_y,
                ),
            )
        )

    def _split_title(self, text: str, font: ImageFont.FreeTypeFont, fallback_fonts) -> list[str]:
        """
        Split the title into two lines at the word break that makes the longer line as short as possible. A line
        break in the title chooses the split instead.
        """

        if "\n" in text:
            first, second = text.split("\n", 1)
            return [first.strip(), second.replace("\n", " ").strip()]

        words = text.split()
        if len(words) < 2:
            return [text]

        best_split, best_width = None, float("inf")
        for i in range(1, len(words)):
            first, second = " ".join(words[:i]), " ".join(words[i:])
            width = max(
                self._get_ucs_chunks_length(first, font, fallback_fonts),
                self._get_ucs_chunks_length(second, font, fallback_fonts),
            )
            if width < best_width:
                best_split, best_width = [first, second], width
        return best_split

    def _create_title_layer(self):
        """
        Process the title into the middle of the header, centered and in yellow, and append it to
        `self.text_layers`. A title too long for one line wraps onto two smaller ones, like Temple of the Dragon Queen.

        The rest of the header (supertitle, subtitle, module code, and banner) is drawn here too, even when the
        title itself is skipped.
        """

        self._create_header_layers()

        text, directives = self._extract_directives(self.get_metadata(CARD_TITLE))
        offset_x, offset_y = self._get_directive_offset(directives)
        text = replace_ticks(text)
        if len(text) == 0 or "{skip}" in text:
            return

        overlay = "{last}" in text
        text = text.replace("{last}", "").replace("{center}", "").strip()

        left_x = self.TITLE_LEFT_X
        right_x = 2 * self.HEADER_CENTER_X - left_x
        max_width = right_x - left_x

        single_line_text = text.replace("\n", " ")
        font = load_font(self.TITLE_FONT, self.TITLE_MAX_FONT_SIZE)
        fallback_fonts = self._load_fallback_fonts(self.TITLE_FONT, self.TITLE_MAX_FONT_SIZE)
        if "\n" not in text and self._get_ucs_chunks_length(single_line_text, font, fallback_fonts) <= max_width:
            lines = [single_line_text]
            font_size = self.TITLE_MAX_FONT_SIZE
        else:
            font_size = self.TITLE_TWO_LINE_MAX_FONT_SIZE
            font = load_font(self.TITLE_FONT, font_size)
            fallback_fonts = self._load_fallback_fonts(self.TITLE_FONT, font_size)
            lines = self._split_title(text, font, fallback_fonts)
            longest = max(lines, key=lambda line: self._get_ucs_chunks_length(line, font, fallback_fonts))
            font, fallback_fonts, font_size, _ = self._fit_font(longest, self.TITLE_FONT, font_size, max_width)

        ascent, descent = font.getmetrics()
        cap_height = self._probe_cap_height(font) or ascent
        line_height = round(font_size * self.TITLE_LINE_HEIGHT_RATIO)
        block_height = cap_height + line_height * (len(lines) - 1)
        first_baseline = self.TITLE_CENTER_Y - block_height // 2 + cap_height

        padding = font_size // 2
        widths = [self._get_ucs_chunks_length(line, font, fallback_fonts) for line in lines]
        center_x = max(left_x + max(widths) // 2, min(self.HEADER_CENTER_X, right_x - max(widths) // 2))
        image_width = max(widths) + 2 * padding
        image = Image.new(
            "RGBA",
            (image_width, ascent + descent + line_height * (len(lines) - 1) + 2 * padding),
            (0, 0, 0, 0),
        )
        draw = ImageDraw.Draw(image)
        for i, (line, width) in enumerate(zip(lines, widths)):
            self._draw_ucs_chunks(
                draw,
                ((image_width - width) // 2, padding + i * line_height),
                line,
                font,
                fallback_fonts,
                primary_font_path=self.TITLE_FONT,
                font_size=font_size,
                fill=self.TITLE_FONT_COLOR,
            )

        drop_shadow_offset = (
            int(self.TITLE_TEXT_DROP_SHADOW_RELATIVE_OFFSET[0] * font_size),
            int(self.TITLE_TEXT_DROP_SHADOW_RELATIVE_OFFSET[1] * font_size),
        )
        image = add_drop_shadow(image, drop_shadow_offset, self.TITLE_TEXT_DROP_SHADOW_COLOR)

        layers = self.overlay_layers if overlay else self.text_layers
        layers.append(
            Layer(
                image,
                (
                    center_x - image_width // 2 + offset_x,
                    first_baseline - ascent - padding + offset_y,
                ),
            )
        )

    def _create_banner_layer(self, raw_text: str):
        """
        Draw the banner text as two centered lines ("DUNGEONS" / "& DRAGONS", split at the most even word break),
        rotate it onto the corner stripe, and append it to `self.text_layers` (or `self.overlay_layers` with
        `{last}`). Honors `{skip}` and `{offset}`.
        """

        text, directives = self._extract_directives(raw_text)
        offset_x, offset_y = self._get_directive_offset(directives)
        text = replace_ticks(text)
        if "{skip}" in text:
            return

        overlay = "{last}" in text
        text = text.replace("{last}", "").replace("{center}", "").strip()
        if len(text) == 0:
            return

        font = load_font(self.BANNER_FONT, self.BANNER_FONT_SIZE)
        fallback_fonts = self._load_fallback_fonts(self.BANNER_FONT, self.BANNER_FONT_SIZE)
        lines = self._split_title(text, font, fallback_fonts)

        # Shrink every line by the same amount until each fits its stretch of the stripe
        font_size = self.BANNER_FONT_SIZE
        while font_size > self.TITLE_MIN_FONT_SIZE:
            font = load_font(self.BANNER_FONT, font_size)
            fallback_fonts = self._load_fallback_fonts(self.BANNER_FONT, font_size)
            widths = [self._get_ucs_chunks_length(line, font, fallback_fonts) for line in lines]
            limits = self.BANNER_LINE_WIDTHS[-len(lines) :]
            if all(width <= limit for width, limit in zip(widths, limits)):
                break
            font_size -= 1

        ascent, _ = font.getmetrics()
        cap_height = self._probe_cap_height(font) or ascent
        line_spacing = round(self.BANNER_LINE_SPACING * font_size / self.BANNER_FONT_SIZE)

        # Draw upright around the middle of a square canvas, then rotate about its center
        size = 2 * max(max(widths), line_spacing * len(lines) + ascent)
        image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        for i, (line, width) in enumerate(zip(lines, widths)):
            cap_middle_y = size / 2 + (i - (len(lines) - 1) / 2) * line_spacing
            self._draw_ucs_chunks(
                draw,
                (round((size - width) / 2), round(cap_middle_y + cap_height / 2 - ascent)),
                line,
                font,
                fallback_fonts,
                primary_font_path=self.BANNER_FONT,
                font_size=font_size,
                fill=self.BANNER_FONT_COLOR,
            )
        image = image.rotate(self.BANNER_ROTATION, resample=Image.Resampling.BICUBIC)

        bbox = image.getchannel("A").getbbox()
        if bbox is None:
            return
        layers = self.overlay_layers if overlay else self.text_layers
        layers.append(
            Layer(
                image.crop(bbox),
                (
                    self.BANNER_CENTER[0] - size // 2 + bbox[0] + offset_x,
                    self.BANNER_CENTER[1] - size // 2 + bbox[1] + offset_y,
                ),
            )
        )

    def _create_rarity_symbol_layer(self):
        """
        Process the set symbol, fit it within the set symbol area (right-aligned and vertically centered on the
        type line's capitals), and append it to `self.collector_layers`.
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
