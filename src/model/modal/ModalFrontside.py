from PIL import Image, ImageDraw

from constants import (
    CARD_ADDITIONAL_TITLES,
    CARD_FRAME_LAYOUT_EXTRAS,
    CARD_TRANSFORM_HINT,
    COLOR_TAG_PATTERN,
    COLOR_TAG_PATTERN_NO_BRACES,
    DIRECTIVE_FONTS,
    PLACEHOLDER_REGEX,
)
from log import log
from model.Layer import Layer
from model.regular.RegularCard import RegularCard
from utils import draw_text, load_font, replace_ticks


class ModalFrontside(RegularCard):
    """
    A layered image representing the frontside of a modal DFC card and all the collection info on it,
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

        # Title Box
        self.TITLE_BOX_X = 295
        self.TITLE_BOX_WIDTH = 1585

        # Title Text
        self.TITLE_X = 322
        self.TITLE_WIDTH = 1552

        # Rules Text
        self.RULES_TEXT_HEIGHT = 740

        # Reminder Text/Box
        self.REMINDER_X = 137
        self.REMINDER_Y = 2500
        self.REMINDER_TEXT_MANA_BOTTOM_Y = 2588
        self.REMINDER_TEXT_BOTTOM_Y = 2602
        self.REMINDER_WIDTH = 734
        self.REMINDER_HEIGHT = 118
        self.REMINDER_MANA_FONT_SIZE = 74
        self.REMINDER_TYPE_MAX_FONT_SIZE = 67
        self.REMINDER_MANA_MIN_FONT_SIZE = 8
        self.REMINDER_TYPE_HINT_FONT_COLOR = (
            (255, 255, 255)
            if "white" not in self.get_metadata(CARD_FRAME_LAYOUT_EXTRAS, [])
            and "light" not in self.get_metadata(CARD_FRAME_LAYOUT_EXTRAS, [])
            else (0, 0, 0)
        )
        self.REMINDER_MANA_HINT_FONT_COLOR = (
            (255, 255, 255)
            if "white" not in self.get_metadata(CARD_FRAME_LAYOUT_EXTRAS, [])
            and "light" not in self.get_metadata(CARD_FRAME_LAYOUT_EXTRAS, [])
            else (0, 0, 0)
        )
        self.REMINDER_TYPE_MANA_GAP = 34

    def create_layers(
        self,
        create_art_layer: bool = True,
        create_frame_layers: bool = True,
        create_watermark_layer: bool = True,
        create_rarity_symbol_layer: bool = True,
        create_footer_layer: bool = True,
        create_mana_cost_layer: bool = True,
        create_title_layer: bool = True,
        create_type_layer: bool = True,
        create_rules_text_layer: bool = True,
        create_power_toughness_layer: bool = True,
        create_reminder_mana_layer: bool = True,
        create_reminder_type_layer: bool = True,
        create_overlay_layers: bool = True,
    ):
        """
        Append every frame, text, and collector layer to the card based on `self.metadata`.

        Parameters
        ----------
        create_art_layer: bool, default: True
            Whether to put the card's art in or not.

        create_frame_layers: bool, default: True
            Whether to put the card's frames on or not.

        create_watermark_layer: bool, default: True
            Whether to put the watermark on the card or not.

        create_rarity_symbol_layer: bool, default: True
            Whether to put the rarity/set symbol on the card or not.

        create_footer_layer: bool, default: True
            Whether to put the footer collector info on the bottom of the card or not.

        create_mana_cost_layer: bool, default: True
            Whether to put the mana cost of the card on it or not.

        create_title_layer: bool, default: True
            Whether to put the title of the card on it or not.

        create_type_layer: bool, default: True
            Whether to put the type line of the card on it or not.

        create_rules_text_layer: bool, default: True
            Whether to put the rules text of the card on it or not.

        create_power_toughness_layer: bool, default: True
            Whether to put the power & toughness of the card on it or not.

        create_reminder_mana_layer: bool, default: True
            Whether to put the mana part of the reminder text at the bottom of the modal or not.

        create_reminder_type_layer: bool, default: True
            Whether to put the type part of the reminder text at the bottom of the modal or not.

        create_overlay_layers: bool, default: True
            Whether to put the overlays on top of the card after everything else or not.
        """

        super().create_layers(
            create_art_layer,
            create_frame_layers,
            create_watermark_layer,
            create_rarity_symbol_layer,
            create_footer_layer,
            create_mana_cost_layer,
            create_title_layer,
            create_type_layer,
            create_rules_text_layer,
            create_power_toughness_layer,
            create_overlay_layers,
        )

        if create_reminder_type_layer:
            self._create_reminder_type_layer()

        if create_reminder_mana_layer:
            self._create_reminder_mana_layer()

    def _create_reminder_type_layer(self):
        """
        Process reminder type text for modal cards and append it to `self.text_layers`.
        """

        type_hint = replace_ticks(self.get_metadata(CARD_ADDITIONAL_TITLES))
        if "{skip}" in type_hint:
            type_hint = ""

        centered = False
        if "{center}" in type_hint:
            centered = True
            type_hint = type_hint.replace("{center}", "")

        segments = []
        last_end = 0
        for match in COLOR_TAG_PATTERN.finditer(type_hint):
            r, g, b = map(int, match.groups()[:3])
            color = (r, g, b)
            segment_text = match.group(4)

            if match.start() > last_end:
                segments.append(
                    (
                        type_hint[last_end : match.start()],
                        self.REMINDER_TYPE_HINT_FONT_COLOR,
                    )
                )

            segments.append((segment_text, color))
            last_end = match.end()

        if last_end < len(type_hint):
            segments.append((type_hint[last_end:], self.REMINDER_TYPE_HINT_FONT_COLOR))

        reminder_type_font = load_font(self.TITLE_FONT, self.REMINDER_TYPE_MAX_FONT_SIZE)
        reminder_type_fallback_fonts = self._load_fallback_fonts(self.TITLE_FONT, self.REMINDER_TYPE_MAX_FONT_SIZE)

        image = Image.new("RGBA", (self.REMINDER_WIDTH, self.REMINDER_HEIGHT), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)

        x_pos = 0
        ascent = reminder_type_font.getmetrics()[0]
        y_pos = (self.REMINDER_TEXT_BOTTOM_Y - self.REMINDER_Y - ascent) // 2
        for seg_text, color in segments:
            self._draw_ucs_chunks(
                draw,
                (x_pos, y_pos),
                seg_text,
                reminder_type_font,
                reminder_type_fallback_fonts,
                primary_font_path=self.TITLE_FONT,
                font_size=self.REMINDER_TYPE_MAX_FONT_SIZE,
                fill=color,
                align="left" if not centered else "center",
            )
            x_pos += self._get_ucs_chunks_length(seg_text, reminder_type_font, reminder_type_fallback_fonts)

        self.reminder_type_x = x_pos + self.REMINDER_TYPE_MANA_GAP
        self.text_layers.append(Layer(image, (self.REMINDER_X, self.REMINDER_Y)))

    def _create_reminder_mana_layer(self):
        """
        Process reminder mana text for modal cards and append it to `self.text_layers`.
        """

        type_hint = self.get_metadata(CARD_ADDITIONAL_TITLES)
        mana_hint = self.get_metadata(CARD_TRANSFORM_HINT)
        if "{skip}" in type_hint:
            type_hint = ""
        if "{skip}" in mana_hint:
            mana_hint = ""

        directive_names = set(DIRECTIVE_FONTS.keys())

        fragments: list[tuple[str, str]] = []
        parts: list[str] = PLACEHOLDER_REGEX.split(mana_hint)
        for i, part in enumerate(parts):
            if i % 2 == 0:
                fragments.append(("text", part))
            else:
                token = part.strip().lower()
                if token == "i":
                    fragments.append(("format", "italic_on"))
                elif token in ("\\i", "/i"):
                    fragments.append(("format", "italic_off"))
                elif token in directive_names:
                    fragments.append(("format", f"fallback_on:{token}"))
                elif token.lstrip("\\/") in directive_names and (token.startswith("\\") or token.startswith("/")):
                    fragments.append(("format", "fallback_off"))
                elif token[:5] == "color":
                    color_match = COLOR_TAG_PATTERN_NO_BRACES.findall(token)
                    if len(color_match) == 0:
                        continue
                    r, g, b = map(int, color_match[0][:3])
                    fragments.append(("color", (r, g, b)))
                elif token in ("\\color", "/color"):
                    fragments.append(("color", "end"))
                elif token == "space":
                    fragments.append(("spacing", "start"))
                elif token in ("\\space", "/space"):
                    fragments.append(("spacing", "end"))
                else:
                    fragments.append(("symbol", token))

        def lay_out_fragments(font_size: int, image: Image.Image | None = None) -> int:
            """
            Get the width of the reminder text at the given font size, drawing it onto `image` if one is given.
            """

            draw = ImageDraw.Draw(image) if image is not None else None

            rules_font = load_font(self.RULES_TEXT_FONT, font_size)
            italics_font = load_font(self.RULES_TEXT_FONT_ITALICS, font_size)
            fallback_fonts = self._load_fallback_fonts(self.RULES_TEXT_FONT, font_size)
            italic_fallback_fonts = self._load_fallback_fonts(self.RULES_TEXT_FONT_ITALICS, font_size, italic=True)

            curr_font_color = self.REMINDER_MANA_HINT_FONT_COLOR

            curr_x = 0
            for kind, value in fragments:
                curr_main_font = rules_font  # regular vs italics
                curr_font = rules_font  # regular vs italics vs a directive fallback font
                curr_directive = None  # the active DIRECTIVE_FONTS key, or None while on curr_main_font

                if kind == "text":
                    bounding_box = curr_font.getbbox(value)
                    text_height = int(bounding_box[3] - bounding_box[1])
                    ascent = curr_font.getmetrics()[0]
                    if value:
                        y_offset = 0
                        if curr_directive is not None:
                            is_italic = curr_main_font is italics_font
                            y_offset = self._fallback_font_y_offset(
                                self.RULES_TEXT_FONT_ITALICS if is_italic else self.RULES_TEXT_FONT,
                                font_size,
                                is_italic,
                                curr_directive,
                            )
                        base_y = self.REMINDER_TEXT_MANA_BOTTOM_Y - self.REMINDER_Y - min(text_height, ascent)
                        if draw is not None:
                            draw_text(
                                draw,
                                (curr_x, base_y + y_offset),
                                value,
                                font=curr_font,
                                anchor="lt",
                                fill=curr_font_color,
                            )
                        curr_x += self._get_rules_text_fragment_length(value, curr_font)
                elif kind == "format":
                    if value in ("italic_on", "italic_off"):
                        curr_main_font = italics_font if value == "italic_on" else rules_font
                        curr_font = curr_main_font
                    elif value.startswith("fallback_on:"):
                        curr_directive = value.split(":", 1)[1]
                        is_italic = curr_main_font is italics_font
                        active_fallback_fonts = italic_fallback_fonts if is_italic else fallback_fonts
                        curr_font = active_fallback_fonts[curr_directive]
                    elif value == "fallback_off":
                        curr_directive = None
                        curr_font = curr_main_font
                    continue
                elif kind == "symbol":
                    if self._lookup_symbol(value) is None:
                        if image is not None:
                            log(f"Unknown placeholder in reminder layer: '{value}'")
                        continue
                    width, height = self._get_symbol_size(value, curr_font, font_size)
                    if image is not None:
                        _, _, symbol_image = self._get_symbol_metrics(value, curr_font, font_size)
                        image.alpha_composite(
                            symbol_image,
                            (
                                int(curr_x),
                                (self.REMINDER_HEIGHT - height) // 2,
                            ),
                        )
                    curr_x += width + self.RULES_TEXT_MANA_SYMBOL_SPACING
                elif kind == "color":
                    if value == "end":
                        curr_font_color = self.REMINDER_MANA_HINT_FONT_COLOR
                    else:
                        curr_font_color = value
                elif kind == "spacing":
                    if value:
                        curr_x += curr_font.getlength(value)

            return curr_x

        font_size = self.REMINDER_MANA_FONT_SIZE
        while (
            font_size > self.REMINDER_MANA_MIN_FONT_SIZE + 1
            and lay_out_fragments(font_size) >= self.REMINDER_WIDTH - self.reminder_type_x
        ):
            font_size -= 1

        image = Image.new("RGBA", (self.REMINDER_WIDTH, self.REMINDER_HEIGHT), (0, 0, 0, 0))
        curr_x = lay_out_fragments(font_size, image)
        self.text_layers.append(Layer(image, (self.REMINDER_X + self.REMINDER_WIDTH - curr_x, self.REMINDER_Y)))
