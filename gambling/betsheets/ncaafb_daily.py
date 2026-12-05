"""Operational entry point: frozen R13 scoring followed by display projection."""
import csv
import hashlib
import json
from pathlib import Path
from .ncaafb.r13_bridge import run
from .ncaafb.r13_contract_audit import KEY, contract_key
from .ncaafb_display_adapter import MODELS, translate
from .chat_display import project, excel_rows, numeric

def comparison_columns(rows):
    """Group models only within an identical priced contract and quote provenance."""
    groups = {}
    comparisons = []
    for row in rows:
        has_contract = (
            all(row.get(k) for k in KEY if k != "line")
            and "line" in row
            and (row.get("quote_source") or row.get("quote_id"))
        )
        if not has_contract:
            comparisons.append({})
            continue
        key = contract_key(row) + tuple(row.get(k) for k in (
            "quote_source", "event_id", "quote_id", "quote_as_of_utc"))
        versions = groups.setdefault(key, {})
        version = row["model_version"]
        if version in versions:
            raise ValueError("Duplicate model for the same quoted contract")
        versions[version] = row
        comparisons.append(versions)
    return comparisons


def render_ledger(ledger):
    ledger = Path(ledger)
    with ledger.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if any(r.get("production") != "NO" for r in rows):
        raise ValueError("Unexpected scoring authority")
    translated = []
    for row, versions in zip(rows, comparison_columns(rows), strict=True):
        record = translate(row)
        record["Baseline EV"] = numeric(row.get("baseline_ev"))
        for version, label in MODELS.items():
            comparable = versions.get(version, {})
            for field, suffix in (("ev", "EV"), ("conditional_ev", "Conditional EV")):
                record[f"{label} {suffix}"] = numeric(comparable.get(field))
        translated.append(record)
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
    interactive = project(export["rows"], "NCAAFB", positive_only=False)
    for name, data in (("chat_display.json", chat), ("complete_export.json", export),
                       ("all_records_display.json", interactive),
                       ("presentation_receipt.json", presentation)):
        with (output / name).open("x", encoding="utf-8") as f:
            json.dump(data, f, indent=2, allow_nan=False)
    template = Path(__file__).with_name("ncaafb_interactive.html").read_text(encoding="utf-8")
    payload = json.dumps(chat, allow_nan=False).replace("<", "\\u003c")
    with (output / "chat_display.html").open("x", encoding="utf-8") as f:
        f.write(template.replace("__BETSHEET__", payload))
    all_payload = json.dumps(interactive, allow_nan=False).replace("<", "\\u003c")
    with (output / "all_records_display.html").open("x", encoding="utf-8") as f:
        f.write(template.replace("__BETSHEET__", all_payload))
    if standardized_xlsx:
        from .ncaafb_workbook import write_workbook
        write_workbook(chat, export, presentation, output / "standardized_betsheet.xlsx")
    return {"scoring": receipt, "presentation": presentation}

