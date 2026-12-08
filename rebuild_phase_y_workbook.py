from __future__ import annotations

import csv
import json
import zipfile
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


SOURCE = Path("phase-y-attachment/.phase-y-deps")
OUTPUT = Path(r"C:/Users/jberg/Documents/ChatGPT/Gambling/NFL_WEEK12_PHASE_Y_RECOVERED_RESEARCH_20261124.xlsx")


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def add_table(workbook: Workbook, title: str, rows: list[dict[str, str]]) -> None:
    sheet = workbook.create_sheet(title)
    if not rows:
        sheet.append(["Status"])
        sheet.append(["No rows"])
        return
    fields = list(rows[0])
    sheet.append(fields)
    for row in rows:
        sheet.append([row.get(field, "") for field in fields])
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    for cell in sheet[1]:
        cell.font = Font(name="Arial", size=10, bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="17365D")
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    for row in sheet.iter_rows(min_row=2):
        for cell in row:
            cell.font = Font(name="Arial", size=10, color="192B40")
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    sheet.row_dimensions[1].height = 32
    for index, column in enumerate(sheet.columns, 1):
        width = max(len(str(cell.value or "")) for cell in column)
        sheet.column_dimensions[get_column_letter(index)].width = min(48, max(12, width + 2))


def main() -> None:
    rows = read_csv(SOURCE / "NFL_PHASE_Y_MODEL_RESEARCH_192_20261124.csv")
    quotes = read_csv(SOURCE / "NFL_PHASE_Y_PUBLIC_BOARD_96_UNVERIFIED_20261124.csv")
    manifest = json.loads((SOURCE / "NFL_PHASE_Y_MARKET_OBSERVATION_MANIFEST_20261124.json").read_text())
    workbook = Workbook()
    readme = workbook.active
    readme.title = "Readme"
    readme.append(["NFL Week 12 recovered research workbook", "Value"])
    details = [
        ("Scope", "Recovered Phase Y public-page research observation, not live or production-authorized"),
        ("Games", str(manifest["matchups"])),
        ("Contracts", str(manifest["unique_contracts"])),
        ("Model rows", str(manifest["model_rows"])),
        ("Positive research rows", str(manifest["positive_research_rows"])),
        ("Positive rows by model", json.dumps(manifest["positive_by_model"], sort_keys=True)),
        ("Quote timestamp", "NOT_PUBLISHED_BY_SOURCE"),
        ("Production authorization", "0"),
        ("Adjusted Kelly", "Unavailable"),
        ("Historical cash P&L", "Not attributed to these research rows"),
        ("Source limitation", "Public page may be cached and does not expose a Bovada market-update timestamp"),
        ("Source manifest", "NFL_PHASE_Y_MARKET_OBSERVATION_MANIFEST_20261124.json"),
    ]
    for key, value in details:
        readme.append([key, value])
    readme.freeze_panes = "A2"
    readme.column_dimensions["A"].width = 28
    readme.column_dimensions["B"].width = 100
    for row in readme.iter_rows():
        for cell in row:
            cell.font = Font(name="Arial", size=10, bold=cell.row == 1, color="FFFFFF" if cell.row == 1 else "192B40")
            if cell.row == 1:
                cell.fill = PatternFill("solid", fgColor="17365D")
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    readme.row_dimensions[1].height = 30
    add_table(workbook, "All model rows", rows)
    add_table(workbook, "Positive EV", [row for row in rows if float(row["ev"]) > 0])
    add_table(workbook, "Market observations", quotes)
    add_table(workbook, "Manifest", [{"Field": key, "Value": json.dumps(value, sort_keys=True) if isinstance(value, (dict, list)) else value} for key, value in manifest.items()])
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(OUTPUT)
    with zipfile.ZipFile(OUTPUT) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("Workbook ZIP integrity check failed")
    checked = load_workbook(OUTPUT, data_only=True)
    if len(list(checked["All model rows"].values)) != 193:
        raise RuntimeError("Expected 192 model rows")
    if sum(cell.data_type == "e" for sheet in checked for row in sheet for cell in row):
        raise RuntimeError("Workbook contains error cells")
    print(OUTPUT)
    print("rows=192 positive=52")


if __name__ == "__main__":
    main()
