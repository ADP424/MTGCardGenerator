import argparse
import copy
import csv
import glob
import json
import os
import re
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from contextlib import nullcontext
from datetime import datetime
from typing import Callable, NamedTuple

from PIL import Image

from constants import (
    CARD_ADDITIONAL_TITLES,
    CARD_ALL_SETS,
    CARD_ART_FALLBACKS,
    CARD_ARTIST,
    CARD_BACKSIDES,
    CARD_CATEGORY,
    CARD_CREATION_DATE,
    CARD_DESCRIPTOR,
    CARD_FOOTER_LARGEST_INDEX,
    CARD_FRAME_LAYOUT,
    CARD_FRAME_LAYOUT_EXTRAS,
    CARD_FRAMES,
    CARD_FRONTSIDE,
    CARD_INDEX,
    CARD_LANGUAGE,
    CARD_ORDERER,
    CARD_ORIGINAL,
    CARD_OVERLAYS,
    CARD_RARITY,
    CARD_SET,
    CARD_SPELLBOOK,
    CARD_SPELLBOOKS,
    CARD_TITLE,
    FRAME_LAYOUT_EXTRAS_LIST,
    GOOGLE_CREDENTIALS_PATH,
    INPUT_ART_PATH,
    INPUT_CARDS_PATH,
    INPUT_SPREADSHEETS_PATH,
    OUTPUT_ART_PATH,
    OUTPUT_CARDS_PATH,
    OUTPUT_TILES_PATH,
    REQUIRED_COLUMNS,
    SETTINGS_PATH,
)
from log import decrease_log_indent, increase_log_indent, log, reset_log
from model.adventure.Adventure import Adventure
from model.battle.Battle import Battle
from model.battle.TransformBattle import TransformBattle
from model.case.Case import Case
from model.class_.Class import Class
from model.conspiracy.Conspiracy import Conspiracy
from model.custom.Neon import Neon
from model.custom.Pokemon import Pokemon
from model.dungeon.Dungeon import Dungeon
from model.dungeon.ExpandedDungeonGlobal import ExpandedDungeonGlobal
from model.dungeon.ExpandedDungeonLocal import ExpandedDungeonLocal
from model.leveler.Leveler import Leveler
from model.modal.ModalBackside import ModalBackside
from model.modal.ModalFrontside import ModalFrontside
from model.modal.short.ShortModalBackside import ShortModalBackside
from model.modal.short.ShortModalFrontside import ShortModalFrontside
from model.mutate.Mutate import Mutate
from model.old.AlphaBetaUnlimited import AlphaBetaUnlimited
from model.old.eighth.EighthEdition import EighthEdition
from model.old.FourthEdition import FourthEdition
from model.omen.Omen import Omen
from model.planeswalker.Planeswalker import Planeswalker
from model.prepare.Prepare import Prepare
from model.pycok.Edifice import Edifice
from model.regular.RegularCard import RegularCard
from model.regular.RegularSplitRulesText import RegularSplitRulesText
from model.room.Room import Room
from model.saga.Saga import Saga
from model.saga.TransformSaga import TransformSaga
from model.showcase.Borderless import Borderless
from model.showcase.BreakingNews import BreakingNews
from model.showcase.BurningRevelations import BurningRevelations
from model.showcase.ClearTextbox import ClearTextbox
from model.showcase.Crystal import Crystal
from model.showcase.DndModule import DndModule
from model.showcase.double_feature.DoubleFeature import DoubleFeature
from model.showcase.double_feature.DoubleFeaturePlaneswalker import (
    DoubleFeaturePlaneswalker,
)
from model.showcase.Draconic import Draconic
from model.showcase.Elemental import Elemental
from model.showcase.extended.Extended import Extended
from model.showcase.extended.ShortExtended import ShortExtended
from model.showcase.Frameless import Frameless
from model.showcase.full_art_basic.FullArtBasicSNC import FullArtBasicSNC
from model.showcase.full_art_basic.FullArtBasicTHB import FullArtBasicTHB
from model.showcase.FullText import FullText
from model.showcase.FutureShifted import FutureShifted
from model.showcase.invention.Invention import Invention
from model.showcase.invention.TextlessInvention import TextlessInvention
from model.showcase.Japan import Japan
from model.showcase.lotr.Ring import RingLOTR
from model.showcase.lotr.Scroll import ScrollLOTR
from model.showcase.mystical_archive.japan.JapaneseMysticalArchive import (
    JapaneseMysticalArchive,
)
from model.showcase.mystical_archive.japan.JapaneseMysticalArchiveHorizontal import (
    JapaneseMysticalArchiveHorizontal,
)
from model.showcase.neon.NeonDynasty import NeonDynasty
from model.showcase.neon.ShortNeonDynasty import ShortNeonDynasty
from model.showcase.Pipboy import Pipboy
from model.showcase.pixel.Pixel import Pixel
from model.showcase.pixel.ShortPixel import ShortPixel
from model.showcase.Playtest import Playtest
from model.showcase.promo.ExtendedPromo import ExtendedPromo
from model.showcase.promo.OpenHousePromo import OpenHousePromo
from model.showcase.promo.Promo import Promo
from model.showcase.Samurai import Samurai
from model.showcase.Sketch import Sketch
from model.showcase.StainedGlass import StainedGlass
from model.showcase.storybook.Storybook import Storybook
from model.showcase.storybook.StorybookAdventure import StorybookAdventure
from model.showcase.storybook.StorybookAdventureMultiverseLegends import (
    StorybookAdventureMultiverseLegends,
)
from model.showcase.textless.MagicFest2025 import MagicFest2025
from model.showcase.textless.Textless import Textless
from model.showcase.Vault import Vault
from model.showcase.WantedPoster import WantedPoster
from model.showcase.Woodland import Woodland
from model.showcase.Zendikar import Zendikar
from model.split.fuse.Fuse import Fuse
from model.split.Split import Split
from model.the_one_set.showcase.Chat import Chat
from model.the_one_set.showcase.Coup import Coup
from model.the_one_set.showcase.Lorcana import Lorcana
from model.the_one_set.showcase.meme.DemotivationalPoster import DemotivationalPoster
from model.the_one_set.showcase.Monopoly import Monopoly
from model.the_one_set.showcase.news.TVNews import TVNews
from model.the_one_set.showcase.Poker import Poker
from model.the_one_set.showcase.SlayTheSpire import (
    SlayTheSpire,
    SlayTheSpireAttack,
    SlayTheSpireAttackTransformFrontside,
    SlayTheSpirePower,
    SlayTheSpirePowerTransformFrontside,
    SlayTheSpireQuest,
    SlayTheSpireQuestTransformFrontside,
    SlayTheSpireSkill,
    SlayTheSpireSkillTransformFrontside,
    SlayTheSpireTransformFrontside,
)
from model.the_one_set.showcase.transparent.Transparent import Transparent
from model.token.DayNightToken import DayNightToken
from model.token.Emblem import Emblem
from model.token.InitiativeToken import InitiativeToken
from model.token.Jumpstart2022Token import Jumpstart2022Token
from model.token.Magic2015Token import Magic2015Token
from model.token.MarkerToken import MarkerToken
from model.token.MonarchToken import MonarchToken
from model.token.OldToken import OldToken
from model.token.ShortToken import ShortToken
from model.token.TallToken import TallToken
from model.token.TextlessMagic2015Token import TextlessMagic2015Token
from model.token.TextlessToken import TextlessToken
from model.token.Token import Token
from model.token.transform.backside.TextlessTokenTransformBackside import (
    TextlessTokenTransformBackside,
)
from model.token.transform.backside.TokenTransformBackside import (
    TokenTransformBackside,
)
from model.token.transform.frontside.TextlessTokenTransformFrontside import (
    TextlessTokenTransformFrontside,
)
from model.token.transform.frontside.TokenTransformFrontside import (
    TokenTransformFrontside,
)
from model.token.UngluedToken import UngluedToken
from model.transform.meld.MeldBacksideBottom import MeldBacksideBottom
from model.transform.meld.MeldBacksideMiddle import MeldBacksideMiddle
from model.transform.meld.MeldBacksideTop import MeldBacksideTop
from model.transform.TransformBackside import TransformBackside
from model.transform.TransformFrontside import TransformFrontside
from utils import (
    alpha_composite_clipped,
    cardname_to_filename,
    get_card_key,
    open_image,
    str_to_datetime,
    str_to_int,
)

ACTIONS = ["render", "tile", "art-extract", "art-audit"]

# How hard to compress output PNGs, from 0 (fastest) to 9 (smallest)
DEFAULT_COMPRESSION_LEVEL = 6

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


def read_rows_from_csv(filepath: str) -> list[dict[str, str]]:
    """
    Read all data rows from a CSV file as a list of column-to-value dicts.

    The file's header row is checked against REQUIRED_COLUMNS. If any are
    missing the file is skipped and the missing columns are logged.

    Parameters
    ----------
    filepath: str
        The path to the CSV file to read.

    Returns
    -------
    list[dict[str, str]]
        One dict per data row, mapping column headers to stripped cell values.
    """

    rows = []
    with open(filepath, "r", encoding="utf8") as f:
        reader = csv.reader(f)
        columns = next(reader)

        missing = REQUIRED_COLUMNS - {col.strip() for col in columns}
        if missing:
            log(f"Skipping '{filepath}': missing required columns: {sorted(missing)}")
            return rows

        for row in reader:
            rows.append(dict(zip(columns, [element.strip() for element in row])))
    return rows


def read_rows_from_xlsx(filepath: str, tabs_whitelist: list[str] = None) -> list[dict[str, str]]:
    """
    Read all data rows from every sheet of an XLSX workbook as column-to-value dicts.

    Each sheet is expected to have a header row followed by data rows, matching the same
    column names used by the CSV files. Sheets with no data rows are skipped. All cell values
    are converted to stripped strings; None cells become empty strings.

    Each sheet's header row is checked against REQUIRED_COLUMNS. If any are missing the
    sheet is skipped and the missing columns are logged.

    Parameters
    ----------
    filepath: str
        The path to the XLSX file to read.

    tabs_whitelist: list[str], optional
        If provided, only process sheets whose names appear in this list (case-insensitive).
        Process all sheets by default.

    Returns
    -------
    list[dict[str, str]]
        One dict per data row, mapping column headers to stripped cell values.
    """

    def _xlsx_cell_to_str(cell) -> str:
        """
        Stringify an XLSX cell value, formatting datetimes as a bare date (no time).
        """

        if cell is None:
            return ""
        if isinstance(cell, datetime):
            return cell.strftime("%m/%d/%Y")
        return str(cell).strip()

    import openpyxl  # imported here so worker processes, which never read spreadsheets, don't load it

    rows = []
    tabs_whitelist_lower = [t.lower() for t in tabs_whitelist] if tabs_whitelist is not None else None
    workbook = openpyxl.load_workbook(filepath, read_only=True, data_only=True)
    for sheet in workbook.worksheets:
        if tabs_whitelist_lower is not None and sheet.title.lower() not in tabs_whitelist_lower:
            continue
        row_iter = sheet.iter_rows(values_only=True)
        header = next(row_iter, None)
        if header is None:
            continue
        columns = [str(c).strip() if c is not None else "" for c in header]

        missing = REQUIRED_COLUMNS - set(columns)
        if missing:
            log(f"Skipping tab '{sheet.title}' in '{filepath}': missing required columns: {sorted(missing)}")
            continue

        for row in row_iter:
            padded_row = list(row) + [None] * (len(columns) - len(row))
            rows.append({col: _xlsx_cell_to_str(cell) for col, cell in zip(columns, padded_row)})
    workbook.close()
    return rows


def extract_google_spreadsheet_id(id_or_url: str) -> str:
    """
    Extract a Google Sheets spreadsheet ID from a full URL, or return the string as-is if
    it is already a bare ID.

    Parameters
    ----------
    id_or_url: str
        A Google Sheets URL (e.g. ``https://docs.google.com/spreadsheets/d/abc123/edit``)
        or a raw spreadsheet ID (e.g. ``abc123``).

    Returns
    -------
    str
        The spreadsheet ID.
    """

    match = re.match(r"https?://docs\.google\.com/spreadsheets/d/([a-zA-Z0-9_-]+)", id_or_url)
    if match:
        return match.group(1)
    return id_or_url.strip()


def fetch_google_sheet_tabs(spreadsheet, worksheets: list) -> dict[str, list[list[str]]] | None:
    """
    Fetch every cell of several worksheets in one request.

    Parameters
    ----------
    spreadsheet: gspread.Spreadsheet
        The spreadsheet the worksheets belong to.

    worksheets: list[gspread.Worksheet]
        The worksheets to fetch.

    Returns
    -------
    dict[str, list[list[str]]] | None
        Each worksheet's rows by its title, the same as `get_all_values` gives them. None if the
        request failed, in which case the worksheets should be read one at a time.
    """

    from gspread.utils import absolute_range_name, fill_gaps

    if len(worksheets) == 0:
        return {}

    try:
        response = spreadsheet.values_batch_get([absolute_range_name(worksheet.title) for worksheet in worksheets])
        return {
            worksheet.title: fill_gaps(value_range.get("values", [[]]))
            for worksheet, value_range in zip(worksheets, response["valueRanges"], strict=True)
        }
    except Exception as e:
        log(f"Couldn't fetch every tab at once, so reading them one at a time: {type(e).__name__}: {e}")
        return None


def read_rows_from_google_sheet(
    client,
    spreadsheet_id: str,
    tabs_whitelist: list[str] = None,
) -> list[dict[str, str]]:
    """
    Read all data rows from a Google Sheets spreadsheet as column-to-value dicts.

    Each worksheet's header row is checked against REQUIRED_COLUMNS. Worksheets with
    missing required columns are skipped with a log message.

    Parameters
    ----------
    client: gspread.Client
        An authorised gspread client.

    spreadsheet_id: str
        The Google Sheets spreadsheet ID.

    tabs_whitelist: list[str], optional
        If provided, only process worksheets whose names appear in this list
        (case-insensitive). Process all worksheets by default.

    Returns
    -------
    list[dict[str, str]]
        One dict per data row, mapping column headers to stripped cell values.
    """

    rows: list[dict[str, str]] = []
    tabs_whitelist_lower = [t.lower() for t in tabs_whitelist] if tabs_whitelist is not None else None

    try:
        spreadsheet = client.open_by_key(spreadsheet_id)
    except Exception as e:
        log(f"Could not open Google Sheet '{spreadsheet_id}': {type(e).__name__}: {e}")
        return rows

    worksheets = [
        worksheet
        for worksheet in spreadsheet.worksheets()
        if tabs_whitelist_lower is None or worksheet.title.lower() in tabs_whitelist_lower
    ]
    values_by_tab = fetch_google_sheet_tabs(spreadsheet, worksheets)

    for worksheet in worksheets:
        try:
            all_values = values_by_tab[worksheet.title] if values_by_tab is not None else worksheet.get_all_values()
        except Exception as e:
            log(f"Error reading tab '{worksheet.title}' in Google Sheet '{spreadsheet_id}': {type(e).__name__}: {e}")
            continue

        if len(all_values) < 2:
            continue

        columns = [str(c).strip() for c in all_values[0]]

        missing = REQUIRED_COLUMNS - set(columns)
        if missing:
            log(
                f"Skipping tab '{worksheet.title}' in Google Sheet '{spreadsheet_id}': "
                f"missing required columns {sorted(missing)}"
            )
            continue

        num_columns = len(columns)
        for row in all_values[1:]:
            padded_row = row + [""] * (num_columns - len(row))
            rows.append({col: str(cell).strip() for col, cell in zip(columns, padded_row)})

    return rows


def read_all_spreadsheets(
    input_path: str,
    sheets_whitelist: list[str] = None,
    tabs_whitelist: list[str] = None,
    google_sheets_ids: list[str] = None,
    google_credentials_path: str = None,
) -> list[dict[str, str]]:
    """
    Read and combine all rows from every CSV, XLSX, and Google Sheets source.

    Parameters
    ----------
    input_path: str
        The local directory to read CSV / XLSX files from.

    sheets_whitelist: list[str], optional
        If provided, only process local files whose stem (filename without extension)
        appears in this list (case-insensitive).

    tabs_whitelist: list[str], optional
        If provided, only process tabs / worksheets whose names appear in this list
        (case-insensitive). Applies to both XLSX files and Google Sheets.

    google_sheets_ids: list[str], optional
        Google Sheets spreadsheet IDs or full URLs to fetch.

    google_credentials_path: str, optional
        Path to a Google service-account JSON key file. Falls back to
        GOOGLE_CREDENTIALS_PATH if not provided.

    Returns
    -------
    list[dict[str, str]]
        One dict per data row across all accepted sources, mapping column headers to
        stripped cell values.
    """

    rows = []
    sheets_whitelist_lower = [s.lower() for s in sheets_whitelist] if sheets_whitelist is not None else None

    def file_on_whitelist(filepath: str) -> bool:
        if sheets_whitelist_lower is None:
            return True
        stem = os.path.splitext(os.path.basename(filepath))[0]
        return stem.lower() in sheets_whitelist_lower

    for filepath in glob.glob(f"{input_path}/*.csv"):
        if not file_on_whitelist(filepath):
            continue
        rows.extend(read_rows_from_csv(filepath))

    for filepath in glob.glob(f"{input_path}/*.xlsx"):

        # Skip Excel lock files that appear while a workbook is open
        if os.path.basename(filepath).startswith("~$"):
            continue
        if not file_on_whitelist(filepath):
            continue
        rows.extend(read_rows_from_xlsx(filepath, tabs_whitelist))

    if google_sheets_ids:
        # Imported here so worker processes, which never read spreadsheets, don't load them
        try:
            import gspread
            from google.oauth2.service_account import (
                Credentials as ServiceAccountCredentials,
            )
        except ImportError:
            gspread = None

        if gspread is None:
            log(
                "Google Sheets support requires the 'gspread' and 'google-auth' packages. "
                "Install them with:  pip install gspread google-auth"
            )
        else:
            credentials_path = google_credentials_path or GOOGLE_CREDENTIALS_PATH
            if not os.path.isfile(credentials_path):
                log(
                    f"Google credentials file not found at '{credentials_path}'. "
                    "Provide a service-account JSON key via --google-credentials."
                )
            else:
                scopes = [
                    "https://www.googleapis.com/auth/spreadsheets.readonly",
                    "https://www.googleapis.com/auth/drive.readonly",
                ]
                credentials = ServiceAccountCredentials.from_service_account_file(credentials_path, scopes=scopes)
                client = gspread.authorize(credentials)
                for id_or_url in google_sheets_ids:
                    spreadsheet_id = extract_google_spreadsheet_id(id_or_url)
                    log(f"Fetching Google Sheet '{spreadsheet_id}'...")
                    rows.extend(read_rows_from_google_sheet(client, spreadsheet_id, tabs_whitelist))

    return rows


def process_spreadsheets(
    card_names_whitelist: list[str] = None,
    card_sets_whitelist: list[str] = None,
    card_categories_whitelist: list[str] = None,
    oldest_date: datetime = None,
    latest_date: datetime = None,
    sort_by: tuple[tuple[str, Callable], tuple[str, Callable], tuple[str, Callable]] = None,
    sheets_whitelist: list[str] = None,
    tabs_whitelist: list[str] = None,
    google_sheets_ids: list[str] = None,
    google_credentials_path: str = None,
    no_spellbooks: bool = False,
    spellbooks_whitelist: list[str] = None,
) -> dict[str, dict[str, RegularCard]]:
    """
    Convert the card info on the input spreadsheets into dictionaries.

    Parameters
    ----------
    card_names_whitelist: list[str], optional
        The names of the cards to process. Process all of them by default.

    card_sets_whitelist: list[str], optional
        The names of the card sets to process. Process all of them by default.

    card_categories_whitelist: list[str], optional
        The names of the card categories to process. Process all of them by default.

    oldest_date: datetime, optional
        The earliest date to process cards from.

    latest_date: datetime, optional
        The latest date to process cards from.

    sort_by: tuple[tuple[str, Callable], tuple[str, Callable], tuple[str, Callable]], optional
        Which card sheet columns to sort the cards by, plus their default values.

    sheets_whitelist: list[str], optional
        The filenames (without extension) of the spreadsheet files to process.
        Process all of them by default.

    tabs_whitelist: list[str], optional
        The names of the XLSX tabs/sheets to process. Process all of them by default.
        Has no effect on CSV files.

    google_sheets_ids: list[str], optional
        Google Sheets spreadsheet IDs or URLs to fetch and include.

    google_credentials_path: str, optional
        Path to a Google service-account JSON key file.

    no_spellbooks: bool, default: False
        If True, don't generate any spellbook copies of cards; only their base versions are kept.

    spellbooks_whitelist: list[str], optional
        If given, only generate spellbook copies for these spellbooks, and only keep those copies
        (base versions and copies of other spellbooks are dropped). Has no effect if no_spellbooks
        is True.

    Returns
    -------
    dict[str, dict[str, RegularCard]]
        A dictionary of spreadsheets in the form { output_directory: spreadsheet }.
        Each spreadsheet is in the form { card_title: card }.
    """

    # Frame Layout to Subclass
    layout_to_subclass = {
        # Regular
        "regular": RegularCard,
        "draconic": Draconic,
        "regular split rules text": RegularSplitRulesText,
        "regular split rules text old": RegularSplitRulesText,
        "mutate": Mutate,
        # Transform
        "transform frontside": TransformFrontside,
        "transform backside": TransformBackside,
        # Meld
        "meld backside top": MeldBacksideTop,
        "meld backside middle": MeldBacksideMiddle,
        "meld backside bottom": MeldBacksideBottom,
        # Modal
        "modal frontside": ModalFrontside,
        "modal backside": ModalBackside,
        "short modal frontside": ShortModalFrontside,
        "short modal backside": ShortModalBackside,
        # Split
        "split": Split,
        "fuse": Fuse,
        # Token
        "token": Token,
        "textless token": TextlessToken,
        "short token": ShortToken,
        "tall token": TallToken,
        "magic 2015 token": Magic2015Token,
        "textless magic 2015 token": TextlessMagic2015Token,
        "old token": OldToken,
        "unglued token": UngluedToken,
        "emblem": Emblem,
        "jumpstart 2022 token": Jumpstart2022Token,
        # Marker Token
        "marker token": MarkerToken,
        "initiative token": InitiativeToken,
        "monarch token": MonarchToken,
        "day night token": DayNightToken,
        # Transform Token
        "token transform frontside": TokenTransformFrontside,
        "token transform backside": TokenTransformBackside,
        "textless token transform frontside": TextlessTokenTransformFrontside,
        "textless token transform backside": TextlessTokenTransformBackside,
        # Planeswalker
        "planeswalker": Planeswalker,
        # Saga
        "saga": Saga,
        "transform saga": TransformSaga,
        # Class
        "class": Class,
        # Case
        "case": Case,
        # Adventure
        "adventure": Adventure,
        # Omen
        "omen": Omen,
        # Prepare
        "prepare": Prepare,
        # Battle
        "battle": Battle,
        "transform battle": TransformBattle,
        # Room
        "room": Room,
        # Conspiracy
        "conspiracy": Conspiracy,
        # Dungeon
        "dungeon": Dungeon,
        "expanded dungeon": ExpandedDungeonGlobal,
        "expanded dungeon global": ExpandedDungeonGlobal,
        "expanded dungeon local": ExpandedDungeonLocal,
        # Edifice
        "edifice": Edifice,
        # Leveler
        "leveler": Leveler,
        # Old
        "4th edition": FourthEdition,
        "8th edition": EighthEdition,
        "alpha beta unlimited": AlphaBetaUnlimited,
        # Custom
        "neon": Neon,
        "pokemon": Pokemon,
        # Showcase
        "transparent": Transparent,
        "full text": FullText,
        "japan": Japan,
        "japanese mystical archive": JapaneseMysticalArchive,
        "japanese mystical archive horizontal": JapaneseMysticalArchiveHorizontal,
        "future shifted": FutureShifted,
        "zendikar": Zendikar,
        "sketch": Sketch,
        "playtest": Playtest,
        "pixel": Pixel,
        "short pixel": ShortPixel,
        "pipboy": Pipboy,
        "wanted poster": WantedPoster,
        "breaking news": BreakingNews,
        "vault": Vault,
        "woodland": Woodland,
        "samurai": Samurai,
        "lorcana": Lorcana,
        "slay the spire": SlayTheSpire,
        "slay the spire transform frontside": SlayTheSpireTransformFrontside,
        "slay the spire transform backside": SlayTheSpire,
        "slay the spire attack": SlayTheSpireAttack,
        "slay the spire attack transform frontside": SlayTheSpireAttackTransformFrontside,
        "slay the spire attack transform backside": SlayTheSpireAttack,
        "slay the spire skill": SlayTheSpireSkill,
        "slay the spire skill transform frontside": SlayTheSpireSkillTransformFrontside,
        "slay the spire skill transform backside": SlayTheSpireSkill,
        "slay the spire power": SlayTheSpirePower,
        "slay the spire power transform frontside": SlayTheSpirePowerTransformFrontside,
        "slay the spire power transform backside": SlayTheSpirePower,
        "slay the spire quest": SlayTheSpireQuest,
        "slay the spire quest transform frontside": SlayTheSpireQuestTransformFrontside,
        "slay the spire quest transform backside": SlayTheSpireQuest,
        "elemental": Elemental,
        "burning revelations": BurningRevelations,
        "dnd module": DndModule,
        "invention": Invention,
        "textless invention": TextlessInvention,
        "monopoly": Monopoly,
        "coup": Coup,
        "chat": Chat,
        "poker": Poker,
        "tv news": TVNews,
        "clear textbox": ClearTextbox,
        "crystal": Crystal,
        "stained glass": StainedGlass,
        "extended": Extended,
        "short extended": ShortExtended,
        "neon dynasty": NeonDynasty,
        "short neon dynasty": ShortNeonDynasty,
        "double feature": DoubleFeature,
        "double feature planeswalker": DoubleFeaturePlaneswalker,
        "borderless": Borderless,
        "frameless": Frameless,
        "textless": Textless,
        "textless magic fest 2025": MagicFest2025,
        # Showcase Meme
        "demotivational poster": DemotivationalPoster,
        # Showcase Promo
        "promo": Promo,
        "extended promo": ExtendedPromo,
        "open house promo": OpenHousePromo,
        # Showcase Full Art Basic Lands
        "full art basic thb": FullArtBasicTHB,
        "full art basic snc": FullArtBasicSNC,
        # Showcase LOTR
        "lotr ring": RingLOTR,
        "lotr scroll": ScrollLOTR,
        # Showcase Storybook
        "storybook": Storybook,
        "storybook adventure": StorybookAdventure,
        "storybook adventure multiverse legends": StorybookAdventureMultiverseLegends,
    }

    if oldest_date is None:
        oldest_date = datetime.min
    if latest_date is None:
        latest_date = datetime.max

    card_sets: dict[str, dict[str, RegularCard]] = {}

    raw_cards: dict[str, dict[str, str]] = {}
    for values in read_all_spreadsheets(
        INPUT_SPREADSHEETS_PATH,
        sheets_whitelist,
        tabs_whitelist,
        google_sheets_ids,
        google_credentials_path,
    ):
        card_title = values.get(CARD_TITLE, "")
        card_descriptor = values.get(CARD_DESCRIPTOR, "")
        card_key = get_card_key(card_title, card_descriptor)

        if len(card_title) == 0:
            continue

        if card_key in raw_cards:
            log(f"Duplicate card key '{card_key}': a later row replaces an earlier one. Give one a Descriptor.")

        raw_cards[card_key] = values

    def get_sorted_keys():
        if sort_by is not None:
            return sorted(
                raw_cards.keys(),
                key=lambda card_key: tuple(sort[1](raw_cards[card_key].get(sort[0], "")) for sort in sort_by),
            )
        return raw_cards.keys()

    sorted_keys = get_sorted_keys()

    # Replace missing columns in alternate cards with copies from their originals
    original_keys: dict[str, str] = {}
    for card_key in sorted_keys:
        card = raw_cards[card_key]
        card_title = card.get(CARD_TITLE, None)
        card_descriptor = card.get(CARD_DESCRIPTOR, None)
        card_original_title = card.get(CARD_ORIGINAL, None)

        # Skip if this isn't an alternate
        if len(card_descriptor) == 0 and len(card_original_title) == 0:
            continue

        original_card = None
        if len(card_original_title) > 0:
            original_card = raw_cards.get(card_original_title, None)
            if original_card is None:
                log(f"Could not find '{card_original_title}' as an original card of an alternate.")
            else:
                original_keys[card_key] = card_original_title

        if original_card is None and len(card_descriptor) > 0:
            original_card = raw_cards.get(get_card_key(card_title), None)
            if original_card is not None:
                original_keys[card_key] = get_card_key(card_title)

        if original_card is not None:
            for key, value in card.items():
                if (
                    not isinstance(value, int)
                    and key
                    not in (
                        CARD_SET,
                        CARD_ARTIST,
                        CARD_OVERLAYS,
                        CARD_FRONTSIDE,
                        CARD_CATEGORY,
                        CARD_FRAME_LAYOUT_EXTRAS,
                        CARD_SPELLBOOKS,
                    )
                    and len(value) == 0
                ):
                    card[key] = original_card[key]
        else:
            log(f"Could not find '{card_title}' as an original card of an alternate.")

    # Work out whose art each card borrows when it has none of its own: an alternate's original, then a
    # backside's frontside, each followed by its own fallbacks
    def get_art_fallbacks(card_key: str, seen: set[str]) -> list[str]:
        fallbacks = []
        card = raw_cards.get(card_key, {})
        for parent_key in (original_keys.get(card_key, ""), card.get(CARD_FRONTSIDE, "")):
            if len(parent_key) == 0 or parent_key in seen:
                continue
            seen.add(parent_key)
            fallbacks.append(parent_key)
            fallbacks.extend(get_art_fallbacks(parent_key, seen))
        return fallbacks

    for card_key in sorted_keys:
        raw_cards[card_key][CARD_ART_FALLBACKS] = get_art_fallbacks(card_key, {card_key})

    expanded_cards: dict[str, dict[str, str]] = {}
    for key in sorted_keys:
        card = raw_cards[key]
        card_sets_raw = card.get(CARD_SET, "")

        set_names = [line.strip() for line in card_sets_raw.splitlines()]
        set_names = [set_name for set_name in set_names if len(set_name) > 0]
        if len(set_names) <= 1:
            card[CARD_ALL_SETS] = set_names
            expanded_cards[key] = card
            continue

        card_title = card.get(CARD_TITLE, "")
        card_descriptor = card.get(CARD_DESCRIPTOR, "")
        for set_name in set_names:
            clone = copy.deepcopy(card)
            clone[CARD_SET] = set_name
            clone[CARD_ALL_SETS] = set_names
            clone_key = get_card_key(card_title, card_descriptor, set_name)
            expanded_cards[clone_key] = clone
    raw_cards = expanded_cards

    sorted_keys = get_sorted_keys()

    # Add indices to all the cards, for collector info
    category_indices: dict[str, dict[str, int]] = {}
    for key in sorted_keys:
        card = raw_cards[key]
        if len(card.get(CARD_FRONTSIDE, "")) > 0:
            card[CARD_INDEX] = ""
            continue

        card_set = card.get(CARD_SET, "")
        if len(card_set) == 0:
            continue

        category = card.get(CARD_CATEGORY, "")
        if not category_indices.get(card_set, False):
            category_indices[card_set] = {}
        if not category_indices[card_set].get(category, False):
            category_indices[card_set][category] = 0
        category_indices[card_set][category] += 1
        card[CARD_INDEX] = str(category_indices[card_set][category])

    # Set largest index of all the cards for the footers
    for key in sorted_keys:
        card = raw_cards[key]
        category = card.get(CARD_CATEGORY, "")
        card_set = card.get(CARD_SET, "")
        if len(card_set) > 0 and len(category) > 0:
            card[CARD_FOOTER_LARGEST_INDEX] = category_indices[card_set][category]

    # Cull any cards not on the whitelist
    def card_on_card_name_whitelist(card_title: str, card_additional_titles: str, card_descriptor: str):
        if card_names_whitelist is None:
            return True
        raw_card_titles = [title.strip() for title in card_additional_titles.split("\n")] + [card_title]
        card_titles = []
        for raw_title in raw_card_titles:
            title = re.sub(r"{.*?}", "", raw_title)
            card_titles.append(title)

        for title in card_titles:
            for card_name in card_names_whitelist:
                if len(card_descriptor) > 0:
                    if (
                        card_name in f"{title} - {card_descriptor}"
                        or card_name in f"{card_title} - {title} - {card_descriptor}"
                    ):
                        return True
                elif card_name in title or card_name in f"{card_title} - {title}":
                    return True
        return False

    def lowercase_whitelist(whitelist: list[str] | None) -> set[str] | None:
        return {entry.lower() for entry in whitelist} if whitelist is not None else None

    card_sets_whitelist_lower = lowercase_whitelist(card_sets_whitelist)
    card_categories_whitelist_lower = lowercase_whitelist(card_categories_whitelist)
    spellbooks_whitelist_lower = lowercase_whitelist(spellbooks_whitelist)

    def card_on_set_whitelist(card_set: str):
        return card_sets_whitelist_lower is None or card_set.lower() in card_sets_whitelist_lower

    def card_on_category_whitelist(card_category: str):
        return card_categories_whitelist_lower is None or card_category.lower() in card_categories_whitelist_lower

    def card_within_date_range(card_creation_date: str):
        converted_creation_date = str_to_datetime(card_creation_date, None)
        return converted_creation_date is None or (oldest_date <= converted_creation_date <= latest_date)

    filtered_cards: dict[str, dict[str, str]] = {}
    for key, metadata in raw_cards.items():
        card_title = metadata.get(CARD_TITLE, "")
        card_additional_titles = metadata.get(CARD_ADDITIONAL_TITLES, "")
        card_descriptor = metadata.get(CARD_DESCRIPTOR, "")
        card_set = metadata.get(CARD_SET, "").lower()
        card_category = metadata.get(CARD_CATEGORY, "").lower()
        card_creation_date = metadata.get(CARD_CREATION_DATE)
        if (
            not card_on_card_name_whitelist(card_title, card_additional_titles, card_descriptor)
            or not card_on_set_whitelist(card_set)
            or not card_on_category_whitelist(card_category)
            or not card_within_date_range(card_creation_date)
        ):
            continue
        filtered_cards[key] = metadata

    # Give each card a class depending on its frame layout (and sort out its frame layout). Alternates
    # already had their blank columns (Frame Layout included) filled from their originals above, so
    # this one pass gives them their final class too.
    for metadata in filtered_cards.values():
        metadata[CARD_FRAME_LAYOUT_EXTRAS] = []
        card_frame_layout = metadata.get(CARD_FRAME_LAYOUT, "").lower()
        for extra_pattern in FRAME_LAYOUT_EXTRAS_LIST:
            extras = re.findall(extra_pattern, card_frame_layout)
            if len(extras) >= 1:
                metadata[CARD_FRAME_LAYOUT_EXTRAS].append(extras[-1].strip())
            for extra in extras:
                card_frame_layout = card_frame_layout.replace(extra, "")
        metadata[CARD_FRAME_LAYOUT] = card_frame_layout.strip()

        subclass = layout_to_subclass.get(metadata[CARD_FRAME_LAYOUT], RegularCard)

        card_set = metadata.get(CARD_SET, "")
        if card_set not in card_sets:
            os.makedirs(f"{OUTPUT_CARDS_PATH}/{card_set}", exist_ok=True)
            card_sets[card_set] = {}

        key = get_card_key(
            metadata.get(CARD_TITLE, ""),
            metadata.get(CARD_DESCRIPTOR, ""),
        )
        card_sets[card_set][key] = subclass(metadata=metadata)

    def get_sorted_cards(card_set: str):
        # Always a new list: callers delete from card_sets[card_set] while walking it
        if sort_by is None:
            return list(card_sets[card_set].values())
        return sorted(
            card_sets[card_set].values(),
            key=lambda card: tuple(sort[1](card.get_metadata(sort[0])) for sort in sort_by),
        )

    for card_set in card_sets:
        sorted_cards = get_sorted_cards(card_set)

        # Add transform backsides to the transform cards and delete them from the dictionary
        # If the backside is missing any collector columns, copy them from the frontside
        for card in sorted_cards:
            frontside_title = card.get_metadata(CARD_FRONTSIDE)

            # Skip if this isn't a transform card
            if len(frontside_title) == 0:
                continue

            # Skip if it's not on the set whitelist
            if not card_on_set_whitelist(card_set):
                continue

            frontside_card = card_sets[card_set].get(frontside_title)
            if frontside_card is not None:
                for key, value in card.metadata.items():
                    if (
                        key
                        in (
                            CARD_INDEX,
                            CARD_CATEGORY,
                            CARD_RARITY,
                            CARD_CREATION_DATE,
                            CARD_LANGUAGE,
                            CARD_SPELLBOOKS,
                        )
                        and len(value) == 0
                    ):
                        card.set_metadata(key, frontside_card.get_metadata(key))
                frontside_card.set_metadata(CARD_BACKSIDES, card, append=True)
            else:
                log(f"Could not find '{frontside_title}' as a frontside.")

            card_title = card.get_metadata(CARD_TITLE)
            card_descriptor = card.get_metadata(CARD_DESCRIPTOR)
            card_key = get_card_key(card_title, card_descriptor)
            del card_sets[card_set][card_key]

    # Resolve expanded/global dungeons' cross-card {to=...}/{continues=...} targets
    for card_set in card_sets:
        for card in card_sets[card_set].values():
            if isinstance(card, (ExpandedDungeonLocal, ExpandedDungeonGlobal)):
                card.link_siblings(card_sets[card_set])

    # Remove cards with blank creation dates, if date filtering is on
    if oldest_date > datetime.min or latest_date < datetime.max:
        for card_set in card_sets:
            for card_name, card in list(card_sets[card_set].items()):
                card_creation_date = card.get_metadata(CARD_CREATION_DATE)
                if len(card_creation_date) == 0:
                    del card_sets[card_set][card_name]

    if not no_spellbooks:
        for card_set in card_sets:
            sorted_cards = get_sorted_cards(card_set)
            new_cards: dict[str, RegularCard] = {}
            spellbook_indices: dict[str, int] = {}

            for card in sorted_cards:
                spellbooks_raw = card.get_metadata(CARD_SPELLBOOKS, "")
                if len(spellbooks_raw) == 0:
                    continue

                for line in spellbooks_raw.splitlines():
                    spellbook_name = line.strip()
                    if len(spellbook_name) == 0:
                        continue
                    if (
                        spellbooks_whitelist_lower is not None
                        and spellbook_name.lower() not in spellbooks_whitelist_lower
                    ):
                        continue

                    if spellbook_indices.get(spellbook_name, False):
                        spellbook_indices[spellbook_name] += 1
                    else:
                        spellbook_indices[spellbook_name] = 1

                    # The backsides get rebuilt below, so don't copy those whole cards
                    clone_metadata = copy.deepcopy(
                        {key: value for key, value in card.metadata.items() if key != CARD_BACKSIDES}
                    )
                    clone_backsides = []
                    for backside in card.get_metadata(CARD_BACKSIDES, []):
                        clone_backside_metadata = copy.deepcopy(backside.metadata)
                        clone_backside_metadata[CARD_CATEGORY] = spellbook_name
                        clone_backside_metadata[CARD_SPELLBOOK] = spellbook_name
                        clone_backside_metadata[CARD_INDEX] = str(spellbook_indices[spellbook_name])
                        clone_backsides.append(backside.__class__(metadata=clone_backside_metadata))
                    clone_metadata[CARD_BACKSIDES] = clone_backsides

                    clone_metadata[CARD_CATEGORY] = spellbook_name
                    clone_metadata[CARD_SPELLBOOK] = spellbook_name
                    clone_metadata[CARD_INDEX] = str(spellbook_indices[spellbook_name])

                    card_title = card.get_metadata(CARD_TITLE)
                    card_descriptor = card.get_metadata(CARD_DESCRIPTOR)
                    spellbook_key = get_card_key(card_title, card_descriptor, spellbook_name)
                    new_cards[spellbook_key] = card.__class__(metadata=clone_metadata)

            for card in new_cards.values():
                card_spellbook = card.get_metadata(CARD_SPELLBOOK)
                card.set_metadata(CARD_FOOTER_LARGEST_INDEX, str(spellbook_indices[card_spellbook]))
                for backside in card.get_metadata(CARD_BACKSIDES):
                    backside.set_metadata(CARD_FOOTER_LARGEST_INDEX, str(spellbook_indices[card_spellbook]))

            if spellbooks_whitelist is not None:
                card_sets[card_set] = new_cards
            else:
                card_sets[card_set].update(new_cards)

    # If sorting is on, sort by the given columns
    if sort_by is not None:
        sorted_card_sets = {}
        for card_set in card_sets:
            sorted_card_sets[card_set] = dict(
                sorted(
                    card_sets[card_set].items(),
                    key=lambda card: tuple(sort[1](card[1].get_metadata(sort[0])) for sort in sort_by),
                )
            )
        return sorted_card_sets

    return card_sets


class CardRenderResult(NamedTuple):
    card_key: str
    image: Image.Image | None
    error: str | None


def render_card_to_image(card: RegularCard, card_key: str, render_size: tuple[int, int] = None) -> CardRenderResult:
    """
    Render a single card's layers into a finished, composited Image. Shared by both the 'render'
    and 'tile' actions' worker functions.

    Parameters
    ----------
    render_size: tuple[int, int], optional
        If given, the (width, height) to resize the final card image to. This is always the last
        step, applied after the card's native-resolution rendering and orientation are finalized.
        Left at native resolution by default.
    """

    try:
        card.create_layers()
        final_card = card.render_card()
        if final_card.width > final_card.height:
            final_card = final_card.transpose(Image.Transpose.ROTATE_90)
        if render_size is not None and tuple(render_size) != final_card.size:
            resized_card = final_card.resize(render_size)
            final_card.close()
            final_card = resized_card
        return CardRenderResult(card_key, final_card, None)
    except Exception:
        return CardRenderResult(card_key, None, traceback.format_exc())


class RenderResult(NamedTuple):
    card_key: str
    error: str | None
    backside_results: list[tuple[str, str | None]]


def _render_top_level_card(
    output_path: str,
    card: RegularCard,
    render_size: tuple[int, int] = None,
    compression_level: int = DEFAULT_COMPRESSION_LEVEL,
) -> RenderResult:

    def render_one(c: RegularCard) -> tuple[str, str | None]:
        key = get_card_key(
            c.get_metadata(CARD_TITLE),
            c.get_metadata(CARD_DESCRIPTOR),
            c.get_metadata(CARD_SPELLBOOK),
        )
        if c.get_metadata(CARD_CATEGORY).lower() == "{skip}":
            return key, None

        result = render_card_to_image(c, key, render_size)
        if result.error is not None:
            return key, result.error

        result.image.save(f"{output_path}/{cardname_to_filename(key)}.png", compress_level=compression_level)
        result.image.close()
        return key, None

    card_key, error = render_one(card)
    backside_results = [render_one(backside) for backside in card.get_metadata(CARD_BACKSIDES, [])]
    return RenderResult(card_key, error, backside_results)


def _log_render_result(result: RenderResult):
    log(f"Processing '{result.card_key}'...")
    increase_log_indent()
    if result.error:
        log(f"ERROR rendering '{result.card_key}':\n{result.error}")
    for backside_key, backside_error in result.backside_results:
        log(f"Processing '{backside_key}'...")
        increase_log_indent()
        if backside_error:
            log(f"ERROR rendering '{backside_key}':\n{backside_error}")
        decrease_log_indent()
    decrease_log_indent()


def _render_card_group(
    work_items: list[tuple[str, RegularCard]],
    render_size: tuple[int, int] = None,
    compression_level: int = DEFAULT_COMPRESSION_LEVEL,
) -> list[RenderResult]:
    return [
        _render_top_level_card(output_path, card, render_size, compression_level) for output_path, card in work_items
    ]


def _group_work_items(work_items: list[tuple[str, RegularCard]]) -> list[list[tuple[str, RegularCard]]]:
    """
    Split cards into groups that should each be rendered by one worker process. The cards of a global
    dungeon are all cropped from one shared image, so splitting them up would render it once per card.
    """

    groups: dict[int, list[tuple[str, RegularCard]]] = {}
    for output_path, card in work_items:
        is_dungeon_part = isinstance(card, ExpandedDungeonGlobal) and card.primary is not None
        groups.setdefault(id(card.primary if is_dungeon_part else card), []).append((output_path, card))
    return list(groups.values())


def _render_cards_parallel(
    executor: ProcessPoolExecutor,
    work_items: list[tuple[str, RegularCard]],
    render_size: tuple[int, int] = None,
    compression_level: int = DEFAULT_COMPRESSION_LEVEL,
):
    futures = [
        executor.submit(_render_card_group, group, render_size, compression_level)
        for group in _group_work_items(work_items)
    ]
    for future in as_completed(futures):
        for result in future.result():
            _log_render_result(result)


def _create_executor(workers: int) -> ProcessPoolExecutor | nullcontext:
    """
    Create the worker processes to share between every set in a run, or a context that gives None if
    `workers` is 1 (sequential).
    """

    return ProcessPoolExecutor(max_workers=workers) if workers > 1 else nullcontext()


def render_cards(
    card_sets: dict[str, dict[str, RegularCard]],
    render_size: tuple[int, int] = None,
    workers: int = 1,
    compression_level: int = DEFAULT_COMPRESSION_LEVEL,
):
    with _create_executor(workers) as executor:
        for card_set, spreadsheet in card_sets.items():
            output_path = f"{OUTPUT_CARDS_PATH}/{card_set}"
            log(f"Processing set at '{output_path}'...")
            increase_log_indent()

            work_items = [(output_path, card) for card in spreadsheet.values()]

            if executor is None:
                for item_output_path, card in work_items:
                    _log_render_result(_render_top_level_card(item_output_path, card, render_size, compression_level))
            else:
                _render_cards_parallel(executor, work_items, render_size, compression_level)

            decrease_log_indent()

            log()


def parse_tile_num_filter(
    tile_nums: list[str] = None,
) -> tuple[list[tuple[str, str]] | None, dict[str, float] | None]:
    if tile_nums is None:
        return None, None

    tile_num_pairs = []
    max_tile_num = {}

    for num in tile_nums:
        category, tile_num = num.split("-")
        converted_tile_num = str_to_int(tile_num)
        if converted_tile_num > 0 or tile_num == "*":
            tile_num_pairs.append((category, tile_num))
            if category not in max_tile_num or converted_tile_num > max_tile_num[category]:
                max_tile_num[category] = str_to_int(tile_num, float("inf"))

    return tile_num_pairs, max_tile_num


def compute_cards_per_tile(tile_image_width: int, tile_image_height: int, card_width: int, card_height: int) -> int:
    return (tile_image_width // card_width) * (tile_image_height // card_height)


class TileSlot(NamedTuple):
    card: RegularCard
    card_key: str


class TileWorkItem(NamedTuple):
    output_file_path: str
    card_set: str
    card_category: str
    tile_num: int
    slots: list[TileSlot]


def compute_tile_work_items(
    card_sets: dict[str, dict[str, RegularCard]],
    tile_num_pairs: list[tuple[str, str]] | None,
    max_tile_num: dict[str, float] | None,
    cards_per_tile: int,
) -> dict[str, list[TileWorkItem]]:
    result: dict[str, list[TileWorkItem]] = {}

    for card_set, spreadsheet in card_sets.items():
        output_path = f"{OUTPUT_TILES_PATH}/{card_set}"
        category_slots: dict[str, list[TileSlot]] = {}

        def add_slot(card: RegularCard):
            card_category = card.get_metadata(CARD_CATEGORY).lower()
            if card_category == "{skip}":
                return
            card_key = get_card_key(
                card.get_metadata(CARD_TITLE),
                card.get_metadata(CARD_DESCRIPTOR),
                card.get_metadata(CARD_SPELLBOOK),
            )
            category_slots.setdefault(card_category, []).append(TileSlot(card, card_key))

        for card in spreadsheet.values():
            add_slot(card)
            for backside in card.get_metadata(CARD_BACKSIDES, []):
                add_slot(backside)

        for card_category, slots in category_slots.items():
            for chunk_index in range(0, len(slots), cards_per_tile):
                tile_num = (chunk_index // cards_per_tile) + 1
                if (
                    max_tile_num is not None
                    and card_category in max_tile_num
                    and tile_num > max_tile_num[card_category]
                ):
                    break
                if tile_num_pairs is not None and (
                    (card_category, str(tile_num)) not in tile_num_pairs and (card_category, "*") not in tile_num_pairs
                ):
                    continue
                chunk = slots[chunk_index : chunk_index + cards_per_tile]
                output_file_path = f"{output_path}/{card_category}/{tile_num}.png"
                result.setdefault(card_set, []).append(
                    TileWorkItem(output_file_path, card_set, card_category, tile_num, chunk)
                )

    return result


class CardTileOutcome(NamedTuple):
    card_key: str
    success: bool
    error: str | None


class TileResult(NamedTuple):
    output_file_path: str
    card_set: str
    card_category: str
    tile_num: int
    card_outcomes: list[CardTileOutcome]


def render_tile_work_item(
    item: TileWorkItem,
    tile_image_width: int,
    tile_image_height: int,
    columns: int,
    card_width: int,
    card_height: int,
    compression_level: int = DEFAULT_COMPRESSION_LEVEL,
) -> TileResult:
    tile_image = Image.new("RGBA", (tile_image_width, tile_image_height), (0, 0, 0, 0))
    card_outcomes: list[CardTileOutcome] = []

    for slot_index, slot in enumerate(item.slots):
        col, row = slot_index % columns, slot_index // columns
        result = render_card_to_image(slot.card, slot.card_key, (card_width, card_height))
        if result.error is not None:
            card_outcomes.append(CardTileOutcome(slot.card_key, False, result.error))
            continue

        alpha_composite_clipped(tile_image, result.image, (col * card_width, row * card_height))
        result.image.close()
        card_outcomes.append(CardTileOutcome(slot.card_key, True, None))

    os.makedirs(os.path.dirname(item.output_file_path), exist_ok=True)
    tile_image.save(item.output_file_path, compress_level=compression_level)
    tile_image.close()

    return TileResult(item.output_file_path, item.card_set, item.card_category, item.tile_num, card_outcomes)


def _log_tile_result(result: TileResult):
    log(f"Saving {result.card_category} tile set to '{result.output_file_path}'...")
    increase_log_indent()
    for outcome in result.card_outcomes:
        if outcome.success:
            log(f"Tiled '{outcome.card_key}'.")
        else:
            log(f"ERROR tiling '{outcome.card_key}': {outcome.error}")
    decrease_log_indent()


def render_tiled_cards(
    card_sets: dict[str, dict[str, RegularCard]],
    tile_nums: list[str] = None,
    render_size: tuple[int, int] = None,
    tile_size: tuple[int, int] = None,
    workers: int = 1,
    compression_level: int = DEFAULT_COMPRESSION_LEVEL,
):
    card_width, card_height = render_size if render_size is not None else (CARD_TILE_WIDTH, CARD_TILE_HEIGHT)
    max_tiling_width, max_tiling_height = tile_size if tile_size is not None else (MAX_TILING_WIDTH, MAX_TILING_HEIGHT)
    tile_image_width = (max_tiling_width // card_width) * card_width
    tile_image_height = (max_tiling_height // card_height) * card_height
    columns = tile_image_width // card_width
    cards_per_tile = compute_cards_per_tile(tile_image_width, tile_image_height, card_width, card_height)

    tile_num_pairs, max_tile_num = parse_tile_num_filter(tile_nums)
    work_items_by_set = compute_tile_work_items(card_sets, tile_num_pairs, max_tile_num, cards_per_tile)

    tile_args = (tile_image_width, tile_image_height, columns, card_width, card_height, compression_level)

    with _create_executor(workers) as executor:
        for card_set in card_sets:
            output_path = f"{OUTPUT_TILES_PATH}/{card_set}"
            log(f"Processing set at '{output_path}'...")
            increase_log_indent()

            items = work_items_by_set.get(card_set, [])
            if executor is None:
                for item in items:
                    _log_tile_result(render_tile_work_item(item, *tile_args))
            else:
                futures = [executor.submit(render_tile_work_item, item, *tile_args) for item in items]
                for future in as_completed(futures):
                    _log_tile_result(future.result())

            decrease_log_indent()

            log()


def capture_art(card_sets: dict[str, dict[str, RegularCard]]):
    if card_sets is not None:

        frame_layout_map = {
            # Regular
            "regular": "regular",
            "regular split rules text": "regular",
            # Transform
            "transform frontside": "regular",
            "transform backside": "regular",
            # Modal
            "modal frontside": "regular",
            "modal backside": "regular",
            # Split TODO: SPLIT ART EXTRACTION POSSIBLE BUT NOT IMPLEMENTED
            "regular split": "split",
            "regular fuse": "split",
            # Token -- Not Allowed
            # Planeswalker -- Not Allowed
            # Vehicle
            "regular vehicle": "regular",
            # Saga
            "regular saga": "saga",
            "transform saga": "saga",
            # Class
            "regular class": "class",
            # Adventure
            "regular adventure": "regular",
            # Battle -- Not Allowed
            # Room -- Not Allowed
            # Showcase
            "sketch": "regular",
        }

        blacklisted_frames = (
            "regular/eldrazi",
            "regular/transform/front/borderless",
            "regular/transform/front/extended",
            "regular/transform/back/borderless",
            "regular/transform/back/extended",
            "regular/modal/borderless",
            "regular/modal/extended",
            "regular/modal/helper",
            "regular/modal/nickname",
            "regular/modal/short",
            "adventure/storybook/",
            "battle/",
            "planeswalker/",
            "room/",
            "token/",
            "showcase/draconic/",
            "showcase/full_text/",
            "showcase/future/",
            "showcase/japan/",
            "showcase/lotr/",
            "showcase/promo/",
            "showcase/transparent/",
            "showcase/zendikar/",
        )

        def frame_supported(frame_path: str) -> bool:
            for unsupported_path in blacklisted_frames:
                if frame_path[: len(unsupported_path)].strip() == unsupported_path.strip():
                    return False
            return True

        for output_path, spreadsheet in card_sets.items():
            output_path = f"{OUTPUT_ART_PATH}/{output_path[output_path.rfind("/") + 1:]}"
            log(f"Processing set at '{output_path}'...")
            os.makedirs(output_path, exist_ok=True)
            increase_log_indent()

            def extract_card_art(card: RegularCard):
                card_title = card.get_metadata(CARD_TITLE)
                card_descriptor = card.get_metadata(CARD_DESCRIPTOR)
                card_key = get_card_key(card_title, card_descriptor)

                card_frame_layout = card.get_metadata(CARD_FRAME_LAYOUT).lower()
                for extra in FRAME_LAYOUT_EXTRAS_LIST:
                    card_frame_layout = card_frame_layout.replace(extra, "")

                art_layout = frame_layout_map.get(card_frame_layout, "")
                if len(art_layout) == 0:
                    log(
                        f"Unsupported frame layout for card extraction: '{card_frame_layout}'. Skipping '{card_key}'..."
                    )
                    return

                card_frames = card.get_metadata(CARD_FRAMES)

                if not all(frame_supported(frame) for frame in card_frames.split("\n")):
                    log(f"Card uses unsupported frame for card extraction. Skipping '{card_key}'...")
                    return

                art_bounding_box = (
                    ART_X[art_layout],
                    ART_Y[art_layout],
                    ART_X[art_layout] + ART_WIDTH[art_layout],
                    ART_Y[art_layout] + ART_HEIGHT[art_layout],
                )

                card_filename = cardname_to_filename(card_key)
                card_path = f"{INPUT_CARDS_PATH}/{card_filename}.png"
                card_image = open_image(card_path)
                if card_image is None:
                    log(f"Couldn't find '{card_filename}' in '{card_path}'. Skipping '{card_key}'...")
                    return

                art = card_image.crop(art_bounding_box)
                base_image = Image.new("RGBA", (1500, 2100), (0, 0, 0, 0))
                base_image.paste(art, art_bounding_box)
                base_image.save(f"{output_path}/{card_filename}.png")
                log(f"Successfully extracted art from '{card_key}'.")

            for card in spreadsheet.values():
                extract_card_art(card)

                increase_log_indent()
                for backside in card.get_metadata(CARD_BACKSIDES, []):
                    extract_card_art(backside)
                decrease_log_indent()

            decrease_log_indent()

            log()

    else:
        art_bounding_box = (
            ART_X["regular"],
            ART_Y["regular"],
            ART_X["regular"] + ART_WIDTH["regular"],
            ART_Y["regular"] + ART_HEIGHT["regular"],
        )

        for card_path in glob.glob(f"{INPUT_CARDS_PATH}/*.png"):
            log(f"Extracting art from '{card_path}'...")
            card_image = open_image(card_path)
            art = card_image.crop(art_bounding_box)
            base_image = Image.new("RGBA", (1500, 2100), (0, 0, 0, 0))
            base_image.paste(art, art_bounding_box)
            card_name = card_path[card_path.rfind("\\") + 1 :]
            base_image.save(f"{OUTPUT_ART_PATH}/{card_name}")


def audit_art(card_sets: dict[str, dict[str, RegularCard]]):
    """
    Check if all the art in the art directory corresponds to a specific card, for the sets provided.
    """

    for output_path, spreadsheet in card_sets.items():
        art_path = f"{INPUT_ART_PATH}/{output_path[output_path.rfind("/") + 1:]}"
        log(f"Finding cards from the set without art in '{art_path}'...")
        increase_log_indent()

        card_filenames = set()

        def check_card_art(card: RegularCard):
            card_title = card.get_metadata(CARD_TITLE)
            card_descriptor = card.get_metadata(CARD_DESCRIPTOR)
            card_key = get_card_key(card_title, card_descriptor)

            card_filename = cardname_to_filename(card_key)
            card_path = f"{art_path}/{card_filename}.png"

            card_frame_layout = card.get_metadata(CARD_FRAME_LAYOUT).lower()
            if "full text" in card_frame_layout or "monopoly" in card_frame_layout:
                card_filenames.add(card_filename)
                return

            if os.path.isfile(card_path):
                card_filenames.add(card_filename)
            elif card.find_art_path()[0] is None:
                log(f"No card art with filename '{card_filename}' for '{card_key}' in '{art_path}'...")

        for card in spreadsheet.values():
            check_card_art(card)

            increase_log_indent()
            for backside in card.get_metadata(CARD_BACKSIDES, []):
                check_card_art(backside)
            decrease_log_indent()

        decrease_log_indent()

        log(f"Finding art in '{art_path}' that doesn't correspond to a card in the set...")
        increase_log_indent()

        for art_path in glob.glob(f"{art_path}/*.png"):
            filename = art_path[art_path.rfind("\\") + 1 : art_path.rfind(".png")]
            if filename not in card_filenames:
                log(f"'{filename}' in '{art_path}' has no associated card in the spreadsheets provided.")

        decrease_log_indent()

        log()


def main(
    action: str,
    card_names_whitelist: list[str] = None,
    card_sets_whitelist: list[str] = None,
    card_categories_whitelist: list[str] = None,
    oldest_date: datetime = None,
    latest_date: datetime = None,
    sort_by_date: bool = True,
    sort_by_orderer: bool = True,
    tile_nums: list[str] = None,
    sheets_whitelist: list[str] = None,
    tabs_whitelist: list[str] = None,
    google_sheets_ids: list[str] = None,
    google_credentials_path: str = None,
    no_spellbooks: bool = False,
    spellbooks_whitelist: list[str] = None,
    render_size: tuple[int, int] = None,
    tile_size: tuple[int, int] = None,
    workers: int = 1,
    compression_level: int = DEFAULT_COMPRESSION_LEVEL,
):
    """
    Run the program.

    Parameters
    ----------
    action: str
        The action to perform (render cards, tile cards, etc.)

    card_names_whitelist: list[str], optional
        The names of the cards to perform the action on (including descriptors when applicable).
        By default, perform the action on all cards.

    card_sets_whitelist: list[str], optional
        The names of the sets to include cards from in performing the action on.
        By default, perform the action on all cards.

    card_categories_whitelist: list[str], optional
        The names of the categories to include cards of in performing the action on.
        By default, perform the action on all cards.

    oldest_date: datetime, optional
        The earliest date to process cards from.

    latest_date: datetime, optional
        The latest date to process cards from.

    sort_by_date: bool, default: False
        Whether to automatically sort the cards by date, then by name, or not.

    sort_by_orderer: bool, default: False
        Whether to automatically sort the cards by the orderer column, then by date, then name, or not.

    tile_nums: list[str], optional
        The category/number pairs for which tiles to process during the tiling action.
        Written as "{category}-{num}" like "regular-12". Processes all by default.

    sheets_whitelist: list[str], optional
        The filenames (without extension) of the spreadsheet files to process.
        Process all of them by default.

    tabs_whitelist: list[str], optional
        The names of the XLSX tabs/sheets to process. Process all of them by default.

    google_sheets_ids: list[str], optional
        Google Sheets spreadsheet IDs or URLs to fetch and include.

    google_credentials_path: str, optional
        Path to a Google service-account JSON key file.

    no_spellbooks: bool, default: False
        If True, don't generate any spellbook copies of cards; only their base versions are kept.

    spellbooks_whitelist: list[str], optional
        If given, only generate spellbook copies for these spellbooks, and only keep those copies
        (base versions and copies of other spellbooks are dropped). Has no effect if no_spellbooks
        is True.

    render_size: tuple[int, int], optional
        The (width, height) to resize final card images to. Applies to the 'render' action's output
        PNGs, and to each card's cell size when packing tiles for the 'tile' action (which defaults
        to 1500x2100 if not given). Left at native resolution by default.

    tile_size: tuple[int, int], optional
        The maximum (width, height) in pixels of each full tile sheet image produced by the 'tile'
        action. Defaults to 10000x10000 if not given. Has no effect on the 'render' action.

    workers: int, default: 1
        Number of worker processes to use in parallel for the 'render' and 'tile' actions.
        Defaults to 1 (sequential).

    compression_level: int, default: 6
        How hard to compress the PNGs from the 'render' and 'tile' actions, from 0 (fastest, largest
        files) to 9 (slowest, smallest files). PNGs are lossless, so this never affects image quality.
    """

    sort_by: tuple[tuple[str, Callable], tuple[str, Callable], tuple[str, Callable]] = None
    if sort_by_date:
        sort_by = (
            (CARD_CREATION_DATE, str_to_datetime),
            (CARD_ORDERER, str_to_int),
            (CARD_TITLE, str),
        )
    if sort_by_orderer:
        if sort_by is not None:
            log("ERROR: User supplied multiple conflicting sort commands.")
            return
        sort_by = (
            (CARD_ORDERER, str_to_int),
            (CARD_CREATION_DATE, str_to_datetime),
            (CARD_TITLE, str),
        )

    reset_log()
    card_sets = process_spreadsheets(
        card_names_whitelist,
        card_sets_whitelist,
        card_categories_whitelist,
        oldest_date,
        latest_date,
        sort_by,
        sheets_whitelist,
        tabs_whitelist,
        google_sheets_ids,
        google_credentials_path,
        no_spellbooks,
        spellbooks_whitelist,
    )
    if action == ACTIONS[0]:
        log("Rendering cards...")
        render_cards(card_sets, render_size=render_size, workers=workers, compression_level=compression_level)
    elif action == ACTIONS[1]:
        log("Tiling cards...")
        render_tiled_cards(
            card_sets,
            tile_nums,
            render_size=render_size,
            tile_size=tile_size,
            workers=workers,
            compression_level=compression_level,
        )
    elif action == ACTIONS[2]:
        log("Capturing art from existing cards...")
        capture_art(card_sets)
    elif action == ACTIONS[3]:
        log("Auditing art...")
        audit_art(card_sets)


def load_settings() -> dict:
    # Keys should match the argparse 'dest' names (e.g. "card_sets_whitelist", "action").
    if not os.path.isfile(SETTINGS_PATH):
        return {}
    with open(SETTINGS_PATH, "r", encoding="utf-8") as settings_file:
        settings = json.load(settings_file)
    for date_key in ("oldest_date", "latest_date"):
        if settings.get(date_key):
            settings[date_key] = [datetime.strptime(settings[date_key], "%m/%d/%Y")]
    return settings


if __name__ == "__main__":
    settings = load_settings()

    parser = argparse.ArgumentParser(description="Generate MTG cards based on the provided CSV file.")

    parser.add_argument(
        "-a",
        "--action",
        type=str,
        choices=ACTIONS,
        default=settings.get("action", ACTIONS[0]),
        dest="action",
        help=f"The action for the program to perform, one of {ACTIONS}.",
    )
    parser.add_argument(
        "-c",
        "--cards",
        nargs="+",
        default=settings.get("card_names_whitelist"),
        help=(
            "Only process the cards with these names (including tokens, alt arts, etc.). "
            "Accepts partial matches (i.e. 'Lotus' matches 'Black Lotus'). "
            "NOTE: If you're rendering alternates, you MUST render the original versions as well, or they will break."
        ),
        dest="card_names_whitelist",
    )
    parser.add_argument(
        "-s",
        "--sets",
        nargs="+",
        default=settings.get("card_sets_whitelist"),
        help=("Only process the cards in these sets."),
        dest="card_sets_whitelist",
    )
    parser.add_argument(
        "-cat",
        "--categories",
        nargs="+",
        default=settings.get("card_categories_whitelist"),
        help=("Only process the cards in these categories."),
        dest="card_categories_whitelist",
    )
    parser.add_argument(
        "-nsb",
        "--no-spellbooks",
        action="store_true",
        default=settings.get("no_spellbooks", False),
        help="Don't generate any spellbook copies of cards; only their base versions are rendered.",
        dest="no_spellbooks",
    )
    parser.add_argument(
        "-sb",
        "--spellbooks",
        nargs="+",
        default=settings.get("spellbooks_whitelist"),
        help=(
            "Only process cards from these spellbooks. Only the spellbook copies are processed, not the "
            "base versions. Has no effect if --no-spellbooks is set."
        ),
        dest="spellbooks_whitelist",
    )
    parser.add_argument(
        "-od",
        "--oldest-date",
        nargs=1,
        type=lambda string: datetime.strptime(string, "%m/%d/%Y"),
        default=settings.get("oldest_date"),
        help="The oldest card creation date to process cards from, in 'MM/DD/YYYY' format.",
        dest="oldest_date",
    )
    parser.add_argument(
        "-ld",
        "--latest-date",
        nargs=1,
        type=lambda string: datetime.strptime(string, "%m/%d/%Y"),
        default=settings.get("latest_date"),
        help="The latest card creation date to process cards from, in 'MM/DD/YYYY' format.",
        dest="latest_date",
    )
    parser.add_argument(
        "-sbd",
        "--sort-by-date",
        action="store_true",
        default=settings.get("sort_by_date", False),
        help=(
            "Whether to sort the provided cards by date (ascending) then card name (ascending)."
            "Sorting matters for what order cards are indexed on in their footer (and for the order when tiling)."
        ),
        dest="sort_by_date",
    )
    parser.add_argument(
        "-sbo",
        "--sort-by-orderer",
        action="store_true",
        default=settings.get("sort_by_orderer", False),
        help=(
            "Whether to sort the provided cards by the 'orderer' column or not."
            "This column is usually for ordering transform backsides, but it can be used to sort whole "
            "sheets if every card is given an 'orderer' value. Cards with the same 'orderer' value are "
            "sorted by date, then name. Cards without an 'orderer' value are considered 'orderer' 0."
        ),
        dest="sort_by_orderer",
    )
    parser.add_argument(
        "-tn",
        "--tile-nums",
        nargs="+",
        default=settings.get("tile_nums"),
        help=(
            "Only process the tiles with these categories and numbers, written as '{category}-{num}' like "
            "'regular-12'. You can also enter '{category}-*' to process all tiles from that category. "
            "Only relevant for the 'tile' action."
        ),
        dest="tile_nums",
    )
    parser.add_argument(
        "-sh",
        "--sheets",
        nargs="+",
        default=settings.get("sheets_whitelist"),
        help=(
            "Only process spreadsheet files whose names (without extension) match these values. "
            "Matches are case-insensitive and apply to both CSV and XLSX files."
        ),
        dest="sheets_whitelist",
    )
    parser.add_argument(
        "-t",
        "--tabs",
        nargs="+",
        default=settings.get("tabs_whitelist"),
        help=(
            "Only process tabs (sheets) with these names from XLSX files. "
            "Matches are case-insensitive. Has no effect on CSV files."
        ),
        dest="tabs_whitelist",
    )
    parser.add_argument(
        "-gs",
        "--google-sheets",
        nargs="+",
        default=settings.get("google_sheets_ids"),
        help=(
            "Google Sheets spreadsheet IDs or full URLs to fetch and process. "
            "Each spreadsheet must be shared with the service account. "
            "Requires a service-account JSON key file (see --google-credentials)."
        ),
        dest="google_sheets_ids",
    )
    parser.add_argument(
        "-gc",
        "--google-credentials",
        type=str,
        default=settings.get("google_credentials_path"),
        help=("Path to a Google service-account JSON key file. " f"Defaults to '{GOOGLE_CREDENTIALS_PATH}'."),
        dest="google_credentials_path",
    )
    parser.add_argument(
        "-rsz",
        "--render-size",
        nargs=2,
        type=int,
        default=settings.get("render_size"),
        help=(
            "The target (width, height) in pixels to resize final card images to, e.g. '-rsz 750 1050'. "
            "This is always the last step, applied after rendering at native resolution. "
            "Affects the 'render' action's output PNGs, and each card's cell size when packing tiles "
            "for the 'tile' action (which defaults to 1500x2100 if this isn't given). "
            "Left at native resolution by default."
        ),
        dest="render_size",
    )
    parser.add_argument(
        "-tsz",
        "--tile-size",
        nargs=2,
        type=int,
        default=settings.get("tile_size"),
        help=(
            "The maximum (width, height) in pixels of each full tile sheet image, e.g. '-tsz 8000 8000'. "
            "Only relevant for the 'tile' action. Defaults to 10000x10000."
        ),
        dest="tile_size",
    )
    parser.add_argument(
        "-w",
        "--workers",
        type=int,
        default=settings.get("workers", 1),
        help=(
            "Number of worker processes to use in parallel. Defaults to 1 (sequential). "
            "Affects the 'render' action (each worker renders whole cards) and the 'tile' "
            "action (each worker renders a whole tile's worth of cards)."
        ),
        dest="workers",
    )
    parser.add_argument(
        "-cl",
        "--compression-level",
        type=int,
        choices=range(10),
        default=settings.get("compression_level", DEFAULT_COMPRESSION_LEVEL),
        help=(
            "How hard to compress output PNGs, from 0 (fastest, largest files) to 9 (slowest, smallest files). "
            f"Never affects image quality. Defaults to {DEFAULT_COMPRESSION_LEVEL}. "
            "Affects the 'render' and 'tile' actions."
        ),
        dest="compression_level",
    )

    args = parser.parse_args()
    main(
        args.action,
        args.card_names_whitelist,
        args.card_sets_whitelist,
        args.card_categories_whitelist,
        args.oldest_date[0] if args.oldest_date is not None else None,
        args.latest_date[0] if args.latest_date is not None else None,
        args.sort_by_date or (not args.sort_by_orderer),
        args.sort_by_orderer,
        args.tile_nums,
        args.sheets_whitelist,
        args.tabs_whitelist,
        args.google_sheets_ids,
        args.google_credentials_path,
        args.no_spellbooks,
        args.spellbooks_whitelist,
        tuple(args.render_size) if args.render_size is not None else None,
        tuple(args.tile_size) if args.tile_size is not None else None,
        args.workers,
        args.compression_level,
    )
