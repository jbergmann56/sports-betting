"""Workbook output from standardized daily presentation data."""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

def excel_value(column, value):
    if column != 'Time CT' or value in (None, ''):
        return value
    dt = datetime.fromisoformat(value)
    if dt.utcoffset() is None:
        raise ValueError('Time CT requires an aware timestamp')
    return dt.astimezone(ZoneInfo('America/Chicago')).strftime('%Y-%m-%d %H:%M CT')


def write_workbook(chat, export, receipt, path):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    path = Path(path)
    if path.exists():
        raise FileExistsError(path)
    wb = Workbook()
    wb.remove(wb.active)

    def sheet(name, columns, rows):
        ws = wb.create_sheet(name)
        ws.append(columns)
        ws.freeze_panes = "A2"
        ws.row_dimensions[1].height = 28
        for cell in ws[1]:
            cell.fill = PatternFill("solid", fgColor="16324F")
            cell.font = Font(bold=True, color="FFFFFF")
            cell.alignment = Alignment(wrap_text=True)
        for i, column in enumerate(columns, 1):
            ws.column_dimensions[get_column_letter(i)].width = (
                34 if column in ("Bet", "model_version", "matchup") else
                24 if column == "Time CT" else 17
            )
        for i, row in enumerate(rows, 2):
            for j, column in enumerate(columns, 1):
                value = excel_value(column, row.get(column))
                cell = ws.cell(i, j, value)
                if isinstance(value, str):
                    cell.data_type = "s"
                if column in ("EV", "Full Kelly", "Adj. Kelly", "baseline_ev",
                              "published_spplus_ml_ev_research") or column.endswith(" EV"):
                    cell.number_format = "0.00%"
                if column in ("Hist. P&L", "$/Bet"):
                    cell.number_format = '"$"#,##0.00;-"$"#,##0.00'
                if column == "Paper P&L":
                    cell.number_format = '0.00"u"'
        if rows:
            ws.auto_filter.ref = ws.dimensions
        return ws

    columns = export["columns"]
    rows = export["rows"]
    positive = [r for r in rows if r.get("EV") is not None and r["EV"] > 0]
    positive.sort(key=lambda r: r["EV"], reverse=True)
    sheet("Positive EV", columns, positive)
    sheet("All records", columns, rows)
    notes = [{"Field": k, "Value": str(v)} for k,v in receipt.items()]
    notes += [{"Field":"Paper P&L", "Value":"Historical simulated flat-stake units; repeated cohort values are not additive."},
              {"Field":"Authority", "Value":"Research only. Missing values are not zero."}]
    notes.append({"Field": "Conditional EV", "Value": "Expected return given a decisive outcome (excluding pushes)."})
    sheet("Read me", ["Field", "Value"], notes).column_dimensions["B"].width = 80
    with path.open("xb") as output:
        wb.save(output)
    return path
