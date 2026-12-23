import re

from PIL import Image

from model.Symbol import Symbol
from utils import open_image

################
# Command Line #
################

ACTIONS = ["render", "tile", "art-extract", "art-audit"]


##########################
# CSV / SPREADSHEET INFO #
##########################

# Which columns in the spreadsheet correspond to which attribute
CARD_TITLE = "Title"
CARD_MANA_COST = "Mana Cost"
CARD_RULES_TEXT = "Rules Text"
CARD_SUPERTYPES = "Supertype(s)"
CARD_TYPES = "Type(s)"
CARD_SUBTYPES = "Subtype(s)"
CARD_POWER_TOUGHNESS = "Power/Toughness"

CARD_FRAMES = "Frame(s)"
CARD_FRAME_LAYOUT = "Frame Layout"
CARD_RARITY = "Rarity"
CARD_WATERMARK = "Watermark"
CARD_WATERMARK_COLOR = "Watermark Color(s)"
CARD_CATEGORY = "Category"
CARD_CREATION_DATE = "Creation Date"
CARD_SET = "Set"
CARD_LANGUAGE = "Language"
CARD_ARTIST = "Artist"
CARD_ADD_TOTAL_TO_FOOTER = "Add Total to Footer?"

CARD_ADDITIONAL_TITLES = "Additional Title(s)"
CARD_DESCRIPTOR = "Descriptor"
CARD_ORDERER = "Orderer"
CARD_TRANSFORM_HINT = "Transform Hint"
CARD_FRONTSIDE = "Transform Frontside"
CARD_ORIGINAL = "Original"
CARD_SPELLBOOKS = "Spellbook(s)"

CARD_OVERLAYS = "Overlay(s)"

# Not in Spreadsheet (Added at Runtime)
CARD_INDEX = "Index"
CARD_BACKSIDES = "Transform Backsides"
CARD_FRAME_LAYOUT_EXTRAS = "Frame Layout Extras"
CARD_FOOTER_LARGEST_INDEX = "Footer Largest Index"
CARD_SPELLBOOK = "Spellbook"
CARD_ALL_SETS = "All Sets"
# Card keys whose art to use, in order, when a card has no art of its own (an alternate's original, a
# backside's frontside, and so on up the chain)
CARD_ART_FALLBACKS = "Art Fallbacks"

# Columns a spreadsheet file/tab must have to be treated as card data (see
# read_rows_from_csv/read_rows_from_xlsx in main.py)
REQUIRED_COLUMNS = {
    CARD_TITLE,
    CARD_MANA_COST,
    CARD_RULES_TEXT,
    CARD_SUPERTYPES,
    CARD_TYPES,
    CARD_SUBTYPES,
    CARD_POWER_TOUGHNESS,
    CARD_FRAMES,
    CARD_FRAME_LAYOUT,
    CARD_RARITY,
    CARD_WATERMARK,
    CARD_WATERMARK_COLOR,
    CARD_CATEGORY,
    CARD_CREATION_DATE,
    CARD_SET,
    CARD_LANGUAGE,
    CARD_ARTIST,
    CARD_ADD_TOTAL_TO_FOOTER,
    CARD_ADDITIONAL_TITLES,
    CARD_DESCRIPTOR,
    CARD_ORDERER,
    CARD_TRANSFORM_HINT,
    CARD_FRONTSIDE,
    CARD_ORIGINAL,
    CARD_SPELLBOOKS,
    CARD_OVERLAYS,
}

##################
# FILE LOCATIONS #
##################

# Input & Output locations
INPUT_SPREADSHEETS_PATH = "spreadsheets"
OUTPUT_CARDS_PATH = "processed_cards"
OUTPUT_TILES_PATH = "processed_tiles"

GOOGLE_CREDENTIALS_PATH = "credentials/google_service_account.json"

SETTINGS_PATH = "settings.json"

INPUT_CARDS_PATH = "existing_cards"
OUTPUT_ART_PATH = "extracted_art"

INPUT_ART_PATH = "images/art"

# Image Locations
FRAMES_PATH = "images/frames"
MANA_SYMBOLS_PATH = "images/mana_symbols"
WATERMARKS_PATH = "images/collector_info/watermarks"
SET_SYMBOLS_PATH = "images/collector_info/set_symbols"
OVERLAYS_PATH = "images/art/overlay"
DICE_SECTION_PATH = "images/other/dice_section"

# The (width, height) of each frame directory under FRAMES_PATH. A key may also name a single frame file
# (path without ".png"), for a stray file whose size differs from the rest of its directory.
FRAME_DIRECTORY_BASE_SIZES: dict[str, tuple[int, int]] = {
    "": (2010, 2814),
    # Top-level small frames
    "adventure": (1500, 2100),
    "adventure/enchantment": (2010, 2814),
    "aftermath": (1500, 2100),
    "attraction": (1500, 2100),
    "cardback": (1500, 2100),
    "colorshifted": (1500, 2100),
    "conspiracy": (1500, 2100),
    "dungeon": (1500, 2100),
    "flip": (1500, 2100),
    "leveler": (1500, 2100),
    "mutate": (1500, 2100),
    "old": (1500, 2100),
    "old/8th": (2010, 2814),
    "planeswalker": (1500, 2100),
    "prototype": (1500, 2100),
    "pycok": (1500, 2100),
    "san_diego_comic_con_2015": (1500, 2100),
    "the_list": (1500, 2100),
    "token": (1500, 2100),
    "vanguard": (1500, 2100),
    # Top-level landscape frames
    "battle": (2814, 2010),
    "room": (2814, 2010),
    "split": (2100, 1500),
    "planechase": (2706, 1888),
    # Modal
    "modal/snow/old": (1500, 2100),
    # Regular
    "regular/transform/back/meld": (2814, 2010),
    # Saga
    "saga/old": (2010, 2814),
    "saga/old/banner_stripe": (1500, 2100),
    "saga/old/chapter": (1500, 2100),
    "saga/old/divider": (1500, 2100),
    "saga/old/holo": (1500, 2100),
    "saga/creature/old": (1500, 2100),
    "saga/creature/old/transform": (2010, 2814),
    "saga/transform": (1500, 2100),
    # TODO: saga/ub/mask/{banner,banner_right,border,frame,pinline,text,text_right,title,type}.png
    # are 1500x2100 when the rest are 2010x2814
    "seventh/regular": (1500, 2100),
    # TODO: seventh/regular/colorless/1.png is 2010x2814 when the others are 1500x2100
    "seventh/textless": (1500, 2100),
    # The One Set
    "the_one_set": (1500, 2100),
    "the_one_set/poker": (2010, 2814),
    "the_one_set/showcase/tv_news": (2100, 1500),
    "the_one_set/showcase/chat": (2010, 2814),
    "the_one_set/showcase/lorcana": (2010, 2814),
    "the_one_set/showcase/slay_the_spire": (2010, 2814),
    "the_one_set/showcase/transparent": (2010, 2814),
    # Custom
    "custom/celid": (1500, 2100),
    # TODO: custom/circuit/white.png is a stray 2010x2814 file
    "custom/circuit": (1500, 2100),
    "custom/classic_shifted": (1500, 2100),
    "custom/classic_shifted/nickname": (2010, 2814),
    "custom/deck_cover": (1500, 2100),
    "custom/dual_lands": (1500, 2100),
    "custom/feuer_ameise": (1500, 2100),
    "custom/feuer_ameise/ixalan": (3000, 4200),
    "custom/m15_eighth": (1500, 2100),
    "custom/m15_eighth/modal": (2010, 2814),
    "custom/m15_eighth/token": (2010, 2814),
    "custom/m15_eighth/transform": (2010, 2814),
    "custom/m15_eighth/universes_beyond/extended": (2010, 2814),
    "custom/magrao": (1500, 2100),
    "custom/neon": (1500, 2100),
    "custom/pokemon": (1500, 2100),
    "custom/simple_invention": (1500, 2100),
    "custom/tapped": (2100, 1500),
    # Showcase
    "showcase/amonkhet_invocation": (1500, 2100),
    "showcase/art_deco": (1500, 2100),
    # TODO: showcase/borderless/mask_no_border.png is a stray 2010x2814 file
    "showcase/borderless": (1500, 2100),
    "showcase/clear_textbox": (2010, 2814),
    "showcase/commander_legends": (1500, 2100),
    "showcase/crystal": (1500, 2100),
    "showcase/dnd": (1500, 2100),
    "showcase/dnd/module": (2010, 2814),
    "showcase/draconic": (2010, 2814),
    "showcase/draconic/adventure_box": (1500, 2100),
    "showcase/dragonstorm": (1500, 2100),
    "showcase/equinox": (1500, 2100),
    "showcase/etched": (1500, 2100),
    "showcase/expedition": (1500, 2100),
    "showcase/extended": (2010, 2814),
    "showcase/extended/planeswalker": (1500, 2100),
    "showcase/extended/short": (1500, 2100),
    "showcase/extended/snow": (1500, 2100),
    "showcase/fang": (1500, 2100),
    "showcase/fnm": (1500, 2100),
    "showcase/full_art_basic": (1500, 2100),
    "showcase/full_text": (1500, 2100),
    "showcase/full_text/power_toughness": (2010, 2814),
    "showcase/future": (1500, 2100),
    "showcase/ghostfire": (4250, 5950),
    "showcase/gilded": (1500, 2100),
    "showcase/ikoria": (1500, 2100),
    # TODO: showcase/ikoria/short/mask/{bottom,left,right,top}.png are stray 1500x2100 files
    "showcase/ikoria/short/mask": (2010, 2814),
    "showcase/invention": (1500, 2100),
    "showcase/invention/colored": (2010, 2814),
    "showcase/invention/power_toughness": (2010, 2814),
    "showcase/ixalan": (1500, 2100),
    "showcase/ixalan/legends": (2010, 2814),
    "showcase/japan": (1500, 2100),
    "showcase/japan/nickname": (2010, 2814),
    "showcase/kaldheim": (1500, 2100),
    "showcase/lotr": (1500, 2100),
    "showcase/lotr/scroll": (2010, 2814),
    "showcase/lotr/saga": (2010, 2814),
    "showcase/textless": (1500, 2100),
    "showcase/modern_horizons_2/legendary_crown": (3000, 4200),
    # TODO: showcase/mystical_archive/red.png is a stray 2693x3770 file (1.34x too big)
    "showcase/neon_dynasty": (1500, 2100),
    "showcase/ninja": (1500, 2100),
    "showcase/oilslick": (1500, 2100),
    "showcase/playtest": (1500, 2100),
    "showcase/praetors": (1500, 2100),
    "showcase/promo": (1500, 2100),
    # TODO: showcase/promo/enchantment/{colorless,land,vehicle}.png are stray 1500x2100 files
    "showcase/promo/enchantment": (2010, 2814),
    "showcase/promo/legendary_crown/colorless": (2010, 2814),
    "showcase/ravnica": (1500, 2100),
    "showcase/samurai": (1500, 2100),
    "showcase/signature_spellbook": (1500, 2100),
    "showcase/skyscraper": (1500, 2100),
    "showcase/stained_glass": (1500, 2100),
    "showcase/storybook": (1500, 2100),
    "showcase/storybook/multiverse_legends/adventure": (2010, 2814),
    "showcase/storybook/multiverse_legends/legendary_crown": (2010, 2814),
    "showcase/tardis": (1500, 2100),
    "showcase/textless_2022": (1500, 2100),
    "showcase/textless_basics": (1500, 2100),
    "showcase/textless_generic": (1500, 2100),
    "showcase/textless_snow_basics": (1500, 2100),
    "showcase/textless_zendikar": (1500, 2100),
    "showcase/token": (1500, 2100),
    "showcase/unhinged": (1500, 2100),
    "showcase/unstable": (1500, 2100),
    "showcase/zendikar": (1500, 2100),
}


def get_frame_base_size(frame_path: str) -> tuple[int, int]:
    """
    Resolve the (width, height) a frame image at the given path was authored at, by finding the
    longest matching key in `FRAME_DIRECTORY_BASE_SIZES`: either a directory prefix of the path, or
    the full path itself (for a single file whose size differs from its directory).

    Parameters
    ----------
    frame_path: str
        A frame path relative to `FRAMES_PATH`, without a leading slash or trailing ".png"
        (e.g. "leveler/red", "the_one_set/showcase/poker/base").

    Returns
    -------
    tuple[int, int]
        The (width, height) that frame directory's images were authored at.
    """

    frame_dir = frame_path.rsplit("/", 1)[0] if "/" in frame_path else ""

    best_prefix = ""
    best_size = FRAME_DIRECTORY_BASE_SIZES[""]
    for prefix, size in FRAME_DIRECTORY_BASE_SIZES.items():
        if prefix not in ("", frame_dir, frame_path) and not frame_dir.startswith(f"{prefix}/"):
            continue
        if len(prefix) >= len(best_prefix):
            best_prefix = prefix
            best_size = size

    return best_size


# Standard Fonts
BELEREN_BOLD = "fonts/beleren/beleren_bold.ttf"
BELEREN_BOLD_SMALL_CAPS = "fonts/beleren/beleren_bold_smallcaps.ttf"

COPPERPLATE_GOTHIC_BOLD = "fonts/copperplate_gothic/copperplate_gothic_bold.ttf"

GILL_SANS = "fonts/gill_sans/gill_sans.ttf"
GILL_SANS_BOLD = "fonts/gill_sans/gill_sans_bold.ttf"
GILL_SANS_ITALICS = "fonts/gill_sans/gill_sans_italics.ttf"
GILL_SANS_BOLD_ITALICS = "fonts/gill_sans/gill_sans_bold_italics.ttf"

GOTHAM_BOLD = "fonts/gotham/gotham_bold.ttf"

GOUDY_MEDIEVAL = "fonts/goudy_medieval/goudy_medieval.ttf"

MATRIX = "fonts/matrix/matrix.ttf"
MATRIX_BOLD = "fonts/matrix/matrix_bold.ttf"
MATRIX_BOLD_SMALL_CAPS = "fonts/matrix/matrix_bold_small_caps.ttf"

MPLANTIN = "fonts/mplantin/mplantin.ttf"
MPLANTIN_BOLD = "fonts/mplantin/mplantin_bold.ttf"
MPLANTIN_ITALICS = "fonts/mplantin/mplantin_italics.ttf"

# Non-Standard/Showcase Fonts
ARIAL_BLACK = "fonts/arial_black/arial_black.ttf"

BITTER_ITALICS = "fonts/bitter/bitter_medium_italics.ttf"

BURNING_REVELATIONS = "fonts/burning_revelations/burning_revelations.ttf"

BARLOW = "fonts/barlow/barlow.ttf"
BARLOW_BOLD = "fonts/barlow/barlow_bold.ttf"
BARLOW_ITALICS = "fonts/barlow/barlow_italics.ttf"

CABIN_CONDENSED = "fonts/cabin/cabin_condensed.ttf"
CABIN_CONDENSED_BOLD = "fonts/cabin/cabin_condensed_bold.ttf"
CABIN_CONDENSED_ITALICS = "fonts/cabin/cabin_condensed_italics.ttf"
CABIN_CONDENSED_BOLD_ITALICS = "fonts/cabin/cabin_condensed_bold_italics.ttf"

DAVISON_AMERICANA = "fonts/davison_americana/davison_americana.ttf"

DECOUR_CONDENSED = "fonts/decour/decour_condensed.ttf"
DECOUR_CONDENSED_ITALICS = "fonts/decour/decour_condensed_italics.ttf"

DF_MARU_GOTHIC = "fonts/df_maru_gothic/df_maru_gothic.ttf"

ETHNOCENTRIC_ITALICS = "fonts/ethnocentric/ethnocentric_italics.ttf"

HELVETICA_NEUE_MEDIUM = "fonts/helvetica_neue/helvetica_neue_medium.ttf"
HELVETICA_NEUE_ITALICS = "fonts/helvetica_neue/helvetica_neue_italics.ttf"
HELVETICA_NEUE_BOLD = "fonts/helvetica_neue/helvetica_neue_bold.ttf"

KLEE_ONE = "fonts/klee_one/klee_one.ttf"
KLEE_ONE_SEMI_BOLD = "fonts/klee_one/klee_one_semi_bold.ttf"

KREON = "fonts/kreon/kreon.ttf"
KREON_BOLD = "fonts/kreon/kreon_bold.ttf"

LATO = "fonts/lato/lato.ttf"
LATO_BOLD = "fonts/lato/lato_bold.ttf"
LATO_ITALICS = "fonts/lato/lato_italics.ttf"

MAXIMILIEN_REGULAR = "fonts/maximilien_regular/maximilien_regular.ttf"

NEO_SANS = "fonts/neo_sans/neo_sans.ttf"
NEO_SANS_ITALICS = "fonts/neo_sans/neo_sans_italics.ttf"

NEUE_KABEL = "fonts/neue_kabel/neue_kabel.ttf"
NEUE_KABEL_ITALICS = "fonts/neue_kabel/neue_kabel_italics.ttf"

NOTO_SANS = "fonts/noto/noto_sans.ttf"
NOTO_SANS_ITALIC = "fonts/noto/noto_sans_italic.ttf"
NOTO_SANS_MATH = "fonts/noto/noto_sans_math.ttf"
NOTO_SANS_SYMBOLS = "fonts/noto/noto_sans_symbols.ttf"
NOTO_SANS_SYMBOLS_2 = "fonts/noto/noto_sans_symbols_2.ttf"
NOTO_SANS_JP = "fonts/noto/noto_sans_jp.ttf"
NOTO_SANS_KR = "fonts/noto/noto_sans_kr.ttf"
NOTO_SANS_SC = "fonts/noto/noto_sans_sc.ttf"
NOTO_SANS_TC = "fonts/noto/noto_sans_tc.ttf"
NOTO_SANS_ARABIC = "fonts/noto/noto_sans_arabic.ttf"
NOTO_SANS_HEBREW = "fonts/noto/noto_sans_hebrew.ttf"
NOTO_SANS_DEVANAGARI = "fonts/noto/noto_sans_devanagari.ttf"
NOTO_SANS_THAI = "fonts/noto/noto_sans_thai.ttf"
NOTO_SANS_TAMIL = "fonts/noto/noto_sans_tamil.ttf"
NOTO_SANS_BENGALI = "fonts/noto/noto_sans_bengali.ttf"
NOTO_EMOJI = "fonts/noto/noto_emoji.ttf"

NUD_MOTOYA_EX_APORO = "fonts/nud_motoya_ex_aporo/nud_motoya_ex_aporo.ttf"

OCR_A = "fonts/ocr_a/ocr_a.ttf"

OFFICINA_SERIF_BLACK = "fonts/officina/officina_serif_black.ttf"

PIXEL = "fonts/pixel/pixel_regular.ttf"

SALOON_GIRL = "fonts/saloon_girl/saloon_girl.ttf"

SOUVENIR_BOLD = "fonts/souvenir/souvenir_bold.otf"
SOUVENIR_MEDIUM = "fonts/souvenir/souvenir_medium.otf"

TIMES_NEW_ROMAN = "fonts/times_new_roman/times_new_roman.ttf"

VERAMONO = "fonts/veramono/veramono.ttf"
VERAMONO_BOLD = "fonts/veramono/veramono_bold.ttf"
VERAMONO_ITALICS = "fonts/veramono/veramono_italics.ttf"


###########################
# FORMATTING & DIMENSIONS #
###########################

# Tiling
CARD_TILE_WIDTH = 1500
CARD_TILE_HEIGHT = 2100
MAX_TILING_WIDTH = 10000
MAX_TILING_HEIGHT = 10000

# Card Art
ART_WIDTH = {
    "regular": 1270,
    "class": 633,
    "saga": 633,
}
ART_HEIGHT = {
    "regular": 929,
    "class": 1522,
    "saga": 1522,
}
ART_X = {
    "regular": 115,
    "class": 115,
    "saga": 752,
}
ART_Y = {
    "regular": 237,
    "class": 237,
    "saga": 237,
}

# Mana Symbols
HYBRID_MANA_SYMBOL_SIZE_MULT = 1.25

# Watermark
WATERMARK_COLORS = {
    # regular
    "white": (183, 157, 88),
    "blue": (140, 172, 197),
    "black": (94, 94, 94),
    "red": (198, 109, 57),
    "green": (89, 140, 82),
    "gold": (202, 179, 77),
    "multicolor": (202, 179, 77),
    "artifact": (100, 125, 134),
    "colorless": (100, 125, 134),
    "land": (94, 84, 72),
    # pycok
    "purple": (100, 32, 156),
    "yellow": (242, 181, 40),
    "cyan": (38, 185, 179),
    "orange": (226, 110, 21),
    "pink": (228, 143, 175),
    "edifice": (61, 40, 23),
    # the one set
    "triangle": (181, 108, 236),
}

# Rarity to Initial (For Footer)
RARITY_TO_INITIAL = {
    "common": "C",
    "uncommon": "U",
    "rare": "R",
    "mythic": "M",
    "land": "L",
    "lato": "O",
    "token": "T",
}

# Card Frame Layout Extras
FRAME_LAYOUT_EXTRAS_LIST = (
    r" pip",
    r"pip ",
    r" white",
    r"white ",
    r" light",
    r"light ",
    r" black",
    r"black ",
    r" dark",
    r"dark ",
    r" vehicle",
    r"vehicle ",
    r"rotate[+-]?(?:\d+(?:\.\d+)?|\.\d+) ",
    r" rotate[+-]?(?:\d+(?:\.\d+)?|\.\d+)",
    # Expanded Dungeon position suffixes (e.g. "Expanded Dungeon Top Title Left"), one pair per
    # images/frames/dungeon/expanded/{top,middle,bottom}/... path that exists.
    r" top title closed",
    r"top title closed ",
    r" top title left",
    r"top title left ",
    r" top title middle",
    r"top title middle ",
    r" top title right",
    r"top title right ",
    r" top left",
    r"top left ",
    r" top middle",
    r"top middle ",
    r" top right",
    r"top right ",
    r" middle closed",
    r"middle closed ",
    r" middle left",
    r"middle left ",
    r" middle middle",
    r"middle middle ",
    r" middle right",
    r"middle right ",
    r" bottom closed",
    r"bottom closed ",
    r" bottom left",
    r"bottom left ",
    r" bottom middle",
    r"bottom middle ",
    r" bottom right",
    r"bottom right ",
    # Global Dungeon tokens (e.g. "Global Dungeon 2x3", "Global Dungeon Part Titleless"): the
    # RxC card-grid size (primary only), the "part" role marker, and the title override.
    r" \d+\s*x\s*\d+",
    r"\d+\s*x\s*\d+ ",
    r" part",
    r"part ",
    r" titleless",
    r"titleless ",
    r" title",
    r"title ",
)

# Splitter for Coloring Text
COLOR_TAG_PATTERN = re.compile(r"\{color\((\d+),(\d+),(\d+)\)\}(.*?)\{\/color\}", flags=re.DOTALL)
COLOR_TAG_PATTERN_NO_BRACES = re.compile(r"color\((\d+),(\d+),(\d+)\)", flags=re.DOTALL)

# Recognized "{name : value}" directives that can follow frame paths or be inside text cells
DIRECTIVE_PATTERN = re.compile(r"\{\s*(offset|symbol)\s*:\s*([^{}]*?)\s*\}", re.IGNORECASE)

# Accepts "(x, y)", "x, y", "( x , y )", negatives, etc.
OFFSET_VALUE_PATTERN = re.compile(r"^\(?\s*([+-]?\d+)\s*[,;]\s*([+-]?\d+)\s*\)?$")


##########
# IMAGES #
##########

# Mono-Colored Mana
WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/white.png")
BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/blue.png")
BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/black.png")
RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/red.png")
GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/green.png")
COLORLESS_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/colorless.png")

# Mono-Colored Mana (PYCOK)
PURPLE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/pycok/purple.png")
YELLOW_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/pycok/yellow.png")
CYAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/pycok/cyan.png")
ORANGE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/pycok/orange.png")
PINK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/pycok/pink.png")

# Numbered Mana
ZERO_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/0.png")
ONE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/1.png")
TWO_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/2.png")
THREE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/3.png")
FOUR_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/4.png")
FIVE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/5.png")
SIX_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/6.png")
SEVEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/7.png")
EIGHT_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/8.png")
NINE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/9.png")
TEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/10.png")
ELEVEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/11.png")
TWELVE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/12.png")
THIRTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/13.png")
FOURTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/14.png")
FIFTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/15.png")
SIXTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/16.png")
SEVENTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/17.png")
EIGHTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/18.png")
NINETEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/19.png")
TWENTY_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/20.png")
HALF_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/half.png")
INFINITY_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/infinity.png")

# Other Mono Mana
SNOW_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/snow.png")
LOVE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/the_one_set/love.png")
TRIANGLE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/the_one_set/triangle.png")

# Tapping
TAP = open_image(f"{MANA_SYMBOLS_PATH}/tap/tap.png")
UNTAP = open_image(f"{MANA_SYMBOLS_PATH}/tap/untap.png")

# Standard Hybrid Mana
WHITE_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/white_blue.png")
WHITE_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/white_black.png")
BLUE_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/blue_black.png")
BLUE_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/blue_red.png")
BLACK_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/black_red.png")
BLACK_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/black_green.png")
RED_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/red_green.png")
RED_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/red_white.png")
GREEN_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/green_white.png")
GREEN_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/green_blue.png")
COLORLESS_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/colorless_white.png")
COLORLESS_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/colorless_blue.png")
COLORLESS_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/colorless_black.png")
COLORLESS_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/colorless_red.png")
COLORLESS_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/colorless_green.png")

# Phyrexian Mana
WHITE_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/phyrexian/white.png")
BLUE_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/phyrexian/blue.png")
BLACK_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/phyrexian/black.png")
RED_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/phyrexian/red.png")
GREEN_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/phyrexian/green.png")
COLORLESS_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/mono/phyrexian/colorless.png")

# Hybrid Generic Mana
TWO_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/generic/white.png")
TWO_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/generic/blue.png")
TWO_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/generic/black.png")
TWO_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/generic/red.png")
TWO_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/generic/green.png")
TWO_COLORLESS_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/generic/colorless.png")
TWO_SNOW_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/generic/snow.png")

# Hybrid Phyrexian Mana
WHITE_BLUE_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/phyrexian/white_blue.png")
WHITE_BLACK_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/phyrexian/white_black.png")
BLUE_BLACK_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/phyrexian/blue_black.png")
BLUE_RED_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/phyrexian/blue_red.png")
BLACK_RED_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/phyrexian/black_red.png")
BLACK_GREEN_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/phyrexian/black_green.png")
RED_GREEN_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/phyrexian/red_green.png")
RED_WHITE_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/phyrexian/red_white.png")
GREEN_WHITE_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/phyrexian/green_white.png")
GREEN_BLUE_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/phyrexian/green_blue.png")

# Hybrid Generic Phyrexian Mana
TWO_WHITE_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/generic/phyrexian/white.png")
TWO_BLUE_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/generic/phyrexian/blue.png")
TWO_BLACK_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/generic/phyrexian/black.png")
TWO_RED_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/generic/phyrexian/red.png")
TWO_GREEN_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/generic/phyrexian/green.png")
TWO_COLORLESS_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/generic/phyrexian/colorless.png")

# Snow Hybrid Mana
SNOW_COLORLESS_MANA = open_image(f"{MANA_SYMBOLS_PATH}/hybrid/snow_colorless.png")

# Love Hybrid Mana
LOVE_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/the_one_set/hybrid/love_white.png")
LOVE_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/the_one_set/hybrid/love_blue.png")
LOVE_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/the_one_set/hybrid/love_black.png")
LOVE_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/the_one_set/hybrid/love_red.png")
LOVE_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/the_one_set/hybrid/love_green.png")
LOVE_COLORLESS_MANA = open_image(f"{MANA_SYMBOLS_PATH}/the_one_set/hybrid/love_colorless.png")

# Other Hybrid Mana
SNOW_LOVE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/the_one_set/hybrid/snow_love.png")

# Standard Trybrid Mana
WHITE_BLUE_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/trybrid/white_blue_black.png")
BLUE_RED_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/trybrid/blue_red_white.png")
GREEN_WHITE_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/trybrid/green_white_blue.png")
RED_WHITE_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/trybrid/red_white_black.png")
WHITE_BLACK_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/trybrid/white_black_green.png")
RED_GREEN_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/trybrid/red_green_white.png")
BLUE_BLACK_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/trybrid/blue_black_red.png")
BLACK_GREEN_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/trybrid/black_green_blue.png")
GREEN_BLUE_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/trybrid/green_blue_red.png")
BLACK_RED_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/trybrid/black_red_green.png")
WHITE_BLUE_COLORLESS_MANA = open_image(f"{MANA_SYMBOLS_PATH}/trybrid/white_blue_colorless.png")
WHITE_BLACK_COLORLESS_MANA = open_image(f"{MANA_SYMBOLS_PATH}/trybrid/white_black_colorless.png")
BLUE_BLACK_COLORLESS_MANA = open_image(f"{MANA_SYMBOLS_PATH}/trybrid/blue_black_colorless.png")
BLUE_RED_COLORLESS_MANA = open_image(f"{MANA_SYMBOLS_PATH}/trybrid/blue_red_colorless.png")
BLACK_RED_COLORLESS_MANA = open_image(f"{MANA_SYMBOLS_PATH}/trybrid/black_red_colorless.png")
BLACK_GREEN_COLORLESS_MANA = open_image(f"{MANA_SYMBOLS_PATH}/trybrid/black_green_colorless.png")
RED_GREEN_COLORLESS_MANA = open_image(f"{MANA_SYMBOLS_PATH}/trybrid/red_green_colorless.png")
RED_WHITE_COLORLESS_MANA = open_image(f"{MANA_SYMBOLS_PATH}/trybrid/red_white_colorless.png")
GREEN_WHITE_COLORLESS_MANA = open_image(f"{MANA_SYMBOLS_PATH}/trybrid/green_white_colorless.png")
GREEN_BLUE_COLORLESS_MANA = open_image(f"{MANA_SYMBOLS_PATH}/trybrid/green_blue_colorless.png")

# Complex Trybrid Mana
BLACK_DOUBLE_GREEN_PHYREXIAN_SNOW_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/trybrid/complex/black_double_green_phyrexian_snow.png"
)

# Variable Mana
X_MANA = open_image(f"{MANA_SYMBOLS_PATH}/variable/x.png")
Y_MANA = open_image(f"{MANA_SYMBOLS_PATH}/variable/y.png")
Z_MANA = open_image(f"{MANA_SYMBOLS_PATH}/variable/z.png")

# Other
ENERGY = open_image(f"{MANA_SYMBOLS_PATH}/energy.png")
TICKET = open_image(f"{MANA_SYMBOLS_PATH}/ticket.png")

# Showcase Future Shifted Mana Symbols
FUTURE_SHIFTED_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/white.png")
FUTURE_SHIFTED_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/blue.png")
FUTURE_SHIFTED_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/black.png")
FUTURE_SHIFTED_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/red.png")
FUTURE_SHIFTED_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/green.png")

FUTURE_SHIFTED_ZERO_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/0.png")
FUTURE_SHIFTED_ONE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/1.png")
FUTURE_SHIFTED_TWO_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/2.png")
FUTURE_SHIFTED_THREE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/3.png")
FUTURE_SHIFTED_FOUR_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/4.png")
FUTURE_SHIFTED_FIVE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/5.png")
FUTURE_SHIFTED_SIX_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/6.png")
FUTURE_SHIFTED_SEVEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/7.png")
FUTURE_SHIFTED_EIGHT_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/8.png")
FUTURE_SHIFTED_NINE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/9.png")
FUTURE_SHIFTED_TEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/10.png")
FUTURE_SHIFTED_ELEVEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/11.png")
FUTURE_SHIFTED_TWELVE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/12.png")
FUTURE_SHIFTED_THIRTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/13.png")
FUTURE_SHIFTED_FOURTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/14.png")
FUTURE_SHIFTED_FIFTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/15.png")
FUTURE_SHIFTED_SIXTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/16.png")
FUTURE_SHIFTED_SEVENTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/17.png")
FUTURE_SHIFTED_EIGHTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/18.png")
FUTURE_SHIFTED_NINETEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/19.png")
FUTURE_SHIFTED_TWENTY_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/mono/20.png")

FUTURE_SHIFTED_WHITE_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/hybrid/white_blue.png")
FUTURE_SHIFTED_WHITE_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/hybrid/white_black.png")
FUTURE_SHIFTED_BLUE_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/hybrid/blue_black.png")
FUTURE_SHIFTED_BLUE_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/hybrid/blue_red.png")
FUTURE_SHIFTED_BLACK_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/hybrid/black_red.png")
FUTURE_SHIFTED_BLACK_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/hybrid/black_green.png")
FUTURE_SHIFTED_RED_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/hybrid/red_green.png")
FUTURE_SHIFTED_RED_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/hybrid/red_white.png")
FUTURE_SHIFTED_GREEN_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/hybrid/green_white.png")
FUTURE_SHIFTED_GREEN_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/hybrid/green_blue.png")

FUTURE_SHIFTED_X_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/future/variable/x.png")

# Showcase Playtest Mana Symbols
PLAYTEST_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/white.png")
PLAYTEST_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/blue.png")
PLAYTEST_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/black.png")
PLAYTEST_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/red.png")
PLAYTEST_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/green.png")
PLAYTEST_COLORLESS_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/colorless.png")

PLAYTEST_ZERO_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/0.png")
PLAYTEST_ONE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/1.png")
PLAYTEST_TWO_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/2.png")
PLAYTEST_THREE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/3.png")
PLAYTEST_FOUR_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/4.png")
PLAYTEST_FIVE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/5.png")
PLAYTEST_SIX_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/6.png")
PLAYTEST_SEVEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/7.png")
PLAYTEST_EIGHT_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/8.png")
PLAYTEST_NINE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/9.png")
PLAYTEST_TEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/10.png")
PLAYTEST_ELEVEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/11.png")
PLAYTEST_TWELVE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/12.png")
PLAYTEST_THIRTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/13.png")
PLAYTEST_FOURTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/14.png")
PLAYTEST_FIFTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/15.png")
PLAYTEST_SIXTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/16.png")
PLAYTEST_SEVENTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/17.png")
PLAYTEST_EIGHTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/18.png")
PLAYTEST_NINETEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/19.png")
PLAYTEST_TWENTY_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/mono/20.png")

PLAYTEST_X_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/variable/x.png")
PLAYTEST_Y_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/variable/y.png")
PLAYTEST_Z_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/playtest/variable/z.png")

MYSTICAL_ARCHIVE_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/white.png")
MYSTICAL_ARCHIVE_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/blue.png")
MYSTICAL_ARCHIVE_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/black.png")
MYSTICAL_ARCHIVE_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/red.png")
MYSTICAL_ARCHIVE_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/green.png")
MYSTICAL_ARCHIVE_COLORLESS_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/colorless.png"
)

MYSTICAL_ARCHIVE_ZERO_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/0.png")
MYSTICAL_ARCHIVE_ONE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/1.png")
MYSTICAL_ARCHIVE_TWO_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/2.png")
MYSTICAL_ARCHIVE_THREE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/3.png")
MYSTICAL_ARCHIVE_FOUR_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/4.png")
MYSTICAL_ARCHIVE_FIVE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/5.png")
MYSTICAL_ARCHIVE_SIX_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/6.png")
MYSTICAL_ARCHIVE_SEVEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/7.png")
MYSTICAL_ARCHIVE_EIGHT_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/8.png")
MYSTICAL_ARCHIVE_NINE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/mono/9.png")

MYSTICAL_ARCHIVE_TAP = open_image(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/tap/tap.png")

MYSTICAL_ARCHIVE_X_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/variable/x.png")

MYSTICAL_ARCHIVE_WHITE_BLUE_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/white_blue.png"
)
MYSTICAL_ARCHIVE_WHITE_BLACK_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/white_black.png"
)
MYSTICAL_ARCHIVE_BLUE_BLACK_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/blue_black.png"
)
MYSTICAL_ARCHIVE_BLUE_RED_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/blue_red.png"
)
MYSTICAL_ARCHIVE_BLACK_RED_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/black_red.png"
)
MYSTICAL_ARCHIVE_BLACK_GREEN_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/black_green.png"
)
MYSTICAL_ARCHIVE_RED_GREEN_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/red_green.png"
)
MYSTICAL_ARCHIVE_RED_WHITE_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/red_white.png"
)
MYSTICAL_ARCHIVE_GREEN_WHITE_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/green_white.png"
)
MYSTICAL_ARCHIVE_GREEN_BLUE_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/green_blue.png"
)

MYSTICAL_ARCHIVE_COLORLESS_WHITE_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/colorless_white.png"
)
MYSTICAL_ARCHIVE_COLORLESS_BLUE_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/colorless_blue.png"
)
MYSTICAL_ARCHIVE_COLORLESS_BLACK_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/colorless_black.png"
)
MYSTICAL_ARCHIVE_COLORLESS_RED_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/colorless_red.png"
)
MYSTICAL_ARCHIVE_COLORLESS_GREEN_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/colorless_green.png"
)

MYSTICAL_ARCHIVE_TWO_WHITE_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/generic/white.png"
)
MYSTICAL_ARCHIVE_TWO_BLUE_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/generic/blue.png"
)
MYSTICAL_ARCHIVE_TWO_BLACK_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/generic/black.png"
)
MYSTICAL_ARCHIVE_TWO_RED_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/generic/red.png"
)
MYSTICAL_ARCHIVE_TWO_GREEN_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/generic/green.png"
)
MYSTICAL_ARCHIVE_TWO_COLORLESS_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/japanese_mystical_archive/hybrid/generic/colorless.png"
)

# Showcase Pokemon Mana Symbols
POKEMON_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/white.png")
POKEMON_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/blue.png")
POKEMON_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/black.png")
POKEMON_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/red.png")
POKEMON_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/green.png")
POKEMON_COLORLESS_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/colorless.png")
POKEMON_SNOW_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/snow.png")

POKEMON_ZERO_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/0.png")
POKEMON_ONE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/1.png")
POKEMON_TWO_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/2.png")
POKEMON_THREE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/3.png")
POKEMON_FOUR_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/4.png")
POKEMON_FIVE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/5.png")
POKEMON_SIX_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/6.png")
POKEMON_SEVEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/7.png")
POKEMON_EIGHT_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/8.png")
POKEMON_NINE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/9.png")
POKEMON_TEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/10.png")
POKEMON_ELEVEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/11.png")
POKEMON_TWELVE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/12.png")
POKEMON_THIRTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/13.png")
POKEMON_FOURTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/14.png")
POKEMON_FIFTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/15.png")
POKEMON_SIXTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/16.png")
POKEMON_SEVENTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/17.png")
POKEMON_EIGHTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/18.png")
POKEMON_NINETEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/19.png")
POKEMON_TWENTY_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/20.png")

POKEMON_TAP = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/tap/tap.png")
POKEMON_UNTAP = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/tap/untap.png")

POKEMON_X_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/variable/x.png")
POKEMON_Y_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/variable/y.png")
POKEMON_Z_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/variable/z.png")

POKEMON_WHITE_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/phyrexian/white.png")
POKEMON_BLUE_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/phyrexian/blue.png")
POKEMON_BLACK_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/phyrexian/black.png")
POKEMON_RED_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/phyrexian/red.png")
POKEMON_GREEN_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/phyrexian/green.png")
POKEMON_COLORLESS_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/mono/phyrexian/colorless.png")

POKEMON_WHITE_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/hybrid/white_blue.png")
POKEMON_WHITE_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/hybrid/white_black.png")
POKEMON_BLUE_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/hybrid/blue_black.png")
POKEMON_BLUE_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/hybrid/blue_red.png")
POKEMON_BLACK_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/hybrid/black_red.png")
POKEMON_BLACK_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/hybrid/black_green.png")
POKEMON_RED_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/hybrid/red_green.png")
POKEMON_RED_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/hybrid/red_white.png")
POKEMON_GREEN_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/hybrid/green_white.png")
POKEMON_GREEN_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/hybrid/green_blue.png")

POKEMON_WHITE_BLUE_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/hybrid/phyrexian/white_blue.png")
POKEMON_WHITE_BLACK_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/hybrid/phyrexian/white_black.png")
POKEMON_BLUE_BLACK_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/hybrid/phyrexian/blue_black.png")
POKEMON_BLUE_RED_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/hybrid/phyrexian/blue_red.png")
POKEMON_BLACK_RED_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/hybrid/phyrexian/black_red.png")
POKEMON_BLACK_GREEN_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/hybrid/phyrexian/black_green.png")
POKEMON_RED_GREEN_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/hybrid/phyrexian/red_green.png")
POKEMON_RED_WHITE_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/hybrid/phyrexian/red_white.png")
POKEMON_GREEN_WHITE_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/hybrid/phyrexian/green_white.png")
POKEMON_GREEN_BLUE_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/pokemon/hybrid/phyrexian/green_blue.png")

# Original (4th Edition / Alpha-Beta-Unlimited) Mana Symbols
ORIGINAL_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/old/mono/white.png")
ORIGINAL_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/old/mono/blue.png")
ORIGINAL_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/old/mono/black.png")
ORIGINAL_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/old/mono/red.png")
ORIGINAL_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/old/mono/green.png")

ORIGINAL_TAP = open_image(f"{MANA_SYMBOLS_PATH}/old/tap/original_tap.png")

# Old (5th Edition / 6th Edition / 7th Edition) Mana Symbols
OLD_TAP = open_image(f"{MANA_SYMBOLS_PATH}/old/tap/old_tap.png")

# Custom Neon Mana Symbols
NEON_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/white.png")
NEON_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/blue.png")
NEON_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/black.png")
NEON_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/red.png")
NEON_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/green.png")
NEON_COLORLESS_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/colorless.png")

NEON_ZERO_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/0.png")
NEON_ONE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/1.png")
NEON_TWO_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/2.png")
NEON_THREE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/3.png")
NEON_FOUR_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/4.png")
NEON_FIVE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/5.png")
NEON_SIX_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/6.png")
NEON_SEVEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/7.png")
NEON_EIGHT_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/8.png")
NEON_NINE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/neon/mono/9.png")

NEON_X_MANA = open_image(f"{MANA_SYMBOLS_PATH}/custom/neon/variable/x.png")

NEON_TAP = open_image(f"{MANA_SYMBOLS_PATH}/custom/neon/tap/tap.png")

# Showcase Pixel Mana Symbols
PIXEL_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/white.png")
PIXEL_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/blue.png")
PIXEL_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/black.png")
PIXEL_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/red.png")
PIXEL_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/green.png")
PIXEL_COLORLESS_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/colorless.png")

PIXEL_ZERO_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/0.png")
PIXEL_ONE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/1.png")
PIXEL_TWO_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/2.png")
PIXEL_THREE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/3.png")
PIXEL_FOUR_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/4.png")
PIXEL_FIVE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/5.png")
PIXEL_SIX_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/6.png")
PIXEL_SEVEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/7.png")
PIXEL_EIGHT_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/8.png")
PIXEL_NINE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/9.png")
PIXEL_TEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/10.png")
PIXEL_ELEVEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/11.png")
PIXEL_TWELVE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/12.png")
PIXEL_THIRTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/13.png")
PIXEL_FOURTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/14.png")
PIXEL_FIFTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/15.png")
PIXEL_SIXTEEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/16.png")
PIXEL_TWENTY_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/20.png")

PIXEL_SNOW_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/snow.png")

PIXEL_TAP = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/tap/tap.png")

PIXEL_WHITE_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/white_blue.png")
PIXEL_WHITE_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/white_black.png")
PIXEL_BLUE_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/blue_black.png")
PIXEL_BLUE_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/blue_red.png")
PIXEL_BLACK_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/black_red.png")
PIXEL_BLACK_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/black_green.png")
PIXEL_RED_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/red_green.png")
PIXEL_RED_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/red_white.png")
PIXEL_GREEN_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/green_white.png")
PIXEL_GREEN_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/green_blue.png")
PIXEL_COLORLESS_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/colorless_white.png")
PIXEL_COLORLESS_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/colorless_blue.png")
PIXEL_COLORLESS_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/colorless_black.png")
PIXEL_COLORLESS_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/colorless_red.png")
PIXEL_COLORLESS_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/colorless_green.png")

PIXEL_WHITE_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/phyrexian/white.png")
PIXEL_BLUE_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/phyrexian/blue.png")
PIXEL_BLACK_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/phyrexian/black.png")
PIXEL_RED_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/phyrexian/red.png")
PIXEL_GREEN_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/phyrexian/green.png")
PIXEL_COLORLESS_PHYREXIAN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/mono/phyrexian/colorless.png")

PIXEL_TWO_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/generic/white.png")
PIXEL_TWO_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/generic/blue.png")
PIXEL_TWO_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/generic/black.png")
PIXEL_TWO_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/generic/red.png")
PIXEL_TWO_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/hybrid/generic/green.png")

PIXEL_X_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/variable/x.png")
PIXEL_Y_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/variable/y.png")

PIXEL_ENERGY = open_image(f"{MANA_SYMBOLS_PATH}/showcase/pixel/energy.png")

# Showcase Wanted Poster Mana Symbols
WANTED_POSTER_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/white.png")
WANTED_POSTER_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/blue.png")
WANTED_POSTER_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/black.png")
WANTED_POSTER_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/red.png")
WANTED_POSTER_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/green.png")
WANTED_POSTER_COLORLESS_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/colorless.png")

WANTED_POSTER_ZERO_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/0.png")
WANTED_POSTER_ONE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/1.png")
WANTED_POSTER_TWO_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/2.png")
WANTED_POSTER_THREE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/3.png")
WANTED_POSTER_FOUR_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/4.png")
WANTED_POSTER_FIVE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/5.png")
WANTED_POSTER_SIX_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/6.png")
WANTED_POSTER_SEVEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/7.png")
WANTED_POSTER_EIGHT_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/8.png")
WANTED_POSTER_NINE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/mono/9.png")

WANTED_POSTER_X_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/wanted_poster/variable/x.png")

# Showcase Breaking News Mana Symbols
BREAKING_NEWS_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/mono/white.png")
BREAKING_NEWS_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/mono/blue.png")
BREAKING_NEWS_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/mono/black.png")
BREAKING_NEWS_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/mono/red.png")
BREAKING_NEWS_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/mono/green.png")
BREAKING_NEWS_COLORLESS_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/mono/colorless.png")

BREAKING_NEWS_ZERO_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/mono/0.png")
BREAKING_NEWS_ONE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/mono/1.png")
BREAKING_NEWS_TWO_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/mono/2.png")
BREAKING_NEWS_THREE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/mono/3.png")
BREAKING_NEWS_FOUR_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/mono/4.png")
BREAKING_NEWS_FIVE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/mono/5.png")
BREAKING_NEWS_SIX_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/mono/6.png")
BREAKING_NEWS_SEVEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/mono/7.png")
BREAKING_NEWS_EIGHT_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/mono/8.png")
BREAKING_NEWS_NINE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/mono/9.png")

BREAKING_NEWS_X_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/variable/x.png")

BREAKING_NEWS_WHITE_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/hybrid/white_blue.png")
BREAKING_NEWS_WHITE_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/hybrid/white_black.png")
BREAKING_NEWS_BLUE_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/hybrid/blue_black.png")
BREAKING_NEWS_BLUE_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/hybrid/blue_red.png")
BREAKING_NEWS_BLACK_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/hybrid/black_red.png")
BREAKING_NEWS_BLACK_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/hybrid/black_green.png")
BREAKING_NEWS_RED_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/hybrid/red_green.png")
BREAKING_NEWS_RED_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/hybrid/red_white.png")
BREAKING_NEWS_GREEN_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/hybrid/green_white.png")
BREAKING_NEWS_GREEN_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/hybrid/green_blue.png")
BREAKING_NEWS_COLORLESS_WHITE_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/hybrid/colorless_white.png"
)
BREAKING_NEWS_COLORLESS_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/hybrid/colorless_blue.png")
BREAKING_NEWS_COLORLESS_BLACK_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/hybrid/colorless_black.png"
)
BREAKING_NEWS_COLORLESS_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/hybrid/colorless_red.png")
BREAKING_NEWS_COLORLESS_GREEN_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/hybrid/colorless_green.png"
)

BREAKING_NEWS_TWO_WHITE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/hybrid/generic/white.png")
BREAKING_NEWS_TWO_BLUE_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/hybrid/generic/blue.png")
BREAKING_NEWS_TWO_BLACK_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/hybrid/generic/black.png")
BREAKING_NEWS_TWO_RED_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/hybrid/generic/red.png")
BREAKING_NEWS_TWO_GREEN_MANA = open_image(f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/hybrid/generic/green.png")
BREAKING_NEWS_TWO_COLORLESS_MANA = open_image(
    f"{MANA_SYMBOLS_PATH}/showcase/breaking_news/hybrid/generic/colorless.png"
)


###########
# SYMBOLS #
###########

PLACEHOLDER_REGEX = re.compile(r"\{([^}]+)\}")

# Maps a lowercase fallback-font directive name
DIRECTIVE_FONTS: dict[str, tuple[str, str | None]] = {
    "ucs": (NOTO_SANS, NOTO_SANS_ITALIC),
    "math": (NOTO_SANS_MATH, None),
    "sym": (NOTO_SANS_SYMBOLS, None),
    "sym2": (NOTO_SANS_SYMBOLS_2, None),
    "jp": (NOTO_SANS_JP, None),
    "kr": (NOTO_SANS_KR, None),
    "sc": (NOTO_SANS_SC, None),
    "tc": (NOTO_SANS_TC, None),
    "arabic": (NOTO_SANS_ARABIC, None),
    "hebrew": (NOTO_SANS_HEBREW, None),
    "hindi": (NOTO_SANS_DEVANAGARI, None),
    "thai": (NOTO_SANS_THAI, None),
    "tamil": (NOTO_SANS_TAMIL, None),  # Noto Sans Tamil has no italic variant
    "bengali": (NOTO_SANS_BENGALI, None),
    "emoji": (NOTO_EMOJI, None),
}

SYMBOL_PLACEHOLDER_KEY = {
    # Mono-Colored Mana
    "w": Symbol(WHITE_MANA),
    "u": Symbol(BLUE_MANA),
    "b": Symbol(BLACK_MANA),
    "r": Symbol(RED_MANA),
    "g": Symbol(GREEN_MANA),
    "c": Symbol(COLORLESS_MANA),
    # Mono-Colored Mana (PYCOK)
    "pp": Symbol(PURPLE_MANA),
    "yw": Symbol(YELLOW_MANA),
    "cy": Symbol(CYAN_MANA),
    "or": Symbol(ORANGE_MANA),
    "pk": Symbol(PINK_MANA),
    # Numbered Mana
    "0": Symbol(ZERO_MANA),
    "1": Symbol(ONE_MANA),
    "2": Symbol(TWO_MANA),
    "3": Symbol(THREE_MANA),
    "4": Symbol(FOUR_MANA),
    "5": Symbol(FIVE_MANA),
    "6": Symbol(SIX_MANA),
    "7": Symbol(SEVEN_MANA),
    "8": Symbol(EIGHT_MANA),
    "9": Symbol(NINE_MANA),
    "10": Symbol(TEN_MANA),
    "11": Symbol(ELEVEN_MANA),
    "12": Symbol(TWELVE_MANA),
    "13": Symbol(THIRTEEN_MANA),
    "14": Symbol(FOURTEEN_MANA),
    "15": Symbol(FIFTEEN_MANA),
    "16": Symbol(SIXTEEN_MANA),
    "17": Symbol(SEVENTEEN_MANA),
    "18": Symbol(EIGHTEEN_MANA),
    "19": Symbol(NINETEEN_MANA),
    "20": Symbol(TWENTY_MANA),
    "1/2": Symbol(HALF_MANA),
    "inf": Symbol(INFINITY_MANA),
    "infinity": Symbol(INFINITY_MANA),
    # Other Mono Mana
    "s": Symbol(SNOW_MANA),
    "l": Symbol(LOVE_MANA),
    "triangle": Symbol(TRIANGLE_MANA),
    # Tapping
    "t": Symbol(TAP),
    "untap": Symbol(UNTAP),
    # Standard Hybrid Mana
    "w/u": Symbol(WHITE_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/w": Symbol(WHITE_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/b": Symbol(WHITE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/w": Symbol(WHITE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/b": Symbol(BLUE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/u": Symbol(BLUE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/r": Symbol(BLUE_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/u": Symbol(BLUE_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/r": Symbol(BLACK_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/b": Symbol(BLACK_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/g": Symbol(BLACK_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/b": Symbol(BLACK_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/g": Symbol(RED_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/r": Symbol(RED_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/w": Symbol(RED_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/r": Symbol(RED_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/w": Symbol(GREEN_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/g": Symbol(GREEN_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/u": Symbol(GREEN_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/g": Symbol(GREEN_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/w": Symbol(COLORLESS_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/c": Symbol(COLORLESS_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/u": Symbol(COLORLESS_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/c": Symbol(COLORLESS_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/b": Symbol(COLORLESS_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/c": Symbol(COLORLESS_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/r": Symbol(COLORLESS_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/c": Symbol(COLORLESS_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/g": Symbol(COLORLESS_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/c": Symbol(COLORLESS_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    # Phyrexian Mana
    "wp": Symbol(WHITE_PHYREXIAN_MANA),
    "pw": Symbol(WHITE_PHYREXIAN_MANA),
    "up": Symbol(BLUE_PHYREXIAN_MANA),
    "pu": Symbol(BLUE_PHYREXIAN_MANA),
    "bp": Symbol(BLACK_PHYREXIAN_MANA),
    "pb": Symbol(BLACK_PHYREXIAN_MANA),
    "rp": Symbol(RED_PHYREXIAN_MANA),
    "pr": Symbol(RED_PHYREXIAN_MANA),
    "gp": Symbol(GREEN_PHYREXIAN_MANA),
    "pg": Symbol(GREEN_PHYREXIAN_MANA),
    "cp": Symbol(COLORLESS_PHYREXIAN_MANA),
    "pc": Symbol(COLORLESS_PHYREXIAN_MANA),
    # Hybrid Generic Mana
    "2/w": Symbol(TWO_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/2": Symbol(TWO_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/u": Symbol(TWO_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/2": Symbol(TWO_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/b": Symbol(TWO_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/2": Symbol(TWO_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/r": Symbol(TWO_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/2": Symbol(TWO_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/g": Symbol(TWO_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/2": Symbol(TWO_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/c": Symbol(TWO_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/2": Symbol(TWO_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/s": Symbol(TWO_SNOW_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "s/2": Symbol(TWO_SNOW_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    # Hybrid Phyrexian Mana
    "wp/up": Symbol(WHITE_BLUE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pw/pu": Symbol(WHITE_BLUE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "up/wp": Symbol(WHITE_BLUE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pu/pw": Symbol(WHITE_BLUE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "wp/bp": Symbol(WHITE_BLACK_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pw/pb": Symbol(WHITE_BLACK_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "bp/wp": Symbol(WHITE_BLACK_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pb/pw": Symbol(WHITE_BLACK_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "up/bp": Symbol(BLUE_BLACK_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pu/pb": Symbol(BLUE_BLACK_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "bp/up": Symbol(BLUE_BLACK_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pb/pu": Symbol(BLUE_BLACK_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "up/rp": Symbol(BLUE_RED_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pu/pr": Symbol(BLUE_RED_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "rp/up": Symbol(BLUE_RED_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pr/pu": Symbol(BLUE_RED_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "bp/rp": Symbol(BLACK_RED_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pb/pr": Symbol(BLACK_RED_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "rp/bp": Symbol(BLACK_RED_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pr/pb": Symbol(BLACK_RED_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "bp/gp": Symbol(BLACK_GREEN_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pb/pg": Symbol(BLACK_GREEN_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "gp/bp": Symbol(BLACK_GREEN_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pg/pb": Symbol(BLACK_GREEN_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "rp/gp": Symbol(RED_GREEN_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pr/pg": Symbol(RED_GREEN_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "gp/rp": Symbol(RED_GREEN_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pg/pr": Symbol(RED_GREEN_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "rp/wp": Symbol(RED_WHITE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pr/pw": Symbol(RED_WHITE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "wp/rp": Symbol(RED_WHITE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pw/pr": Symbol(RED_WHITE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "gp/wp": Symbol(GREEN_WHITE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pg/pw": Symbol(GREEN_WHITE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "wp/gp": Symbol(GREEN_WHITE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pw/pg": Symbol(GREEN_WHITE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "gp/up": Symbol(GREEN_BLUE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pg/pu": Symbol(GREEN_BLUE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "up/gp": Symbol(GREEN_BLUE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pu/pg": Symbol(GREEN_BLUE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    # Hybrid Generic Phyrexian Mana
    "2/wp": Symbol(TWO_WHITE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "wp/2": Symbol(TWO_WHITE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/pw": Symbol(TWO_WHITE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pw/2": Symbol(TWO_WHITE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/up": Symbol(TWO_BLUE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "up/2": Symbol(TWO_BLUE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/pu": Symbol(TWO_BLUE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pu/2": Symbol(TWO_BLUE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/bp": Symbol(TWO_BLACK_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "bp/2": Symbol(TWO_BLACK_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/pb": Symbol(TWO_BLACK_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pb/2": Symbol(TWO_BLACK_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/rp": Symbol(TWO_RED_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "rp/2": Symbol(TWO_RED_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/pr": Symbol(TWO_RED_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pr/2": Symbol(TWO_RED_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/gp": Symbol(TWO_GREEN_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "gp/2": Symbol(TWO_GREEN_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/pg": Symbol(TWO_GREEN_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pg/2": Symbol(TWO_GREEN_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/cp": Symbol(TWO_COLORLESS_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "cp/2": Symbol(TWO_COLORLESS_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/pc": Symbol(TWO_COLORLESS_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pc/2": Symbol(TWO_COLORLESS_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    # Snow Hybrid Mana
    "s/c": Symbol(SNOW_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/s": Symbol(SNOW_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    # Love Hybrid Mana
    "l/w": Symbol(LOVE_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/l": Symbol(LOVE_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "l/u": Symbol(LOVE_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/l": Symbol(LOVE_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "l/b": Symbol(LOVE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/l": Symbol(LOVE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "l/r": Symbol(LOVE_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/l": Symbol(LOVE_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "l/g": Symbol(LOVE_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/l": Symbol(LOVE_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "l/c": Symbol(LOVE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/l": Symbol(LOVE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    # Other Hybrid Mana
    "s/l": Symbol(SNOW_LOVE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "l/s": Symbol(SNOW_LOVE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    # Standard Trybrid Mana
    "w/u/b": Symbol(WHITE_BLUE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/b/u": Symbol(WHITE_BLUE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/w/b": Symbol(WHITE_BLUE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/b/w": Symbol(WHITE_BLUE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/w/u": Symbol(WHITE_BLUE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/u/w": Symbol(WHITE_BLUE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/r/w": Symbol(BLUE_RED_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/w/r": Symbol(BLUE_RED_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/u/w": Symbol(BLUE_RED_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/w/u": Symbol(BLUE_RED_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/u/r": Symbol(BLUE_RED_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/r/u": Symbol(BLUE_RED_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/w/u": Symbol(GREEN_WHITE_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/u/w": Symbol(GREEN_WHITE_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/g/u": Symbol(GREEN_WHITE_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/u/g": Symbol(GREEN_WHITE_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/g/w": Symbol(GREEN_WHITE_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/w/g": Symbol(GREEN_WHITE_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/w/b": Symbol(RED_WHITE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/b/w": Symbol(RED_WHITE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/r/b": Symbol(RED_WHITE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/b/r": Symbol(RED_WHITE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/r/w": Symbol(RED_WHITE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/w/r": Symbol(RED_WHITE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/b/g": Symbol(WHITE_BLACK_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/g/b": Symbol(WHITE_BLACK_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/w/g": Symbol(WHITE_BLACK_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/g/w": Symbol(WHITE_BLACK_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/w/b": Symbol(WHITE_BLACK_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/b/w": Symbol(WHITE_BLACK_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/g/w": Symbol(RED_GREEN_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/w/g": Symbol(RED_GREEN_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/r/w": Symbol(RED_GREEN_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/w/r": Symbol(RED_GREEN_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/r/g": Symbol(RED_GREEN_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/g/r": Symbol(RED_GREEN_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/b/r": Symbol(BLUE_BLACK_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/r/b": Symbol(BLUE_BLACK_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/u/r": Symbol(BLUE_BLACK_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/r/u": Symbol(BLUE_BLACK_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/u/b": Symbol(BLUE_BLACK_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/b/u": Symbol(BLUE_BLACK_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/g/u": Symbol(BLACK_GREEN_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/u/g": Symbol(BLACK_GREEN_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/b/u": Symbol(BLACK_GREEN_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/u/b": Symbol(BLACK_GREEN_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/b/g": Symbol(BLACK_GREEN_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/g/b": Symbol(BLACK_GREEN_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/u/r": Symbol(GREEN_BLUE_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/r/u": Symbol(GREEN_BLUE_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/g/r": Symbol(GREEN_BLUE_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/r/g": Symbol(GREEN_BLUE_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/g/u": Symbol(GREEN_BLUE_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/u/g": Symbol(GREEN_BLUE_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/r/g": Symbol(BLACK_RED_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/g/r": Symbol(BLACK_RED_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/b/g": Symbol(BLACK_RED_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/g/b": Symbol(BLACK_RED_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/b/r": Symbol(BLACK_RED_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/r/b": Symbol(BLACK_RED_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/u/c": Symbol(WHITE_BLUE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/c/u": Symbol(WHITE_BLUE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/w/c": Symbol(WHITE_BLUE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/c/w": Symbol(WHITE_BLUE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/w/u": Symbol(WHITE_BLUE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/u/w": Symbol(WHITE_BLUE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/b/c": Symbol(WHITE_BLACK_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/c/b": Symbol(WHITE_BLACK_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/w/c": Symbol(WHITE_BLACK_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/c/w": Symbol(WHITE_BLACK_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/w/b": Symbol(WHITE_BLACK_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/b/w": Symbol(WHITE_BLACK_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/b/c": Symbol(BLUE_BLACK_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/c/b": Symbol(BLUE_BLACK_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/u/c": Symbol(BLUE_BLACK_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/c/u": Symbol(BLUE_BLACK_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/u/b": Symbol(BLUE_BLACK_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/b/u": Symbol(BLUE_BLACK_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/r/c": Symbol(BLUE_RED_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/c/r": Symbol(BLUE_RED_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/u/c": Symbol(BLUE_RED_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/c/u": Symbol(BLUE_RED_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/u/r": Symbol(BLUE_RED_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/r/u": Symbol(BLUE_RED_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/r/c": Symbol(BLACK_RED_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/c/r": Symbol(BLACK_RED_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/b/c": Symbol(BLACK_RED_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/c/b": Symbol(BLACK_RED_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/b/r": Symbol(BLACK_RED_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/r/b": Symbol(BLACK_RED_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/g/c": Symbol(BLACK_GREEN_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/c/g": Symbol(BLACK_GREEN_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/b/c": Symbol(BLACK_GREEN_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/c/b": Symbol(BLACK_GREEN_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/b/g": Symbol(BLACK_GREEN_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/g/b": Symbol(BLACK_GREEN_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/g/c": Symbol(RED_GREEN_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/c/g": Symbol(RED_GREEN_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/r/c": Symbol(RED_GREEN_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/c/r": Symbol(RED_GREEN_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/r/g": Symbol(RED_GREEN_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/g/r": Symbol(RED_GREEN_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/w/c": Symbol(RED_WHITE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/c/w": Symbol(RED_WHITE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/r/c": Symbol(RED_WHITE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/c/r": Symbol(RED_WHITE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/r/w": Symbol(RED_WHITE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/w/r": Symbol(RED_WHITE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/w/c": Symbol(GREEN_WHITE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/c/w": Symbol(GREEN_WHITE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/g/c": Symbol(GREEN_WHITE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/c/g": Symbol(GREEN_WHITE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/g/w": Symbol(GREEN_WHITE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/w/g": Symbol(GREEN_WHITE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/u/c": Symbol(GREEN_BLUE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/c/u": Symbol(GREEN_BLUE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/g/c": Symbol(GREEN_BLUE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/c/g": Symbol(GREEN_BLUE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/g/u": Symbol(GREEN_BLUE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/u/g": Symbol(GREEN_BLUE_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    # Complex Trybrid Mana
    "b/pgpg/s": Symbol(BLACK_DOUBLE_GREEN_PHYREXIAN_SNOW_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/s/pgpg": Symbol(BLACK_DOUBLE_GREEN_PHYREXIAN_SNOW_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pgpg/b/s": Symbol(BLACK_DOUBLE_GREEN_PHYREXIAN_SNOW_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pgpg/s/b": Symbol(BLACK_DOUBLE_GREEN_PHYREXIAN_SNOW_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "s/b/pgpg": Symbol(BLACK_DOUBLE_GREEN_PHYREXIAN_SNOW_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "s/pgpg/b": Symbol(BLACK_DOUBLE_GREEN_PHYREXIAN_SNOW_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    # Variable Mana
    "x": Symbol(X_MANA),
    "y": Symbol(Y_MANA),
    "z": Symbol(Z_MANA),
    # Other
    "e": Symbol(ENERGY, recolorable=True),
    "tk": Symbol(TICKET, recolorable=True),
}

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

PLAYTEST_SYMBOL_PLACEHOLDER_KEY = {
    # Mono-Colored Mana
    "w": Symbol(PLAYTEST_WHITE_MANA),
    "u": Symbol(PLAYTEST_BLUE_MANA),
    "b": Symbol(PLAYTEST_BLACK_MANA),
    "r": Symbol(PLAYTEST_RED_MANA),
    "g": Symbol(PLAYTEST_GREEN_MANA),
    "c": Symbol(PLAYTEST_COLORLESS_MANA),
    # Numbered Mana
    "0": Symbol(PLAYTEST_ZERO_MANA),
    "1": Symbol(PLAYTEST_ONE_MANA),
    "2": Symbol(PLAYTEST_TWO_MANA),
    "3": Symbol(PLAYTEST_THREE_MANA),
    "4": Symbol(PLAYTEST_FOUR_MANA),
    "5": Symbol(PLAYTEST_FIVE_MANA),
    "6": Symbol(PLAYTEST_SIX_MANA),
    "7": Symbol(PLAYTEST_SEVEN_MANA),
    "8": Symbol(PLAYTEST_EIGHT_MANA),
    "9": Symbol(PLAYTEST_NINE_MANA),
    "10": Symbol(PLAYTEST_TEN_MANA),
    "11": Symbol(PLAYTEST_ELEVEN_MANA),
    "12": Symbol(PLAYTEST_TWELVE_MANA),
    "13": Symbol(PLAYTEST_THIRTEEN_MANA),
    "14": Symbol(PLAYTEST_FOURTEEN_MANA),
    "15": Symbol(PLAYTEST_FIFTEEN_MANA),
    "16": Symbol(PLAYTEST_SIXTEEN_MANA),
    "17": Symbol(PLAYTEST_SEVENTEEN_MANA),
    "18": Symbol(PLAYTEST_EIGHTEEN_MANA),
    "19": Symbol(PLAYTEST_NINETEEN_MANA),
    "20": Symbol(PLAYTEST_TWENTY_MANA),
    # Variable Mana
    "x": Symbol(PLAYTEST_X_MANA),
    "y": Symbol(PLAYTEST_Y_MANA),
    "z": Symbol(PLAYTEST_Z_MANA),
}

MYSTICAL_ARCHIVE_SYMBOL_PLACEHOLDER_KEY = {
    # Mono-Colored Mana
    "w": Symbol(MYSTICAL_ARCHIVE_WHITE_MANA),
    "u": Symbol(MYSTICAL_ARCHIVE_BLUE_MANA),
    "b": Symbol(MYSTICAL_ARCHIVE_BLACK_MANA),
    "r": Symbol(MYSTICAL_ARCHIVE_RED_MANA),
    "g": Symbol(MYSTICAL_ARCHIVE_GREEN_MANA),
    "c": Symbol(MYSTICAL_ARCHIVE_COLORLESS_MANA),
    # Numbered Mana
    "0": Symbol(MYSTICAL_ARCHIVE_ZERO_MANA),
    "1": Symbol(MYSTICAL_ARCHIVE_ONE_MANA),
    "2": Symbol(MYSTICAL_ARCHIVE_TWO_MANA),
    "3": Symbol(MYSTICAL_ARCHIVE_THREE_MANA),
    "4": Symbol(MYSTICAL_ARCHIVE_FOUR_MANA),
    "5": Symbol(MYSTICAL_ARCHIVE_FIVE_MANA),
    "6": Symbol(MYSTICAL_ARCHIVE_SIX_MANA),
    "7": Symbol(MYSTICAL_ARCHIVE_SEVEN_MANA),
    "8": Symbol(MYSTICAL_ARCHIVE_EIGHT_MANA),
    "9": Symbol(MYSTICAL_ARCHIVE_NINE_MANA),
    # Tapping
    "t": Symbol(MYSTICAL_ARCHIVE_TAP),
    # Variable Mana
    "x": Symbol(MYSTICAL_ARCHIVE_X_MANA),
    # Standard Hybrid Mana
    "w/u": Symbol(MYSTICAL_ARCHIVE_WHITE_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/w": Symbol(MYSTICAL_ARCHIVE_WHITE_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/b": Symbol(MYSTICAL_ARCHIVE_WHITE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/w": Symbol(MYSTICAL_ARCHIVE_WHITE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/b": Symbol(MYSTICAL_ARCHIVE_BLUE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/u": Symbol(MYSTICAL_ARCHIVE_BLUE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/r": Symbol(MYSTICAL_ARCHIVE_BLUE_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/u": Symbol(MYSTICAL_ARCHIVE_BLUE_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/r": Symbol(MYSTICAL_ARCHIVE_BLACK_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/b": Symbol(MYSTICAL_ARCHIVE_BLACK_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/g": Symbol(MYSTICAL_ARCHIVE_BLACK_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/b": Symbol(MYSTICAL_ARCHIVE_BLACK_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/g": Symbol(MYSTICAL_ARCHIVE_RED_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/r": Symbol(MYSTICAL_ARCHIVE_RED_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/w": Symbol(MYSTICAL_ARCHIVE_RED_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/r": Symbol(MYSTICAL_ARCHIVE_RED_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/w": Symbol(MYSTICAL_ARCHIVE_GREEN_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/g": Symbol(MYSTICAL_ARCHIVE_GREEN_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/u": Symbol(MYSTICAL_ARCHIVE_GREEN_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/g": Symbol(MYSTICAL_ARCHIVE_GREEN_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/w": Symbol(MYSTICAL_ARCHIVE_COLORLESS_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/c": Symbol(MYSTICAL_ARCHIVE_COLORLESS_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/u": Symbol(MYSTICAL_ARCHIVE_COLORLESS_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/c": Symbol(MYSTICAL_ARCHIVE_COLORLESS_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/b": Symbol(MYSTICAL_ARCHIVE_COLORLESS_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/c": Symbol(MYSTICAL_ARCHIVE_COLORLESS_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/r": Symbol(MYSTICAL_ARCHIVE_COLORLESS_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/c": Symbol(MYSTICAL_ARCHIVE_COLORLESS_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/g": Symbol(MYSTICAL_ARCHIVE_COLORLESS_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/c": Symbol(MYSTICAL_ARCHIVE_COLORLESS_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    # Hybrid Generic Mana
    "2/w": Symbol(MYSTICAL_ARCHIVE_TWO_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/2": Symbol(MYSTICAL_ARCHIVE_TWO_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/u": Symbol(MYSTICAL_ARCHIVE_TWO_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/2": Symbol(MYSTICAL_ARCHIVE_TWO_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/b": Symbol(MYSTICAL_ARCHIVE_TWO_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/2": Symbol(MYSTICAL_ARCHIVE_TWO_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/r": Symbol(MYSTICAL_ARCHIVE_TWO_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/2": Symbol(MYSTICAL_ARCHIVE_TWO_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/g": Symbol(MYSTICAL_ARCHIVE_TWO_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/2": Symbol(MYSTICAL_ARCHIVE_TWO_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/c": Symbol(MYSTICAL_ARCHIVE_TWO_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/2": Symbol(MYSTICAL_ARCHIVE_TWO_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
}

POKEMON_SYMBOL_PLACEHOLDER_KEY = {
    # Mono-Colored Mana
    "w": Symbol(POKEMON_WHITE_MANA),
    "u": Symbol(POKEMON_BLUE_MANA),
    "b": Symbol(POKEMON_BLACK_MANA),
    "r": Symbol(POKEMON_RED_MANA),
    "g": Symbol(POKEMON_GREEN_MANA),
    "c": Symbol(POKEMON_COLORLESS_MANA),
    "s": Symbol(POKEMON_SNOW_MANA),
    # Numbered Mana
    "0": Symbol(POKEMON_ZERO_MANA),
    "1": Symbol(POKEMON_ONE_MANA),
    "2": Symbol(POKEMON_TWO_MANA),
    "3": Symbol(POKEMON_THREE_MANA),
    "4": Symbol(POKEMON_FOUR_MANA),
    "5": Symbol(POKEMON_FIVE_MANA),
    "6": Symbol(POKEMON_SIX_MANA),
    "7": Symbol(POKEMON_SEVEN_MANA),
    "8": Symbol(POKEMON_EIGHT_MANA),
    "9": Symbol(POKEMON_NINE_MANA),
    "10": Symbol(POKEMON_TEN_MANA),
    "11": Symbol(POKEMON_ELEVEN_MANA),
    "12": Symbol(POKEMON_TWELVE_MANA),
    "13": Symbol(POKEMON_THIRTEEN_MANA),
    "14": Symbol(POKEMON_FOURTEEN_MANA),
    "15": Symbol(POKEMON_FIFTEEN_MANA),
    "16": Symbol(POKEMON_SIXTEEN_MANA),
    "17": Symbol(POKEMON_SEVENTEEN_MANA),
    "18": Symbol(POKEMON_EIGHTEEN_MANA),
    "19": Symbol(POKEMON_NINETEEN_MANA),
    "20": Symbol(POKEMON_TWENTY_MANA),
    # Tapping
    "t": Symbol(POKEMON_TAP),
    "untap": Symbol(POKEMON_UNTAP),
    # Variable Mana
    "x": Symbol(POKEMON_X_MANA),
    "y": Symbol(POKEMON_Y_MANA),
    "z": Symbol(POKEMON_Z_MANA),
    # Phyrexian Mana
    "wp": Symbol(POKEMON_WHITE_PHYREXIAN_MANA),
    "pw": Symbol(POKEMON_WHITE_PHYREXIAN_MANA),
    "up": Symbol(POKEMON_BLUE_PHYREXIAN_MANA),
    "pu": Symbol(POKEMON_BLUE_PHYREXIAN_MANA),
    "bp": Symbol(POKEMON_BLACK_PHYREXIAN_MANA),
    "pb": Symbol(POKEMON_BLACK_PHYREXIAN_MANA),
    "rp": Symbol(POKEMON_RED_PHYREXIAN_MANA),
    "pr": Symbol(POKEMON_RED_PHYREXIAN_MANA),
    "gp": Symbol(POKEMON_GREEN_PHYREXIAN_MANA),
    "pg": Symbol(POKEMON_GREEN_PHYREXIAN_MANA),
    "cp": Symbol(POKEMON_COLORLESS_PHYREXIAN_MANA),
    "pc": Symbol(POKEMON_COLORLESS_PHYREXIAN_MANA),
    # Standard Hybrid Mana
    "w/u": Symbol(POKEMON_WHITE_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/w": Symbol(POKEMON_WHITE_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/b": Symbol(POKEMON_WHITE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/w": Symbol(POKEMON_WHITE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/b": Symbol(POKEMON_BLUE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/u": Symbol(POKEMON_BLUE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/r": Symbol(POKEMON_BLUE_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/u": Symbol(POKEMON_BLUE_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/r": Symbol(POKEMON_BLACK_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/b": Symbol(POKEMON_BLACK_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/g": Symbol(POKEMON_BLACK_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/b": Symbol(POKEMON_BLACK_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/g": Symbol(POKEMON_RED_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/r": Symbol(POKEMON_RED_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/w": Symbol(POKEMON_RED_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/r": Symbol(POKEMON_RED_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/w": Symbol(POKEMON_GREEN_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/g": Symbol(POKEMON_GREEN_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/u": Symbol(POKEMON_GREEN_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/g": Symbol(POKEMON_GREEN_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    # Hybrid Phyrexian Mana
    "wp/up": Symbol(POKEMON_WHITE_BLUE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pw/pu": Symbol(POKEMON_WHITE_BLUE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "up/wp": Symbol(POKEMON_WHITE_BLUE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pu/pw": Symbol(POKEMON_WHITE_BLUE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "wp/bp": Symbol(POKEMON_WHITE_BLACK_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pw/pb": Symbol(POKEMON_WHITE_BLACK_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "bp/wp": Symbol(POKEMON_WHITE_BLACK_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pb/pw": Symbol(POKEMON_WHITE_BLACK_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "up/bp": Symbol(POKEMON_BLUE_BLACK_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pu/pb": Symbol(POKEMON_BLUE_BLACK_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "bp/up": Symbol(POKEMON_BLUE_BLACK_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pb/pu": Symbol(POKEMON_BLUE_BLACK_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "up/rp": Symbol(POKEMON_BLUE_RED_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pu/pr": Symbol(POKEMON_BLUE_RED_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "rp/up": Symbol(POKEMON_BLUE_RED_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pr/pu": Symbol(POKEMON_BLUE_RED_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "bp/rp": Symbol(POKEMON_BLACK_RED_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pb/pr": Symbol(POKEMON_BLACK_RED_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "rp/bp": Symbol(POKEMON_BLACK_RED_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pr/pb": Symbol(POKEMON_BLACK_RED_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "bp/gp": Symbol(POKEMON_BLACK_GREEN_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pb/pg": Symbol(POKEMON_BLACK_GREEN_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "gp/bp": Symbol(POKEMON_BLACK_GREEN_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pg/pb": Symbol(POKEMON_BLACK_GREEN_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "rp/gp": Symbol(POKEMON_RED_GREEN_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pr/pg": Symbol(POKEMON_RED_GREEN_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "gp/rp": Symbol(POKEMON_RED_GREEN_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pg/pr": Symbol(POKEMON_RED_GREEN_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "rp/wp": Symbol(POKEMON_RED_WHITE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pr/pw": Symbol(POKEMON_RED_WHITE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "wp/rp": Symbol(POKEMON_RED_WHITE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pw/pr": Symbol(POKEMON_RED_WHITE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "gp/wp": Symbol(POKEMON_GREEN_WHITE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pg/pw": Symbol(POKEMON_GREEN_WHITE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "wp/gp": Symbol(POKEMON_GREEN_WHITE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pw/pg": Symbol(POKEMON_GREEN_WHITE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "gp/up": Symbol(POKEMON_GREEN_BLUE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pg/pu": Symbol(POKEMON_GREEN_BLUE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "up/gp": Symbol(POKEMON_GREEN_BLUE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "pu/pg": Symbol(POKEMON_GREEN_BLUE_PHYREXIAN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
}

ORIGINAL_SYMBOL_PLACEHOLDER_KEY = {
    # Mono-Colored Mana
    "w": Symbol(ORIGINAL_WHITE_MANA),
    "u": Symbol(ORIGINAL_BLUE_MANA),
    "b": Symbol(ORIGINAL_BLACK_MANA),
    "r": Symbol(ORIGINAL_RED_MANA),
    "g": Symbol(ORIGINAL_GREEN_MANA),
    # Tapping
    "t": Symbol(ORIGINAL_TAP),
}

NEON_SYMBOL_PLACEHOLDER_KEY = {
    # Mono-Colored Mana
    "w": Symbol(NEON_WHITE_MANA),
    "u": Symbol(NEON_BLUE_MANA),
    "b": Symbol(NEON_BLACK_MANA),
    "r": Symbol(NEON_RED_MANA),
    "g": Symbol(NEON_GREEN_MANA),
    "c": Symbol(NEON_COLORLESS_MANA),
    # Numbered Mana
    "0": Symbol(NEON_ZERO_MANA),
    "1": Symbol(NEON_ONE_MANA),
    "2": Symbol(NEON_TWO_MANA),
    "3": Symbol(NEON_THREE_MANA),
    "4": Symbol(NEON_FOUR_MANA),
    "5": Symbol(NEON_FIVE_MANA),
    "6": Symbol(NEON_SIX_MANA),
    "7": Symbol(NEON_SEVEN_MANA),
    "8": Symbol(NEON_EIGHT_MANA),
    "9": Symbol(NEON_NINE_MANA),
    # Tapping
    "t": Symbol(NEON_TAP),
    # Variable Mana
    "x": Symbol(NEON_X_MANA),
}

PIXEL_SYMBOL_RESAMPLE = Image.NEAREST

PIXEL_SYMBOL_PLACEHOLDER_KEY = {
    # Mono-Colored Mana
    "w": Symbol(PIXEL_WHITE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "u": Symbol(PIXEL_BLUE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "b": Symbol(PIXEL_BLACK_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "r": Symbol(PIXEL_RED_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "g": Symbol(PIXEL_GREEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "c": Symbol(PIXEL_COLORLESS_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    # Numbered Mana
    "0": Symbol(PIXEL_ZERO_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "1": Symbol(PIXEL_ONE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "2": Symbol(PIXEL_TWO_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "3": Symbol(PIXEL_THREE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "4": Symbol(PIXEL_FOUR_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "5": Symbol(PIXEL_FIVE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "6": Symbol(PIXEL_SIX_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "7": Symbol(PIXEL_SEVEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "8": Symbol(PIXEL_EIGHT_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "9": Symbol(PIXEL_NINE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "10": Symbol(PIXEL_TEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "11": Symbol(PIXEL_ELEVEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "12": Symbol(PIXEL_TWELVE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "13": Symbol(PIXEL_THIRTEEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "14": Symbol(PIXEL_FOURTEEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "15": Symbol(PIXEL_FIFTEEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "16": Symbol(PIXEL_SIXTEEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "20": Symbol(PIXEL_TWENTY_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    # Other Mono Mana
    "s": Symbol(PIXEL_SNOW_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    # Tapping
    "t": Symbol(PIXEL_TAP, resample=PIXEL_SYMBOL_RESAMPLE),
    # Standard Hybrid Mana
    "w/u": Symbol(PIXEL_WHITE_BLUE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "u/w": Symbol(PIXEL_WHITE_BLUE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "w/b": Symbol(PIXEL_WHITE_BLACK_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "b/w": Symbol(PIXEL_WHITE_BLACK_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "u/b": Symbol(PIXEL_BLUE_BLACK_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "b/u": Symbol(PIXEL_BLUE_BLACK_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "u/r": Symbol(PIXEL_BLUE_RED_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "r/u": Symbol(PIXEL_BLUE_RED_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "b/r": Symbol(PIXEL_BLACK_RED_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "r/b": Symbol(PIXEL_BLACK_RED_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "b/g": Symbol(PIXEL_BLACK_GREEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "g/b": Symbol(PIXEL_BLACK_GREEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "r/g": Symbol(PIXEL_RED_GREEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "g/r": Symbol(PIXEL_RED_GREEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "r/w": Symbol(PIXEL_RED_WHITE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "w/r": Symbol(PIXEL_RED_WHITE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "g/w": Symbol(PIXEL_GREEN_WHITE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "w/g": Symbol(PIXEL_GREEN_WHITE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "g/u": Symbol(PIXEL_GREEN_BLUE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "u/g": Symbol(PIXEL_GREEN_BLUE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "c/w": Symbol(PIXEL_COLORLESS_WHITE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "w/c": Symbol(PIXEL_COLORLESS_WHITE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "c/u": Symbol(PIXEL_COLORLESS_BLUE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "u/c": Symbol(PIXEL_COLORLESS_BLUE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "c/b": Symbol(PIXEL_COLORLESS_BLACK_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "b/c": Symbol(PIXEL_COLORLESS_BLACK_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "c/r": Symbol(PIXEL_COLORLESS_RED_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "r/c": Symbol(PIXEL_COLORLESS_RED_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "c/g": Symbol(PIXEL_COLORLESS_GREEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "g/c": Symbol(PIXEL_COLORLESS_GREEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    # Phyrexian Mana
    "wp": Symbol(PIXEL_WHITE_PHYREXIAN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "pw": Symbol(PIXEL_WHITE_PHYREXIAN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "up": Symbol(PIXEL_BLUE_PHYREXIAN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "pu": Symbol(PIXEL_BLUE_PHYREXIAN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "bp": Symbol(PIXEL_BLACK_PHYREXIAN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "pb": Symbol(PIXEL_BLACK_PHYREXIAN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "rp": Symbol(PIXEL_RED_PHYREXIAN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "pr": Symbol(PIXEL_RED_PHYREXIAN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "gp": Symbol(PIXEL_GREEN_PHYREXIAN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "pg": Symbol(PIXEL_GREEN_PHYREXIAN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "cp": Symbol(PIXEL_COLORLESS_PHYREXIAN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "pc": Symbol(PIXEL_COLORLESS_PHYREXIAN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    # Hybrid Generic Mana
    "2/w": Symbol(PIXEL_TWO_WHITE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "w/2": Symbol(PIXEL_TWO_WHITE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "2/u": Symbol(PIXEL_TWO_BLUE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "u/2": Symbol(PIXEL_TWO_BLUE_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "2/b": Symbol(PIXEL_TWO_BLACK_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "b/2": Symbol(PIXEL_TWO_BLACK_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "2/r": Symbol(PIXEL_TWO_RED_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "r/2": Symbol(PIXEL_TWO_RED_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "2/g": Symbol(PIXEL_TWO_GREEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "g/2": Symbol(PIXEL_TWO_GREEN_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    # Variable Mana
    "x": Symbol(PIXEL_X_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    "y": Symbol(PIXEL_Y_MANA, resample=PIXEL_SYMBOL_RESAMPLE),
    # Other
    "e": Symbol(PIXEL_ENERGY, recolorable=True, resample=PIXEL_SYMBOL_RESAMPLE),
}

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

# Anything missing here (hybrid, phyrexian, 10+, etc.) falls back to SYMBOL_PLACEHOLDER_KEY
BREAKING_NEWS_SYMBOL_PLACEHOLDER_KEY = {
    # Mono-Colored Mana
    "w": Symbol(BREAKING_NEWS_WHITE_MANA),
    "u": Symbol(BREAKING_NEWS_BLUE_MANA),
    "b": Symbol(BREAKING_NEWS_BLACK_MANA),
    "r": Symbol(BREAKING_NEWS_RED_MANA),
    "g": Symbol(BREAKING_NEWS_GREEN_MANA),
    "c": Symbol(BREAKING_NEWS_COLORLESS_MANA),
    # Numbered Mana
    "0": Symbol(BREAKING_NEWS_ZERO_MANA),
    "1": Symbol(BREAKING_NEWS_ONE_MANA),
    "2": Symbol(BREAKING_NEWS_TWO_MANA),
    "3": Symbol(BREAKING_NEWS_THREE_MANA),
    "4": Symbol(BREAKING_NEWS_FOUR_MANA),
    "5": Symbol(BREAKING_NEWS_FIVE_MANA),
    "6": Symbol(BREAKING_NEWS_SIX_MANA),
    "7": Symbol(BREAKING_NEWS_SEVEN_MANA),
    "8": Symbol(BREAKING_NEWS_EIGHT_MANA),
    "9": Symbol(BREAKING_NEWS_NINE_MANA),
    # Variable Mana
    "x": Symbol(BREAKING_NEWS_X_MANA),
    # Standard Hybrid Mana
    "w/u": Symbol(BREAKING_NEWS_WHITE_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/w": Symbol(BREAKING_NEWS_WHITE_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/b": Symbol(BREAKING_NEWS_WHITE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/w": Symbol(BREAKING_NEWS_WHITE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/b": Symbol(BREAKING_NEWS_BLUE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/u": Symbol(BREAKING_NEWS_BLUE_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/r": Symbol(BREAKING_NEWS_BLUE_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/u": Symbol(BREAKING_NEWS_BLUE_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/r": Symbol(BREAKING_NEWS_BLACK_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/b": Symbol(BREAKING_NEWS_BLACK_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/g": Symbol(BREAKING_NEWS_BLACK_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/b": Symbol(BREAKING_NEWS_BLACK_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/g": Symbol(BREAKING_NEWS_RED_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/r": Symbol(BREAKING_NEWS_RED_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/w": Symbol(BREAKING_NEWS_RED_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/r": Symbol(BREAKING_NEWS_RED_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/w": Symbol(BREAKING_NEWS_GREEN_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/g": Symbol(BREAKING_NEWS_GREEN_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/u": Symbol(BREAKING_NEWS_GREEN_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/g": Symbol(BREAKING_NEWS_GREEN_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/w": Symbol(BREAKING_NEWS_COLORLESS_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/c": Symbol(BREAKING_NEWS_COLORLESS_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/u": Symbol(BREAKING_NEWS_COLORLESS_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/c": Symbol(BREAKING_NEWS_COLORLESS_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/b": Symbol(BREAKING_NEWS_COLORLESS_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/c": Symbol(BREAKING_NEWS_COLORLESS_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/r": Symbol(BREAKING_NEWS_COLORLESS_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/c": Symbol(BREAKING_NEWS_COLORLESS_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/g": Symbol(BREAKING_NEWS_COLORLESS_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/c": Symbol(BREAKING_NEWS_COLORLESS_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    # Hybrid Generic Mana
    "2/w": Symbol(BREAKING_NEWS_TWO_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "w/2": Symbol(BREAKING_NEWS_TWO_WHITE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/u": Symbol(BREAKING_NEWS_TWO_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "u/2": Symbol(BREAKING_NEWS_TWO_BLUE_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/b": Symbol(BREAKING_NEWS_TWO_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "b/2": Symbol(BREAKING_NEWS_TWO_BLACK_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/r": Symbol(BREAKING_NEWS_TWO_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "r/2": Symbol(BREAKING_NEWS_TWO_RED_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/g": Symbol(BREAKING_NEWS_TWO_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "g/2": Symbol(BREAKING_NEWS_TWO_GREEN_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "2/c": Symbol(BREAKING_NEWS_TWO_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
    "c/2": Symbol(BREAKING_NEWS_TWO_COLORLESS_MANA, HYBRID_MANA_SYMBOL_SIZE_MULT),
}

# Showcase Burning Revelations Mana Symbols (generated by tools/build_burning_revelations_mana_symbols.py)
BURNING_REVELATIONS_MANA_PATH = f"{MANA_SYMBOLS_PATH}/showcase/burning_revelations"
_BURNING_REVELATIONS_COLORS = {"w": "white", "u": "blue", "b": "black", "r": "red", "g": "green"}
_BURNING_REVELATIONS_HYBRIDS = (
    ("w", "u"),
    ("w", "b"),
    ("u", "b"),
    ("u", "r"),
    ("b", "r"),
    ("b", "g"),
    ("r", "g"),
    ("r", "w"),
    ("g", "w"),
    ("g", "u"),
)
BURNING_REVELATIONS_SYMBOL_PLACEHOLDER_KEY = {
    # Mono-Colored Mana
    **{
        key: Symbol(open_image(f"{BURNING_REVELATIONS_MANA_PATH}/mono/{name}.png"))
        for key, name in {**_BURNING_REVELATIONS_COLORS, "c": "colorless"}.items()
    },
    # Numbered Mana
    **{str(n): Symbol(open_image(f"{BURNING_REVELATIONS_MANA_PATH}/mono/{n}.png")) for n in range(21)},
    # Variable Mana
    **{v: Symbol(open_image(f"{BURNING_REVELATIONS_MANA_PATH}/variable/{v}.png")) for v in "xyz"},
    # Tap
    "t": Symbol(open_image(f"{BURNING_REVELATIONS_MANA_PATH}/tap/tap.png")),
    # Standard Hybrid Mana, either order
    **{
        f"{a}/{b}": Symbol(
            open_image(
                f"{BURNING_REVELATIONS_MANA_PATH}/hybrid/"
                f"{_BURNING_REVELATIONS_COLORS[first]}_{_BURNING_REVELATIONS_COLORS[second]}.png"
            ),
            HYBRID_MANA_SYMBOL_SIZE_MULT,
        )
        for first, second in _BURNING_REVELATIONS_HYBRIDS
        for a, b in ((first, second), (second, first))
    },
}

# Showcase Slay the Spire Mana Symbols (generated by tools/build_slay_the_spire_mana_symbols.py)
SLAY_THE_SPIRE_MANA_PATH = f"{MANA_SYMBOLS_PATH}/the_one_set/showcase/slay_the_spire"
_SLAY_THE_SPIRE_COLORS = {"w": "white", "u": "blue", "b": "black", "r": "red", "g": "green"}


def _slay_the_spire_symbol(name: str, size_mult: float = 1.0) -> Symbol:
    """
    A Slay the Spire mana symbol, scaled up so the gem itself (not its faint shadow) is as big as a standard symbol,
    which fills its whole image.
    """

    image = open_image(f"{SLAY_THE_SPIRE_MANA_PATH}/{name}.png")
    if image is None:
        return Symbol(image)
    left, top, right, bottom = image.getchannel("A").point(lambda alpha: 255 if alpha > 128 else 0).getbbox()
    return Symbol(image, size_mult * max(image.size) / max(right - left, bottom - top))


SLAY_THE_SPIRE_SYMBOL_PLACEHOLDER_KEY = {
    # Mono-Colored Mana
    **{
        key: _slay_the_spire_symbol(f"mono/{name}")
        for key, name in {**_SLAY_THE_SPIRE_COLORS, "c": "colorless"}.items()
    },
    # Numbered Mana
    **{str(n): _slay_the_spire_symbol(f"mono/{n}") for n in range(21)},
    # Variable Mana
    **{v: _slay_the_spire_symbol(f"variable/{v}") for v in "xyz"},
    # Tap
    "t": _slay_the_spire_symbol("tap/tap"),
    # Energy (the Regent's star gem)
    "e": _slay_the_spire_symbol("energy"),
    # Standard Hybrid Mana, either order
    **{
        f"{a}/{b}": _slay_the_spire_symbol(
            f"hybrid/{_SLAY_THE_SPIRE_COLORS[first]}_{_SLAY_THE_SPIRE_COLORS[second]}", HYBRID_MANA_SYMBOL_SIZE_MULT
        )
        for first, second in _BURNING_REVELATIONS_HYBRIDS
        for a, b in ((first, second), (second, first))
    },
    # Colorless Hybrid Mana, either order
    **{
        key: _slay_the_spire_symbol(f"hybrid/colorless_{name}", HYBRID_MANA_SYMBOL_SIZE_MULT)
        for color, name in _SLAY_THE_SPIRE_COLORS.items()
        for key in (f"c/{color}", f"{color}/c")
    },
    # Hybrid Generic Mana, either order
    **{
        key: _slay_the_spire_symbol(f"hybrid/generic/{name}", HYBRID_MANA_SYMBOL_SIZE_MULT)
        for color, name in {**_SLAY_THE_SPIRE_COLORS, "c": "colorless"}.items()
        for key in (f"2/{color}", f"{color}/2")
    },
}

# Planeswalker Abilities
PLANESWALKER_ABILITY_BODY_EVEN = Symbol(open_image(f"{FRAMES_PATH}/planeswalker/ability/body/even.png"))
PLANESWALKER_ABILITY_BODY_ODD = Symbol(open_image(f"{FRAMES_PATH}/planeswalker/ability/body/odd.png"))
PLANESWALKER_ABILITY_TOP_EVEN = Symbol(open_image(f"{FRAMES_PATH}/planeswalker/ability/top/even.png"))
PLANESWALKER_ABILITY_TOP_ODD = Symbol(open_image(f"{FRAMES_PATH}/planeswalker/ability/top/odd.png"))
PLANESWALKER_ABILITY_BODY_SOLID_EVEN = Symbol(open_image(f"{FRAMES_PATH}/planeswalker/ability/body/solid/even.png"))
PLANESWALKER_ABILITY_BODY_SOLID_ODD = Symbol(open_image(f"{FRAMES_PATH}/planeswalker/ability/body/solid/odd.png"))
PLANESWALKER_ABILITY_TOP_SOLID_EVEN = Symbol(open_image(f"{FRAMES_PATH}/planeswalker/ability/top/solid/even.png"))
PLANESWALKER_ABILITY_TOP_SOLID_ODD = Symbol(open_image(f"{FRAMES_PATH}/planeswalker/ability/top/solid/odd.png"))

# Planeswalker Ability Cost Borders
PLANESWALKER_ABILITY_COST_BORDER_POSITIVE = Symbol(open_image(f"{FRAMES_PATH}/planeswalker/ability/cost/positive.png"))
PLANESWALKER_ABILITY_COST_BORDER_NEGATIVE = Symbol(open_image(f"{FRAMES_PATH}/planeswalker/ability/cost/negative.png"))
PLANESWALKER_ABILITY_COST_BORDER_NEUTRAL = Symbol(open_image(f"{FRAMES_PATH}/planeswalker/ability/cost/neutral.png"))

# Saga
SAGA_CHAPTER_FRAME = Symbol(open_image(f"{FRAMES_PATH}/saga/chapter.png"))
SAGA_CHAPTER_DIVIDING_LINE = Symbol(open_image(f"{FRAMES_PATH}/saga/divider.png"), (1.0, 0.67))
SAGA_BANNER_STRIPE = Symbol(open_image(f"{FRAMES_PATH}/saga/banner_stripe.png"))

# Class
CLASS_HEADER = Symbol(open_image(f"{FRAMES_PATH}/class/header.png"))

# Future Shifted
FUTURE_SHIFTED_TYPE_ICON_KEY = {
    "artifact": Symbol(open_image(f"{FRAMES_PATH}/showcase/future/type_icon/artifact.png")),
    "creature": Symbol(open_image(f"{FRAMES_PATH}/showcase/future/type_icon/creature.png")),
    "enchantment": Symbol(open_image(f"{FRAMES_PATH}/showcase/future/type_icon/enchantment.png")),
    "instant": Symbol(open_image(f"{FRAMES_PATH}/showcase/future/type_icon/instant.png")),
    "land": Symbol(open_image(f"{FRAMES_PATH}/showcase/future/type_icon/land.png")),
    "planeswalker": Symbol(open_image(f"{FRAMES_PATH}/showcase/future/type_icon/planeswalker.png")),
    "sorcery": Symbol(open_image(f"{FRAMES_PATH}/showcase/future/type_icon/sorcery.png")),
    "multitype": Symbol(open_image(f"{FRAMES_PATH}/showcase/future/type_icon/multitype.png")),
}

# Lorcana
LORCANA_MANA_COST_MEDALLION = Symbol(open_image(f"{FRAMES_PATH}/the_one_set/showcase/lorcana/mana_cost/medallion.png"))
LORCANA_MANA_COST_HEXAGON = Symbol(open_image(f"{FRAMES_PATH}/the_one_set/showcase/lorcana/mana_cost/hexagon.png"))

# Slay the Spire
SLAY_THE_SPIRE_PATH = f"{FRAMES_PATH}/the_one_set/showcase/slay_the_spire"
SLAY_THE_SPIRE_MANA_COST_ORBS = {
    color: Symbol(open_image(f"{SLAY_THE_SPIRE_PATH}/mana_cost/{color}.png"))
    for color in ("white", "blue", "black", "red", "green", "colorless")
}
SLAY_THE_SPIRE_TYPE_PLAQUES = {
    rarity: open_image(f"{SLAY_THE_SPIRE_PATH}/type_plaque/{rarity}.png")
    for rarity in ("common", "uncommon", "rare", "mythic", "lato")
}

# Other
RULES_DIVIDING_LINE = Symbol(open_image("images/other/divider.png"))
LIGHT_RULES_DIVIDING_LINE = Symbol(open_image("images/other/light_divider.png"))
BURNING_REVELATIONS_RULES_DIVIDING_LINE = Symbol(open_image("images/other/burning_revelations_divider.png"))
LORCANA_RULES_DIVIDING_LINE = Symbol(open_image("images/other/lorcana_divider.png"))
ARTIST_BRUSH = Symbol(open_image("images/collector_info/artist_brush.png"), 1.25)
BLACK_BRUSH = Symbol(open_image("images/collector_info/black_brush.png"), recolorable=True)
