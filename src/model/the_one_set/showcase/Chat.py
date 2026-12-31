import re

from PIL import Image, ImageDraw

from constants import (
    BARLOW,
    BARLOW_ITALICS,
    CARD_ADDITIONAL_TITLES,
    CARD_FRAMES,
    CARD_MANA_COST,
    CARD_RULES_TEXT,
    CARD_SUBTYPES,
    CARD_SUPERTYPES,
    CARD_TITLE,
    CARD_TYPES,
    CARD_WATERMARK,
    CARD_WATERMARK_COLOR,
    COLOR_TAG_PATTERN,
    FRAMES_PATH,
    VERAMONO_BOLD,
    WATERMARK_COLORS,
)
from log import log
from model.Layer import Layer
from model.regular.RegularCard import RegularCard
from utils import load_font, open_image, replace_ticks


class Chat(RegularCard):
    """
    A layered image representing a showcase card in the style of a Chat messenger app,
    and all the collection info on it, with all relevant card metadata.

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

    CHAT_TITLE_TOKEN_PATTERN = re.compile(r"chattitle(\d+)", re.IGNORECASE)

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

        # Chat Window
        # The coordinates are all relative to if a chat window frame was placed at (0, 0)
        # Users position each window and its text with {offset:(x, y)} directives
        self.CHAT_WINDOW_WIDTH = 1809
        self.CHAT_WINDOW_HEIGHT = 636
        self.CHAT_WINDOW_TITLE_BOX_X = 48
        self.CHAT_WINDOW_TITLE_BOX_Y = 12
        self.CHAT_WINDOW_TITLE_BOX_WIDTH = 1788
        self.CHAT_WINDOW_TITLE_BOX_HEIGHT = 90
        self.CHAT_WINDOW_TITLE_BOX_MARGIN = 16
        self.CHAT_WINDOW_RULES_BOX_X = 570
        self.CHAT_WINDOW_RULES_BOX_Y = 113
        self.CHAT_WINDOW_RULES_BOX_WIDTH = 1266
        self.CHAT_WINDOW_RULES_BOX_HEIGHT = 515

        self.CHAT_TITLE_FONT_SCALE = 1.0
        self.CHAT_TITLE_SEPARATOR = "~"
        self.CHAT_TITLE_SEPARATOR_COLOR = (255, 255, 255)
        self.CHAT_TITLE_SEPARATOR_GAP = self.RULES_TEXT_MANA_SYMBOL_SPACING

        # Mana Cost
        # Drawn right-aligned in the first window's title bar, in place of that window's rarity symbol
        self.TITLE_BOX_X = self.CHAT_WINDOW_TITLE_BOX_X
        self.TITLE_BOX_Y = self.CHAT_WINDOW_TITLE_BOX_Y
        self.TITLE_BOX_WIDTH = self.CHAT_WINDOW_TITLE_BOX_WIDTH
        self.TITLE_BOX_HEIGHT = self.CHAT_WINDOW_TITLE_BOX_HEIGHT
        self.MANA_COST_SYMBOL_SIZE = 70
        self.MANA_COST_SYMBOL_OUTLINE_SIZE = 7
        self.MANA_COST_SYMBOL_SHADOW_OFFSET = (0, 0)
        self.MANA_COST_TEXT_FONT = VERAMONO_BOLD
        self.MANA_COST_TEXT_COLOR = (255, 255, 255)

        # Type Box
        self.TYPE_BOX_Y = self.CHAT_WINDOW_TITLE_BOX_Y
        self.TYPE_BOX_HEIGHT = self.CHAT_WINDOW_TITLE_BOX_HEIGHT
        self.TYPE_X = self.CHAT_WINDOW_TITLE_BOX_X + self.CHAT_WINDOW_TITLE_BOX_MARGIN
        self.TYPE_BOTTOM_Y = self.CHAT_WINDOW_TITLE_BOX_Y + self.CHAT_WINDOW_TITLE_BOX_HEIGHT - 25
        self.TYPE_WIDTH = self.CHAT_WINDOW_TITLE_BOX_WIDTH - 2 * self.CHAT_WINDOW_TITLE_BOX_MARGIN
        self.TYPE_MAX_FONT_SIZE = 70
        self.TYPE_FONT = VERAMONO_BOLD
        self.TYPE_FONT_COLOR = (255, 255, 255)

        # Set / Rarity Symbol
        self.SET_SYMBOL_WIDTH = 75
        self.SET_SYMBOL_X = (
            self.CHAT_WINDOW_TITLE_BOX_X
            + self.CHAT_WINDOW_TITLE_BOX_WIDTH
            - self.SET_SYMBOL_WIDTH
            - self.CHAT_WINDOW_TITLE_BOX_MARGIN
        )
        self.SET_SYMBOL_Y = (
            self.CHAT_WINDOW_TITLE_BOX_Y + (self.CHAT_WINDOW_TITLE_BOX_HEIGHT - self.SET_SYMBOL_WIDTH) // 2
        )

        # Rules Text Box
        self.RULES_BOX_X = self.CHAT_WINDOW_RULES_BOX_X
        self.RULES_BOX_Y = self.CHAT_WINDOW_RULES_BOX_Y
        self.RULES_BOX_WIDTH = self.CHAT_WINDOW_RULES_BOX_WIDTH
        self.RULES_BOX_HEIGHT = self.CHAT_WINDOW_RULES_BOX_HEIGHT

        # Rules Text
        self.RULES_TEXT_X = self.CHAT_WINDOW_RULES_BOX_X
        self.RULES_TEXT_Y = self.CHAT_WINDOW_RULES_BOX_Y
        self.RULES_TEXT_WIDTH = self.CHAT_WINDOW_RULES_BOX_WIDTH
        self.RULES_TEXT_HEIGHT = self.CHAT_WINDOW_RULES_BOX_HEIGHT
        self.RULES_TEXT_FONT = BARLOW
        self.RULES_TEXT_FONT_ITALICS = BARLOW_ITALICS
        self.RULES_TEXT_MAX_FONT_SIZE = 80
        self.RULES_TEXT_FONT_COLOR = (255, 255, 255)

        # Power & Toughness Text
        self.POWER_TOUGHNESS_FONT = VERAMONO_BOLD
        self.POWER_TOUGHNESS_FONT_SIZE = 161
        self.POWER_TOUGHNESS_FONT_COLOR = (255, 255, 255)
        self.POWER_TOUGHNESS_WIDTH = 507
        self.POWER_TOUGHNESS_HEIGHT = 249
        self.POWER_TOUGHNESS_X = 1434
        self.POWER_TOUGHNESS_Y = 2424

        # Footer
        self.FOOTER_X = 80
        self.FOOTER_Y = 2653
        self.FOOTER_WIDTH = self.CARD_WIDTH - 2 * 80
        self.ARTIST_FONT = VERAMONO_BOLD
        self.LEGAL_FONT = BARLOW

        # Determine the per-window values. Window N is the Nth "chat/window" line in Frame(s), and its frame
        # offset is the default position of everything in it: rules text section N, type line N (and its
        # rarity symbol), and watermark N. An {offset} written on a rules section or type line replaces it.
        # Rules Text is split on "{end}"; Title + Additional Title(s) and the type columns are split per line.
        # These are index-aligned: entry N belongs to window N, a "{skip}" entry leaves only that window's
        # value blank, and missing trailing entries are blank. Watermark and Watermark Color(s) follow
        # `_get_watermark_entries` instead: a single entry applies to every window.
        self.window_frame_offsets = self._get_window_frame_offsets()
        self.window_rules_texts = [text.strip() for text in self.get_metadata(CARD_RULES_TEXT).split("{end}")]
        self.window_titles = [self.get_metadata(CARD_TITLE).strip()] + [
            title.strip() for title in self.get_metadata(CARD_ADDITIONAL_TITLES).split("\n")
        ]
        self.window_count = max(
            len(self.window_frame_offsets), len(self.window_rules_texts), len(self._get_type_lines())
        )
        self.window_watermark_entries = self._get_watermark_entries(self.window_count)

        # Rendered chat title images, keyed by (window index, rules text font size)
        self._chat_title_image_cache: dict[tuple[int, int], Image.Image] = {}

        # The left edge of the mana cost in the first window's title bar (in window coordinates),
        # set by `_create_mana_cost_layer`. The first type line shrinks to fit left of it.
        self._window_mana_cost_left: int | None = None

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
            Whether to put the title of the card on it or not. Ignored; a chat card's title is drawn inline
            in the rules text, as each message's username.

        create_type_layer: bool, default: True
            Whether to put the type line of the card on it or not.

        create_rules_text_layer: bool, default: True
            Whether to put the rules text of the card on it or not.

        create_power_toughness_layer: bool, default: True
            Whether to put the power & toughness of the card on it or not.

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
            False,  # a chat card's title is drawn inline in the rules text, as each message's username
            create_type_layer,
            create_rules_text_layer,
            create_power_toughness_layer,
            create_overlay_layers,
        )

    def _get_window_frame_offsets(self) -> list[tuple[int, int]]:
        """
        Get the offset of every chat window frame (each Frame(s) line whose path contains "chat/window"),
        in order. These are the windows' default positions.

        Returns
        -------
        list[tuple[int, int]]
            One (x, y) offset per chat window frame.
        """

        offsets: list[tuple[int, int]] = []
        for frame_line in self.get_metadata(CARD_FRAMES).split("\n"):
            frame_path, directives = self._extract_directives(frame_line)
            if "chat/window" in frame_path.lower():
                offsets.append(self._get_directive_offset(directives))
        return offsets

    def _get_window_offset(self, index: int, directives: dict[str, str] | None = None) -> tuple[int, int]:
        """
        Resolve the position of an element in the given window: its own {offset} directive if it has one,
        otherwise the window frame's offset (or (0, 0) if there aren't that many window frames).
        """

        if directives is not None and "offset" in directives:
            return self._get_directive_offset(directives)
        return self.window_frame_offsets[index] if index < len(self.window_frame_offsets) else (0, 0)

    @staticmethod
    def _with_offset(text: str, offset: tuple[int, int]) -> str:
        """
        Append an {offset} directive to a cell value.
        """

        return f"{text}{{offset:({offset[0]}, {offset[1]})}}"

    def _get_type_lines(self) -> list[tuple[str, str, str]]:
        """
        Split the type columns into their newline-separated lines, one per chat window.

        Returns
        -------
        list[tuple[str, str, str]]
            A list of (supertypes, types, subtypes) tuples, still containing any directives.
        """

        supertype_lines = self.get_metadata(CARD_SUPERTYPES).split("\n")
        type_lines = self.get_metadata(CARD_TYPES).split("\n")
        subtype_lines = self.get_metadata(CARD_SUBTYPES).split("\n")
        line_count = max(len(supertype_lines), len(type_lines), len(subtype_lines))
        return [
            (
                supertype_lines[idx].strip() if idx < len(supertype_lines) else "",
                type_lines[idx].strip() if idx < len(type_lines) else "",
                subtype_lines[idx].strip() if idx < len(subtype_lines) else "",
            )
            for idx in range(line_count)
        ]

    def _get_type_line_offset(self, index: int) -> tuple[int, int]:
        """
        Resolve the position of window N's title bar: type line N's own {offset} if any, else the window's.
        """

        type_lines = self._get_type_lines()
        directives: dict[str, str] = {}
        if index < len(type_lines):
            for cell in type_lines[index]:
                directives.update(self._extract_directives(cell)[1])
        return self._get_window_offset(index, directives)

    def _get_rules_section_offset(self, index: int) -> tuple[int, int]:
        """
        Resolve the position of window N's rules box: rules section N's own {offset} if any, else the window's.
        """

        section = self.window_rules_texts[index] if index < len(self.window_rules_texts) else ""
        return self._get_window_offset(index, self._extract_directives(section)[1])

    def _is_mana_cost_in_first_window(self) -> bool:
        """
        Whether the mana cost is drawn in its default spot, the first window's title bar (where it replaces
        the rarity symbol): it is non-blank, not "{skip}", and has no {offset} directive of its own.
        """

        text, directives = self._extract_directives(self.get_metadata(CARD_MANA_COST))
        return len(text.strip()) > 0 and "{skip}" not in text and "offset" not in directives

    def _create_mana_cost_layer(self):
        """
        Draw the mana cost right-aligned in the first window's title bar, positioned like the first type line.
        An {offset} on the mana cost replaces that position, like on type lines and rules sections.
        """

        self._window_mana_cost_left = None
        full_mana_cost = self.get_metadata(CARD_MANA_COST)
        in_first_window = self._is_mana_cost_in_first_window()
        offset_x, offset_y = 0, 0
        if in_first_window:
            offset_x, offset_y = self._get_type_line_offset(0)
            self.metadata[CARD_MANA_COST] = self._with_offset(full_mana_cost, (offset_x, offset_y))

        layer_counts = (len(self.text_layers), len(self.overlay_layers))
        super()._create_mana_cost_layer()
        self.metadata[CARD_MANA_COST] = full_mana_cost

        if not in_first_window:
            return
        for layers, count in zip((self.text_layers, self.overlay_layers), layer_counts):
            if len(layers) > count:
                layer = layers[-1]
                bbox = layer.image.getbbox()
                if bbox is not None:
                    self._window_mana_cost_left = layer.position[0] + bbox[0] - offset_x

    def _create_type_layer(self):
        """
        Process each newline-separated type line into its own layer in its own chat window's title bar.
        Per-line directives in Supertype(s), Type(s), and Subtype(s) apply only to their own line.
        The first type line shrinks to fit left of the mana cost instead of the rarity symbol.
        """

        full_supertypes = self.get_metadata(CARD_SUPERTYPES)
        full_types = self.get_metadata(CARD_TYPES)
        full_subtypes = self.get_metadata(CARD_SUBTYPES)
        full_set_symbol_x = self.SET_SYMBOL_X

        for idx, (supertypes, types, subtypes) in enumerate(self._get_type_lines()):
            offset = self._get_type_line_offset(idx)
            # Strip any per-line offset and re-apply the resolved one, so the line lands in its window
            self.metadata[CARD_SUPERTYPES] = self._strip_offset(supertypes)
            self.metadata[CARD_TYPES] = self._with_offset(self._strip_offset(types), offset)
            self.metadata[CARD_SUBTYPES] = self._strip_offset(subtypes)
            if idx == 0 and self._window_mana_cost_left is not None:
                # The type layer's right bound is min(type box end, SET_SYMBOL_X)
                self.SET_SYMBOL_X = self._window_mana_cost_left - self.CHAT_WINDOW_TITLE_BOX_MARGIN
            else:
                self.SET_SYMBOL_X = full_set_symbol_x
            super()._create_type_layer()

        self.SET_SYMBOL_X = full_set_symbol_x
        self.metadata[CARD_SUPERTYPES] = full_supertypes
        self.metadata[CARD_TYPES] = full_types
        self.metadata[CARD_SUBTYPES] = full_subtypes

    def _strip_offset(self, text: str) -> str:
        """
        Remove any {offset} directive from a cell value, keeping every other directive.
        """

        cleaned, directives = self._extract_directives(text)
        for key, value in directives.items():
            if key != "offset":
                cleaned += f"{{{key}:{value}}}"
        return cleaned

    def _create_rarity_symbol_layer(self):
        """
        Draw the rarity/set symbol in the title bar of every chat window with a non-blank type line
        (a "{skip}" type line counts as blank), positioned like that type line. The first window
        has none while the mana cost is drawn there (see `_is_mana_cost_in_first_window`).
        """

        full_set_symbol_x = self.SET_SYMBOL_X
        full_set_symbol_y = self.SET_SYMBOL_Y
        mana_cost_in_first_window = self._is_mana_cost_in_first_window()
        for idx, type_line in enumerate(self._get_type_lines()):
            if idx == 0 and mana_cost_in_first_window:
                continue
            text = "".join(self._extract_directives(cell)[0] for cell in type_line).strip()
            if len(text) == 0 or "{skip}" in text:
                continue
            offset_x, offset_y = self._get_type_line_offset(idx)
            self.SET_SYMBOL_X = full_set_symbol_x + offset_x
            self.SET_SYMBOL_Y = full_set_symbol_y + offset_y
            super()._create_rarity_symbol_layer()
        self.SET_SYMBOL_X = full_set_symbol_x
        self.SET_SYMBOL_Y = full_set_symbol_y

    def _create_watermark_layer(self):
        """
        Paste each chat window's watermark centered in that window's rules box, positioned like that
        window's rules text section. See `_get_watermark_entries` for how the cells map to windows.
        """

        full_watermark = self.get_metadata(CARD_WATERMARK)
        full_watermark_colors = self.get_metadata(CARD_WATERMARK_COLOR)
        full_rules_box_x = self.RULES_BOX_X
        full_rules_box_y = self.RULES_BOX_Y
        for idx, (watermark, colors) in enumerate(self.window_watermark_entries):
            offset_x, offset_y = self._get_rules_section_offset(idx)
            self.RULES_BOX_X = full_rules_box_x + offset_x
            self.RULES_BOX_Y = full_rules_box_y + offset_y
            self.metadata[CARD_WATERMARK] = watermark
            self.metadata[CARD_WATERMARK_COLOR] = colors
            super()._create_watermark_layer()
        self.RULES_BOX_X = full_rules_box_x
        self.RULES_BOX_Y = full_rules_box_y
        self.metadata[CARD_WATERMARK] = full_watermark
        self.metadata[CARD_WATERMARK_COLOR] = full_watermark_colors

    def _create_rules_text_layer(self):
        """
        Process MTG rules text in the rules text box, exchanging placeholders for symbols and text
        formatting, and append it to `self.text_layers`. Each "{end}" section goes in its own window.
        """

        full_rules_text = self.get_metadata(CARD_RULES_TEXT)
        for idx, section_text in enumerate(self.window_rules_texts):
            section_text = self._prefix_chat_titles(idx, section_text)
            if "offset" not in self._extract_directives(section_text)[1]:
                section_text = self._with_offset(section_text, self._get_window_offset(idx))
            self.metadata[CARD_RULES_TEXT] = section_text
            super()._create_rules_text_layer()
        self.metadata[CARD_RULES_TEXT] = full_rules_text

    def _prefix_chat_titles(self, index: int, text: str) -> str:
        """
        Prefix every rules paragraph in the given section with an internal "{chattitleN}" token,
        which `_get_symbol_metrics` later swaps for the rendered chat title image. Flavor text
        blocks and "{lns}" soft line breaks are not prefixed.

        Parameters
        ----------
        index: int
            The chat window index this section belongs to.

        text: str
            The raw rules text section.

        Returns
        -------
        str
            The processed section text.
        """

        cleaned, directives = self._extract_directives(text)
        if len(cleaned.strip()) == 0 or "{skip}" in cleaned:
            return text
        if len(self._get_window_title_plain(index)) == 0:
            return text

        cleaned = re.sub(r"\{ln\}", "\n", cleaned, flags=re.IGNORECASE)

        token = f"{{chattitle{index}}}"
        sections = re.split(r"(\{flavor\}|\{divider\})", cleaned, flags=re.IGNORECASE)
        result = ""
        in_flavor = False
        for part in sections:
            lowered = part.lower()
            if lowered == "{flavor}":
                in_flavor = True
                result += part
                continue
            if lowered == "{divider}":
                in_flavor = False
                result += part
                continue
            if part == "":
                continue
            if in_flavor:
                result += part
                in_flavor = False
                continue

            lines = part.split("\n")
            prefixed_lines = []
            for line_index, line in enumerate(lines):
                at_line_start = line_index > 0 or len(result) == 0 or result.endswith("\n")
                if at_line_start and len(line.strip()) > 0:
                    prefixed_lines.append(token + line)
                else:
                    prefixed_lines.append(line)
            result += "\n".join(prefixed_lines)

        for key, value in directives.items():
            result += f"{{{key}:{value}}}"
        return result

    def _get_symbol_size(self, token, font, font_size):
        """
        Return the width and height of the given token's image, scaled to the current font size.
        """

        if Chat.CHAT_TITLE_TOKEN_PATTERN.fullmatch(token.strip()) is not None:
            return self._get_symbol_metrics(token, font, font_size)[:2]
        return super()._get_symbol_size(token, font, font_size)

    def _get_symbol_metrics(self, token, font, font_size, tint_color=None):
        """
        Return the width, height, and image scaled to the current font size for the given token.
        """

        match = Chat.CHAT_TITLE_TOKEN_PATTERN.fullmatch(token.strip())
        if match is not None:
            title_image = self._get_chat_title_image(int(match.group(1)), font_size)
            return title_image.width, title_image.height, title_image
        return super()._get_symbol_metrics(token, font, font_size, tint_color)

    def _get_window_title_text(self, index: int) -> str:
        """
        Fetch the (tick-replaced, directive/control-tag stripped) title text for the given window,
        color tags included. A title containing "{skip}" anywhere is blank.
        """

        raw_title = self.window_titles[index] if index < len(self.window_titles) else ""
        if "{skip}" in raw_title:
            return ""
        raw_title, _ = self._extract_directives(raw_title)
        for tag in ("{last}", "{center}"):
            raw_title = raw_title.replace(tag, "")
        return replace_ticks(raw_title.strip())

    def _get_window_title_plain(self, index: int) -> str:
        """
        Fetch the window title with color tags reduced to their inner text.
        """

        return COLOR_TAG_PATTERN.sub(lambda match: match.group(4), self._get_window_title_text(index)).strip()

    def _get_chat_title_colors(self, index: int) -> list[tuple[int, int, int]]:
        """
        Parse the given window's Watermark Color(s) entry (see `_get_watermark_entries`) into
        its default chat title color(s). Falls back to white if nothing valid is given.
        """

        colors = self.window_watermark_entries[index][1] if index < len(self.window_watermark_entries) else ""
        parsed: list[tuple[int, int, int]] = []
        if len(colors) > 0:
            for color in colors.split("\n"):
                color = WATERMARK_COLORS.get(color.lower().strip())
                if color is not None:
                    parsed.append(color)
        if len(parsed) == 0:
            parsed.append((255, 255, 255))
        return parsed

    def _recolor_chat_title(self, image: Image.Image, colors: list[tuple[int, int, int]]) -> Image.Image:
        """
        Recolor a title image with the given color(s). Two colors are split
        half and half, left to right, using the same mask the watermark uses.
        """

        def recolor(base: Image.Image, color: tuple[int, int, int]) -> Image.Image:
            alpha = base.getchannel("A")
            solid = Image.new("RGBA", base.size, color)
            recolored = Image.new("RGBA", base.size)
            recolored.paste(solid, mask=alpha)
            return recolored

        if len(colors) == 1:
            return recolor(image, colors[0])

        left_color = recolor(image, colors[0])
        right_color = recolor(image, colors[1])
        mask = open_image(f"{FRAMES_PATH}/regular/mask/left.png")
        if mask is None:
            log("Could not find the left color-split mask for the chat title. Using the first color only.")
            return recolor(image, colors[0])
        mask = mask.resize(image.size).getchannel("A")
        return Image.composite(left_color, right_color, mask)

    def _get_chat_title_image(self, index: int, rules_font_size: int) -> Image.Image:
        """
        Render (and cache) the "<title> ~" image for the given window.
        """

        cache_key = (index, rules_font_size)
        cached = self._chat_title_image_cache.get(cache_key)
        if cached is not None:
            return cached

        title_text_raw = self._get_window_title_text(index)
        title_font_size = max(int(rules_font_size * self.CHAT_TITLE_FONT_SCALE), 1)
        title_font = load_font(self.TITLE_FONT, title_font_size)
        title_fallback_fonts = self._load_fallback_fonts(self.TITLE_FONT, title_font_size)

        segments: list[tuple[str, tuple[int, int, int] | None]] = []
        last_end = 0
        for match in COLOR_TAG_PATTERN.finditer(title_text_raw):
            r, g, b = map(int, match.groups()[:3])
            if match.start() > last_end:
                segments.append((title_text_raw[last_end : match.start()], None))
            segments.append((match.group(4), (r, g, b)))
            last_end = match.end()
        if last_end < len(title_text_raw):
            segments.append((title_text_raw[last_end:], None))

        has_custom_color = any(color is not None for _, color in segments)
        title_text = "".join(segment_text for segment_text, _ in segments)
        if len(title_text.strip()) == 0:
            empty = Image.new("RGBA", (1, 1), (0, 0, 0, 0))
            self._chat_title_image_cache[cache_key] = empty
            return empty

        watermark_colors = self._get_chat_title_colors(index)
        title_width = max(self._get_ucs_chunks_length(title_text, title_font, title_fallback_fonts), 1)
        separator_width = max(
            self._get_ucs_chunks_length(self.CHAT_TITLE_SEPARATOR, title_font, title_fallback_fonts),
            1,
        )

        rules_font = load_font(self.RULES_TEXT_FONT, rules_font_size)
        cap_bbox = rules_font.getbbox("H")
        rules_cap_center = (cap_bbox[1] + cap_bbox[3]) / 2
        rules_ascent = rules_font.getmetrics()[0]
        title_ascent, title_descent = title_font.getmetrics()
        natural_height = title_ascent + title_descent
        target_height = int(2 * (title_ascent + rules_cap_center - rules_ascent))
        image_height = max(natural_height, target_height, 1)

        image = Image.new(
            "RGBA",
            (title_width + self.CHAT_TITLE_SEPARATOR_GAP + separator_width, image_height),
            (0, 0, 0, 0),
        )

        title_image = Image.new("RGBA", (title_width, image_height), (0, 0, 0, 0))
        title_draw = ImageDraw.Draw(title_image)
        if has_custom_color:
            x_pos = 0
            default_color = watermark_colors[0]
            for segment_text, color in segments:
                self._draw_ucs_chunks(
                    title_draw,
                    (x_pos, 0),
                    segment_text,
                    title_font,
                    title_fallback_fonts,
                    primary_font_path=self.TITLE_FONT,
                    font_size=title_font_size,
                    fill=color if color is not None else default_color,
                )
                x_pos += self._get_ucs_chunks_length(segment_text, title_font, title_fallback_fonts)
        else:
            self._draw_ucs_chunks(
                title_draw,
                (0, 0),
                title_text,
                title_font,
                title_fallback_fonts,
                primary_font_path=self.TITLE_FONT,
                font_size=title_font_size,
                fill=(255, 255, 255),
            )
            title_image = self._recolor_chat_title(title_image, watermark_colors)
        image.alpha_composite(title_image, (0, 0))

        draw = ImageDraw.Draw(image)
        self._draw_ucs_chunks(
            draw,
            (title_width + self.CHAT_TITLE_SEPARATOR_GAP, 0),
            self.CHAT_TITLE_SEPARATOR,
            title_font,
            title_fallback_fonts,
            primary_font_path=self.TITLE_FONT,
            font_size=title_font_size,
            fill=self.CHAT_TITLE_SEPARATOR_COLOR,
        )

        self._chat_title_image_cache[cache_key] = image
        return image
