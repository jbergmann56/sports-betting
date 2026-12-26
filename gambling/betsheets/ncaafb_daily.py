"""Operational entry point: frozen R13 scoring followed by display projection."""
import csv
import hashlib
import json
from pathlib import Path
from .ncaafb.r13_bridge import run
from .ncaafb.model_comparison import display_override
from .ncaafb.spplus_descriptive import attach_published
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


COVERAGE_FIELDS = {
    "internal_ev": "EV",
    "conditional_ev": "conditional_ev",
    "full_kelly": "Full Kelly",
    "adjusted_kelly": "Adj. Kelly",
    "baseline_ev": "Baseline EV",
    "historical_cash_pnl": "Hist. P&L",
    "cash_pnl_per_bet": "$/Bet",
    "published_spplus_probability": "published_spplus_board_second_probability",
    "published_spplus_margin": "published_spplus_board_second_margin",
    "published_spplus_ml_ev_research": "published_spplus_ml_ev_research",
}


def numerical_coverage(rows):
    """Report populated numeric values, including zero, without changing records."""
    rows = list(rows)
    def summarize(group):
        result = {}
        for label, field in COVERAGE_FIELDS.items():
            populated = invalid = 0
            for row in group:
                try:
                    value = numeric(row.get(field))
                except (TypeError, ValueError, OverflowError):
                    invalid += 1
                    continue
                populated += value is not None
            result[label] = {"populated": populated, "total": len(group),
                             "missing": len(group) - populated - invalid,
                             "invalid": invalid}
        return result
    models = {}
    for row in rows:
        models.setdefault(row["Model"], []).append(row)
    return {"overall": summarize(rows),
            "by_model": {model: summarize(group) for model, group in sorted(models.items())}}


def render_ledger(ledger, *, published_spplus=None, spplus_aliases=None, research_models=None):
    ledger = Path(ledger)
    with ledger.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if any(r.get("production") != "NO" for r in rows):
        raise ValueError("Unexpected scoring authority")
    if published_spplus is not None:
        rows = attach_published(rows, published_spplus, spplus_aliases)
    labels = MODELS | (research_models or {})
    translated = []
    for row, versions in zip(rows, comparison_columns(rows), strict=True):
        record = translate(row)
        if research_models:
            record["Model"] = labels[row["model_version"]]
            display_override(row, record)
            for p in ("p_win", "p_push", "p_loss"):
                record[p] = numeric(row.get(p))
        if row.get("numeric_score_status"):
            if row["market"] == "Total":
                record["Bet"] = row["matchup"] + " " + record["Bet"]
            if row["odds"]:
                record["Bet"] += f" ({numeric(row['odds']):+g})"
            record["Score"] = row["numeric_score_status"]
        record["Baseline EV"] = numeric(row.get("baseline_ev"))
        record["published_spplus_ml_ev_research"] = numeric(row.get("published_spplus_ml_ev_research"))
        for version, label in labels.items():
            comparable = versions.get(version, {})
            for field, suffix in (("ev", "EV"), ("conditional_ev", "Conditional EV")):
                record[f"{label} {suffix}"] = numeric(comparable.get(field))
        translated.append(record)
    chat = project(translated, "NCAAFB")
    columns, records = excel_rows(translated, "NCAAFB")
    if "Score" in columns:
        columns.remove("Score")
        columns.insert(columns.index("Tier") + 1, "Score")
        if "published_spplus_ml_ev_research" in columns:
            columns.remove("published_spplus_ml_ev_research")
            columns.insert(columns.index("EV") + 1, "published_spplus_ml_ev_research")
    if research_models:
        leading = ["Time CT", "Bet", "Model", "Tier", "Score", "p_win", "p_push", "p_loss", "EV",
                   *(f"{label} EV" for label in research_models.values()), "Full Kelly", "Adj. Kelly",
                   *(c for c in ("4W bets", "4W P&L ($)", "YTD bets", "YTD P&L ($)", "4W coverage", "YTD coverage",
                                 "Hist. P&L", "$/Bet") if c in columns)]
        columns = leading + [col for col in columns if col not in leading]
    return chat, {"columns": columns, "rows": records}, {
        "ledger_sha256": hashlib.sha256(ledger.read_bytes()).hexdigest(),
        "input_records": len(rows), "export_records": len(records),
        "positive_records": chat["eligible_records"], "production": "NO",
        "numerical_coverage": numerical_coverage(records)
    }

def build_daily(archive, *, standardized_xlsx=False, published_spplus=None,
                spplus_aliases=None, **options):
    output = Path(options["output"]).resolve()
    receipt = run(archive, **options)
    chat, export, presentation = render_ledger(output / "all.csv", published_spplus=published_spplus,
                                              spplus_aliases=spplus_aliases)
    write_views(output, chat, export, presentation, standardized_xlsx)
    return {"scoring": receipt, "presentation": presentation}


def write_views(output, chat, export, presentation, standardized_xlsx):
    interactive = project(export["rows"], "NCAAFB", positive_only=False)
    if "scope" in presentation:
        interactive["coverage"] = {k: v for k, v in presentation.items() if k != "numerical_coverage"}
    for name, data in (("chat_display.json", chat), ("all_records_display.json", interactive),
                       ("complete_export.json", export),
                       ("presentation_receipt.json", presentation)):
        with (output / name).open("x", encoding="utf-8") as f:
            json.dump(data, f, indent=2, allow_nan=False)
    template = Path(__file__).with_name("ncaafb_interactive.html").read_text(encoding="utf-8")
    payload = json.dumps(interactive, allow_nan=False).replace("<", "\\u003c")
    with (output / "chat_display.html").open("x", encoding="utf-8") as f:
        f.write(template.replace("__BETSHEET__", payload).replace("__DEFAULT_VIEW__", "Positive EV"))
    all_payload = json.dumps(interactive, allow_nan=False).replace("<", "\\u003c")
    with (output / "all_records_display.html").open("x", encoding="utf-8") as f:
        f.write(template.replace("__BETSHEET__", all_payload).replace("__DEFAULT_VIEW__", "All records"))
    if standardized_xlsx:
        from .ncaafb_workbook import write_workbook
        write_workbook(chat, export, presentation, output / "standardized_betsheet.xlsx")


def build_from_paste(archive, text, *, day, output, standardized_xlsx=False, **options):
    """Single-date manual intake; retain exact text and normalized board separately."""
    from .ncaafb.paste_board import parse, FIELDS
    if "board" in options:
        raise ValueError("Manual intake cannot override board")
    rows = parse(text, day)
    output = Path(output).resolve()
    intake = output.with_name(output.name + ".intake")
    if output.exists():
        raise FileExistsError(output)
    intake.mkdir(parents=True, exist_ok=False)
    raw = intake / "paste.txt"
    raw.write_bytes(text.encode("utf-8"))
    board = intake / "board.csv"
    with board.open("x", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    receipt = {"day": day, "games": len(rows),
               "paste_sha256": hashlib.sha256(raw.read_bytes()).hexdigest(),
               "board_sha256": hashlib.sha256(board.read_bytes()).hexdigest(),
               "source": "user_pasted", "production": "NO"}
    with (intake / "intake_receipt.json").open("x", encoding="utf-8") as f:
        json.dump(receipt, f, indent=2)
    result = build_daily(archive, day=day, board=board, output=output,
                         standardized_xlsx=standardized_xlsx, **options)
    return {"intake": receipt, **result}


def build_slate(archive, dated_pastes, *, output, date_options, standardized_xlsx=False):
    """Orchestrate explicit date partitions without guessing dates or cutoffs.

    dated_pastes maps ISO dates to original single-date text blocks.
    date_options supplies each date's schedule, week, cutoff and observation.
    Preserve completed date outputs if a subsequent date fails.
    """
    from datetime import date
    from .ncaafb.paste_board import parse
    if not dated_pastes or set(dated_pastes) != set(date_options):
        raise ValueError("Every slate date requires exactly one options entry")
    for day, text in dated_pastes.items():
        if date.fromisoformat(day).isoformat() != day:
            raise ValueError("Require canonical ISO date")
        opts = date_options[day]
        if set(opts) & {"day", "output", "board", "standardized_xlsx", "archive", "text"}:
            raise ValueError("Reserved date option")
        if not {"week", "schedule", "cutoff", "observed"} <= set(opts):
            raise ValueError("Missing date-specific scoring inputs")
        parse(text, day)
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    results = {}
    for day in sorted(dated_pastes):
        results[day] = build_from_paste(
            archive, dated_pastes[day], day=day, output=output / day,
            standardized_xlsx=standardized_xlsx, **date_options[day])
    receipt = {"production": "NO", "dates": results,
               "input_records": sum(r["presentation"]["input_records"] for r in results.values()),
               "positive_records": sum(r["presentation"]["positive_records"] for r in results.values())}
    with (output / "slate_receipt.json").open("x", encoding="utf-8") as f:
        json.dump(receipt, f, indent=2, allow_nan=False)
    return receipt
