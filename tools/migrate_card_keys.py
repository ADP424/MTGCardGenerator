"""
One-off migration for the card key change that dropped Additional Title(s) from card keys
(`Title - Additional Title - Descriptor` -> `Title - Descriptor`).

Reads every CSV/XLSX in spreadsheets/, works out each card's key under the old and the new rules (alternates
included, the same way main.py fills their blank cells from their original), and then:

- renames art files in every folder under images/art/ from the old key's filename to the new one,
- reports rows whose new keys collide (give one of them a Descriptor),
- lists the Original / Transform Frontside cells, and dungeon {to=...} / {continues=...} / {dungeon=...}
  directives, that still name a card by its old key.

Nothing is renamed if the target file already exists or two old names would map to the same new one; those
are reported instead. With --apply, every rename is recorded in images/art/_key_migration/renames.csv, which
--undo reads to put the files back.

Usage:
    python tools/migrate_card_keys.py            # dry run: report only
    python tools/migrate_card_keys.py --apply    # rename the art files too
    python tools/migrate_card_keys.py --undo     # reverse the renames recorded by --apply
"""

import argparse
import csv
import glob
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

from utils import cardname_to_filename  # noqa: E402

SPREADSHEETS_PATH = "spreadsheets"
ART_PATH = "images/art"
OUTPUT_PATH = os.path.join(ART_PATH, "_key_migration")
MANIFEST_PATH = os.path.join(OUTPUT_PATH, "renames.csv")
REPORT_PATH = os.path.join(OUTPUT_PATH, "report.txt")

TITLE = "Title"
ADDITIONAL_TITLES = "Additional Title(s)"
DESCRIPTOR = "Descriptor"
ORIGINAL = "Original"
FRONTSIDE = "Transform Frontside"

# Columns main.py never copies from an original into an alternate
NOT_INHERITED = {"Set", "Artist", "Overlay(s)", FRONTSIDE, "Category", "Spellbook(s)"}

DUNGEON_DIRECTIVE = re.compile(r"\{(to|continues|dungeon)=([^}]*)\}")


def strip_markup(text: str) -> str:
    return re.sub(r"{.*?}", "", text)


def old_key(title: str, additional_titles: str, descriptor: str) -> str:
    key = strip_markup(title)
    for extra in additional_titles.split("\n"):
        extra = strip_markup(extra.strip())
        if len(extra) > 0:
            key += f" - {extra}"
    return key + (f" - {strip_markup(descriptor)}" if len(descriptor) > 0 else "")


def new_key(title: str, descriptor: str) -> str:
    return strip_markup(title) + (f" - {strip_markup(descriptor)}" if len(descriptor) > 0 else "")


def column_letter(index: int) -> str:
    letters = ""
    index += 1
    while index > 0:
        index, remainder = divmod(index - 1, 26)
        letters = chr(65 + remainder) + letters
    return letters


class Row:
    def __init__(self, source: str, row_number: int, headers: list[str], values: dict[str, str]):
        self.source = source
        self.row_number = row_number
        self.headers = headers
        self.values = values

    def get(self, column: str) -> str:
        return self.values.get(column, "") or ""

    def cell(self, column: str) -> str:
        return f"{os.path.basename(self.source)} {column_letter(self.headers.index(column))}{self.row_number}"

    def describe(self) -> str:
        return f"{os.path.basename(self.source)} row {self.row_number} ('{self.get(TITLE)}')"


def read_rows() -> list[Row]:
    rows = []
    for path in sorted(glob.glob(os.path.join(SPREADSHEETS_PATH, "*.csv"))):
        with open(path, encoding="utf-8-sig", newline="") as file:
            reader = csv.reader(file)
            headers = next(reader, [])
            for number, values in enumerate(reader, start=2):
                rows.append(Row(path, number, headers, dict(zip(headers, (str(v) for v in values)))))

    xlsx_paths = sorted(glob.glob(os.path.join(SPREADSHEETS_PATH, "*.xlsx")))
    if xlsx_paths:
        import openpyxl

        for path in xlsx_paths:
            workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
            for sheet in workbook.worksheets:
                sheet_rows = sheet.iter_rows(values_only=True)
                headers = [str(h or "") for h in next(sheet_rows, [])]
                for number, values in enumerate(sheet_rows, start=2):
                    cells = ["" if v is None else str(v) for v in values]
                    rows.append(Row(f"{path} [{sheet.title}]", number, headers, dict(zip(headers, cells))))

    return [row for row in rows if len(row.get(TITLE)) > 0]


def resolve_keys(rows: list[Row]):
    """
    Return (old keys, new keys, collisions, changed originals): each row's final old and new key (by
    `id(row)`), the new keys that more than one row shares, and the alternates whose original (the row they
    fill blank cells from) is a different row under the new rules, as (alternate, old original, new original).

    Alternates fill their blank cells from their original first, as main.py does, so an alternate that
    inherits Additional Title(s) gets the same old key it renders under today.
    """

    # Old rules: dedupe by old key, then alternates inherit from the original found by old key
    old_raw = {}
    for row in rows:
        old_raw[old_key(row.get(TITLE), row.get(ADDITIONAL_TITLES), row.get(DESCRIPTOR))] = row

    def inherited(row: Row, original: Row | None) -> dict[str, str]:
        values = dict(row.values)
        if original is not None:
            for column, value in values.items():
                if column not in NOT_INHERITED and len(value or "") == 0:
                    values[column] = original.get(column)
        return values

    old_final, old_originals = {}, {}
    for row in rows:
        original = None
        descriptor, original_cell = row.get(DESCRIPTOR), row.get(ORIGINAL)
        if len(original_cell) > 0:
            original = old_raw.get(original_cell)
        if original is None and len(descriptor) > 0:
            original = old_raw.get(old_key(row.get(TITLE), row.get(ADDITIONAL_TITLES), ""))
        values = inherited(row, original) if (descriptor or original_cell) else row.values
        old_originals[id(row)] = original
        old_final[id(row)] = old_key(
            values.get(TITLE, ""), values.get(ADDITIONAL_TITLES, "") or "", values.get(DESCRIPTOR, "") or ""
        )

    # New rules: the Original cell is read as if it had already been updated to the new key
    old_to_new_original = {}
    for row in rows:
        old_to_new_original.setdefault(old_final[id(row)], row)

    new_raw: dict[str, Row] = {}
    by_new_key: dict[str, list[Row]] = defaultdict(list)
    for row in rows:
        key = new_key(row.get(TITLE), row.get(DESCRIPTOR))
        new_raw[key] = row
        by_new_key[key].append(row)

    new_final, changed_originals = {}, []
    for row in rows:
        original = None
        descriptor, original_cell = row.get(DESCRIPTOR), row.get(ORIGINAL)
        if len(original_cell) > 0:
            target = old_to_new_original.get(original_cell)
            original = target if target is not None else new_raw.get(original_cell)
        if original is None and len(descriptor) > 0:
            original = new_raw.get(new_key(row.get(TITLE), ""))
        values = inherited(row, original) if (descriptor or original_cell) else row.values
        if (descriptor or original_cell) and original is not old_originals[id(row)]:
            changed_originals.append((row, old_originals[id(row)], original))
        new_final[id(row)] = new_key(values.get(TITLE, ""), values.get(DESCRIPTOR, "") or "")

    collisions = {key: group for key, group in by_new_key.items() if len(group) > 1}
    return old_final, new_final, collisions, changed_originals


def plan_renames(
    rows: list[Row], old_final: dict[int, str], new_final: dict[int, str], collisions: dict[str, list[Row]]
):
    """
    Return (renames, conflicts): renames is a list of (folder, old filename, new filename); conflicts is a
    list of human-readable reasons a file was left alone. Rows whose new key collides with another row's are
    skipped entirely: their final names depend on the Descriptors they're given.
    """

    key_map: dict[str, set[str]] = defaultdict(set)
    for row in rows:
        old, new = old_final[id(row)], new_final[id(row)]
        if old != new and new not in collisions:
            key_map[old].add(new)

    unchanged_keys = {old_final[id(row)] for row in rows if old_final[id(row)] == new_final[id(row)]}

    folders = sorted(entry.path for entry in os.scandir(ART_PATH) if entry.is_dir() and entry.path != OUTPUT_PATH)

    renames, conflicts = [], []
    for folder in folders:
        existing = set(os.listdir(folder))
        targets: dict[str, list[str]] = defaultdict(list)
        for old, news in key_map.items():
            old_file = f"{cardname_to_filename(old)}.png"
            if old_file not in existing:
                continue
            if len(news) > 1:
                conflicts.append(f"{folder}/{old_file}: rows with this old key now map to {sorted(news)}")
                continue
            targets[f"{cardname_to_filename(next(iter(news)))}.png"].append(old_file)

        for new_file, old_files in sorted(targets.items()):
            if len(old_files) > 1:
                conflicts.append(f"{folder}/{new_file}: claimed by {sorted(old_files)}, none renamed")
            elif new_file in existing:
                note = " (that file is another card's art)" if new_file[:-4] in unchanged_keys else ""
                conflicts.append(f"{folder}/{old_files[0]}: target '{new_file}' already exists{note}")
            else:
                renames.append((folder, old_files[0], new_file))

    return renames, conflicts


def stale_references(rows: list[Row], old_final: dict[int, str], new_final: dict[int, str]):
    """
    Return (cell, current value, suggested value) for every Original / Transform Frontside cell and every
    dungeon directive that names a card by an old key that has changed.
    """

    changed = {}
    for row in rows:
        old, new = old_final[id(row)], new_final[id(row)]
        if old != new:
            changed.setdefault(old, new)

    edits = []
    for row in rows:
        for column in (ORIGINAL, FRONTSIDE):
            value = row.get(column).strip()
            if value in changed:
                edits.append((row.cell(column), value, changed[value]))

        for column, value in row.values.items():
            for match in DUNGEON_DIRECTIVE.finditer(value or ""):
                body = match.group(2)
                new_body = body
                for old in sorted(changed, key=len, reverse=True):
                    if old in new_body:
                        new_body = new_body.replace(old, changed[old])
                if new_body != body:
                    edits.append((row.cell(column), match.group(0), "{" + f"{match.group(1)}={new_body}" + "}"))
    return edits


def undo():
    if not os.path.isfile(MANIFEST_PATH):
        print(f"No manifest at '{MANIFEST_PATH}'.")
        return
    with open(MANIFEST_PATH, encoding="utf-8", newline="") as file:
        entries = list(csv.reader(file))[1:]
    for folder, old_file, new_file in reversed(entries):
        source, target = os.path.join(folder, new_file), os.path.join(folder, old_file)
        if os.path.exists(source) and not os.path.exists(target):
            os.rename(source, target)
        else:
            print(f"Skipped '{source}' -> '{target}'")
    os.rename(MANIFEST_PATH, MANIFEST_PATH + ".undone")
    print(f"Reversed {len(entries)} renames.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--apply", action="store_true", help="Rename the art files (default: dry run).")
    parser.add_argument("--undo", action="store_true", help="Reverse the renames recorded by --apply.")
    args = parser.parse_args()

    sys.stdout.reconfigure(encoding="utf-8")

    if args.undo:
        undo()
        return

    rows = read_rows()
    old_final, new_final, collisions, changed_originals = resolve_keys(rows)
    renames, conflicts = plan_renames(rows, old_final, new_final, collisions)
    edits = stale_references(rows, old_final, new_final)

    lines = [f"Read {len(rows)} rows from '{SPREADSHEETS_PATH}'.", ""]

    lines.append(f"== Rows whose new keys collide ({len(collisions)}) ==")
    lines.append("Only the last of each group survives; give the others a Descriptor.")
    for key, group in sorted(collisions.items()):
        lines.append(f"  '{key}':")
        lines.extend(f"      {row.describe()}, Additional Title(s): {row.get(ADDITIONAL_TITLES)!r}" for row in group)
    lines.append("")

    lines.append(f"== Alternates that would inherit from a different row ({len(changed_originals)}) ==")
    lines.append("Point their Original cell at the row they should copy blank cells from.")
    for row, old, new in changed_originals:
        old_text = old.describe() if old is not None else "nothing"
        new_text = new.describe() if new is not None else "nothing"
        lines.append(f"  {row.describe()}: was {old_text}, now {new_text}")
    lines.append("")

    lines.append(f"== Cells to edit ({len(edits)}) ==")
    lines.extend(f"  {cell}: {old!r} -> {new!r}" for cell, old, new in edits)
    lines.append("")

    lines.append(f"== Art renames ({len(renames)}) ==")
    lines.extend(f"  {folder}: '{old}' -> '{new}'" for folder, old, new in renames)
    lines.append("")

    lines.append(f"== Art files left alone ({len(conflicts)}) ==")
    lines.extend(f"  {conflict}" for conflict in conflicts)

    report = "\n".join(lines)
    print(report)

    os.makedirs(OUTPUT_PATH, exist_ok=True)
    with open(REPORT_PATH, "w", encoding="utf-8") as file:
        file.write(report + "\n")

    if not args.apply:
        print("\nDry run: nothing renamed. Re-run with --apply to rename the art files.")
        return

    if os.path.isfile(MANIFEST_PATH):
        print(f"\n'{MANIFEST_PATH}' already exists from an earlier --apply; undo or remove it first.")
        return

    with open(MANIFEST_PATH, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["folder", "old", "new"])
        for folder, old, new in renames:
            os.rename(os.path.join(folder, old), os.path.join(folder, new))
            writer.writerow([folder, old, new])
    print(f"\nRenamed {len(renames)} files. Manifest: '{MANIFEST_PATH}'.")


if __name__ == "__main__":
    main()
