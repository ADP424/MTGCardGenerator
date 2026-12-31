import re

from model.Symbol import Symbol
from utils import LazyImage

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
    "showcase/borderless": (1500, 2100),
    "showcase/borderless/mask": (2010, 2814),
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
    "showcase/storybook/adventure": (2010, 2814),
    "showcase/storybook/adventure/alternate": (1500, 2100),
    "showcase/storybook/legendary_crown": (2010, 2814),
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


# Frame directories that reuse another directory's images (so you type "{key}/" and it replaces with "{value}/")
FRAME_DIRECTORY_ALIASES: dict[str, str] = {
    "case": "class",
}


def resolve_frame_path(frame_path: str) -> str:
    """
    Swap the top-level directory of a frame path for the one its images are really in, if it's an
    alias in `FRAME_DIRECTORY_ALIASES`.

    Parameters
    ----------
    frame_path: str
        A frame path relative to `FRAMES_PATH`, without a leading slash or trailing ".png"
        (e.g. "case/enchantment/green").

    Returns
    -------
    str
        The path to the actual frame (e.g. "class/enchantment/green").
    """

    directory, separator, rest = frame_path.partition("/")
    return f"{FRAME_DIRECTORY_ALIASES.get(directory, directory)}{separator}{rest}"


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


#########
# FONTS #
#########

# RegularCard
BELEREN_BOLD = "fonts/beleren/beleren_bold.ttf"
BELEREN_BOLD_SMALL_CAPS = "fonts/beleren/beleren_bold_smallcaps.ttf"
GOTHAM_BOLD = "fonts/gotham/gotham_bold.ttf"
MPLANTIN = "fonts/mplantin/mplantin.ttf"
MPLANTIN_ITALICS = "fonts/mplantin/mplantin_italics.ttf"

# BreakingNews
SALOON_GIRL = "fonts/saloon_girl/saloon_girl.ttf"

# BurningRevelations
BURNING_REVELATIONS = "fonts/burning_revelations/burning_revelations.ttf"

# Chat
BARLOW = "fonts/barlow/barlow.ttf"
BARLOW_ITALICS = "fonts/barlow/barlow_italics.ttf"
VERAMONO_BOLD = "fonts/veramono/veramono_bold.ttf"

# Coup
ETHNOCENTRIC_ITALICS = "fonts/ethnocentric/ethnocentric_italics.ttf"
MAXIMILIEN_REGULAR = "fonts/maximilien_regular/maximilien_regular.ttf"

# DemotivationalPoster
TIMES_NEW_ROMAN = "fonts/times_new_roman/times_new_roman.ttf"

# DemotivationalPoster, Monopoly
NEUE_KABEL = "fonts/neue_kabel/neue_kabel.ttf"

# DemotivationalPoster, Playtest
LATO = "fonts/lato/lato.ttf"
LATO_BOLD = "fonts/lato/lato_bold.ttf"
LATO_ITALICS = "fonts/lato/lato_italics.ttf"

# DIRECTIVE_FONTS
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

# DndModule
SOUVENIR_BOLD = "fonts/souvenir/souvenir_bold.otf"
SOUVENIR_MEDIUM = "fonts/souvenir/souvenir_medium.otf"

# EighthEdition
MATRIX_BOLD_SMALL_CAPS = "fonts/matrix/matrix_bold_small_caps.ttf"

# EighthEdition, Invention, TextlessInvention
MATRIX_BOLD = "fonts/matrix/matrix_bold.ttf"

# Invention, TextlessInvention
MATRIX = "fonts/matrix/matrix.ttf"

# JapaneseMysticalArchiveHorizontal
DF_MARU_GOTHIC = "fonts/df_maru_gothic/df_maru_gothic.ttf"
KLEE_ONE = "fonts/klee_one/klee_one.ttf"
NUD_MOTOYA_EX_APORO = "fonts/nud_motoya_ex_aporo/nud_motoya_ex_aporo.ttf"

# Lorcana
CABIN_CONDENSED = "fonts/cabin/cabin_condensed.ttf"
CABIN_CONDENSED_BOLD = "fonts/cabin/cabin_condensed_bold.ttf"
CABIN_CONDENSED_ITALICS = "fonts/cabin/cabin_condensed_italics.ttf"
CABIN_CONDENSED_BOLD_ITALICS = "fonts/cabin/cabin_condensed_bold_italics.ttf"

# Monopoly
COPPERPLATE_GOTHIC_BOLD = "fonts/copperplate_gothic/copperplate_gothic_bold.ttf"
NEUE_KABEL_ITALICS = "fonts/neue_kabel/neue_kabel_italics.ttf"

# OriginalCard
GOUDY_MEDIEVAL = "fonts/goudy_medieval/goudy_medieval.ttf"

# Pipboy
NEO_SANS = "fonts/neo_sans/neo_sans.ttf"
NEO_SANS_ITALICS = "fonts/neo_sans/neo_sans_italics.ttf"
OCR_A = "fonts/ocr_a/ocr_a.ttf"

# Pixel
PIXEL = "fonts/pixel/pixel_regular.ttf"

# Pokemon
GILL_SANS = "fonts/gill_sans/gill_sans.ttf"
GILL_SANS_BOLD = "fonts/gill_sans/gill_sans_bold.ttf"
GILL_SANS_ITALICS = "fonts/gill_sans/gill_sans_italics.ttf"
GILL_SANS_BOLD_ITALICS = "fonts/gill_sans/gill_sans_bold_italics.ttf"

# SlayTheSpire
BITTER_ITALICS = "fonts/bitter/bitter_medium_italics.ttf"
KREON = "fonts/kreon/kreon.ttf"
KREON_BOLD = "fonts/kreon/kreon_bold.ttf"

# TVNews
HELVETICA_NEUE_MEDIUM = "fonts/helvetica_neue/helvetica_neue_medium.ttf"
HELVETICA_NEUE_ITALICS = "fonts/helvetica_neue/helvetica_neue_italics.ttf"

# TVNews, WantedPoster
ARIAL_BLACK = "fonts/arial_black/arial_black.ttf"

# WantedPoster
DAVISON_AMERICANA = "fonts/davison_americana/davison_americana.ttf"
DECOUR_CONDENSED = "fonts/decour/decour_condensed.ttf"
DECOUR_CONDENSED_ITALICS = "fonts/decour/decour_condensed_italics.ttf"
OFFICINA_SERIF_BLACK = "fonts/officina/officina_serif_black.ttf"

# Unused
MPLANTIN_BOLD = "fonts/mplantin/mplantin_bold.ttf"
BARLOW_BOLD = "fonts/barlow/barlow_bold.ttf"
HELVETICA_NEUE_BOLD = "fonts/helvetica_neue/helvetica_neue_bold.ttf"
KLEE_ONE_SEMI_BOLD = "fonts/klee_one/klee_one_semi_bold.ttf"
VERAMONO = "fonts/veramono/veramono.ttf"
VERAMONO_ITALICS = "fonts/veramono/veramono_italics.ttf"


###########################
# FORMATTING & DIMENSIONS #
###########################

# Mana Symbols
HYBRID_MANA_SYMBOL_SIZE_MULT = 1.25
MANA_COLOR_NAMES = {"w": "white", "u": "blue", "b": "black", "r": "red", "g": "green"}
HYBRID_COLOR_PAIRS = (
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


##########
# IMAGES #
##########

# Mono-Colored Mana
WHITE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/white.png")
BLUE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/blue.png")
BLACK_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/black.png")
RED_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/red.png")
GREEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/green.png")
COLORLESS_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/colorless.png")

# Mono-Colored Mana (PYCOK)
PURPLE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/pycok/purple.png")
YELLOW_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/pycok/yellow.png")
CYAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/pycok/cyan.png")
ORANGE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/pycok/orange.png")
PINK_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/pycok/pink.png")

# Numbered Mana
ZERO_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/0.png")
ONE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/1.png")
TWO_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/2.png")
THREE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/3.png")
FOUR_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/4.png")
FIVE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/5.png")
SIX_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/6.png")
SEVEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/7.png")
EIGHT_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/8.png")
NINE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/9.png")
TEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/10.png")
ELEVEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/11.png")
TWELVE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/12.png")
THIRTEEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/13.png")
FOURTEEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/14.png")
FIFTEEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/15.png")
SIXTEEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/16.png")
SEVENTEEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/17.png")
EIGHTEEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/18.png")
NINETEEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/19.png")
TWENTY_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/20.png")
HALF_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/half.png")
INFINITY_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/infinity.png")

# Other Mono Mana
SNOW_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/snow.png")
LOVE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/the_one_set/love.png")
TRIANGLE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/the_one_set/triangle.png")

# Tapping
TAP = LazyImage(f"{MANA_SYMBOLS_PATH}/tap/tap.png")
UNTAP = LazyImage(f"{MANA_SYMBOLS_PATH}/tap/untap.png")

# Standard Hybrid Mana
WHITE_BLUE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/white_blue.png")
WHITE_BLACK_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/white_black.png")
BLUE_BLACK_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/blue_black.png")
BLUE_RED_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/blue_red.png")
BLACK_RED_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/black_red.png")
BLACK_GREEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/black_green.png")
RED_GREEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/red_green.png")
RED_WHITE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/red_white.png")
GREEN_WHITE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/green_white.png")
GREEN_BLUE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/green_blue.png")
COLORLESS_WHITE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/colorless_white.png")
COLORLESS_BLUE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/colorless_blue.png")
COLORLESS_BLACK_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/colorless_black.png")
COLORLESS_RED_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/colorless_red.png")
COLORLESS_GREEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/colorless_green.png")

# Phyrexian Mana
WHITE_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/phyrexian/white.png")
BLUE_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/phyrexian/blue.png")
BLACK_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/phyrexian/black.png")
RED_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/phyrexian/red.png")
GREEN_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/phyrexian/green.png")
COLORLESS_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/mono/phyrexian/colorless.png")

# Hybrid Generic Mana
TWO_WHITE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/generic/white.png")
TWO_BLUE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/generic/blue.png")
TWO_BLACK_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/generic/black.png")
TWO_RED_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/generic/red.png")
TWO_GREEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/generic/green.png")
TWO_COLORLESS_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/generic/colorless.png")
TWO_SNOW_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/generic/snow.png")

# Hybrid Phyrexian Mana
WHITE_BLUE_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/phyrexian/white_blue.png")
WHITE_BLACK_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/phyrexian/white_black.png")
BLUE_BLACK_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/phyrexian/blue_black.png")
BLUE_RED_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/phyrexian/blue_red.png")
BLACK_RED_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/phyrexian/black_red.png")
BLACK_GREEN_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/phyrexian/black_green.png")
RED_GREEN_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/phyrexian/red_green.png")
RED_WHITE_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/phyrexian/red_white.png")
GREEN_WHITE_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/phyrexian/green_white.png")
GREEN_BLUE_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/phyrexian/green_blue.png")

# Hybrid Generic Phyrexian Mana
TWO_WHITE_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/generic/phyrexian/white.png")
TWO_BLUE_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/generic/phyrexian/blue.png")
TWO_BLACK_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/generic/phyrexian/black.png")
TWO_RED_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/generic/phyrexian/red.png")
TWO_GREEN_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/generic/phyrexian/green.png")
TWO_COLORLESS_PHYREXIAN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/generic/phyrexian/colorless.png")

# Snow Hybrid Mana
SNOW_COLORLESS_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/hybrid/snow_colorless.png")

# Love Hybrid Mana
LOVE_WHITE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/the_one_set/hybrid/love_white.png")
LOVE_BLUE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/the_one_set/hybrid/love_blue.png")
LOVE_BLACK_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/the_one_set/hybrid/love_black.png")
LOVE_RED_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/the_one_set/hybrid/love_red.png")
LOVE_GREEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/the_one_set/hybrid/love_green.png")
LOVE_COLORLESS_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/the_one_set/hybrid/love_colorless.png")

# Other Hybrid Mana
SNOW_LOVE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/the_one_set/hybrid/snow_love.png")

# Standard Trybrid Mana
WHITE_BLUE_BLACK_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/trybrid/white_blue_black.png")
BLUE_RED_WHITE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/trybrid/blue_red_white.png")
GREEN_WHITE_BLUE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/trybrid/green_white_blue.png")
RED_WHITE_BLACK_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/trybrid/red_white_black.png")
WHITE_BLACK_GREEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/trybrid/white_black_green.png")
RED_GREEN_WHITE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/trybrid/red_green_white.png")
BLUE_BLACK_RED_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/trybrid/blue_black_red.png")
BLACK_GREEN_BLUE_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/trybrid/black_green_blue.png")
GREEN_BLUE_RED_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/trybrid/green_blue_red.png")
BLACK_RED_GREEN_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/trybrid/black_red_green.png")
WHITE_BLUE_COLORLESS_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/trybrid/white_blue_colorless.png")
WHITE_BLACK_COLORLESS_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/trybrid/white_black_colorless.png")
BLUE_BLACK_COLORLESS_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/trybrid/blue_black_colorless.png")
BLUE_RED_COLORLESS_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/trybrid/blue_red_colorless.png")
BLACK_RED_COLORLESS_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/trybrid/black_red_colorless.png")
BLACK_GREEN_COLORLESS_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/trybrid/black_green_colorless.png")
RED_GREEN_COLORLESS_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/trybrid/red_green_colorless.png")
RED_WHITE_COLORLESS_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/trybrid/red_white_colorless.png")
GREEN_WHITE_COLORLESS_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/trybrid/green_white_colorless.png")
GREEN_BLUE_COLORLESS_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/trybrid/green_blue_colorless.png")

# Complex Trybrid Mana
BLACK_DOUBLE_GREEN_PHYREXIAN_SNOW_MANA = LazyImage(
    f"{MANA_SYMBOLS_PATH}/trybrid/complex/black_double_green_phyrexian_snow.png"
)

# Variable Mana
X_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/variable/x.png")
Y_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/variable/y.png")
Z_MANA = LazyImage(f"{MANA_SYMBOLS_PATH}/variable/z.png")

# Other
ENERGY = LazyImage(f"{MANA_SYMBOLS_PATH}/energy.png")
TICKET = LazyImage(f"{MANA_SYMBOLS_PATH}/ticket.png")


# Old (5th Edition / 6th Edition / 7th Edition) Mana Symbols
OLD_TAP = LazyImage(f"{MANA_SYMBOLS_PATH}/old/tap/old_tap.png")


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

# Other
RULES_DIVIDING_LINE = Symbol(LazyImage("images/other/divider.png"))
LIGHT_RULES_DIVIDING_LINE = Symbol(LazyImage("images/other/light_divider.png"))
ARTIST_BRUSH = Symbol(LazyImage("images/collector_info/artist_brush.png"), 1.25)
BLACK_BRUSH = Symbol(LazyImage("images/collector_info/black_brush.png"), recolorable=True)
