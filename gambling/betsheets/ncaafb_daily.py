"""Operational entry point: frozen R13 scoring followed by display projection."""
import csv
import hashlib
import json
from pathlib import Path
from .ncaafb.r13_bridge import run
from .ncaafb_display_adapter import translate
from .chat_display import project, excel_rows

def render_ledger(ledger):
    ledger = Path(ledger)
    with ledger.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if any(r.get("production") != "NO" for r in rows):
        raise ValueError("Unexpected scoring authority")
    translated = [translate(r) for r in rows]
    chat = project(translated, "NCAAFB")
    columns, records = excel_rows(translated, "NCAAFB")
    return chat, {"columns": columns, "rows": records}, {
        "ledger_sha256": hashlib.sha256(ledger.read_bytes()).hexdigest(),
        "input_records": len(rows), "export_records": len(records),
        "positive_records": chat["eligible_records"], "production": "NO"
    }

def build_daily(archive, *, standardized_xlsx=False, **options):
    output = Path(options["output"]).resolve()
    receipt = run(archive, **options)
    chat, export, presentation = render_ledger(output / "all.csv")
    for name, data in (("chat_display.json", chat), ("complete_export.json", export),
                       ("presentation_receipt.json", presentation)):
        with (output / name).open("x", encoding="utf-8") as f:
            json.dump(data, f, indent=2, allow_nan=False)
    if standardized_xlsx:
        from .ncaafb_workbook import write_workbook
        write_workbook(chat, export, presentation, output / "standardized_betsheet.xlsx")
    return {"scoring": receipt, "presentation": presentation}
