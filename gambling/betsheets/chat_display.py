"""Presentation-only projection of standardized betsheet records.

Input rows use display column names plus Market and optional sport extensions.
EV and Kelly values are decimal fractions, cash values are dollars, paper
values are units. This module does not calculate forecasts or authorize wagers.
"""
import json
from pathlib import Path
from math import isfinite
from datetime import datetime

CONFIG = Path(__file__).with_name("chat_display_contract.json")
MODEL_EV_COLUMNS = (
    "Champion EV", "Champion Conditional EV",
    "Challenger EV", "Challenger Conditional EV",
    "Shadow V3 EV", "Shadow V3 Conditional EV",
    "Shared ML EV", "Shared ML Conditional EV",
    "Shared PFPA EV", "Shared PFPA Conditional EV",
)

# Keep spreadsheet and CSV headers unique for case-insensitive consumers while
# retaining the compact display fields (EV, Tier, Segment, Market).
EXPORT_COLUMN_ALIASES = {
    "tier": "model_tier",
    "ev": "model_ev",
    "segment": "model_segment",
    "market": "model_market",
}

def load_contract():
    return json.loads(CONFIG.read_text(encoding="utf-8"))

def numeric(value):
    if value is None or value == "":
        return None
    if isinstance(value, bool):
        raise ValueError("Boolean is not a numeric display value")
    x = float(value)
    if not isfinite(x):
        raise ValueError("Nonfinite display value")
    return x

def project(rows, sport, *, positive_only=True, filters=None, sort=None):
    cfg = load_contract()
    columns = cfg["required_columns"] + cfg["sport_extensions"].get(sport.upper(), [])
    default_sort = cfg["chat_rendering"]["default_sort"]
    sort = default_sort if sort is None else sort
    filters = filters or {}
    if set(filters) - set(cfg["filters"]):
        raise ValueError("Unknown filter")
    if sort not in cfg["sort_options"] + cfg["sport_extensions"].get(sport.upper(), []):
        raise ValueError("Unknown sort")
    numeric_fields = {"EV", "Full Kelly", "Adj. Kelly", "Hist. P&L", "$/Bet", "Paper P&L"}
    all_rows = []
    for source in rows:
        if not all(k in source for k in ("Time CT", "Bet", "Model", "Tier", "Market", "EV")):
            raise ValueError("Missing required source identity or EV field")
        r = {k: numeric(source.get(k)) if k in numeric_fields else source.get(k)
             for k in columns}
        r["Market"] = source["Market"]
        r["_metadata"] = {k: source.get(
            k, source.get(EXPORT_COLUMN_ALIASES.get(k, ""))) for k in (
            "model_version", "segment", "production", "status", "cash_coverage",
            "feature_source", "quote_source",
            "ev_null_reason", "full_kelly_basis", "full_kelly_null_reason", "adjusted_kelly_null_reason", "cash_attribution_status", "baseline_status", "baseline_id",
            "segment_null_reason", "status_reason",
            "baseline_forecast_id", "baseline_source_url", "baseline_observed_utc",
            "published_spplus_status", "published_spplus_board_second_probability",
            "published_spplus_board_second_margin", "published_spplus_winner",
            "published_spplus_source", "published_spplus_kickoff",
            "published_spplus_ml_ev_research", "published_spplus_ml_ev_status",
            "paper_reference_bets", "paper_reference_cohort", "paper_reference_units",
            "paper_reference_first", "paper_reference_last", "paper_reference_source",
            "paper_reference_coverage") if k in source}
        if sport.upper() == "NCAAFB":
            r["Segment"] = source.get("segment", source.get("model_segment")) or None
            r["_metadata"]["conditional_ev"] = numeric(source.get("conditional_ev"))
            r["_metadata"]["comparison_ev"] = {
                key: numeric(source.get(key)) for key in MODEL_EV_COLUMNS
            }
            comparison_reason = source.get("status_reason") or source.get("status") or "NOT_SUPPLIED_BY_RELEASE"
            r["_metadata"]["comparison_ev_null_reason"] = {
                key: (None if r["_metadata"]["comparison_ev"][key] is not None else comparison_reason)
                for key in MODEL_EV_COLUMNS
            }
            r["_metadata"]["baseline_ev"] = numeric(source.get("baseline_ev"))
            r["_metadata"]["baseline_point_edge"] = numeric(source.get("baseline_point_edge"))
            r["_metadata"]["baseline_probability"] = numeric(source.get("baseline_probability"))
            r["_metadata"]["published_spplus_ml_ev_research"] = numeric(
                source.get("published_spplus_ml_ev_research"))
        all_rows.append(r)
    eligible = [r for r in all_rows if not positive_only or
                (r["EV"] is not None and r["EV"] > 0)]
    options = {k: sorted({str(r[k]) for r in eligible if r.get(k) is not None})
               for k in cfg["filters"]}
    visible = [r for r in eligible if all(v in (None, "All") or r.get(k) == v
                                          for k, v in filters.items())]
    def time_key(row):
        value = row["Time CT"]
        if not value:
            return (1, 0)
        dt = datetime.fromisoformat(str(value))
        if dt.utcoffset() is None:
            raise ValueError("Time CT must include UTC offset")
        return (0, dt.timestamp())
    if sort == "Time CT":
        visible.sort(key=time_key)
    else:
        visible.sort(key=lambda r: (r.get(sort) is None, -(r.get(sort) or 0)))
    return {"columns": columns, "rows": visible, "filters": options,
            "sort_options": cfg["sort_options"] + cfg["sport_extensions"].get(sport.upper(), []),
            "reset_filters": cfg["reset_filters"], "total_records": len(all_rows),
            "eligible_records": len(eligible), "visible_records": len(visible),
            "missing_value": None,
            "presentation_version": 1,
            "default_sort": default_sort,
            "numeric_sort_direction": "descending",
            "missing_sort_position": "last",
            "field_units": {k: ("fraction" if k in ("EV", "Full Kelly", "Adj. Kelly")
                               else "stake_units" if k == "Paper P&L" else "USD")
                            for k in columns if k in numeric_fields}}

def excel_rows(rows, sport):
    """Retain every input row with portable, case-insensitively unique headers."""
    cfg = load_contract()
    columns = cfg["required_columns"] + cfg["sport_extensions"].get(sport.upper(), [])
    rows = list(rows)
    extra = list(dict.fromkeys(k for r in rows for k in r if k not in columns))
    aliases = {}
    used = {name.casefold() for name in columns}
    for field in extra:
        output_name = EXPORT_COLUMN_ALIASES.get(field, field)
        if output_name == field and output_name.casefold() in used:
            output_name = f"source_{field}"
        if output_name.casefold() in used:
            raise ValueError(f"Export column name collision: {field}")
        aliases[field] = output_name
        used.add(output_name.casefold())
    export_columns = columns + [aliases[field] for field in extra]
    export_rows = []
    for source in rows:
        row = {field: source.get(field) for field in columns}
        row.update({aliases[field]: source.get(field) for field in extra})
        export_rows.append(row)
    return export_columns, export_rows
