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
    from artifact_tool import Workbook, SpreadsheetFile
    path = Path(path)
    if path.exists():
        raise FileExistsError(path)
    wb = Workbook.create()
    def sheet(name, columns, rows, table):
        s = wb.worksheets.add(name)
        matrix = [columns] + [[excel_value(c, r.get(c)) for c in columns] for r in rows]
        region = s.get_range_by_indexes(0, 0, len(matrix), len(columns))
        region.values = matrix
        if rows:
            s.tables.add(region, True, table)
        s.get_range_by_indexes(0, 0, 1, len(columns)).format = {
            "fill": "#16324F", "font": {"bold": True, "color": "#FFFFFF"},
            "row_height": 22, "wrap_text": True}
        s.freeze_panes.freeze_rows(1)
        for i, c in enumerate(columns):
            s.get_range_by_indexes(0, i, len(matrix), 1).format.column_width = (
                34 if c in ("Bet", "model_version", "matchup") else 24 if c == "Time CT" else 17)
            if rows and c in ("EV", "Full Kelly", "Adj. Kelly", "baseline_ev"):
                s.get_range_by_indexes(1, i, len(rows), 1).set_number_format("0.00%")
            if rows and c in ("Hist. P&L", "$/Bet"):
                s.get_range_by_indexes(1, i, len(rows), 1).set_number_format('"$"#,##0.00;-"$"#,##0.00')
            if rows and c == "Paper P&L":
                s.get_range_by_indexes(1, i, len(rows), 1).set_number_format('0.00"u"')
    columns = export["columns"]
    rows = export["rows"]
    positive = [r for r in rows if r.get("EV") is not None and r["EV"] > 0]
    sheet("Positive EV", columns, positive, "PositiveRecords")
    sheet("All records", columns, rows, "CompleteRecords")
    notes = [{"Field": k, "Value": str(v)} for k,v in receipt.items()]
    notes += [{"Field":"Paper P&L", "Value":"Historical simulated flat-stake units; repeated cohort values are not additive."},
              {"Field":"Authority", "Value":"Research only. Missing values are not zero."}]
    sheet("Read me", ["Field","Value"], notes, "PresentationReceipt")
    wb.worksheets.get_item("Read me").get_range("B:B").format.column_width = 80
    SpreadsheetFile.export_xlsx(wb).save(str(path))
    return path
