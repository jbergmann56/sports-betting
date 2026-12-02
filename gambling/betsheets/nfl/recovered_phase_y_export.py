"""Portable exporter for recovered Phase Y research evidence.

This exporter does not score, authorize wagers, or assign cash P&L. It converts
the recovered CSV and manifest into a standards-compliant workbook without the
unavailable historical artifact_tool runtime.
"""

from __future__ import annotations

import csv
import json
import argparse
import zipfile
from pathlib import Path
from typing import Iterable, Mapping

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Export recovered NFL Phase Y research evidence")
    parser.add_argument("--models", type=Path, required=True, help="Model-row CSV")
    parser.add_argument("--quotes", type=Path, required=True, help="Market-observation CSV")
    parser.add_argument("--manifest", type=Path, required=True, help="Repricing manifest JSON")
    parser.add_argument("--output", type=Path, required=True, help="New XLSX output path")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    export_recovered_research(
        args.output,
        read_csv(args.models),
        read_csv(args.quotes),
        read_manifest(args.manifest),
    )
    return 0


def _rows(source: Iterable[Mapping[str, object]]) -> list[dict[str, object]]:
    return [dict(row) for row in source]


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def read_manifest(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def _table(workbook: Workbook, title: str, rows: list[dict[str, object]]) -> None:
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


def export_recovered_research(
    output: Path,
    model_rows: Iterable[Mapping[str, object]],
    quote_rows: Iterable[Mapping[str, object]],
    manifest: Mapping[str, object],
) -> Path:
    """Write a portable, research-only workbook and verify its ZIP contents."""
    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    models = _rows(model_rows)
    quotes = _rows(quote_rows)
    workbook = Workbook()
    readme = workbook.active
    readme.title = "Readme"
    readme.append(["NFL recovered research workbook", "Value"])
    details = [
        ("Scope", "Recovered Phase Y observation; research-only"),
        ("Games", manifest.get("matchups", "")),
        ("Contracts", manifest.get("unique_contracts", "")),
        ("Model rows", manifest.get("model_rows", "")),
        ("Positive research rows", manifest.get("positive_research_rows", "")),
        ("Production authorization", "0"),
        ("Adjusted Kelly", "Unavailable"),
        ("Historical cash P&L", "Not attributed"),
        ("Quote timestamp", "NOT_PUBLISHED_BY_SOURCE"),
    ]
    for key, value in details:
        readme.append([key, value])
    readme.freeze_panes = "A2"
    readme.column_dimensions["A"].width = 28
    readme.column_dimensions["B"].width = 88
    for row in readme.iter_rows():
        for cell in row:
            cell.font = Font(name="Arial", size=10, bold=cell.row == 1, color="FFFFFF" if cell.row == 1 else "192B40")
            if cell.row == 1:
                cell.fill = PatternFill("solid", fgColor="17365D")
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    _table(workbook, "All model rows", models)
    _table(workbook, "Positive EV", [row for row in models if float(row.get("ev", 0) or 0) > 0])
    _table(workbook, "Market observations", quotes)
    _table(workbook, "Manifest", [{"Field": key, "Value": json.dumps(value, sort_keys=True) if isinstance(value, (dict, list)) else value} for key, value in manifest.items()])
    output.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(output)
    with zipfile.ZipFile(output) as archive:
        if archive.testzip() is not None:
            raise ValueError("Workbook ZIP integrity failed")
    checked = load_workbook(output, data_only=True)
    if sum(cell.data_type == "e" for sheet in checked for row in sheet for cell in row):
        raise ValueError("Workbook contains spreadsheet error cells")
    return output


if __name__ == "__main__":
    raise SystemExit(main())
