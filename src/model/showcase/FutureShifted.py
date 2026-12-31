import re

from PIL import Image, ImageDraw

from constants import (
    BLACK_BRUSH,
    CARD_ARTIST,
    CARD_CREATION_DATE,
    CARD_FRAME_LAYOUT_EXTRAS,
    CARD_MANA_COST,
    CARD_POWER_TOUGHNESS,
    CARD_TYPES,
    FRAMES_PATH,
    MANA_SYMBOLS_PATH,
    SYMBOL_PLACEHOLDER_KEY,
)
from log import log
from model.Layer import Layer
from model.old.eighth.EighthEdition import EighthEdition
from model.regular.RegularCard import RegularCard
from model.Symbol import Symbol
from utils import LazyImage, add_drop_shadow, load_font

# Mana Symbols
FUTURE_SHIFTED_WHITE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/white.png")
FUTURE_SHIFTED_BLUE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/blue.png")
FUTURE_SHIFTED_BLACK_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/black.png")
FUTURE_SHIFTED_RED_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/red.png")
FUTURE_SHIFTED_GREEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/green.png")

FUTURE_SHIFTED_ZERO_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/0.png")
FUTURE_SHIFTED_ONE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/1.png")
FUTURE_SHIFTED_TWO_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/2.png")
FUTURE_SHIFTED_THREE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/3.png")
FUTURE_SHIFTED_FOUR_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/4.png")
FUTURE_SHIFTED_FIVE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/5.png")
FUTURE_SHIFTED_SIX_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/6.png")
FUTURE_SHIFTED_SEVEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/7.png")
FUTURE_SHIFTED_EIGHT_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/8.png")
FUTURE_SHIFTED_NINE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/9.png")
FUTURE_SHIFTED_TEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/10.png")
FUTURE_SHIFTED_ELEVEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/11.png")
FUTURE_SHIFTED_TWELVE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/12.png")
FUTURE_SHIFTED_THIRTEEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/13.png")
FUTURE_SHIFTED_FOURTEEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/14.png")
FUTURE_SHIFTED_FIFTEEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/15.png")
FUTURE_SHIFTED_SIXTEEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/16.png")
FUTURE_SHIFTED_SEVENTEEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/17.png")
FUTURE_SHIFTED_EIGHTEEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/18.png")
FUTURE_SHIFTED_NINETEEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/19.png")
FUTURE_SHIFTED_TWENTY_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/20.png")

FUTURE_SHIFTED_WHITE_BLUE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/hybrid/white_blue.png")
FUTURE_SHIFTED_WHITE_BLACK_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/hybrid/white_black.png")
FUTURE_SHIFTED_BLUE_BLACK_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/hybrid/blue_black.png")
FUTURE_SHIFTED_BLUE_RED_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/hybrid/blue_red.png")
FUTURE_SHIFTED_BLACK_RED_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/hybrid/black_red.png")
FUTURE_SHIFTED_BLACK_GREEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/hybrid/black_green.png")
FUTURE_SHIFTED_RED_GREEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/hybrid/red_green.png")
FUTURE_SHIFTED_RED_WHITE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/hybrid/red_white.png")
FUTURE_SHIFTED_GREEN_WHITE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/hybrid/green_white.png")
FUTURE_SHIFTED_GREEN_BLUE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/hybrid/green_blue.png")

FUTURE_SHIFTED_X_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/showcase/future/variable/x.png")

FUTURE_SHIFTED_SYMBOL_PLACEHOLDER_KEY = {
    # Mono-Colored Mana
    "w": Symbol(FUTURE_SHIFTED_WHITE_MANA),
    "u": Symbol(FUTURE_SHIFTED_BLUE_MANA),
    "b": Symbol(FUTURE_SHIFTED_BLACK_MANA),
    "r": Symbol(FUTURE_SHIFTED_RED_MANA),
    "g": Symbol(FUTURE_SHIFTED_GREEN_MANA),
    # Numbered Mana
    "0": Symbol(FUTURE_SHIFTED_ZERO_MANA),
    "1": Symbol(FUTURE_SHIFTED_ONE_MANA),
    "2": Symbol(FUTURE_SHIFTED_TWO_MANA),
    "3": Symbol(FUTURE_SHIFTED_THREE_MANA),
    "4": Symbol(FUTURE_SHIFTED_FOUR_MANA),
    "5": Symbol(FUTURE_SHIFTED_FIVE_MANA),
    "6": Symbol(FUTURE_SHIFTED_SIX_MANA),
    "7": Symbol(FUTURE_SHIFTED_SEVEN_MANA),
    "8": Symbol(FUTURE_SHIFTED_EIGHT_MANA),
    "9": Symbol(FUTURE_SHIFTED_NINE_MANA),
    "10": Symbol(FUTURE_SHIFTED_TEN_MANA),
    "11": Symbol(FUTURE_SHIFTED_ELEVEN_MANA),
    "12": Symbol(FUTURE_SHIFTED_TWELVE_MANA),
    "13": Symbol(FUTURE_SHIFTED_THIRTEEN_MANA),
    "14": Symbol(FUTURE_SHIFTED_FOURTEEN_MANA),
    "15": Symbol(FUTURE_SHIFTED_FIFTEEN_MANA),
    "16": Symbol(FUTURE_SHIFTED_SIXTEEN_MANA),
    "17": Symbol(FUTURE_SHIFTED_SEVENTEEN_MANA),
    "18": Symbol(FUTURE_SHIFTED_EIGHTEEN_MANA),
    "19": Symbol(FUTURE_SHIFTED_NINETEEN_MANA),
    "20": Symbol(FUTURE_SHIFTED_TWENTY_MANA),
    # Standard Hybrid Mana
    "w/u": Symbol(FUTURE_SHIFTED_WHITE_BLUE_MANA),
    "u/w": Symbol(FUTURE_SHIFTED_WHITE_BLUE_MANA),
    "w/b": Symbol(FUTURE_SHIFTED_WHITE_BLACK_MANA),
    "b/w": Symbol(FUTURE_SHIFTED_WHITE_BLACK_MANA),
    "u/b": Symbol(FUTURE_SHIFTED_BLUE_BLACK_MANA),
    "b/u": Symbol(FUTURE_SHIFTED_BLUE_BLACK_MANA),
    "u/r": Symbol(FUTURE_SHIFTED_BLUE_RED_MANA),
    "r/u": Symbol(FUTURE_SHIFTED_BLUE_RED_MANA),
    "b/r": Symbol(FUTURE_SHIFTED_BLACK_RED_MANA),
    "r/b": Symbol(FUTURE_SHIFTED_BLACK_RED_MANA),
    "b/g": Symbol(FUTURE_SHIFTED_BLACK_GREEN_MANA),
    "g/b": Symbol(FUTURE_SHIFTED_BLACK_GREEN_MANA),
    "r/g": Symbol(FUTURE_SHIFTED_RED_GREEN_MANA),
    "g/r": Symbol(FUTURE_SHIFTED_RED_GREEN_MANA),
    "r/w": Symbol(FUTURE_SHIFTED_RED_WHITE_MANA),
    "w/r": Symbol(FUTURE_SHIFTED_RED_WHITE_MANA),
    "g/w": Symbol(FUTURE_SHIFTED_GREEN_WHITE_MANA),
    "w/g": Symbol(FUTURE_SHIFTED_GREEN_WHITE_MANA),
    "g/u": Symbol(FUTURE_SHIFTED_GREEN_BLUE_MANA),
    "u/g": Symbol(FUTURE_SHIFTED_GREEN_BLUE_MANA),
    # Variable Mana
    "x": Symbol(FUTURE_SHIFTED_X_MANA),
}

# Type Icons
FUTURE_SHIFTED_TYPE_ICON_KEY = {
    "artifact": Symbol(LazyImage(f"{FRAMES_PATH}/showcase/future/type_icon/artifact.png")),
    "creature": Symbol(LazyImage(f"{FRAMES_PATH}/showcase/future/type_icon/creature.png")),
    "enchantment": Symbol(LazyImage(f"{FRAMES_PATH}/showcase/future/type_icon/enchantment.png")),
    "instant": Symbol(LazyImage(f"{FRAMES_PATH}/showcase/future/type_icon/instant.png")),
    "land": Symbol(LazyImage(f"{FRAMES_PATH}/showcase/future/type_icon/land.png")),
    "planeswalker": Symbol(LazyImage(f"{FRAMES_PATH}/showcase/future/type_icon/planeswalker.png")),
    "sorcery": Symbol(LazyImage(f"{FRAMES_PATH}/showcase/future/type_icon/sorcery.png")),
    "multitype": Symbol(LazyImage(f"{FRAMES_PATH}/showcase/future/type_icon/multitype.png")),
}


class FutureShifted(EighthEdition):
    """
    A layered image representing a card with a future shifted showcase frame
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

    # Symbols
    RULES_TEXT_DIVIDER = None

    def __init__(
        self,
        metadata: dict[str, str | list[RegularCard]] = None,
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
        self.TITLE_BOX_X = 121
        self.TITLE_BOX_Y = 141
        self.TITLE_BOX_WIDTH = 1759
        self.TITLE_BOX_HEIGHT = 153

        # Mana Cost
        self.MANA_COST_SYMBOL_SIZE = 161
        self.MANA_COST_SYMBOL_X = {
            1: 247,
            2: 165,
            3: 125,
            4: 125,
            5: 159,
            6: 287,
        }
        self.MANA_COST_SYMBOL_Y = {
            1: 379,
            2: 561,
            3: 761,
            4: 965,
            5: 1183,
            6: 1387,
        }

        # Title Text
        self.TITLE_X = 355
        self.TITLE_BOTTOM_Y = 305
        self.TITLE_MAX_FONT_SIZE = 125
        self.TITLE_WIDTH = 1474
        self.TITLE_FONT_COLOR = (
            (255, 255, 255)
            if "white" not in self.get_metadata(CARD_FRAME_LAYOUT_EXTRAS, [])
            and "light" not in self.get_metadata(CARD_FRAME_LAYOUT_EXTRAS, [])
            else (0, 0, 0)
        )

        # Type Box
        self.TYPE_BOX_Y = 1591
        self.TYPE_BOX_HEIGHT = 153

        # Type Text
        self.TYPE_X = 244 if "pip" not in self.get_metadata(CARD_FRAME_LAYOUT_EXTRAS, []) else 339
        self.TYPE_BOTTOM_Y = 1724
        self.TYPE_WIDTH = 1493 if "pip" not in self.get_metadata(CARD_FRAME_LAYOUT_EXTRAS, []) else 1398
        self.TYPE_FONT_COLOR = (
            (255, 255, 255)
            if "white" not in self.get_metadata(CARD_FRAME_LAYOUT_EXTRAS, [])
            and "light" not in self.get_metadata(CARD_FRAME_LAYOUT_EXTRAS, [])
            else (0, 0, 0)
        )

        # Rules Text Box
        self.RULES_BOX_X = 150
        self.RULES_BOX_Y = 1762
        self.RULES_BOX_WIDTH = 1713
        self.RULES_BOX_HEIGHT = 750

        # Rules Text
        self.RULES_TEXT_X = 180
        self.RULES_TEXT_WIDTH = 1655
        self.RULES_TEXT_HEIGHT = 764

        # Power & Toughness Text
        self.POWER_TOUGHNESS_X = 1533
        self.POWER_TOUGHNESS_Y = 2500
        self.POWER_TOUGHNESS_WIDTH = 324
        self.POWER_TOUGHNESS_HEIGHT = 172
        self.POWER_TOUGHNESS_FONT_COLOR = (
            (255, 255, 255)
            if "white" not in self.get_metadata(CARD_FRAME_LAYOUT_EXTRAS, [])
            and "light" not in self.get_metadata(CARD_FRAME_LAYOUT_EXTRAS, [])
            else (0, 0, 0)
        )

        # Set / Rarity Symbol
        self.SET_SYMBOL_X = 1788
        self.SET_SYMBOL_Y = 1628
        self.SET_SYMBOL_WIDTH = 94

        # Footer
        # All RELATIVE values assume 0 degree rotation, the way the text would be read
        # This means width, height, tab length, etc. but NOT x or y coordinates
        self.FOOTER_Y = 2552
        self.FOOTER_WIDTH = 1673 if len(self.get_metadata(CARD_POWER_TOUGHNESS)) == 0 else 1339
        self.FOOTER_FONT_COLOR = (
            (255, 255, 255)
            if "white" not in self.get_metadata(CARD_FRAME_LAYOUT_EXTRAS, [])
            and "light" not in self.get_metadata(CARD_FRAME_LAYOUT_EXTRAS, [])
            else (0, 0, 0)
        )

        # Type Icon
        self.TYPE_ICON_X = 137
        self.TYPE_ICON_Y = 135
        self.TYPE_ICON_SIZE = 79
        self.TYPE_ICON_COLOR = (
            (255, 255, 255)
            if "white" not in self.get_metadata(CARD_FRAME_LAYOUT_EXTRAS, [])
            and "light" not in self.get_metadata(CARD_FRAME_LAYOUT_EXTRAS, [])
            else (0, 0, 0)
        )

    def create_layers(
        self,
        create_art_layer: bool = True,
        create_frame_layers: bool = True,
        create_type_icon_layer: bool = True,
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

        create_type_icon_layer: bool, default: True
            Whether to put the future shifted card's type icon in the top left or not.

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

        if create_type_icon_layer:
            self._create_type_icon_layer()

    def _create_type_icon_layer(self):
        """
        Process the type icon for the top left of the future shifted frame, and append it to `self.frame_layers`.
        """

        card_type = self.get_metadata(CARD_TYPES).lower()
        type_icon = FUTURE_SHIFTED_TYPE_ICON_KEY.get(card_type, FUTURE_SHIFTED_TYPE_ICON_KEY["multitype"])
        scale = self.TYPE_ICON_SIZE / type_icon.image.height

        type_icon_image = type_icon.get_formatted_image(type_icon.image.width * scale, type_icon.image.height * scale)

        alpha = type_icon_image.getchannel("A")
        solid = Image.new("RGBA", type_icon_image.size, self.TYPE_ICON_COLOR)
        recolored_type_icon_image = Image.new("RGBA", type_icon_image.size)
        recolored_type_icon_image.paste(solid, mask=alpha)

        self.frame_layers.append(
            Layer(
                recolored_type_icon_image,
                (self.TYPE_ICON_X, self.TYPE_ICON_Y),
            )
        )

    def _create_mana_cost_layer(self):
        """
        Process MTG mana cost into the spots on the future shifted frame, exchanging
        mana placeholders for symbols, and append it to `self.text_layers`.
        """

        text = self.get_metadata(CARD_MANA_COST)
        if len(text) == 0 or "{skip}" in text:
            return

        text = self._preprocess_mana_cost_text(text)
        text = re.sub(r"{+|}+", " ", text)
        text = re.sub(r"\s+", " ", text)
        text = text.strip()

        image = Image.new("RGBA", (self.CARD_WIDTH, self.CARD_HEIGHT), (0, 0, 0, 0))

        num = 1
        sentinel = self._MANA_COST_TEXT_SENTINEL
        for sym in text.split(" "):
            if num > 6:
                log("Future shifted frames can only support up to six mana cost symbols. Skipping '{sym}'...")

            if sym.startswith(sentinel):
                log(f"Future shifted frames do not support text tokens in mana cost; skipping '{sym[len(sentinel):]}'.")
                continue

            symbol = FUTURE_SHIFTED_SYMBOL_PLACEHOLDER_KEY.get(sym.strip().lower(), None)
            if symbol is None:
                log(
                    f"Unknown placeholder for future shifted card: '{{{sym.strip().lower()}}}'. Using regular symbol..."
                )
                symbol = SYMBOL_PLACEHOLDER_KEY.get(sym.strip().lower(), None)
                if symbol is None:
                    log(f"STILL unknown placeholder: '{{{sym.strip().lower()}}}'.")
                    continue

            scale = self.MANA_COST_SYMBOL_SIZE / symbol.image.height
            width = int(symbol.image.width * scale)
            height = int(symbol.image.height * scale)
            symbol_image = symbol.get_formatted_image(width, height, ignore_size_ratio=True)

            x_location = self.MANA_COST_SYMBOL_X.get(num, 0)
            y_location = self.MANA_COST_SYMBOL_Y.get(num, 0)

            image.alpha_composite(symbol_image, (x_location, y_location))

            num += 1

        self.text_layers.append(Layer(image, (0, 0)))

    def _create_footer_layer(self):
        """
        Draw "<artist> <brush icon>", right-justified, followed on the line below by the
        card's creation date, also right-justified. Everything is drawn white with a drop shadow.
        """

        artist = self.get_metadata(CARD_ARTIST)
        creation_date = self.get_metadata(CARD_CREATION_DATE)

        footer_font = load_font(self.FOOTER_FONT, self.FOOTER_FONT_SIZE)
        footer_fallback_fonts = self._load_fallback_fonts(self.FOOTER_FONT, self.FOOTER_FONT_SIZE)

        creation_date_font = load_font(self.LEGAL_FONT, self.CREATION_DATE_FOOTER_FONT_SIZE)
        creation_date_fallback_fonts = self._load_fallback_fonts(self.LEGAL_FONT, self.CREATION_DATE_FOOTER_FONT_SIZE)

        ascent, descent = footer_font.getmetrics()
        line_height = ascent + descent
        gap = line_height + line_height // self.FOOTER_LINE_HEIGHT_TO_GAP_RATIO

        image = Image.new("RGBA", (self.FOOTER_WIDTH, self.FOOTER_HEIGHT), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)

        brush_scale = self.BLACK_BRUSH_WIDTH / BLACK_BRUSH.image.height
        brush_width = self.BLACK_BRUSH_WIDTH
        brush_height = int(BLACK_BRUSH.image.height * brush_scale)
        brush_image = BLACK_BRUSH.get_formatted_image(brush_width, brush_height, self.FOOTER_FONT_OUTLINE_SIZE)
        tinted_brush_image = Image.new("RGBA", brush_image.size, self.FOOTER_FONT_COLOR)
        tinted_brush_image.putalpha(brush_image.getchannel("A"))

        if len(artist) > 0:
            artist_width = self._get_ucs_chunks_length(artist, footer_font, footer_fallback_fonts)
            line_width = brush_image.width + self.FOOTER_ARTIST_GAP_LENGTH + artist_width
            line_x = self.FOOTER_WIDTH - self.FOOTER_FONT_OUTLINE_SIZE - line_width

            image.alpha_composite(tinted_brush_image, (line_x, self.FOOTER_FONT_OUTLINE_SIZE - 52))
            self._draw_ucs_chunks(
                draw,
                (
                    line_x + brush_image.width + self.FOOTER_ARTIST_GAP_LENGTH,
                    self.FOOTER_FONT_OUTLINE_SIZE,
                ),
                artist,
                footer_font,
                footer_fallback_fonts,
                primary_font_path=self.FOOTER_FONT,
                font_size=self.FOOTER_FONT_SIZE,
                fill=self.FOOTER_FONT_COLOR,
                stroke_width=self.FOOTER_FONT_OUTLINE_SIZE,
                stroke_fill="black",
            )

        image = add_drop_shadow(image, (1, 1), (0, 0, 0))
        draw = ImageDraw.Draw(image)

        if len(creation_date) > 0:
            creation_date_width = self._get_ucs_chunks_length(
                creation_date, creation_date_font, creation_date_fallback_fonts
            )
            self._draw_ucs_chunks(
                draw,
                (
                    self.FOOTER_WIDTH - self.FOOTER_FONT_OUTLINE_SIZE - creation_date_width,
                    self.FOOTER_FONT_OUTLINE_SIZE + gap,
                ),
                creation_date,
                creation_date_font,
                creation_date_fallback_fonts,
                primary_font_path=self.LEGAL_FONT,
                font_size=self.CREATION_DATE_FOOTER_FONT_SIZE,
                fill=self.FOOTER_FONT_COLOR,
                stroke_width=self.FOOTER_FONT_OUTLINE_SIZE,
                stroke_fill="black",
            )

        self.text_layers.append(Layer(image, (self.FOOTER_X, self.FOOTER_Y)))
