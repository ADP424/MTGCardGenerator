from PIL import Image, ImageDraw, ImageFont

from constants import (
    ARIAL_BLACK,
    CARD_ALL_SETS,
    CARD_RARITY,
    CARD_RULES_TEXT,
    CARD_SET,
    CARD_SUBTYPES,
    CARD_SUPERTYPES,
    CARD_TITLE,
    CARD_TYPES,
    HELVETICA_NEUE_ITALICS,
    HELVETICA_NEUE_MEDIUM,
    SET_SYMBOLS_PATH,
)
from log import log
from model.Layer import Layer
from model.regular.RegularCard import RegularCard
from utils import add_drop_shadow, draw_text, load_font, open_image, replace_ticks


class TVNews(RegularCard):
    """
    A layered image representing a "TV news" broadcast-styled showcase card and all the
    collection info on it, with all relevant card metadata.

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

        # Mana Cost Box
        self.TITLE_BOX_X = 1826
        self.TITLE_BOX_Y = 83
        self.TITLE_BOX_WIDTH = 852
        self.TITLE_BOX_HEIGHT = 276
        self.MANA_COST_ALIGN = "center"
        self.MANA_COST_SYMBOL_SHADOW_OFFSET = (0, 0)
        self.MANA_COST_SYMBOL_OUTLINE_SIZE = 8
        self.MANA_COST_SYMBOL_SIZE = 134

        # Set / Rarity Symbol Box
        self.SET_SYMBOL_X = 135
        self.SET_SYMBOL_Y = 1103
        self.SET_SYMBOL_WIDTH = 598
        self.SET_SYMBOL_HEIGHT = 465
        self.SET_SYMBOL_SCALE = 0.8

        # Title/Type Box
        self.TITLE_TYPE_BOX_X = 787
        self.TITLE_TYPE_BOX_Y = 1103
        self.TITLE_TYPE_BOX_WIDTH = 1892
        self.TITLE_TYPE_BOX_HEIGHT = 155
        self.TITLE_TYPE_BOX_MARGIN = 54
        self.TITLE_TYPE_BULLET_GAP = 32

        self.TITLE_FONT = ARIAL_BLACK
        self.TITLE_FONT_COLOR = (255, 255, 255)
        self.TITLE_MAX_FONT_SIZE = 107
        self.TITLE_MIN_FONT_SIZE = 6

        self.TYPE_FONT = ARIAL_BLACK
        self.TYPE_FONT_COLOR = (255, 255, 255)
        # The type line's max font size relative to the title's current font size
        self.TYPE_TO_TITLE_FONT_SIZE_RATIO = 0.75
        self.TYPE_MIN_FONT_SIZE = 6

        # Rules Text Box
        self.RULES_BOX_X = 787
        self.RULES_BOX_Y = 1269
        self.RULES_BOX_WIDTH = 1892
        self.RULES_BOX_HEIGHT = 431

        # Rules Text
        self.RULES_TEXT_X = 787
        self.RULES_TEXT_Y = 1269
        self.RULES_TEXT_WIDTH = 1892
        self.RULES_TEXT_HEIGHT = 431
        self.RULES_TEXT_FONT = HELVETICA_NEUE_MEDIUM
        self.RULES_TEXT_FONT_ITALICS = HELVETICA_NEUE_ITALICS
        self.RULES_TEXT_FONT_COLOR = (0, 0, 0)
        self.RULES_TEXT_MAX_FONT_SIZE = 94

        # Second Rules Text Box
        self.SECOND_RULES_BOX_X = 135
        self.SECOND_RULES_BOX_Y = 1579
        self.SECOND_RULES_BOX_WIDTH = 598
        self.SECOND_RULES_BOX_HEIGHT = 122

        # Second Rules Text
        self.SECOND_RULES_TEXT_X = 135
        self.SECOND_RULES_TEXT_Y = 1579
        self.SECOND_RULES_TEXT_WIDTH = 598
        self.SECOND_RULES_TEXT_HEIGHT = 122
        self.SECOND_RULES_TEXT_FONT_COLOR = (255, 255, 255)
        self.SECOND_RULES_TEXT_MAX_FONT_SIZE = 64

        # Footer
        self.FOOTER_ROTATION = 0
        self.FOOTER_X = 135
        self.FOOTER_Y = 1903
        self.FOOTER_WIDTH = self.CARD_WIDTH - 2 * 135
        self.FOOTER_HEIGHT = 127
        self.FOOTER_FONT_SIZE = 32
        self.FOOTER_FONT_OUTLINE_SIZE = 3
        self.FOOTER_LINE_HEIGHT_TO_GAP_RATIO = 2
        self.FOOTER_TAB_LENGTH = 24
        self.FOOTER_ARTIST_GAP_LENGTH = 5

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
            Whether to put the title of the card on it or not.

        create_type_layer: bool, default: True
            Whether to put the type line of the card on it or not. Ignored; a TV news card's type line is
            drawn by `_create_title_layer`, so the two shrink together.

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
            create_title_layer,
            False,  # a TV news card's type line is drawn by `_create_title_layer`, so the two shrink together
            create_rules_text_layer,
            create_power_toughness_layer,
            create_overlay_layers,
        )

    def _get_type_line_text(self) -> str:
        """
        Build the plain type line text (supertypes + types [+ em-dash + subtypes]), directive-free.

        Returns
        -------
        str
            The type line text, with directives already stripped.
        """

        supertypes, _ = self._extract_directives(self.get_metadata(CARD_SUPERTYPES))
        types, _ = self._extract_directives(self.get_metadata(CARD_TYPES))
        subtypes, _ = self._extract_directives(self.get_metadata(CARD_SUBTYPES))

        first_part = f"{replace_ticks(supertypes)} {replace_ticks(types)}"
        second_part = replace_ticks(subtypes)
        if len(second_part) > 0:
            text = ", ".join((first_part, second_part)).strip()
        else:
            text = first_part.strip()
        return text

    def _create_title_layer(self):
        """
        Process the title and type line into the shared title/type bar, separated by a bullet.
        Both shrink together (keeping the title strictly bigger than the type line) until the
        combined text fits the box, then append the result to `self.text_layers`.
        """

        title_text, directives = self._extract_directives(self.get_metadata(CARD_TITLE))
        title_text = replace_ticks(title_text)
        title_text = title_text.replace("{skip}", "")
        offset_x, offset_y = self._get_directive_offset(directives)

        type_text = replace_ticks(self._get_type_line_text())

        if len(title_text) == 0 and len(type_text) == 0:
            return

        max_width = self.TITLE_TYPE_BOX_WIDTH - 2 * self.TITLE_TYPE_BOX_MARGIN

        def measure(
            title_font_size: int, type_font_size: int
        ) -> tuple[int, ImageFont.FreeTypeFont, ImageFont.FreeTypeFont]:
            title_font = load_font(self.TITLE_FONT, title_font_size)
            type_font = load_font(self.TYPE_FONT, type_font_size)
            title_fallback_fonts = self._load_fallback_fonts(self.TITLE_FONT, title_font_size)
            type_fallback_fonts = self._load_fallback_fonts(self.TYPE_FONT, type_font_size)

            width = 0
            if len(title_text) > 0:
                width += self._get_ucs_chunks_length(title_text, title_font, title_fallback_fonts)
            if len(title_text) > 0 and len(type_text) > 0:
                width += self.TITLE_TYPE_BULLET_GAP + title_font.getlength("•") + self.TITLE_TYPE_BULLET_GAP
            if len(type_text) > 0:
                width += self._get_ucs_chunks_length(type_text, type_font, type_fallback_fonts)
            return int(width), title_font, type_font

        title_font_size = self.TITLE_MAX_FONT_SIZE
        type_font_size = max(int(title_font_size * self.TYPE_TO_TITLE_FONT_SIZE_RATIO), self.TYPE_MIN_FONT_SIZE)
        total_width, title_font, type_font = measure(title_font_size, type_font_size)

        while (
            total_width > max_width
            and title_font_size > self.TITLE_MIN_FONT_SIZE
            and type_font_size > self.TYPE_MIN_FONT_SIZE
        ):
            title_font_size -= 1
            type_font_size = max(int(title_font_size * self.TYPE_TO_TITLE_FONT_SIZE_RATIO), self.TYPE_MIN_FONT_SIZE)
            total_width, title_font, type_font = measure(title_font_size, type_font_size)

        title_fallback_fonts = self._load_fallback_fonts(self.TITLE_FONT, title_font_size)
        type_fallback_fonts = self._load_fallback_fonts(self.TYPE_FONT, type_font_size)

        image = Image.new("RGBA", (self.TITLE_TYPE_BOX_WIDTH, self.TITLE_TYPE_BOX_HEIGHT), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)

        title_ascent, title_descent = title_font.getmetrics()
        type_ascent, type_descent = type_font.getmetrics()
        title_y = (self.TITLE_TYPE_BOX_HEIGHT - (title_ascent + title_descent)) // 2
        type_y = (self.TITLE_TYPE_BOX_HEIGHT - (type_ascent + type_descent)) // 2

        curr_x = self.TITLE_TYPE_BOX_MARGIN
        if len(title_text) > 0:
            self._draw_ucs_chunks(
                draw,
                (curr_x, title_y),
                title_text,
                title_font,
                title_fallback_fonts,
                primary_font_path=self.TITLE_FONT,
                font_size=title_font_size,
                fill=self.TITLE_FONT_COLOR,
            )
            curr_x += self._get_ucs_chunks_length(title_text, title_font, title_fallback_fonts)

        if len(title_text) > 0 and len(type_text) > 0:
            curr_x += self.TITLE_TYPE_BULLET_GAP
            bullet_y = title_y
            draw_text(draw, (curr_x, bullet_y), "•", font=title_font, fill=self.TITLE_FONT_COLOR)
            curr_x += int(title_font.getlength("•")) + self.TITLE_TYPE_BULLET_GAP

        if len(type_text) > 0:
            self._draw_ucs_chunks(
                draw,
                (curr_x, type_y),
                type_text,
                type_font,
                type_fallback_fonts,
                primary_font_path=self.TYPE_FONT,
                font_size=type_font_size,
                fill=self.TYPE_FONT_COLOR,
            )

        image = add_drop_shadow(image, self.TITLE_TEXT_DROP_SHADOW_RELATIVE_OFFSET)

        self.text_layers.append(Layer(image, (self.TITLE_TYPE_BOX_X + offset_x, self.TITLE_TYPE_BOX_Y + offset_y)))

    def _create_rarity_symbol_layer(self):
        """
        Process the rarity/set symbol and append it to `self.collector_layers`, scaled to fill
        (but not exceed) the left blue box, and centered within it.
        """

        card_set = self.get_metadata(CARD_SET).lower().replace(" ", "_")
        if len(card_set) == 0:
            return

        rarity = self.get_metadata(CARD_RARITY).lower()
        if rarity in ("token", "land"):
            rarity = "common"
        if len(rarity) == 0 or "{skip}" in rarity:
            return

        overlay = False
        if "{last}" in rarity:
            rarity = rarity.replace("{last}", "")
            overlay = True

        all_sets = [set_name.lower().replace(" ", "_") for set_name in self.get_metadata(CARD_ALL_SETS, [card_set])]
        candidate_sets = [card_set] + [set_name for set_name in all_sets if set_name != card_set]

        rarity_symbol = None
        tried_symbol_paths = []
        for candidate_set in candidate_sets:
            for symbol_source in ("custom", "official"):
                symbol_path = f"{SET_SYMBOLS_PATH}/{symbol_source}/{candidate_set}/{rarity}.png"
                tried_symbol_paths.append(symbol_path)
                rarity_symbol = open_image(symbol_path)
                if rarity_symbol is not None:
                    break
            if rarity_symbol is not None:
                if candidate_set != card_set:
                    log(
                        f"No rarity symbol for '{self.get_metadata(CARD_TITLE)}' in '{card_set}'. "
                        f"Falling back to the symbol from '{candidate_set}'."
                    )
                break

        if rarity_symbol is None:
            log(f"Could not find rarity symbol under any of: {', '.join(f"'{path}'" for path in tried_symbol_paths)}.")
            return

        scale = (
            min(self.SET_SYMBOL_WIDTH / rarity_symbol.width, self.SET_SYMBOL_HEIGHT / rarity_symbol.height)
            * self.SET_SYMBOL_SCALE
        )
        width = max(int(rarity_symbol.width * scale), 1)
        height = max(int(rarity_symbol.height * scale), 1)
        rarity_symbol = rarity_symbol.resize((width, height))

        position = (
            self.SET_SYMBOL_X + (self.SET_SYMBOL_WIDTH - width) // 2,
            self.SET_SYMBOL_Y + (self.SET_SYMBOL_HEIGHT - height) // 2,
        )

        layers = self.collector_layers if not overlay else self.overlay_layers
        layers.append(Layer(rarity_symbol, position))

    def _create_rules_text_layer(self):
        """
        Process MTG rules text into the gray rules text box, and optionally a short second rules
        text (after "{end}") into the red box below the rarity symbol - meant for a land's mana
        ability. Exchanges placeholders for symbols and text formatting as usual.
        """

        full_rules_text = self.get_metadata(CARD_RULES_TEXT)
        rules_texts = full_rules_text.split("{end}")
        main_rules_text = rules_texts[0].strip()
        second_rules_text = rules_texts[1].strip() if len(rules_texts) > 1 else ""

        main_rules_box = (self.RULES_BOX_X, self.RULES_BOX_Y, self.RULES_BOX_WIDTH, self.RULES_BOX_HEIGHT)
        main_rules_text_box = (self.RULES_TEXT_X, self.RULES_TEXT_Y, self.RULES_TEXT_WIDTH, self.RULES_TEXT_HEIGHT)
        main_font_color = self.RULES_TEXT_FONT_COLOR
        main_max_font_size = self.RULES_TEXT_MAX_FONT_SIZE

        self.set_metadata(CARD_RULES_TEXT, main_rules_text)
        super()._create_rules_text_layer()

        if len(second_rules_text) > 0:
            self.RULES_BOX_X, self.RULES_BOX_Y, self.RULES_BOX_WIDTH, self.RULES_BOX_HEIGHT = (
                self.SECOND_RULES_BOX_X,
                self.SECOND_RULES_BOX_Y,
                self.SECOND_RULES_BOX_WIDTH,
                self.SECOND_RULES_BOX_HEIGHT,
            )
            self.RULES_TEXT_X, self.RULES_TEXT_Y, self.RULES_TEXT_WIDTH, self.RULES_TEXT_HEIGHT = (
                self.SECOND_RULES_TEXT_X,
                self.SECOND_RULES_TEXT_Y,
                self.SECOND_RULES_TEXT_WIDTH,
                self.SECOND_RULES_TEXT_HEIGHT,
            )
            self.RULES_TEXT_FONT_COLOR = self.SECOND_RULES_TEXT_FONT_COLOR
            self.RULES_TEXT_MAX_FONT_SIZE = self.SECOND_RULES_TEXT_MAX_FONT_SIZE

            self.set_metadata(CARD_RULES_TEXT, f"{{center}}{second_rules_text}")
            super()._create_rules_text_layer()

            self.RULES_BOX_X, self.RULES_BOX_Y, self.RULES_BOX_WIDTH, self.RULES_BOX_HEIGHT = main_rules_box
            self.RULES_TEXT_X, self.RULES_TEXT_Y, self.RULES_TEXT_WIDTH, self.RULES_TEXT_HEIGHT = main_rules_text_box
            self.RULES_TEXT_FONT_COLOR = main_font_color
            self.RULES_TEXT_MAX_FONT_SIZE = main_max_font_size

        self.set_metadata(CARD_RULES_TEXT, full_rules_text)
