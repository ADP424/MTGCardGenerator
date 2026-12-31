import os
import re
from collections.abc import Iterator, Mapping
from functools import lru_cache

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFont

import constants
from constants import (
    ARTIST_BRUSH,
    BELEREN_BOLD,
    BELEREN_BOLD_SMALL_CAPS,
    CARD_ADD_TOTAL_TO_FOOTER,
    CARD_ALL_SETS,
    CARD_ART_FALLBACKS,
    CARD_ARTIST,
    CARD_CREATION_DATE,
    CARD_DESCRIPTOR,
    CARD_FOOTER_LARGEST_INDEX,
    CARD_FRAME_LAYOUT_EXTRAS,
    CARD_FRAMES,
    CARD_INDEX,
    CARD_LANGUAGE,
    CARD_MANA_COST,
    CARD_OVERLAYS,
    CARD_POWER_TOUGHNESS,
    CARD_RARITY,
    CARD_RULES_TEXT,
    CARD_SET,
    CARD_SPELLBOOK,
    CARD_SUBTYPES,
    CARD_SUPERTYPES,
    CARD_TITLE,
    CARD_TRANSFORM_HINT,
    CARD_TYPES,
    CARD_WATERMARK,
    CARD_WATERMARK_COLOR,
    COLOR_TAG_PATTERN,
    COLOR_TAG_PATTERN_NO_BRACES,
    DICE_SECTION_PATH,
    DIRECTIVE_FONTS,
    DIRECTIVE_PATTERN,
    FRAMES_PATH,
    GOTHAM_BOLD,
    INPUT_ART_PATH,
    MPLANTIN,
    MPLANTIN_ITALICS,
    OFFSET_VALUE_PATTERN,
    OVERLAYS_PATH,
    PLACEHOLDER_REGEX,
    RARITY_TO_INITIAL,
    RULES_DIVIDING_LINE,
    SET_SYMBOLS_PATH,
    SYMBOL_PLACEHOLDER_KEY,
    WATERMARK_COLORS,
    WATERMARKS_PATH,
    get_frame_base_size,
)
from log import log
from model.Layer import Layer
from model.Symbol import Symbol
from utils import (
    add_drop_shadow,
    alpha_composite_clipped,
    apply_alpha_mask,
    cardname_to_filename,
    draw_text,
    get_card_key,
    load_font,
    open_image,
    replace_ticks,
)

# Matches a {DIRECTIVE}...{/DIRECTIVE} or {DIRECTIVE}...{\DIRECTIVE} block for any key of `DIRECTIVE_FONTS`
_FONT_DIRECTIVE_NAMES = sorted(DIRECTIVE_FONTS, key=len, reverse=True)
_FONT_DIRECTIVE_PATTERN = re.compile(
    r"\{(" + "|".join(re.escape(name) for name in _FONT_DIRECTIVE_NAMES) + r")\}(.*?)(?:\{/\1\}|\{\\\1\})",
    re.DOTALL | re.IGNORECASE,
)

# The names of the symbols and symbol tables in `constants`, by id (see `RegularCard.__getstate__`)
_CONSTANT_NAMES = {
    id(value): name for name, value in vars(constants).items() if name.isupper() and isinstance(value, (Symbol, dict))
}


class _ConstantReference:
    """
    Stands in for a value from `constants` in a pickled card.
    """

    def __init__(self, name: str):
        self.name = name


@lru_cache(maxsize=2048)
def _load_fallback_font(
    primary_font_path: str, font_size: int, italic: bool, directive: str
) -> tuple[ImageFont.FreeTypeFont, int]:
    """
    Load one directive's fallback font (see `DIRECTIVE_FONTS`) at a size that visually matches
    `primary_font_path` at `font_size`.

    Parameters
    ----------
    primary_font_path: str
        Path to the main font to visually match.

    font_size: int
        The nominal font size the primary font is being drawn at.

    italic: bool
        Whether to use the directive's italic font, if it has one.

    directive: str
        The directive name (a key of `DIRECTIVE_FONTS`).

    Returns
    -------
    tuple[FreeTypeFont, int]
        The font, and the y-offset that lines its baseline up with the primary font's.
    """

    primary_font = load_font(primary_font_path, font_size)
    primary_cap_height = RegularCard._probe_cap_height(primary_font)
    if primary_cap_height is None or primary_cap_height <= 0:
        primary_ascent, primary_descent = primary_font.getmetrics()
        primary_cap_height = primary_ascent - primary_descent

    regular_path, italic_path = DIRECTIVE_FONTS[directive]
    path = italic_path if (italic and italic_path is not None) else regular_path

    probe_font = load_font(path, font_size)
    probe_cap_height = RegularCard._probe_cap_height(probe_font)
    if probe_cap_height is not None and probe_cap_height > 0:
        scale = primary_cap_height / probe_cap_height
    else:
        probe_ascent, probe_descent = probe_font.getmetrics()
        probe_font_metric = probe_ascent - probe_descent
        scale = primary_cap_height / probe_font_metric if probe_font_metric > 0 else 1.0

    adjusted_size = max(1, round(font_size * scale))
    fallback_font = probe_font if adjusted_size == font_size else load_font(path, adjusted_size)
    return fallback_font, primary_font.getmetrics()[0] - fallback_font.getmetrics()[0]


class FallbackFonts(Mapping):
    """
    Maps each directive name (e.g. "ucs", "emoji", "jp") to its fallback font, sized to match a primary font.
    Each font is only loaded when it's looked up, since most cards use none of them.
    """

    def __init__(self, primary_font_path: str, font_size: int, italic: bool = False):
        self._key = (primary_font_path, font_size, italic)

    def __getitem__(self, directive: str) -> ImageFont.FreeTypeFont:
        return _load_fallback_font(*self._key, directive)[0]

    def __iter__(self) -> Iterator[str]:
        return iter(DIRECTIVE_FONTS)

    def __len__(self) -> int:
        return len(DIRECTIVE_FONTS)


@lru_cache(maxsize=256)
def _get_mana_cost_font_size(font_path: str, symbol_size: int) -> int:
    """
    Get the largest font size whose capital letters are no taller than a mana symbol.
    """

    font_size = symbol_size * 2
    while font_size > 1:
        bbox = load_font(font_path, font_size).getbbox("M")
        if (bbox[3] - bbox[1]) <= symbol_size:
            break
        font_size -= 1
    return font_size


class RegularCard:
    """
    A layered image representing a card and all the collection info on it, with all relevant card metadata.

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
        self.metadata = metadata if metadata is not None else {}
        self.art_layer = art_layer if art_layer is not None else Layer(None)
        self.frame_layers = frame_layers if frame_layers is not None else []
        self.collector_layers = collector_layers if collector_layers is not None else []
        self.text_layers = text_layers if text_layers is not None else []
        self.overlay_layers = overlay_layers if overlay_layers is not None else []

        # Overall Card
        self.CARD_WIDTH = 2010
        self.CARD_HEIGHT = 2814

        # Title Box
        self.TITLE_BOX_X = 121
        self.TITLE_BOX_Y = 141
        self.TITLE_BOX_WIDTH = 1759
        self.TITLE_BOX_HEIGHT = 153

        # Symbols
        self.MANA_SYMBOL_KEY = SYMBOL_PLACEHOLDER_KEY

        # Mana Cost
        self.MANA_COST_SYMBOL_SIZE = 94
        self.MANA_COST_SYMBOL_SPACING = 8
        self.MANA_COST_ALIGN = "right"
        self.MANA_COST_SYMBOL_SHADOW_OFFSET = (-1, 8)
        self.MANA_COST_SYMBOL_SHADOW_COLOR = (0, 0, 0)
        self.MANA_COST_SYMBOL_OUTLINE_SIZE = 0
        self.MANA_COST_SYMBOL_OUTLINE_COLOR = (0, 0, 0)
        self.MANA_COST_TEXT_FONT = BELEREN_BOLD
        self.MANA_COST_TEXT_COLOR = (0, 0, 0)

        # Title Text
        self.TITLE_X = 172
        self.TITLE_BOTTOM_Y = 268
        self.TITLE_WIDTH = 1667
        self.TITLE_MAX_FONT_SIZE = 106
        self.TITLE_MIN_FONT_SIZE = 8
        self.TITLE_FONT = BELEREN_BOLD
        self.TITLE_FONT_COLOR = (0, 0, 0)
        self.TITLE_TEXT_ALIGN = "left"
        self.TITLE_TEXT_OUTLINE_RELATIVE_SIZE = 0
        self.TITLE_TEXT_OUTLINE_COLOR = (0, 0, 0)
        self.TITLE_TEXT_DROP_SHADOW_RELATIVE_OFFSET = (0, 0)
        self.TITLE_TEXT_DROP_SHADOW_COLOR = (0, 0, 0)

        # Type Box
        self.TYPE_BOX_Y = 1591
        self.TYPE_BOX_HEIGHT = 153

        # Type Text
        self.TYPE_X = 172 if "pip" not in self.get_metadata(CARD_FRAME_LAYOUT_EXTRAS, []) else 267
        self.TYPE_BOTTOM_Y = 1715
        self.TYPE_WIDTH = 1667 if "pip" not in self.get_metadata(CARD_FRAME_LAYOUT_EXTRAS, []) else 1572
        self.TYPE_MAX_FONT_SIZE = 90
        self.TYPE_MIN_FONT_SIZE = 8
        self.TYPE_FONT = BELEREN_BOLD
        self.TYPE_FONT_COLOR = (0, 0, 0)
        self.TYPE_TEXT_ALIGN = "left"
        self.TYPE_SUBTYPE_SEPARATOR = " — "
        self.TYPE_TEXT_OUTLINE_RELATIVE_SIZE = 0
        self.TYPE_TEXT_OUTLINE_COLOR = (0, 0, 0)
        self.TYPE_TEXT_DROP_SHADOW_RELATIVE_OFFSET = (0, 0)
        self.TYPE_TEXT_DROP_SHADOW_COLOR = (0, 0, 0)

        # Rules Text Box
        self.RULES_BOX_X = 150
        self.RULES_BOX_Y = 1762
        self.RULES_BOX_WIDTH = 1713
        self.RULES_BOX_HEIGHT = 835

        # Rules Text
        self.RULES_TEXT_X = 150
        self.RULES_TEXT_Y = 1762
        self.RULES_TEXT_WIDTH = 1704
        self.RULES_TEXT_HEIGHT = 835
        self.RULES_TEXT_FONT = MPLANTIN
        self.RULES_TEXT_FONT_ITALICS = MPLANTIN_ITALICS
        self.RULES_TEXT_MAX_FONT_SIZE = 105
        self.RULES_TEXT_MIN_FONT_SIZE = 8
        self.RULES_TEXT_FONT_COLOR = (0, 0, 0)
        self.RULES_TEXT_OUTLINE_RELATIVE_SIZE = 0
        self.RULES_TEXT_OUTLINE_COLOR = (0, 0, 0)
        self.RULES_TEXT_BOLD_RELATIVE_SIZE = 0.04
        self.RULES_TEXT_MANA_SYMBOL_SCALE = 0.78
        self.RULES_TEXT_MANA_SYMBOL_SPACING = 7
        self.RULES_TEXT_LINE_HEIGHT_TO_GAP_RATIO = 4
        self.RULES_TEXT_LIMIT_HORIZONTAL_BUFFER = 7
        self.RULES_TEXT_LIMIT_VERTICAL_BUFFER = 11
        self.RULES_TEXT_DROP_SHADOW_RELATIVE_OFFSET = (0, 0)
        self.RULES_TEXT_DROP_SHADOW_COLOR = (0, 0, 0)
        self.RULES_TEXT_VERTICAL_ALIGNMENT = "center"
        # The alignment each rules/flavor block starts in, before any {center}/{right}/... tag
        self.RULES_TEXT_DEFAULT_ALIGN = "left"

        # Power & Toughness Text
        self.POWER_TOUGHNESS_X = 1562
        self.POWER_TOUGHNESS_Y = 2500
        self.POWER_TOUGHNESS_WIDTH = 338
        self.POWER_TOUGHNESS_HEIGHT = 166
        self.POWER_TOUGHNESS_FONT = BELEREN_BOLD_SMALL_CAPS
        self.POWER_TOUGHNESS_FONT_SIZE = 107
        self.POWER_TOUGHNESS_FONT_COLOR = (
            (0, 0, 0) if "vehicle" not in self.get_metadata(CARD_FRAME_LAYOUT_EXTRAS, []) else (255, 255, 255)
        )
        self.POWER_TOUGHNESS_OUTLINE_SIZE = 0
        self.POWER_TOUGHNESS_OUTLINE_COLOR = (0, 0, 0)
        self.POWER_TOUGHNESS_DROP_SHADOW_RELATIVE_OFFSET = (0, 0)
        self.POWER_TOUGHNESS_DROP_SHADOW_COLOR = (0, 0, 0)

        # Watermark
        self.WATERMARK_HEIGHT_TO_RULES_TEXT_HEIGHT_SCALE = 0.77
        self.WATERMARK_OPACITY = 0.4

        # Set / Rarity Symbol
        self.SET_SYMBOL_X = 1737
        self.SET_SYMBOL_Y = 1605
        self.SET_SYMBOL_WIDTH = 121

        # Footer
        # All RELATIVE values assume 0 degree rotation, the way the text would be read
        # This means width, height, tab length, etc. but NOT x or y coordinates
        self.FOOTER_ROTATION = 0
        self.FOOTER_X = 129
        self.FOOTER_Y = 2637
        self.FOOTER_WIDTH = 1747
        self.FOOTER_HEIGHT = 204
        self.FOOTER_FONT = GOTHAM_BOLD
        self.ARTIST_FONT = BELEREN_BOLD_SMALL_CAPS
        self.LEGAL_FONT = MPLANTIN
        self.FOOTER_FONT_SIZE = 47
        self.FOOTER_FONT_OUTLINE_SIZE = 4
        self.FOOTER_FONT_COLOR = (255, 255, 255)
        self.FOOTER_FONT_OUTLINE_COLOR = (0, 0, 0)
        self.FOOTER_ARTIST_BRUSH = ARTIST_BRUSH
        self.FOOTER_LINE_HEIGHT_TO_GAP_RATIO = 2
        self.FOOTER_TAB_LENGTH = 34
        self.FOOTER_ARTIST_GAP_LENGTH = 7

        # Other
        self.RULES_TEXT_DIVIDER = RULES_DIVIDING_LINE
        self.HOLO_STAMP_X = 882
        self.HOLO_STAMP_Y = 2543

        # Reverse Power & Toughness Text
        self.REVERSE_POWER_TOUGHNESS_X = float("inf")
        self.REVERSE_POWER_TOUGHNESS_Y = float("inf")

        # Set when mana cost layer is made to help with title spacing
        self.mana_cost_x = float("inf")

    def __getstate__(self) -> dict:
        """
        Swap symbols and symbol tables from `constants` for their names when pickling (or deep copying)
        the card, so they aren't copied each time.
        """

        return {
            key: _ConstantReference(_CONSTANT_NAMES[id(value)]) if id(value) in _CONSTANT_NAMES else value
            for key, value in self.__dict__.items()
        }

    def __setstate__(self, state: dict):
        self.__dict__.update(
            {
                key: getattr(constants, value.name) if isinstance(value, _ConstantReference) else value
                for key, value in state.items()
            }
        )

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
            Whether to put the type line of the card on it or not.

        create_rules_text_layer: bool, default: True
            Whether to put the rules text of the card on it or not.

        create_power_toughness_layer: bool, default: True
            Whether to put the power & toughness of the card on it or not.

        create_overlay_layers: bool, default: True
            Whether to put the overlays on top of the card after everything else or not.
        """

        # art layer
        if create_art_layer:
            self._create_art_layer()

        # frame layers
        if create_frame_layers:
            self._create_frame_layers()

        # collector info layers
        if create_watermark_layer:
            self._create_watermark_layer()
        if create_rarity_symbol_layer:
            self._create_rarity_symbol_layer()
        if create_footer_layer:
            self._create_footer_layer()

        # text layers
        if create_mana_cost_layer:
            self._create_mana_cost_layer()
        if create_title_layer:
            self._create_title_layer()
        if create_type_layer:
            self._create_type_layer()
        if create_rules_text_layer:
            self._create_rules_text_layer()
        if create_power_toughness_layer:
            self._create_power_toughness_layer()

        # overlay layers
        if create_overlay_layers:
            self._create_overlay_layers()

    def render_card(self, close_images: bool = True) -> Image.Image:
        """
        Merge all layers into one image.

        Returns
        -------
        Image
            The merged image.

        close_images: bool, default: True
            Whether to close the images used in the card layers or not.
            This means the card cannot be rendered again, but it frees memory.
        """

        composite_image = Image.new("RGBA", (self.CARD_WIDTH, self.CARD_HEIGHT), (0, 0, 0, 0))

        for layer in (
            [self.art_layer] + self.frame_layers + self.collector_layers + self.text_layers + self.overlay_layers
        ):
            composite_image = self._paste_layer(layer, composite_image, close_images)

        return composite_image

    def _paste_layer(self, layer: "Layer", composite_image: Image.Image, close_images: bool) -> Image.Image:
        """
        Paste a single layer onto the image, scaling it up/down first if it carries a
        `base_size` that doesn't match this card's own canvas size.

        Parameters
        ----------
        layer: Layer
            The layer to paste. Scaled in place first if `layer.base_size` requires it.

        composite_image: Image
            The RGBA image to paste `layer` onto. May be modified in place, so use the returned image instead.

        close_images: bool
            Whether to close `layer.image` (and clear the reference) after pasting.

        Returns
        -------
        Image
            `composite_image` with `layer` pasted onto it.
        """

        target_size = (self.CARD_WIDTH, self.CARD_HEIGHT)
        if layer.image is not None and layer.base_size is not None and layer.base_size != target_size:
            scale_x = target_size[0] / layer.base_size[0]
            scale_y = target_size[1] / layer.base_size[1]
            scaled_size = (round(layer.image.width * scale_x), round(layer.image.height * scale_y))
            layer.image = layer.image.resize(scaled_size, resample=Image.Resampling.HAMMING)
            layer.position = (round(layer.position[0] * scale_x), round(layer.position[1] * scale_y))

        if layer.image is not None:
            image = layer.image if layer.image.mode == "RGBA" else layer.image.convert("RGBA")
            bounding_box = image.getbbox()
            if bounding_box == (0, 0, *composite_image.size) and tuple(layer.position) == (0, 0):
                composite_image = Image.alpha_composite(composite_image, image)
            elif bounding_box is not None:
                # Only blend the part of the card the layer actually covers
                x, y = layer.position
                position = (x + bounding_box[0], y + bounding_box[1])
                alpha_composite_clipped(composite_image, image.crop(bounding_box), position)

        if close_images and layer.image:
            layer.image.close()
            layer.image = None

        return composite_image

    def get_metadata(self, key: str, default: str | list["RegularCard"] = "") -> str | list["RegularCard"]:
        """
        Fetch an entry from the card's metadata.

        Parameters
        ----------
        key: str
            The metadata entry to fetch the value of.

        default: any, default: ""
            The default value to return if the metadata entry isn't found.

        Returns
        -------

        """

        return self.metadata.get(key, default)

    def set_metadata(self, key: str, value: str, append: bool = False):
        """
        Add new metadata to the card. If `append = True`, try to append the value to the existing
        metadata entry instead.

        Parameters
        ----------
        key: str
            The metadata entry to add, replace, or append to.

        value: str
            The value to set the metadata entry to.

        append: bool, default: False
            Whether to append the value to the existing value of the metadata entry or not.
        """

        if not append:
            self.metadata[key] = value
        else:
            if not self.get_metadata(key, False):
                self.metadata[key] = []
            if isinstance(self.metadata[key], list):
                self.metadata[key].append(value)
            else:
                log(f"The value of '{key}' is not a list.")

    def _extract_directives(self, text: str) -> tuple[str, dict[str, str]]:
        """
        Strip every recognized `{directive:value}` block out of the given text and collect them.

        Directives may appear anywhere in the text (before or after a frame path, at the start or
        end of a text section, etc.) and whitespace is permitted around every part of the block.

        Parameters
        ----------
        text: str
            The raw cell text or single line/section of it.

        Returns
        -------
        tuple[str, dict[str, str]]
            The text with all directive blocks removed, and a dict of {directive_name: raw_value}.
        """

        directives: dict[str, str] = {}

        def _collect(match: re.Match) -> str:
            directives[match.group(1).strip().lower()] = match.group(2).strip()
            return ""

        cleaned = DIRECTIVE_PATTERN.sub(_collect, text)
        return cleaned, directives

    def _get_directive_offset(self, directives: dict[str, str]) -> tuple[int, int]:
        """
        Parse the "offset" directive out of an extracted directive dict.

        Parameters
        ----------
        directives: dict[str, str]
            Directives previously collected by `_extract_directives`.

        Returns
        -------
        tuple[int, int]
            The (x, y) offset, or (0, 0) if absent or malformed.
        """

        raw_offset = directives.get("offset")
        if raw_offset is None:
            return (0, 0)
        match = OFFSET_VALUE_PATTERN.match(raw_offset.strip())
        if match is None:
            log(f"Invalid offset directive value '{raw_offset}'. Using (0, 0).")
            return (0, 0)
        return (int(match.group(1)), int(match.group(2)))

    def _get_watermark_entries(self, count: int) -> list[tuple[str, str]]:
        """
        Split the Watermark and Watermark Color(s) cells into one (watermark, colors) entry per
        watermark slot, for layouts with more than one watermark (split halves, room doors, chat windows).

        Both cells are split on "{end}". Watermark Color(s) can't be split on newlines because two lines
        already mean a two-color split, so Watermark also takes "{end}" for consistency, though it falls
        back to one entry per line when it has no "{end}". A cell with a single entry applies to every slot.
        A cell with several entries is index-aligned: entry N belongs to slot N, and missing trailing
        entries are blank. "{skip}" leaves its slot blank, e.g. "duck{end}{skip}" only marks the first slot.

        Parameters
        ----------
        count: int
            The number of watermark slots on the card.

        Returns
        -------
        list[tuple[str, str]]
            `count` (watermark, colors) tuples, each ready to be set as the cell value for one slot.
        """

        def split_entries(cell: str, allow_newlines: bool) -> list[str]:
            if "{end}" in cell:
                entries = cell.split("{end}")
            elif allow_newlines:
                entries = cell.split("\n")
            else:
                entries = [cell]
            entries = [entry.strip() for entry in entries]
            if len(entries) == 1:
                return entries * count
            return [entries[idx] if idx < len(entries) else "" for idx in range(count)]

        watermarks = split_entries(self.get_metadata(CARD_WATERMARK), allow_newlines=True)
        colors = split_entries(self.get_metadata(CARD_WATERMARK_COLOR), allow_newlines=False)
        return list(zip(watermarks, colors))

    def _create_art_layer(self, log_errors: bool = True):
        """
        Create the art layer of the card from the art folder.

        Parameters
        ----------
        log_errors: bool, default: True
            Whether to log when art isn't found for the card or not.
        """

        card_key = self._get_art_key()
        card_set = self.get_metadata(CARD_SET)
        art_path, tried_art_paths = self.find_art_path()

        art_image = open_image(art_path) if art_path is not None else None
        if art_image is not None and art_path != tried_art_paths[0] and log_errors:
            log(f"No art for '{card_key}' in '{card_set}'. Falling back to '{art_path}'.")

        if art_image is None and log_errors:
            log(f"Couldn't find art under any of: {', '.join(f"'{path}'" for path in tried_art_paths)}.")

        self.art_layer = Layer(art_image)

    def _get_art_key(self) -> str:
        """
        Get the card key this card's own art file is named after (title and descriptor, no spellbook).
        """

        card_title, _ = self._extract_directives(self.get_metadata(CARD_TITLE))
        return get_card_key(card_title, self.get_metadata(CARD_DESCRIPTOR))

    def find_art_path(self) -> tuple[str | None, list[str]]:
        """
        Find the art file this card should use. Its own art comes first, from its own set and then its
        other sets; failing that, the art of each card in `CARD_ART_FALLBACKS` (its original if it's an
        alternate, its frontside if it's a backside), searched the same way.

        Returns
        -------
        tuple[str | None, list[str]]
            The path of the art to use (None if there's none), and every path that was considered, in order.
        """

        card_set = self.get_metadata(CARD_SET)
        all_sets = self.get_metadata(CARD_ALL_SETS, [card_set])
        candidate_sets = [card_set] + [set_name for set_name in all_sets if set_name != card_set]
        candidate_keys = [self._get_art_key()] + list(self.get_metadata(CARD_ART_FALLBACKS, []))

        tried_art_paths = []
        for candidate_key in candidate_keys:
            filename = cardname_to_filename(candidate_key)
            for candidate_set in candidate_sets:
                art_path = f"{INPUT_ART_PATH}/{candidate_set}/{filename}.png"
                tried_art_paths.append(art_path)
                if os.path.isfile(art_path):
                    return art_path, tried_art_paths

        return None, tried_art_paths

    def _create_frame_layers(self):
        """
        Append every frame layer to the card based on `self.metadata`.
        """

        card_frames = self.get_metadata(CARD_FRAMES)
        if len(card_frames) == 0:
            return

        pending_masks: list[Image.Image] = []

        before = True  # tracks if it's hit "{end}" yet, meaning frames to render after text
        for frame_line in card_frames.split("\n"):
            frame_line, directives = self._extract_directives(frame_line)
            offset = self._get_directive_offset(directives)
            frame_path = frame_line.lower().strip()
            if len(frame_path) == 0:
                continue

            if frame_path == "{end}":
                before = False
                continue

            frame = open_image(f"{FRAMES_PATH}/{frame_path}.png")
            if frame is None:
                log(f"Invalid frame path '{frame_path}'.")
                continue

            if "mask/" in frame_path.lower():
                pending_masks.append(frame)
                continue

            if len(pending_masks) > 0:
                combined_mask = Image.new("L", frame.size, 255)
                for mask in pending_masks:
                    base = mask.getchannel("A")
                    if base.size != frame.size:
                        base = base.resize(frame.size)
                    combined_mask = ImageChops.multiply(combined_mask, base)

                # Preserves the r, g, b and alpha separation to prevent banding
                frame = apply_alpha_mask(frame, combined_mask)
                pending_masks.clear()

            layer = Layer(frame, offset, base_size=get_frame_base_size(frame_path))
            if before:
                self.frame_layers.append(layer)
            else:
                self.overlay_layers.append(layer)

        if pending_masks:
            log(
                f"Warning: {len(pending_masks)} mask layer(s) at end of frame list with no following frame."
                " They were ignored."
            )

    def _create_watermark_layer(self):
        """
        Process a watermark image and append it to `self.collector_layers`.
        Assumes the image is in RGBA format.
        """

        watermark_name = self.get_metadata(CARD_WATERMARK)
        if len(watermark_name) == 0 or "{skip}" in watermark_name:
            return

        overlay = False
        if "{last}" in watermark_name:
            watermark_name = watermark_name.replace("{last}", "")
            overlay = True

        watermark_path = f"{WATERMARKS_PATH}/{watermark_name}.png"
        watermark = open_image(watermark_path)
        if watermark is None:
            log(f"Could not find watermark at '{watermark_path}'.")
            return

        colors = self.get_metadata(CARD_WATERMARK_COLOR)
        watermark_color = []
        if len(colors) > 0 and "{skip}" not in colors:
            for color in colors.split("\n"):
                color = WATERMARK_COLORS.get(color.lower().strip())
                if color is not None:
                    watermark_color.append(color)

        if not watermark_color:
            watermark_color = (0, 0, 0)

        watermark_height = int(self.WATERMARK_HEIGHT_TO_RULES_TEXT_HEIGHT_SCALE * self.RULES_BOX_HEIGHT)
        resized = watermark.resize(
            (
                int((watermark_height / watermark.height) * watermark.width),
                watermark_height,
            )
        )

        def recolor(image: Image.Image, color: tuple[int, int, int]) -> Image.Image:
            alpha = image.getchannel("A")
            solid = Image.new("RGBA", image.size, color)
            recolored_image = Image.new("RGBA", image.size)
            recolored_image.paste(solid, mask=alpha)
            return recolored_image

        recolored = resized
        if isinstance(watermark_color, tuple):
            recolored = recolor(recolored, watermark_color)
        elif isinstance(watermark_color, list):
            if len(watermark_color) == 1:
                recolored = recolor(recolored, watermark_color[0])
            else:
                left_color = recolor(resized, watermark_color[0]).convert("RGBA")
                right_color = recolor(resized, watermark_color[1]).convert("RGBA")
                mask = open_image(f"{FRAMES_PATH}/regular/mask/left.png").resize(resized.size).getchannel("A")
                recolored = Image.composite(left_color, right_color, mask)

        r, g, b, alpha = recolored.split()
        alpha = ImageEnhance.Brightness(alpha).enhance(self.WATERMARK_OPACITY)
        made_translucent = Image.merge("RGBA", (r, g, b, alpha))

        layers = self.collector_layers if not overlay else self.overlay_layers
        layers.append(
            Layer(
                made_translucent,
                (
                    self.RULES_BOX_X + (self.RULES_BOX_WIDTH - recolored.width) // 2,
                    self.RULES_BOX_Y + (self.RULES_BOX_HEIGHT - recolored.height) // 2,
                ),
            )
        )

    def _create_rarity_symbol_layer(self):
        """
        Process mana cost into the mana cost header, exchanging mana placeholders for symbols,
        and append it to `self.text_layers`.
        """

        card_set = self.get_metadata(CARD_SET).lower().replace(" ", "_")
        if len(card_set) == 0:
            return

        rarity, directives = self._extract_directives(self.get_metadata(CARD_RARITY).lower())
        if rarity in ("token", "land"):
            rarity = "common"
        if len(rarity) == 0 or "{skip}" in rarity:
            return

        overlay = False
        if "{last}" in rarity:
            rarity = rarity.replace("{last}", "")
            overlay = True

        symbol_override = directives.get("symbol")
        if symbol_override is not None:
            symbol_path = f"{SET_SYMBOLS_PATH}/{symbol_override}.png"
            rarity_symbol = open_image(symbol_path)
            if rarity_symbol is None:
                log(f"Could not find rarity symbol override at '{symbol_path}'.")
                return
        else:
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
                log(
                    "Could not find rarity symbol under any of: "
                    f"{', '.join(f"'{path}'" for path in tried_symbol_paths)}."
                )
                return

        rarity_symbol = rarity_symbol.resize(
            (
                self.SET_SYMBOL_WIDTH,
                int((self.SET_SYMBOL_WIDTH / rarity_symbol.width) * rarity_symbol.height),
            )
        )
        layers = self.collector_layers if not overlay else self.overlay_layers
        layers.append(Layer(rarity_symbol, (self.SET_SYMBOL_X, self.SET_SYMBOL_Y)))

    @staticmethod
    def _probe_cap_height(font: ImageFont.FreeTypeFont) -> int | None:
        """
        Measure a font's capital-letter cap height using the 'H' glyph, or return None if 'H' isn't
        a real glyph in this font.

        Parameters
        ----------
        font: FreeTypeFont
            The font to probe.

        Returns
        -------
        int | None
            The pixel cap height of 'H' in this font, or None if 'H' isn't a genuine glyph.
        """

        h_bbox = font.getbbox("H")
        if h_bbox is None or h_bbox[3] <= h_bbox[1]:
            return None
        notdef_bbox = font.getbbox(chr(0xF8FF))
        if h_bbox == notdef_bbox:
            return None
        return h_bbox[3] - h_bbox[1]

    def _get_left_overhang(self, font: ImageFont.FreeTypeFont, text: str) -> int:
        """
        Measure how far a piece of text's leftmost part sits left of its drawing origin.

        Parameters
        ----------
        font: FreeTypeFont
            The font `text` will be drawn in.

        text: str
            The text to measure. Only its first character matters, since that's the one that can
            overhang a left-aligned box's edge.

        Returns
        -------
        int
            How many pixels of ink overhang to the left of the drawing origin.
        """

        if len(text) == 0:
            return 0
        bbox = font.getbbox(text[0])
        if bbox is None or bbox[0] >= 0:
            return 0
        return -bbox[0]

    def _get_top_overhang(self, font: ImageFont.FreeTypeFont, text: str) -> int:
        """
        Measure how far a piece of text's topmost ink sits above its drawing origin.

        Parameters
        ----------
        font: FreeTypeFont
            The font `text` will be drawn in.

        text: str
            The text to measure. Only its first character matters.

        Returns
        -------
        int
            How many pixels of ink overhang above the drawing origin.
        """

        if len(text) == 0:
            return 0
        bbox = font.getbbox(text[0])
        if bbox is None or bbox[1] >= 0:
            return 0
        return -bbox[1]

    def _load_fallback_fonts(
        self,
        primary_font_path: str,
        font_size: int,
        italic: bool = False,
    ) -> FallbackFonts:
        """
        Get every directive fallback font (see `DIRECTIVE_FONTS`) at a size that visually matches
        `primary_font_path` at `font_size`, for use with `_split_ucs_chunks`/`_draw_ucs_chunks`/
        `_get_ucs_chunks_length` and the rules-text fragment wrapper.

        Each font is loaded (and cached) the first time it's looked up, since this is called from
        inside per-font-size retry loops that run on every card render.

        Parameters
        ----------
        primary_font_path: str
            Path to the main font currently being used, to visually match fallback fonts against.

        font_size: int
            The nominal font size the primary font is being drawn at.

        italic: bool
            Whether italics are currently active; directives with an italic variant (see
            `DIRECTIVE_FONTS`) will use it when True.

        Returns
        -------
        FallbackFonts
            Maps each directive name (e.g. "ucs", "emoji", "jp") to its size-adjusted font.
        """

        return FallbackFonts(primary_font_path, font_size, italic)

    def _fallback_font_y_offset(
        self,
        primary_font_path: str,
        font_size: int,
        italic: bool,
        directive: str,
    ) -> int:
        """
        Get the y-offset to add when drawing a fallback-font fragment, so its baseline lines up
        with the primary font's baseline at the same nominal top-of-line `y` origin.

        Parameters
        ----------
        primary_font_path: str
            Path to the main font currently being used.

        font_size: int
            The nominal font size the primary font is being drawn at.

        italic: bool
            Whether italics are currently active.

        directive: str
            The directive name (a key of `DIRECTIVE_FONTS`) whose fallback font's offset to return.

        Returns
        -------
        int
            The y-offset to add to the fallback-font fragment's draw position.
        """

        return _load_fallback_font(primary_font_path, font_size, italic, directive)[1]

    def _split_ucs_chunks(
        self,
        text: str,
        primary_font: ImageFont.FreeTypeFont,
        fallback_fonts: dict[str, ImageFont.FreeTypeFont],
    ) -> list[tuple[str, ImageFont.FreeTypeFont, str | None]]:
        """
        Split text into normal chunks and directive fallback-font chunks.

        Parameters
        ----------
        text: str
            The input string with optional {DIRECTIVE}...{/DIRECTIVE} sections.

        primary_font: FreeTypeFont
            The font to use for any text outside a directive block.

        fallback_fonts: dict[str, FreeTypeFont]
            Maps directive name to the font to use for that directive's blocks, as returned by
            `_load_fallback_fonts`.

        Returns
        -------
        list[tuple[str, FreeTypeFont, str | None]]
            A list of tuples in the form (chunk, font, directive_name_or_None). directive_name is
            None for primary-font chunks, and the directive key (for fallback y-offset lookups)
            otherwise.
        """

        if "{" not in text:
            return [(text, primary_font, None)] if len(text) > 0 else []

        # A directive open tag without a corresponding close tag means do it for the rest of the text
        lower_text = text.lower()
        for name in _FONT_DIRECTIVE_NAMES:
            open_tag = f"{{{name}}}"
            close_tag_slash = f"{{/{name}}}"
            close_tag_backslash = f"{{\\{name}}}"
            if lower_text.count(open_tag) > (lower_text.count(close_tag_slash) + lower_text.count(close_tag_backslash)):
                text += close_tag_slash

        chunks: list[tuple[str, ImageFont.FreeTypeFont, str | None]] = []
        last_index = 0
        for match in _FONT_DIRECTIVE_PATTERN.finditer(text):
            start, end = match.span()

            if start > last_index:
                chunks.append((text[last_index:start], primary_font, None))

            directive = match.group(1).lower()
            chunks.append((match.group(2), fallback_fonts[directive], directive))

            last_index = end

        if last_index < len(text):
            chunks.append((text[last_index:], primary_font, None))

        return chunks

    def _draw_ucs_chunks(
        self,
        draw: ImageDraw.ImageDraw,
        position: tuple[int, int],
        text: str,
        primary_font: ImageFont.FreeTypeFont,
        fallback_fonts: dict[str, ImageFont.FreeTypeFont],
        primary_font_path: str | None = None,
        font_size: int | None = None,
        italic: bool = False,
        **kwargs,
    ):
        """
        Draw text with mixed fonts on a single line, switching to a directive fallback font (see
        `DIRECTIVE_FONTS`) for any {DIRECTIVE}...{/DIRECTIVE} sections, to handle international
        text, emoji, and other characters unsupported by the main card fonts.

        Parameters
        ----------
        draw: ImageDraw.ImageDraw
            The Pillow drawing context.

        position: tuple[int, int]
            The (x, y) starting position.

        text: str
            The text to draw in the given fonts.

        primary_font: FreeTypeFont
            The main font to use.

        fallback_fonts: dict[str, FreeTypeFont]
            Maps directive name to fallback font, as returned by `_load_fallback_fonts`.

        primary_font_path: str | None
            Path to `primary_font`, needed to look up each fallback font's baseline y-offset. If
            None, no y-offset correction is applied (fallback chunks draw at the same y as primary).

        font_size: int | None
            The nominal font size `primary_font`/`fallback_fonts` were loaded at, needed alongside
            `primary_font_path` for the y-offset cache lookup.

        italic: bool
            Whether italics are currently active, needed alongside `primary_font_path` for the
            y-offset cache lookup.

        kwargs: dict
            Additional arguments passed to `utils.draw_text` (fill, stroke_width, stroke_fill, etc.).
        """

        chunks = self._split_ucs_chunks(text, primary_font, fallback_fonts)
        x, y = position
        for chunk_text, font, directive in chunks:
            draw_y = y
            if directive is not None and primary_font_path is not None and font_size is not None:
                draw_y += self._fallback_font_y_offset(primary_font_path, font_size, italic, directive)
            draw_text(draw, (x, draw_y), chunk_text, font=font, **kwargs)
            x += font.getlength(chunk_text)

    def _get_ucs_chunks_length(
        self,
        text: str,
        primary_font: ImageFont.FreeTypeFont,
        fallback_fonts: dict[str, ImageFont.FreeTypeFont],
    ):
        """
        Get the total pixel length (like FreeTypeFont.getlength) of the text written in the font
        after having the directive fallback-font chunks (see `DIRECTIVE_FONTS`) converted.

        Parameters
        ----------
        text: str
            The text to get the length of in the given fonts.

        primary_font: FreeTypeFont
            The main font to use.

        fallback_fonts: dict[str, FreeTypeFont]
            Maps directive name to fallback font, as returned by `_load_fallback_fonts`.

        Returns
        -------
        int
            The length of the text after being split into directive chunks and written in the
            given fonts.
        """

        chunks = self._split_ucs_chunks(text, primary_font, fallback_fonts)
        total_length = 0
        for chunk_text, font, _directive in chunks:
            total_length += font.getlength(chunk_text)
        return int(total_length)

    def _create_footer_layer(self):
        """
        Process MTG mana cost into the mana cost header, exchanging mana placeholders for symbols,
        and append it to `self.text_layers`.
        """

        card_set = self.get_metadata(CARD_SET)
        rarity, _ = self._extract_directives(self.get_metadata(CARD_RARITY).lower())
        creation_date = self.get_metadata(CARD_CREATION_DATE)
        language = self.get_metadata(CARD_LANGUAGE)
        artist = self.get_metadata(CARD_ARTIST)
        spellbook = self.get_metadata(CARD_SPELLBOOK)

        index = self.get_metadata(CARD_INDEX).zfill(len(str(self.get_metadata(CARD_FOOTER_LARGEST_INDEX))))
        rarity_initial = RARITY_TO_INITIAL.get(rarity.strip().lower(), "")

        footer_font = load_font(self.FOOTER_FONT, self.FOOTER_FONT_SIZE)
        artist_font = load_font(self.ARTIST_FONT, self.FOOTER_FONT_SIZE)
        legal_font = load_font(self.LEGAL_FONT, self.FOOTER_FONT_SIZE)

        footer_fallback_fonts = self._load_fallback_fonts(self.FOOTER_FONT, self.FOOTER_FONT_SIZE)
        artist_fallback_fonts = self._load_fallback_fonts(self.ARTIST_FONT, self.FOOTER_FONT_SIZE)
        legal_fallback_fonts = self._load_fallback_fonts(self.LEGAL_FONT, self.FOOTER_FONT_SIZE)

        image = Image.new("RGBA", (self.FOOTER_WIDTH, self.FOOTER_HEIGHT), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)

        try:
            add_total_to_footer = int(self.get_metadata(CARD_ADD_TOTAL_TO_FOOTER)) > 0
        except ValueError:
            add_total_to_footer = False
        collector_number_text = (
            f"{index}{f"/{self.get_metadata(CARD_FOOTER_LARGEST_INDEX)}" if add_total_to_footer else ""}"
        )
        self._draw_ucs_chunks(
            draw,
            (self.FOOTER_FONT_OUTLINE_SIZE, self.FOOTER_FONT_OUTLINE_SIZE),
            collector_number_text,
            footer_font,
            footer_fallback_fonts,
            primary_font_path=self.FOOTER_FONT,
            font_size=self.FOOTER_FONT_SIZE,
            fill=self.FOOTER_FONT_COLOR,
            stroke_width=self.FOOTER_FONT_OUTLINE_SIZE,
            stroke_fill=self.FOOTER_FONT_OUTLINE_COLOR,
        )

        # Render the spellbook name (if this is part of a spellbook)
        spellbook_text = ""
        if len(spellbook) > 0:
            spellbook_text = f"SB:{spellbook}"
            collector_number_text_width = (
                self._get_ucs_chunks_length(
                    collector_number_text,
                    footer_font,
                    footer_fallback_fonts,
                )
                + self.FOOTER_FONT_OUTLINE_SIZE
            )
            self._draw_ucs_chunks(
                draw,
                (
                    collector_number_text_width + self.FOOTER_TAB_LENGTH,
                    self.FOOTER_FONT_OUTLINE_SIZE,
                ),
                spellbook_text,
                footer_font,
                footer_fallback_fonts,
                primary_font_path=self.FOOTER_FONT,
                font_size=self.FOOTER_FONT_SIZE,
                fill=self.FOOTER_FONT_COLOR,
                stroke_width=self.FOOTER_FONT_OUTLINE_SIZE,
                stroke_fill=self.FOOTER_FONT_OUTLINE_COLOR,
            )

        top_left_bounding_box = footer_font.getbbox(collector_number_text)
        collector_number_text_height = (
            int(top_left_bounding_box[3] - top_left_bounding_box[1]) + self.FOOTER_FONT_OUTLINE_SIZE
        )
        set_info_y = collector_number_text_height + collector_number_text_height // self.FOOTER_LINE_HEIGHT_TO_GAP_RATIO

        set_info_text = f"{card_set}{" • " if len(card_set) > 0 else ""}{language}"
        self._draw_ucs_chunks(
            draw,
            (self.FOOTER_FONT_OUTLINE_SIZE, set_info_y),
            set_info_text,
            footer_font,
            footer_fallback_fonts,
            primary_font_path=self.FOOTER_FONT,
            font_size=self.FOOTER_FONT_SIZE,
            fill=self.FOOTER_FONT_COLOR,
            stroke_width=self.FOOTER_FONT_OUTLINE_SIZE,
            stroke_fill=self.FOOTER_FONT_OUTLINE_COLOR,
        )

        rarity_artist_x = (
            max(
                self._get_ucs_chunks_length(
                    collector_number_text,
                    footer_font,
                    footer_fallback_fonts,
                )
                + self.FOOTER_FONT_OUTLINE_SIZE
                + (self.FOOTER_TAB_LENGTH + self.FOOTER_FONT_OUTLINE_SIZE if len(spellbook) > 0 else 0)
                + self._get_ucs_chunks_length(spellbook_text, footer_font, footer_fallback_fonts),
                self._get_ucs_chunks_length(set_info_text, footer_font, footer_fallback_fonts)
                + self.FOOTER_FONT_OUTLINE_SIZE,
            )
            + self.FOOTER_TAB_LENGTH
        )

        self._draw_ucs_chunks(
            draw,
            (rarity_artist_x, self.FOOTER_FONT_OUTLINE_SIZE),
            rarity_initial,
            footer_font,
            footer_fallback_fonts,
            primary_font_path=self.FOOTER_FONT,
            font_size=self.FOOTER_FONT_SIZE,
            fill=self.FOOTER_FONT_COLOR,
            stroke_width=self.FOOTER_FONT_OUTLINE_SIZE,
            stroke_fill=self.FOOTER_FONT_OUTLINE_COLOR,
        )

        scale = self.FOOTER_FONT_SIZE / self.FOOTER_ARTIST_BRUSH.image.height
        artist_brush_width = int(self.FOOTER_ARTIST_BRUSH.image.width * scale)
        artist_brush_height = int(self.FOOTER_ARTIST_BRUSH.image.height * scale)
        artist_brush_image = self.FOOTER_ARTIST_BRUSH.get_formatted_image(
            artist_brush_width,
            artist_brush_height,
            self.FOOTER_FONT_OUTLINE_SIZE,
            outline_color=self.FOOTER_FONT_OUTLINE_COLOR,
            tint_color=self.FOOTER_FONT_COLOR,
        )

        if len(artist) > 0:
            image.alpha_composite(
                artist_brush_image,
                (rarity_artist_x, set_info_y - artist_brush_image.height // 4),
            )
        self._draw_ucs_chunks(
            draw,
            (
                rarity_artist_x + artist_brush_image.width + self.FOOTER_ARTIST_GAP_LENGTH,
                set_info_y,
            ),
            artist,
            artist_font,
            artist_fallback_fonts,
            primary_font_path=self.ARTIST_FONT,
            font_size=self.FOOTER_FONT_SIZE,
            anchor="lt",
            fill=self.FOOTER_FONT_COLOR,
            stroke_width=self.FOOTER_FONT_OUTLINE_SIZE,
            stroke_fill=self.FOOTER_FONT_OUTLINE_COLOR,
        )

        creation_date_width = (
            self._get_ucs_chunks_length(creation_date, legal_font, legal_fallback_fonts) + self.FOOTER_FONT_OUTLINE_SIZE
        )
        self._draw_ucs_chunks(
            draw,
            (self.FOOTER_WIDTH - creation_date_width, set_info_y),
            creation_date,
            legal_font,
            legal_fallback_fonts,
            primary_font_path=self.LEGAL_FONT,
            font_size=self.FOOTER_FONT_SIZE,
            fill=self.FOOTER_FONT_COLOR,
            stroke_width=self.FOOTER_FONT_OUTLINE_SIZE,
            stroke_fill=self.FOOTER_FONT_OUTLINE_COLOR,
        )

        if self.FOOTER_ROTATION == 90:
            image = image.transpose(Image.Transpose.ROTATE_90)
        elif self.FOOTER_ROTATION == 180:
            image = image.transpose(Image.Transpose.ROTATE_180)
        if self.FOOTER_ROTATION == 270:
            image = image.transpose(Image.Transpose.ROTATE_270)
        self.text_layers.append(Layer(image, (self.FOOTER_X, self.FOOTER_Y)))

    _MANA_COST_TEXT_SENTINEL = "\x00TEXT\x00"

    def _lookup_symbol(self, token: str):
        """
        Look up a mana/rules-text placeholder token in `self.MANA_SYMBOL_KEY`, falling back to
        `SYMBOL_PLACEHOLDER_KEY` if the subclass's key doesn't have it (e.g. Playtest cards using
        a symbol that has no dedicated playtest artwork).
        """

        symbol = self.MANA_SYMBOL_KEY.get(token.lower(), None)
        if symbol is None and self.MANA_SYMBOL_KEY is not SYMBOL_PLACEHOLDER_KEY:
            symbol = SYMBOL_PLACEHOLDER_KEY.get(token.lower(), None)
        return symbol

    def _preprocess_mana_cost_text(self, text: str) -> str:
        """
        Replace {text}...{/text} spans with prefixed tokens so their contents are
        never looked up as symbols. Must be called before brace-stripping.
        """

        return re.sub(
            r"\{text\}(.*?)\{/text\}",
            lambda m: self._MANA_COST_TEXT_SENTINEL + m.group(1).replace(" ", "\x00SP\x00"),
            text,
            flags=re.IGNORECASE,
        )

    def _create_mana_cost_layer(self):
        """
        Process MTG mana cost into the mana cost header, exchanging mana placeholders for symbols,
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

        centered = False
        if "{center}" in text:
            text = text.replace("{center}", "")
            centered = True

        text = self._preprocess_mana_cost_text(text)
        text = re.sub(r"{+|}+", " ", text)
        text = re.sub(r"\s+", " ", text)
        text = text.strip()

        image = Image.new("RGBA", (self.TITLE_BOX_WIDTH, self.TITLE_BOX_HEIGHT), (0, 0, 0, 0))

        # Compute the font size in line with MANA_COST_SYMBOL_SIZE
        _text_font_size = _get_mana_cost_font_size(self.MANA_COST_TEXT_FONT, self.MANA_COST_SYMBOL_SIZE)
        _mana_text_font = load_font(self.MANA_COST_TEXT_FONT, _text_font_size)

        # Each element is (image, is_text_token) so spacing logic can differentiate
        elements: list[tuple[Image.Image, bool]] = []
        sentinel = RegularCard._MANA_COST_TEXT_SENTINEL
        for sym in text.split(" "):
            sym = sym.strip()
            forced_text = sym.startswith(sentinel)
            if forced_text:
                display = sym[len(sentinel) :].replace("\x00SP\x00", " ")
            else:
                display = sym
                symbol = self._lookup_symbol(sym)
                if symbol is not None:
                    scale = self.MANA_COST_SYMBOL_SIZE / symbol.image.height
                    width = int(symbol.image.width * scale)
                    height = int(symbol.image.height * scale)
                    sym_img = add_drop_shadow(
                        symbol.get_formatted_image(width, height, self.MANA_COST_SYMBOL_OUTLINE_SIZE),
                        self.MANA_COST_SYMBOL_SHADOW_OFFSET,
                        self.MANA_COST_SYMBOL_SHADOW_COLOR,
                    )
                    elements.append((sym_img, False))
                    continue

            # Render as plain text at cap-height == MANA_COST_SYMBOL_SIZE, outlined to match the pips.
            outline_size = int(self.MANA_COST_SYMBOL_OUTLINE_SIZE)
            bbox = _mana_text_font.getbbox(display)
            text_w = max(int(_mana_text_font.getlength(display)), 1)
            text_img = Image.new(
                "RGBA",
                (text_w + 2 * outline_size, self.MANA_COST_SYMBOL_SIZE + 2 * outline_size),
                (0, 0, 0, 0),
            )
            draw = ImageDraw.Draw(text_img)
            cap_height = bbox[3] - bbox[1]
            text_y = (self.MANA_COST_SYMBOL_SIZE - cap_height) // 2 - bbox[1]
            draw_text(
                draw,
                (outline_size, text_y + outline_size),
                display,
                font=_mana_text_font,
                fill=self.MANA_COST_TEXT_COLOR,
                stroke_width=outline_size,
                stroke_fill=self.MANA_COST_SYMBOL_OUTLINE_COLOR,
            )
            elements.append((text_img, True))

        if not elements:
            return

        def _spacing(i: int) -> int:
            """
            Gap between element i and element i+1.
            """

            if elements[i][1] and elements[i + 1][1]:
                return self.MANA_COST_SYMBOL_SPACING // 2
            return self.MANA_COST_SYMBOL_SPACING

        total_width = sum(e.width for e, _ in elements) + sum(_spacing(i) for i in range(len(elements) - 1))

        text_align = "center" if centered else self.MANA_COST_ALIGN
        if text_align == "center":
            curr_x = (self.TITLE_BOX_WIDTH - total_width) // 2
        elif text_align == "left":
            if self.MANA_COST_SYMBOL_SPACING > 0:
                curr_x = self.MANA_COST_SYMBOL_SPACING + self.MANA_COST_SYMBOL_OUTLINE_SIZE
            else:
                curr_x = self.MANA_COST_SYMBOL_OUTLINE_SIZE
        else:  # right (default)
            if self.MANA_COST_SYMBOL_SPACING > 0:
                curr_x = (
                    self.TITLE_BOX_WIDTH
                    - total_width
                    - 2 * self.MANA_COST_SYMBOL_SPACING
                    - self.MANA_COST_SYMBOL_OUTLINE_SIZE
                )
            else:
                curr_x = self.TITLE_BOX_WIDTH - total_width - self.MANA_COST_SYMBOL_OUTLINE_SIZE

        start_x = curr_x
        for i, (elem_image, _) in enumerate(elements):
            if curr_x + elem_image.width <= self.TITLE_BOX_WIDTH:
                image.alpha_composite(
                    elem_image,
                    (int(curr_x), (self.TITLE_BOX_HEIGHT - elem_image.height) // 2),
                )
            else:
                log("The mana cost is too long and has been cut off.")
                break
            curr_x += elem_image.width + (_spacing(i) if i < len(elements) - 1 else 0)

        if offset_y == 0:
            # the cost is still on the title line, so let the title shrink around its real position
            self.mana_cost_x = self.TITLE_BOX_X + start_x + offset_x - self.MANA_COST_SYMBOL_SPACING

        layers = self.text_layers if not overlay else self.overlay_layers
        layers.append(Layer(image, (self.TITLE_BOX_X + offset_x, self.TITLE_BOX_Y + offset_y)))

    def _create_title_layer(self):
        """
        Process title text into the title and append it to `self.text_layers`.
        """

        text, directives = self._extract_directives(self.get_metadata(CARD_TITLE))
        offset_x, offset_y = self._get_directive_offset(directives)
        text = replace_ticks(text)
        if len(text) == 0 or "{skip}" in text:
            return

        overlay = False
        if "{last}" in text:
            text = text.replace("{last}", "")
            overlay = True

        centered = False
        if "{center}" in text:
            text = text.replace("{center}", "")
            centered = True

        segments = []
        last_end = 0
        for match in COLOR_TAG_PATTERN.finditer(text):
            r, g, b = map(int, match.groups()[:3])
            color = (r, g, b)
            segment_text = match.group(4)

            if match.start() > last_end:
                segments.append((text[last_end : match.start()], self.TITLE_FONT_COLOR))

            segments.append((segment_text, color))
            last_end = match.end()

        if last_end < len(text):
            segments.append((text[last_end:], self.TITLE_FONT_COLOR))

        font_size = self.TITLE_MAX_FONT_SIZE
        title_font = load_font(self.TITLE_FONT, font_size)
        title_fallback_fonts = self._load_fallback_fonts(self.TITLE_FONT, font_size)

        def get_title_length():
            return int(
                sum(
                    self._get_ucs_chunks_length(seg_text, title_font, title_fallback_fonts)
                    * (1 + self.TITLE_TEXT_OUTLINE_RELATIVE_SIZE)
                    for seg_text, _ in segments
                )
            )

        title_length = get_title_length()
        while (
            self.TITLE_X + title_length > min(self.mana_cost_x, self.TITLE_X + self.TITLE_WIDTH)
            and font_size >= self.TITLE_MIN_FONT_SIZE
        ):
            font_size -= 1
            title_font = load_font(self.TITLE_FONT, font_size)
            title_fallback_fonts = self._load_fallback_fonts(self.TITLE_FONT, font_size)
            title_length = get_title_length()

        image = Image.new("RGBA", (self.TITLE_WIDTH, self.TITLE_BOX_HEIGHT), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)

        text_align = self.TITLE_TEXT_ALIGN if not centered else "center"
        if text_align == "left":
            x_pos = int(self.TITLE_TEXT_OUTLINE_RELATIVE_SIZE * font_size)
        elif text_align == "center":
            x_pos = (self.TITLE_WIDTH - title_length + int(self.TITLE_TEXT_OUTLINE_RELATIVE_SIZE * font_size)) // 2

        overhang_x, overhang_y = 0, 0
        if text_align == "left" and len(segments) > 0:
            overhang_x = self._get_left_overhang(title_font, segments[0][0])
            overhang_y = self._get_top_overhang(title_font, segments[0][0])

        ascent = title_font.getmetrics()[0]
        y_pos = (self.TITLE_BOTTOM_Y - self.TITLE_BOX_Y - ascent) // 2
        for seg_text, color in segments:
            self._draw_ucs_chunks(
                draw,
                (x_pos + overhang_x, y_pos + overhang_y),
                seg_text,
                title_font,
                title_fallback_fonts,
                primary_font_path=self.TITLE_FONT,
                font_size=font_size,
                fill=color,
                align=text_align,
                stroke_width=(self.TITLE_TEXT_OUTLINE_RELATIVE_SIZE * font_size),
                stroke_fill=self.TITLE_TEXT_OUTLINE_COLOR,
            )
            x_pos += int(
                self._get_ucs_chunks_length(seg_text, title_font, title_fallback_fonts)
                * (1 + self.TITLE_TEXT_OUTLINE_RELATIVE_SIZE)
            )

        drop_shadow_offset = (
            int(self.TITLE_TEXT_DROP_SHADOW_RELATIVE_OFFSET[0] * font_size),
            int(self.TITLE_TEXT_DROP_SHADOW_RELATIVE_OFFSET[1] * font_size),
        )
        image = add_drop_shadow(image, drop_shadow_offset, self.TITLE_TEXT_DROP_SHADOW_COLOR)

        layers = self.text_layers if not overlay else self.overlay_layers
        layers.append(
            Layer(
                image,
                (self.TITLE_X + offset_x - overhang_x, self.TITLE_BOX_Y + offset_y + overhang_y),
            )
        )

    def _create_type_layer(self):
        """
        Process type text into the type box and append it to `self.text_layers`.
        """

        supertypes, supertype_directives = self._extract_directives(self.get_metadata(CARD_SUPERTYPES))
        types, type_directives = self._extract_directives(self.get_metadata(CARD_TYPES))
        subtypes, subtype_directives = self._extract_directives(self.get_metadata(CARD_SUBTYPES))
        directives = {**supertype_directives, **type_directives, **subtype_directives}
        offset_x, offset_y = self._get_directive_offset(directives)

        first_part = f"{replace_ticks(supertypes)} {replace_ticks(types)}"
        second_part = replace_ticks(subtypes)
        if len(second_part) > 0:
            text = self.TYPE_SUBTYPE_SEPARATOR.join((first_part, second_part)).strip()
        else:
            text = first_part.strip()

        text = replace_ticks(text)
        if len(text) == 0 or "{skip}" in text:
            return

        overlay = False
        if "{last}" in text:
            text = text.replace("{last}", "")
            overlay = True

        centered = False
        if "{center}" in text:
            text = text.replace("{center}", "")
            centered = True

        segments = []
        last_end = 0
        for match in COLOR_TAG_PATTERN.finditer(text):
            r, g, b = map(int, match.groups()[:3])
            color = (r, g, b)
            segment_text = match.group(4)

            if match.start() > last_end:
                segments.append((text[last_end : match.start()], self.TYPE_FONT_COLOR))

            segments.append((segment_text, color))
            last_end = match.end()

        if last_end < len(text):
            segments.append((text[last_end:], self.TYPE_FONT_COLOR))

        font_size = self.TYPE_MAX_FONT_SIZE
        type_font = load_font(self.TYPE_FONT, font_size)
        type_fallback_fonts = self._load_fallback_fonts(self.TYPE_FONT, font_size)

        def get_type_length():
            return int(
                sum(
                    self._get_ucs_chunks_length(seg_text, type_font, type_fallback_fonts)
                    * (1 + self.TYPE_TEXT_OUTLINE_RELATIVE_SIZE)
                    for seg_text, _ in segments
                )
            )

        type_right_bound = min(self.TYPE_X + self.TYPE_WIDTH, self.SET_SYMBOL_X)

        type_length = get_type_length()
        while self.TYPE_X + type_length > type_right_bound and font_size >= self.TYPE_MIN_FONT_SIZE:
            font_size -= 1
            type_font = load_font(self.TYPE_FONT, font_size)
            type_fallback_fonts = self._load_fallback_fonts(self.TYPE_FONT, font_size)
            type_length = get_type_length()

        image = Image.new("RGBA", (self.TYPE_WIDTH, self.TYPE_BOX_HEIGHT), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)

        ascent = type_font.getmetrics()[0]
        y_pos = (self.TYPE_BOTTOM_Y - self.TYPE_BOX_Y - ascent) // 2

        text_align = self.TYPE_TEXT_ALIGN if not centered else "center"
        if text_align == "left":
            x_pos = int(self.TYPE_TEXT_OUTLINE_RELATIVE_SIZE * font_size)
        elif text_align == "center":
            x_pos = (type_right_bound - self.TYPE_X - type_length) // 2 + int(
                self.TYPE_TEXT_OUTLINE_RELATIVE_SIZE * font_size
            )

        overhang_x, overhang_y = 0, 0
        if text_align == "left" and len(segments) > 0:
            overhang_x = self._get_left_overhang(type_font, segments[0][0])
            overhang_y = self._get_top_overhang(type_font, segments[0][0])

        for seg_text, color in segments:
            self._draw_ucs_chunks(
                draw,
                (x_pos + overhang_x, y_pos + overhang_y),
                seg_text,
                type_font,
                type_fallback_fonts,
                primary_font_path=self.TYPE_FONT,
                font_size=font_size,
                fill=color,
                stroke_width=(self.TYPE_TEXT_OUTLINE_RELATIVE_SIZE * font_size),
                stroke_fill=self.TYPE_TEXT_OUTLINE_COLOR,
            )
            x_pos += int(
                self._get_ucs_chunks_length(seg_text, type_font, type_fallback_fonts)
                * (1 + self.TITLE_TEXT_OUTLINE_RELATIVE_SIZE)
            )

        drop_shadow_offset = (
            int(self.TYPE_TEXT_DROP_SHADOW_RELATIVE_OFFSET[0] * font_size),
            int(self.TYPE_TEXT_DROP_SHADOW_RELATIVE_OFFSET[1] * font_size),
        )
        image = add_drop_shadow(image, drop_shadow_offset, self.TYPE_TEXT_DROP_SHADOW_COLOR)

        layers = self.text_layers if not overlay else self.overlay_layers
        layers.append(
            Layer(
                image,
                (self.TYPE_X + offset_x - overhang_x, self.TYPE_BOX_Y + offset_y + overhang_y),
            )
        )

    def _replace_text_placeholders(self, text: str) -> str:
        """
        Replace standard placeholders in the format `{PLACEHOLDER}` with what they represent.
        """

        cardname, _ = self._extract_directives(self.get_metadata(CARD_TITLE))
        new_text = text
        new_text = re.sub(
            "{cardname}",
            cardname.replace("{skip}", "").strip(),
            new_text,
            flags=re.IGNORECASE,
        )
        new_text = re.sub("{-}", "—", new_text)
        new_text = re.sub("{ln}", "\n", new_text, flags=re.IGNORECASE)
        return new_text

    def _get_symbol_size(self, token: str, font: ImageFont.FreeTypeFont, font_size: int) -> tuple[int, int]:
        """
        Return the width and height `_get_symbol_metrics` would, without making the symbol's image.
        Override both together.

        Parameters
        ----------
        token: str
            The token to convert to an image via `SYMBOL_PLACEHOLDER_KEY`.

        font: FreeTypeFont
            The font to write the placeholder with, should no symbol be found.

        font_size: int
            The font size to scale the symbols to.

        Returns
        -------
        tuple[int, int]
            The (width, height) of the symbol, or of its text placeholder if no symbol was found.
        """

        symbol = self._lookup_symbol(token)
        if symbol is None:
            return int(font.getlength(f"[{token}]")), font_size

        scale = self.RULES_TEXT_MANA_SYMBOL_SCALE * font_size / symbol.image.height
        return symbol.get_formatted_size(
            int(symbol.image.width * scale),
            int(symbol.image.height * scale),
            int(self.RULES_TEXT_OUTLINE_RELATIVE_SIZE * font_size),
        )

    def _get_symbol_metrics(
        self,
        token: str,
        font: ImageFont.FreeTypeFont,
        font_size: int,
        tint_color: str | tuple[int, int, int] | None = None,
    ) -> tuple[int, int, Image.Image | None]:
        """
        Return the width, height, and image scaled to current font size for the given token.

        Parameters
        ----------
        token: str
            The token to convert to an image via `SYMBOL_PLACEHOLDER_KEY`.

        font: FreeTypeFont
            The font to write the placeholder with, should no symbol be found.

        font_size: int
            The font size to scale the symbols to.

        tint_color: str | tuple[int, int, int] | None, default: None
            The color to tint the symbol to, if it is marked as recolorable.

        Returns
        -------
        tuple[int, int, int, Image | None]
            A tuple in the form (width, height, image | None). Image is None if no symbol image was
            found for the given token and a text placeholder was used instead.
        """

        symbol = self._lookup_symbol(token)

        if symbol is None:
            placeholder = f"[{token}]"
            return int(font.getlength(placeholder)), font_size, None

        scale = self.RULES_TEXT_MANA_SYMBOL_SCALE * font_size / symbol.image.height
        width = int(symbol.image.width * scale)
        height = int(symbol.image.height * scale)
        symbol_image = symbol.get_formatted_image(
            width,
            height,
            int(self.RULES_TEXT_OUTLINE_RELATIVE_SIZE * font_size),
            tint_color=tint_color,
        )
        return symbol_image.width, symbol_image.height, symbol_image

    def _get_rules_text_fragment_length(self, text: str, font: ImageFont.FreeTypeFont, bold: bool = False) -> int:
        """
        Return the length of the text if it were written in the given font in the rules text box.

        Parameters
        ----------
        text: str
            The text to get the length of.

        font: FreeTypeFont
            The font the text would be written in.

        bold: bool
            Whether the text is bolded or not.

        Returns
        -------
        int
            The length of the text written in the given font if it were written in the rules text box.
        """

        bold_relative_size = self.RULES_TEXT_BOLD_RELATIVE_SIZE if bold else 0
        return int(font.getlength(text) * (1 + max(self.RULES_TEXT_OUTLINE_RELATIVE_SIZE, bold_relative_size)))

    def _get_rules_text_starting_y(self, margin: int, usable_height: int, content_height: int) -> int:
        """
        Get the y-offset (within the rules text box) that the text block should start being drawn at,
        based on `self.RULES_TEXT_VERTICAL_ALIGNMENT`.
        """

        if self.RULES_TEXT_VERTICAL_ALIGNMENT == "top":
            return margin
        if self.RULES_TEXT_VERTICAL_ALIGNMENT == "bottom":
            return margin + usable_height - content_height
        return margin + (usable_height - content_height) // 2

    def _get_rules_text_layout(self, text: str) -> tuple[
        list[list[tuple[str, list[tuple[str, str | int, ImageFont.FreeTypeFont, int, bool]]]]],
        int,
        int,
        int,
        int,
    ]:
        """
        Get all the rules text properly laid out into words, lines, and symbols.
        Helper function for `_create_rules_text_layer`.

        Parameters
        ----------
        text: str
            The text to lay out into properly formatted lines.

        Returns
        -------
        tuple[
            list[list[tuple[str, list[tuple[str, str, ImageFont.FreeTypeFont, int, bool]]]]],
            int,
            int,
            int,
            int,
        ]
        """

        text, _ = self._extract_directives(text)
        text = self._replace_text_placeholders(text)

        sections = re.split(r"(\{flavor\}|\{divider\})", text, flags=re.IGNORECASE)
        rules_text_blocks: list[tuple[str, str]] = []
        current_type = "rules"
        for part in sections:
            if part.lower() == "{flavor}":
                current_type = "flavor"
                continue
            elif part.lower() == "{divider}":
                current_type = "rules"
                continue
            elif part.strip() == "":
                continue
            else:
                rules_text_blocks.append((current_type, part))
                current_type = "rules"  # reset to rules unless flavor continues

        dice_on = False
        directive_names = set(DIRECTIVE_FONTS.keys())

        def parse_fragments(line: str) -> list[tuple[str, str]]:
            """
            Return [("text", str), ("symbol", token), ("format", "italic_on"/"italic_off", etc.), ...]
            """

            fragments = []
            parts: list[str] = PLACEHOLDER_REGEX.split(line)
            nonlocal dice_on

            for i, part in enumerate(parts):
                if i % 2 == 0:
                    fragments.append(("text", part))
                else:
                    token = part.strip().lower()
                    if token == "i":
                        fragments.append(("format", "italic_on"))
                    elif token in ("\\i", "/i"):
                        fragments.append(("format", "italic_off"))
                    elif token == "bold":
                        fragments.append(("format", "bold_on"))
                    elif token in ("\\bold", "/bold"):
                        fragments.append(("format", "bold_off"))
                    elif token == "nobreak":
                        fragments.append(("format", "nobreak_on"))
                    elif token in ("\\nobreak", "/nobreak"):
                        fragments.append(("format", "nobreak_off"))
                    elif token in ("center", "right", "left", "hardright"):
                        fragments.append(("format", f"align_{token}"))
                    elif token in (
                        "\\center",
                        "/center",
                        "\\right",
                        "/right",
                        "\\left",
                        "/left",
                        "\\hardright",
                        "/hardright",
                    ):
                        fragments.append(("format", "align_left"))
                    elif token in directive_names:
                        fragments.append(("format", f"fallback_on:{token}"))
                    elif token.lstrip("\\/") in directive_names and (token.startswith("\\") or token.startswith("/")):
                        fragments.append(("format", "fallback_off"))
                    elif token[:4] == "dice":
                        color = re.search(r"-[a-zA-Z]+", part)
                        color = color[0][1:] if color is not None else ""
                        fragments.append(("format", f"dice_start_{color}"))
                        dice_on = True
                    elif token in ("\\dice", "/dice"):
                        fragments.append(("format", "dice_off"))
                        dice_on = False
                    elif token == "bullet":
                        fragments.append(("bullet", "•"))
                    elif dice_on and re.search(r"\d+-\d+|\d+", token):
                        fragments.append(("dice", token))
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
            return fragments

        def wrap_text_fragments(
            frags: list[tuple[str, str]],
            regular_font: ImageFont.FreeTypeFont,
            italic_font: ImageFont.FreeTypeFont,
            fallback_fonts: dict[str, ImageFont.FreeTypeFont],
            italic_fallback_fonts: dict[str, ImageFont.FreeTypeFont],
            italic_main_y_offset: int,
            get_line_max_width=lambda align: max_line_width,
            starting_align: str = "left",
            advance_line=lambda: None,
        ) -> list[tuple[str, list[tuple[str, str, ImageFont.FreeTypeFont, int, bool]]]]:
            """
            Split the lines into individual words and symbols, then wrap them so that they fit within
            the max width for each line's alignment.
            """

            def get_fallback_font(directive: str, is_italic: bool) -> tuple[ImageFont.FreeTypeFont, int]:
                font_path = self.RULES_TEXT_FONT_ITALICS if is_italic else self.RULES_TEXT_FONT
                fonts = italic_fallback_fonts if is_italic else fallback_fonts
                return fonts[directive], self._fallback_font_y_offset(font_path, font_size, is_italic, directive)

            lines = []
            curr_fragment = []
            curr_width = 0
            curr_align = starting_align
            next_align = starting_align

            advance_line()

            curr_line_width = get_line_max_width(curr_align)
            curr_main_font = regular_font  # regular vs italics
            curr_font = regular_font  # regular vs italics vs a directive fallback font
            curr_directive = None  # the active DIRECTIVE_FONTS key, or None while on curr_main_font
            curr_y_offset = 0  # baseline-alignment offset for curr_font, 0 while on curr_main_font
            curr_bold = False  # independent of curr_font, toggled separately by "{bold}"/"{/bold}"
            curr_nobreak = False  # "{nobreak}"/"{/nobreak}": break words between lines instead of wrapping

            indent = 0
            draw_text = True

            # Where the current run of unspaced text and symbols starts, so it can be moved to the next line as one word
            word_start = 0
            word_start_width = 0

            def mark_word_start():
                nonlocal word_start, word_start_width
                word_start, word_start_width = len(curr_fragment), curr_width

            def go_to_newline(connected_width: int | None = None):
                """
                Start a new line. If `connected_width` (the width of the piece about to be added) is given,
                bring the unspaced run it's attached to along with it, unless they can't fit on one line.
                """

                nonlocal curr_fragment, curr_width, curr_line_width, curr_align
                old_fragment = curr_fragment
                run_width = curr_width - word_start_width
                has_text_before_run = word_start_width > indent
                if curr_fragment:
                    lines.append((curr_align, curr_fragment))
                curr_fragment, curr_width = [], indent
                curr_align = next_align
                advance_line()
                curr_line_width = get_line_max_width(curr_align)
                if indent > 0:
                    curr_fragment.append(("indent", indent, curr_font, curr_y_offset, curr_bold))
                run_start = word_start
                mark_word_start()

                if (
                    connected_width is not None
                    and has_text_before_run
                    and curr_width + run_width + connected_width <= curr_line_width
                ):
                    curr_fragment += old_fragment[run_start:]
                    del old_fragment[run_start:]
                    curr_width += run_width

            for kind, value in frags:
                if kind == "format":
                    if value in ("italic_on", "italic_off"):
                        curr_main_font = italic_font if value == "italic_on" else regular_font
                        if curr_directive is None:
                            curr_font = curr_main_font
                            curr_y_offset = italic_main_y_offset if value == "italic_on" else 0
                        else:
                            is_italic = curr_main_font is italic_font
                            curr_font, curr_y_offset = get_fallback_font(curr_directive, is_italic)
                    elif value in ("bold_on", "bold_off"):
                        curr_bold = value == "bold_on"
                    elif value in ("nobreak_on", "nobreak_off"):
                        curr_nobreak = value == "nobreak_on"
                    elif value.startswith("fallback_on:"):
                        curr_directive = value.split(":", 1)[1]
                        is_italic = curr_main_font is italic_font
                        curr_font, curr_y_offset = get_fallback_font(curr_directive, is_italic)
                    elif value == "fallback_off":
                        curr_directive = None
                        curr_font = curr_main_font
                        curr_y_offset = 0
                    elif value[:10] == "dice_start":
                        curr_fragment.append((value, None, curr_font, curr_y_offset, curr_bold))
                    elif value == "dice_off":
                        curr_fragment.append(("dice_end", None, curr_font, curr_y_offset, curr_bold))
                    elif value.startswith("align_"):
                        next_align = value[len("align_") :]
                        if next_align != "left":
                            # opening a tag mid-line retroactively centers/right-aligns the whole line
                            curr_align = next_align
                            curr_line_width = get_line_max_width(curr_align)
                    continue
                elif kind == "symbol":
                    if value.lower() == "lns":
                        indent = 0
                        go_to_newline()
                        continue
                    width, _ = self._get_symbol_size(value, curr_font, font_size)
                    if curr_fragment and curr_width + width > curr_line_width:
                        go_to_newline(None if curr_nobreak else width)
                    curr_fragment.append(("symbol", value, curr_font, curr_y_offset, curr_bold))
                    curr_width += width + self.RULES_TEXT_MANA_SYMBOL_SPACING
                elif kind == "bullet":
                    draw_kind = "text" if draw_text else "spacing"
                    bullet_width = self._get_rules_text_fragment_length(f"{value} ", curr_font, curr_bold)
                    curr_fragment.append((draw_kind, f"{value} ", curr_font, curr_y_offset, curr_bold))
                    curr_width += bullet_width
                    indent = bullet_width
                    mark_word_start()
                elif kind == "dice":
                    dice_section_width = self._get_rules_text_fragment_length(f"{value} | ", curr_font, curr_bold)
                    curr_fragment.append(("dice", value, curr_font, curr_y_offset, curr_bold))
                    curr_width += dice_section_width
                    mark_word_start()
                elif kind == "spacing":
                    draw_text = False if value == "start" else True
                elif kind == "text":
                    draw_kind = "text" if draw_text else "spacing"
                    for word in re.findall(r"\S+|\s+", value):
                        word = replace_ticks(word)
                        width = self._get_rules_text_fragment_length(word, curr_font, curr_bold)

                        if word.isspace():
                            if not curr_fragment:
                                continue
                            if curr_width + width > curr_line_width:
                                go_to_newline()
                                continue
                            curr_fragment.append((draw_kind, word, curr_font, curr_y_offset, curr_bold))
                            curr_width += width
                            mark_word_start()
                        else:
                            fits_remaining_width = not curr_fragment or curr_width + width <= curr_line_width
                            if curr_nobreak and not fits_remaining_width:
                                for char in word:
                                    char_width = self._get_rules_text_fragment_length(char, curr_font, curr_bold)
                                    if curr_fragment and curr_width + char_width > curr_line_width:
                                        go_to_newline()
                                    curr_fragment.append((draw_kind, char, curr_font, curr_y_offset, curr_bold))
                                    curr_width += char_width
                                continue

                            if not fits_remaining_width:
                                go_to_newline(width)
                            if width > curr_line_width:
                                for char in word:
                                    char_width = width = self._get_rules_text_fragment_length(
                                        char, curr_font, curr_bold
                                    )
                                    if curr_fragment and curr_width + char_width > curr_line_width:
                                        go_to_newline()
                                    curr_fragment.append((draw_kind, char, curr_font, curr_y_offset, curr_bold))
                                    curr_width += char_width
                            else:
                                curr_fragment.append((draw_kind, word, curr_font, curr_y_offset, curr_bold))
                                curr_width += width
                else:
                    curr_fragment.append((kind, value, curr_font, curr_y_offset, curr_bold))

            if curr_fragment:
                lines.append((curr_align, curr_fragment))
            else:
                lines.append((curr_align, [("text", "", curr_font, curr_y_offset, curr_bold)]))
            return lines

        parsed_blocks = [
            (text_type, [parse_fragments(line) for line in raw_text.split("\n")])
            for text_type, raw_text in rules_text_blocks
        ]

        for font_size in range(self.RULES_TEXT_MAX_FONT_SIZE, self.RULES_TEXT_MIN_FONT_SIZE - 1, -1):
            rules_font = load_font(self.RULES_TEXT_FONT, font_size)
            italics_font = load_font(self.RULES_TEXT_FONT_ITALICS, font_size)
            fallback_fonts = self._load_fallback_fonts(self.RULES_TEXT_FONT, font_size, italic=False)
            italic_fallback_fonts = self._load_fallback_fonts(self.RULES_TEXT_FONT_ITALICS, font_size, italic=True)
            # Aligns the italic font's baseline with the regular font's when they're different typeface
            italic_main_y_offset = rules_font.getmetrics()[0] - italics_font.getmetrics()[0]

            line_height = int(font_size * (1 + self.RULES_TEXT_OUTLINE_RELATIVE_SIZE))
            margin = int(font_size * 0.25)
            max_line_width = self.RULES_TEXT_WIDTH - 2 * margin
            curr_y = 0

            def wrap_all_blocks(
                get_line_max_width,
                max_height: float = float("inf"),
            ) -> list[list[tuple[str, list[tuple[str, str, ImageFont.FreeTypeFont, int, bool]]]]] | None:
                """
                Split the text into lines that fit the rules box horizontally, using
                `get_line_max_width(align)` to get the max width for each line as it's wrapped.
                Give up and return None as soon as the lines are taller than `max_height`.
                """

                nonlocal curr_y

                def advance_line():
                    nonlocal curr_y
                    curr_y += line_height

                blocks = []
                height = 0  # of the lines and the gaps between them, but not the dividers
                for text_type, parsed_lines in parsed_blocks:
                    blocks.append([])
                    target_font = italics_font if text_type == "flavor" else rules_font
                    carried_align = self.RULES_TEXT_DEFAULT_ALIGN
                    for fragments in parsed_lines:
                        if fragments:
                            wrapped = wrap_text_fragments(
                                fragments,
                                target_font,
                                italics_font,
                                fallback_fonts,
                                italic_fallback_fonts,
                                italic_main_y_offset if text_type != "flavor" else 0,
                                get_line_max_width,
                                carried_align,
                                advance_line,
                            )
                            blocks[-1] += wrapped
                            height += len(wrapped) * line_height
                            if height > max_height:
                                return None
                            carried_align = wrapped[-1][0]
                            curr_y += line_height // self.RULES_TEXT_LINE_HEIGHT_TO_GAP_RATIO
                            height += line_height // self.RULES_TEXT_LINE_HEIGHT_TO_GAP_RATIO
                            blocks[-1].append(("newline", [("newline", None)]))
                    blocks[-1].pop()  # remove the ending newline
                    height -= line_height // self.RULES_TEXT_LINE_HEIGHT_TO_GAP_RATIO
                    if len(blocks) < len(rules_text_blocks):
                        curr_y += (
                            self.RULES_TEXT_DIVIDER.image.height + line_height
                            if self.RULES_TEXT_DIVIDER is not None
                            else line_height
                        )
                return blocks

            def get_content_height(lines_by_block) -> int:
                height = 0
                for idx, lines in enumerate(lines_by_block):
                    for _, line in lines:
                        if line[0][0] == "newline":
                            height += line_height // self.RULES_TEXT_LINE_HEIGHT_TO_GAP_RATIO
                        else:
                            height += line_height
                    if idx < len(lines_by_block) - 1:
                        height += (
                            self.RULES_TEXT_DIVIDER.image.height + line_height
                            if self.RULES_TEXT_DIVIDER is not None
                            else line_height
                        )
                return height

            # Pass 1: Wrap at full box width to determine line count/order and each line's alignment
            usable_height = self.RULES_TEXT_HEIGHT - 2 * margin
            rules_lines = wrap_all_blocks(lambda _: max_line_width, usable_height)
            if rules_lines is None:
                continue
            content_height = get_content_height(rules_lines)
            if content_height > usable_height:
                continue

            def get_line_width(line):
                line_width = 0
                for kind, value, frag_font, _, bold in line:
                    if kind == "text" or kind == "dice":
                        if value:
                            line_width += self._get_rules_text_fragment_length(value, frag_font, bold)
                    elif kind == "symbol":
                        width, _ = self._get_symbol_size(value, frag_font, font_size)
                        line_width += width + self.RULES_TEXT_MANA_SYMBOL_SPACING
                    elif kind == "indent":
                        line_width += value
                return line_width

            def get_final_line_width():
                return get_line_width(rules_lines[-1][-1][1])

            starting_y = self._get_rules_text_starting_y(margin, usable_height, content_height)

            # Check for power/toughness overlap
            if (
                len(self.get_metadata(CARD_POWER_TOUGHNESS)) > 0
                and self.RULES_TEXT_Y + starting_y + content_height + self.RULES_TEXT_LIMIT_VERTICAL_BUFFER
                >= self.POWER_TOUGHNESS_Y
                and self.RULES_TEXT_X + get_final_line_width() + margin + self.RULES_TEXT_LIMIT_HORIZONTAL_BUFFER
                >= self.POWER_TOUGHNESS_X
            ):
                continue

            # Check for holo stamp overlap
            if (
                "/holo" in self.get_metadata(CARD_FRAMES)
                and self.RULES_TEXT_Y + starting_y + content_height + self.RULES_TEXT_LIMIT_VERTICAL_BUFFER
                >= self.HOLO_STAMP_Y
                and self.RULES_TEXT_X + get_final_line_width() + margin + self.RULES_TEXT_LIMIT_HORIZONTAL_BUFFER
                >= self.HOLO_STAMP_X
            ):
                continue

            # Check for reverse power/toughness overlap
            if (
                len(self.get_metadata(CARD_TRANSFORM_HINT)) > 0
                and self.RULES_TEXT_Y + starting_y + content_height + self.RULES_TEXT_LIMIT_VERTICAL_BUFFER
                >= self.REVERSE_POWER_TOUGHNESS_Y
                and self.RULES_TEXT_X + get_final_line_width() + margin + self.RULES_TEXT_LIMIT_HORIZONTAL_BUFFER
                >= self.REVERSE_POWER_TOUGHNESS_X
            ):
                continue

            # Second pass
            holo_active = "/holo" in self.get_metadata(CARD_FRAMES)
            pt_active = len(self.get_metadata(CARD_POWER_TOUGHNESS)) > 0
            reverse_pt_active = len(self.get_metadata(CARD_TRANSFORM_HINT)) > 0
            box_left = self.RULES_TEXT_X + margin
            box_right = self.RULES_TEXT_X + self.RULES_TEXT_WIDTH - margin

            def get_right_align_shift(card_y_bottom: int) -> int:
                shift = 0
                for zone_active, zone_y, zone_x in (
                    (pt_active, self.POWER_TOUGHNESS_Y, self.POWER_TOUGHNESS_X),
                    (reverse_pt_active, self.REVERSE_POWER_TOUGHNESS_Y, self.REVERSE_POWER_TOUGHNESS_X),
                ):
                    if zone_active and card_y_bottom >= zone_y:
                        allowed_right = zone_x - self.RULES_TEXT_LIMIT_HORIZONTAL_BUFFER
                        shift = max(shift, box_right - allowed_right)
                return shift

            if holo_active or pt_active or reverse_pt_active:
                reject_font_size = False

                def get_line_max_width(align):
                    nonlocal reject_font_size
                    if align in ("left", "right"):
                        return max_line_width
                    card_y_bottom = self.RULES_TEXT_Y + curr_y + self.RULES_TEXT_LIMIT_VERTICAL_BUFFER

                    if holo_active and card_y_bottom >= self.HOLO_STAMP_Y:
                        reject_font_size = True
                        return 0

                    right_limit = box_right
                    for zone_active, zone_y, zone_x in (
                        (pt_active, self.POWER_TOUGHNESS_Y, self.POWER_TOUGHNESS_X),
                        (reverse_pt_active, self.REVERSE_POWER_TOUGHNESS_Y, self.REVERSE_POWER_TOUGHNESS_X),
                    ):
                        if zone_active and card_y_bottom >= zone_y:
                            right_limit = min(right_limit, zone_x - self.RULES_TEXT_LIMIT_HORIZONTAL_BUFFER)

                    return max(right_limit - box_left, 0)

                curr_y = starting_y
                rules_lines = wrap_all_blocks(get_line_max_width)

                if reject_font_size:
                    continue

                content_height = get_content_height(rules_lines)
                if content_height > usable_height:
                    continue

                # For left-aligned text, redo at a smaller font size if it overlaps with stuff
                # For right-aligned text, try shifting it leftward if it overlaps with stuff, then redo if impossible
                line_y = starting_y
                for lines in rules_lines:
                    for align, line in lines:
                        if line[0][0] == "newline":
                            line_y += line_height // self.RULES_TEXT_LINE_HEIGHT_TO_GAP_RATIO
                            continue
                        line_y += line_height
                        if align not in ("left", "right"):
                            continue
                        card_y_bottom = self.RULES_TEXT_Y + line_y + self.RULES_TEXT_LIMIT_VERTICAL_BUFFER
                        if align == "left":
                            if holo_active and card_y_bottom >= self.HOLO_STAMP_Y:
                                if (
                                    self.RULES_TEXT_X
                                    + get_line_width(line)
                                    + margin
                                    + self.RULES_TEXT_LIMIT_HORIZONTAL_BUFFER
                                    >= self.HOLO_STAMP_X
                                ):
                                    reject_font_size = True
                                    continue
                            for zone_active, zone_y, zone_x in (
                                (pt_active, self.POWER_TOUGHNESS_Y, self.POWER_TOUGHNESS_X),
                                (reverse_pt_active, self.REVERSE_POWER_TOUGHNESS_Y, self.REVERSE_POWER_TOUGHNESS_X),
                            ):
                                if (
                                    zone_active
                                    and card_y_bottom >= zone_y
                                    and box_left + get_line_width(line) + self.RULES_TEXT_LIMIT_HORIZONTAL_BUFFER
                                    >= zone_x
                                ):
                                    reject_font_size = True
                            continue

                        if holo_active and card_y_bottom >= self.HOLO_STAMP_Y:
                            reject_font_size = True
                            continue
                        shift = get_right_align_shift(card_y_bottom)
                        if shift > 0 and box_right - shift - get_line_width(line) < box_left:
                            reject_font_size = True
                if reject_font_size:
                    continue

            break
        else:
            raise ValueError("Text is too long to fit in box even at minimum font size.")

        return rules_lines, font_size, margin, content_height, usable_height

    def _create_rules_text_layer(self):
        """
        Process MTG rules text in the rules text box, exchanging placeholders for symbols and text formatting,
        and append it to `self.text_layers`.
        """

        text = self.get_metadata(CARD_RULES_TEXT)
        if len(text) == 0 or "{skip}" in text:
            return

        text, directives = self._extract_directives(text)
        offset_x, offset_y = self._get_directive_offset(directives)
        if len(text.strip()) == 0:
            return

        overlay = False
        if "{last}" in text:
            text = text.replace("{last}", "")
            overlay = True

        rules_lines, font_size, margin, content_height, usable_height = self._get_rules_text_layout(text)

        background_image = Image.new("RGBA", (self.RULES_TEXT_WIDTH, self.RULES_TEXT_HEIGHT), (0, 0, 0, 0))
        image = Image.new("RGBA", (self.RULES_TEXT_WIDTH, self.RULES_TEXT_HEIGHT), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)

        line_height = int(font_size * (1 + self.RULES_TEXT_OUTLINE_RELATIVE_SIZE))
        curr_y = self._get_rules_text_starting_y(margin, usable_height, content_height)
        _rules_font = load_font(self.RULES_TEXT_FONT, font_size)
        _cap_bbox = _rules_font.getbbox("H")
        font_cap_center = (_cap_bbox[1] + _cap_bbox[3]) / 2

        pt_active = len(self.get_metadata(CARD_POWER_TOUGHNESS)) > 0
        reverse_pt_active = len(self.get_metadata(CARD_TRANSFORM_HINT)) > 0

        def get_right_align_shift(line_bottom_y: int) -> int:
            """
            How far left a right-aligned line ending at local-space `line_bottom_y` needs to shift to
            clear the power/toughness or reverse power/toughness box, without changing its word wrap.
            """

            card_y_bottom = self.RULES_TEXT_Y + line_bottom_y + self.RULES_TEXT_LIMIT_VERTICAL_BUFFER
            box_right = self.RULES_TEXT_X + self.RULES_TEXT_WIDTH - margin
            shift = 0
            for zone_active, zone_y, zone_x in (
                (pt_active, self.POWER_TOUGHNESS_Y, self.POWER_TOUGHNESS_X),
                (reverse_pt_active, self.REVERSE_POWER_TOUGHNESS_Y, self.REVERSE_POWER_TOUGHNESS_X),
            ):
                if zone_active and card_y_bottom >= zone_y:
                    allowed_right = zone_x - self.RULES_TEXT_LIMIT_HORIZONTAL_BUFFER
                    shift = max(shift, box_right - allowed_right)
            return max(shift, 0)

        def draw_lines(
            lines: list[tuple[str, list[tuple[str, str | int, ImageFont.FreeTypeFont, int, bool]]]],
        ):
            """
            Render lines of text as images. Each fragment's 4th element is a y-offset.
            The 5th element is whether the fragment is bolded.
            """

            curr_font_color = self.RULES_TEXT_FONT_COLOR

            nonlocal curr_y
            dice_row_toggle = True
            dice_section_y = -1
            dice_section = None

            def draw_bolded_text(xy: tuple[int, int], value: str, font: ImageFont.FreeTypeFont, bold: bool, **kwargs):
                """
                Draw text with the regular outline, then (if bolded) draw it again with a second,
                fill-colored stroke on top to fatten the glyphs.
                """

                draw_text(draw, xy, value, font=font, **kwargs)
                if bold:
                    draw_text(
                        draw,
                        xy,
                        value,
                        font=font,
                        fill=kwargs["fill"],
                        stroke_width=(self.RULES_TEXT_BOLD_RELATIVE_SIZE * font_size),
                        stroke_fill=kwargs["fill"],
                    )

            for align, line_fragments in lines:
                if line_fragments and line_fragments[0][0] == "newline":
                    curr_y += (
                        line_height // self.RULES_TEXT_LINE_HEIGHT_TO_GAP_RATIO
                    )  # add an extra gap for user-specified newlines
                    continue

                if line_fragments[0][0][:10] == "dice_start":
                    dice_row_toggle = True
                    dice_section_y = curr_y
                    color = line_fragments[0][0][11:]
                    dice_section = open_image(f"{DICE_SECTION_PATH}/{color}.png")
                    if dice_section is None:
                        log(f"Dice section color '{color}' not found. Using colorless...")
                        dice_section = open_image(f"{DICE_SECTION_PATH}/colorless.png")

                if align in ("center", "right", "hardright"):
                    total_line_length = 0
                    for kind, value, frag_font, _y_offset, bold in line_fragments:
                        if kind in ("text", "dice"):
                            if value:
                                total_line_length += self._get_rules_text_fragment_length(value, frag_font, bold)
                        elif kind == "symbol":
                            width, _ = self._get_symbol_size(value, frag_font, font_size)
                            total_line_length += width + self.RULES_TEXT_MANA_SYMBOL_SPACING
                    outline_padding = int(self.RULES_TEXT_OUTLINE_RELATIVE_SIZE * font_size)
                    if align == "right":
                        shift = get_right_align_shift(curr_y + line_height)
                        curr_x = self.RULES_TEXT_WIDTH - margin - total_line_length + outline_padding - shift
                    elif align == "hardright":
                        curr_x = self.RULES_TEXT_WIDTH - margin - total_line_length + outline_padding
                    else:
                        curr_x = (self.RULES_TEXT_WIDTH - total_line_length + outline_padding) // 2
                else:
                    curr_x = margin + int(self.RULES_TEXT_OUTLINE_RELATIVE_SIZE * font_size)

                for kind, value, frag_font, y_offset, bold in line_fragments:
                    if kind == "text":
                        if value:
                            draw_bolded_text(
                                (curr_x, curr_y + y_offset),
                                value,
                                frag_font,
                                bold,
                                fill=curr_font_color,
                                stroke_width=(self.RULES_TEXT_OUTLINE_RELATIVE_SIZE * font_size),
                                stroke_fill=self.RULES_TEXT_OUTLINE_COLOR,
                            )
                            curr_x += self._get_rules_text_fragment_length(value, frag_font, bold)
                    elif kind == "symbol":
                        width, _, symbol_image = self._get_symbol_metrics(value, frag_font, font_size, curr_font_color)
                        if symbol_image is not None:
                            image.alpha_composite(
                                symbol_image,
                                (
                                    int(curr_x),
                                    int(curr_y + font_cap_center - symbol_image.height / 2),
                                ),
                            )
                        else:
                            placeholder = f"[{value}]"
                            draw_bolded_text(
                                (curr_x, curr_y),
                                placeholder,
                                frag_font,
                                bold,
                                fill="red",
                                stroke_width=(self.RULES_TEXT_OUTLINE_RELATIVE_SIZE * font_size),
                                stroke_fill=self.RULES_TEXT_OUTLINE_COLOR,
                            )
                        curr_x += width + self.RULES_TEXT_MANA_SYMBOL_SPACING
                    elif kind == "indent":
                        curr_x += value
                    elif kind == "color":
                        if value == "end":
                            curr_font_color = self.RULES_TEXT_FONT_COLOR
                        else:
                            curr_font_color = value
                    elif kind == "spacing":
                        if value:
                            curr_x += self._get_rules_text_fragment_length(value, frag_font, bold)
                    elif kind == "dice":
                        if dice_section_y > -1:
                            if not dice_row_toggle:
                                ascent, descent = frag_font.getmetrics()
                                text_height = (ascent - descent + line_height) // 2
                                dice_margins = text_height // (2 * self.RULES_TEXT_LINE_HEIGHT_TO_GAP_RATIO)
                                dice_section = dice_section.resize(
                                    (
                                        self.RULES_TEXT_WIDTH - margin,
                                        curr_y - dice_section_y + dice_margins,
                                    )
                                )
                                background_image.alpha_composite(
                                    dice_section,
                                    (margin // 2, dice_section_y - 2 * dice_margins),
                                )
                                dice_row_toggle = True
                            else:
                                dice_row_toggle = False
                            dice_section_y = curr_y

                        draw_bolded_text(
                            (curr_x, curr_y),
                            value,
                            frag_font,
                            bold,
                            fill=curr_font_color,
                            stroke_width=(1 + self.RULES_TEXT_OUTLINE_RELATIVE_SIZE * font_size),
                            stroke_fill=self.RULES_TEXT_OUTLINE_COLOR,
                        )
                        curr_x += self._get_rules_text_fragment_length(value, frag_font, bold)
                        draw_bolded_text(
                            (curr_x, curr_y),
                            " | ",
                            frag_font,
                            bold,
                            fill=curr_font_color,
                            stroke_width=(self.RULES_TEXT_OUTLINE_RELATIVE_SIZE * font_size),
                            stroke_fill=self.RULES_TEXT_OUTLINE_COLOR,
                        )
                        curr_x += self._get_rules_text_fragment_length(" | ", frag_font, bold)

                curr_y += line_height

                if line_fragments[-1][0] == "dice_end":
                    if dice_section_y > -1:
                        if not dice_row_toggle:
                            last_font = line_fragments[-1][2]
                            ascent, descent = last_font.getmetrics()
                            text_height = (ascent - descent + line_height) // 2
                            dice_margins = text_height // (2 * self.RULES_TEXT_LINE_HEIGHT_TO_GAP_RATIO)
                            dice_section = dice_section.resize(
                                (
                                    self.RULES_TEXT_WIDTH - margin,
                                    curr_y - dice_section_y + text_height // 2,
                                )
                            )
                            background_image.alpha_composite(
                                dice_section,
                                (margin // 2, dice_section_y - 2 * dice_margins),
                            )
                    dice_section_y = -1

        dividing_line = (
            self.RULES_TEXT_DIVIDER.get_formatted_image(self.RULES_TEXT_WIDTH, self.RULES_TEXT_DIVIDER.image.height)
            if self.RULES_TEXT_DIVIDER is not None
            else None
        )
        for idx, lines in enumerate(rules_lines):
            if idx > 0:
                curr_y += line_height // 2
                if dividing_line is not None:
                    image.alpha_composite(
                        dividing_line,
                        (0, curr_y),
                    )
                    curr_y += dividing_line.height + line_height // 2
            draw_lines(lines)

        drop_shadow_offset = (
            int(self.RULES_TEXT_DROP_SHADOW_RELATIVE_OFFSET[0] * font_size),
            int(self.RULES_TEXT_DROP_SHADOW_RELATIVE_OFFSET[1] * font_size),
        )
        image = add_drop_shadow(image, drop_shadow_offset, self.RULES_TEXT_DROP_SHADOW_COLOR)

        self.frame_layers.append(Layer(background_image, (self.RULES_TEXT_X + offset_x, self.RULES_TEXT_Y + offset_y)))

        layers = self.text_layers if not overlay else self.overlay_layers
        layers.append(Layer(image, (self.RULES_TEXT_X + offset_x, self.RULES_TEXT_Y + offset_y)))

    def _create_power_toughness_layer(self):
        """
        Process power & toughness text into the power & toughness area and append it to `self.text_layers`.
        """

        text, directives = self._extract_directives(self.get_metadata(CARD_POWER_TOUGHNESS))
        offset_x, offset_y = self._get_directive_offset(directives)
        text = text.replace("*", "★").strip()
        if len(text) == 0 or "{skip}" in text:
            return

        overlay = False
        if "{last}" in text:
            text = text.replace("{last}", "")
            overlay = True

        segments = []
        last_end = 0
        for match in COLOR_TAG_PATTERN.finditer(text):
            r, g, b = map(int, match.groups()[:3])
            color = (r, g, b)
            segment_text = match.group(4)

            if match.start() > last_end:
                segments.append((text[last_end : match.start()], self.POWER_TOUGHNESS_FONT_COLOR))

            segments.append((segment_text, color))
            last_end = match.end()

        if last_end < len(text):
            segments.append((text[last_end:], self.POWER_TOUGHNESS_FONT_COLOR))

        power_toughness_font = load_font(self.POWER_TOUGHNESS_FONT, self.POWER_TOUGHNESS_FONT_SIZE)
        power_toughness_fallback_fonts = self._load_fallback_fonts(
            self.POWER_TOUGHNESS_FONT, self.POWER_TOUGHNESS_FONT_SIZE
        )

        total_width = int(
            sum(
                self._get_ucs_chunks_length(
                    seg_text,
                    power_toughness_font,
                    power_toughness_fallback_fonts,
                )
                for seg_text, _ in segments
            )
        )
        bounding_box = power_toughness_font.getbbox(text or " ")
        text_height = int(bounding_box[3] - bounding_box[1])

        # The P/T box only positions the text; pad the image around it so wide or outlined text isn't clipped
        padding = self.POWER_TOUGHNESS_FONT_SIZE + self.POWER_TOUGHNESS_OUTLINE_SIZE
        padding_x = padding + max(total_width - self.POWER_TOUGHNESS_WIDTH, 0)
        padding_y = padding
        image = Image.new(
            "RGBA",
            (self.POWER_TOUGHNESS_WIDTH + 2 * padding_x, self.POWER_TOUGHNESS_HEIGHT + 2 * padding_y),
            (0, 0, 0, 0),
        )
        draw = ImageDraw.Draw(image)

        x_pos = padding_x + (self.POWER_TOUGHNESS_WIDTH - total_width) // 2
        y_pos = padding_y + (self.POWER_TOUGHNESS_HEIGHT - text_height) // 2

        for seg_text, color in segments:
            self._draw_ucs_chunks(
                draw,
                (x_pos, y_pos),
                seg_text,
                power_toughness_font,
                power_toughness_fallback_fonts,
                primary_font_path=self.POWER_TOUGHNESS_FONT,
                font_size=self.POWER_TOUGHNESS_FONT_SIZE,
                fill=color,
                anchor="lt",
                stroke_width=self.POWER_TOUGHNESS_OUTLINE_SIZE,
                stroke_fill=self.POWER_TOUGHNESS_OUTLINE_COLOR,
            )
            x_pos += self._get_ucs_chunks_length(seg_text, power_toughness_font, power_toughness_fallback_fonts)

        drop_shadow_offset = (
            int(self.POWER_TOUGHNESS_DROP_SHADOW_RELATIVE_OFFSET[0] * self.POWER_TOUGHNESS_FONT_SIZE),
            int(self.POWER_TOUGHNESS_DROP_SHADOW_RELATIVE_OFFSET[1] * self.POWER_TOUGHNESS_FONT_SIZE),
        )
        image = add_drop_shadow(image, drop_shadow_offset, self.POWER_TOUGHNESS_DROP_SHADOW_COLOR)

        layers = self.text_layers if not overlay else self.overlay_layers
        layers.append(
            Layer(
                image,
                (
                    self.POWER_TOUGHNESS_X + offset_x - padding_x,
                    self.POWER_TOUGHNESS_Y + offset_y - padding_y,
                ),
            )
        )

    def _create_overlay_layers(self):
        """
        Create images from the filepaths in the overlays from `self.metadata` and append them to `self.overlay_layers`.
        """

        card_overlays = self.get_metadata(CARD_OVERLAYS)
        if len(card_overlays) == 0:
            return

        for overlay_line in card_overlays.split("\n"):
            overlay_line, directives = self._extract_directives(overlay_line)
            offset = self._get_directive_offset(directives)
            image_path = overlay_line.lower().strip()
            if len(image_path) == 0:
                continue
            overlay = open_image(f"{OVERLAYS_PATH}/{image_path}.png")
            if overlay is None:
                log(f"Could not find overlay '{image_path}'.")
                continue
            self.overlay_layers.append(Layer(overlay) if offset == (0, 0) else Layer(overlay, offset))
