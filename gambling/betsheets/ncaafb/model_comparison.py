"""Model Comparison and SP+ Benchmark workbook sheets, built only from the sealed daily ledger rows.

Nothing is rescored: every figure is copied from a ledger row. A model that did not price a contract keeps its
status and reason; a missing value is a blank, never zero. SP+ stays an external, unverified benchmark.
"""
from __future__ import annotations

from .r13_contract_audit import KEY, contract_key

COMPARISON_SHEET = "Model Comparison"
BENCHMARK_SHEET = "SP+ Benchmark"

ROLES = {   # model_version -> (role label, role kind)
    "NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028": ("Champion", "Production"),
    "FROZEN-CONTINUOUS-v1-20261023": ("Challenger", "Challenger"),
    "NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119": ("Shadow V3", "Shadow"),
    "EXISTING-W8PLUS-ML-UNCHANGED": ("ML rule", "Production"),
    "EXISTING-OU-RESEARCH-UNCHANGED": ("PFPA total", "Research"),
}
# Pinned release ids, repeated here so the sheets build without the numpy research stack
# (morning_report.RESEARCH carries the same ids; a test compares them where numpy exists).
RESEARCH = {"NCAAFB_JOINT_ANALOG_P6_20261219_V1": "Phase 6", "NCAAFB_P7_JOINT_TILT_20261219_V1": "Phase 7",
            "NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220": "Postseason challenger"}
ROLES.update({version: (label, "Research") for version, label in RESEARCH.items()})
ORDER = list(ROLES)

# Berg's override of 2026-12-25 23:19 CT (docs/research/decisions/2026-12-25-ncaafb-postseason-champion-override.md,
# migration 0017): for the 2026 postseason the W8 postseason model is champion (moneyline only) and the regular-season
# models are challengers. It applies to rows scored at or after the decision; earlier runs keep the roles they had.
OVERRIDE_UTC = "2026-12-26T05:19:00+00:00"
OVERRIDE_RECORD = "user override 2026-12-25"
POSTSEASON_ROLES = {
    "NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220": ("Postseason champion", "Production"),
    "NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028": ("Regular-season challenger", "Challenger"),
    "EXISTING-W8PLUS-ML-UNCHANGED": ("ML rule (regular-season challenger)", "Challenger"),
}


def _utc(value):
    from datetime import datetime, timezone
    try:
        stamp = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    return stamp if stamp.tzinfo else stamp.replace(tzinfo=timezone.utc)


def overridden(row: dict) -> bool:
    """True when the row was scored at or after the postseason override and its model's role changed."""
    scored = _utc(row.get("score_utc") or "")
    return (row.get("model_version") in POSTSEASON_ROLES and scored is not None
            and scored >= _utc(OVERRIDE_UTC))


def role(row: dict) -> tuple:
    """(label, kind) for a ledger row: the override for rows scored after it, otherwise the original role."""
    if overridden(row):
        return POSTSEASON_ROLES[row["model_version"]]
    return ROLES.get(row.get("model_version"), (row.get("model_version"), "Research"))
def champion(row: dict) -> bool:
    return overridden(row) and role(row)[1] == "Production"


def display_override(row, record):
    """Overlay effective labels on presentation fields only. Preserve sealed and comparison keys."""
    if overridden(row):
        record["Model"] = role(row)[0]
        if champion(row):
            if row.get("numeric_score_status") == "SCORED_EV":
                record["Tier"] = "No tier"
            record["Adj. Kelly"] = None
            record["adjusted_kelly_null_reason"] = "NO_VALIDATED_POSTSEASON_SIZING"


NOTE = ("Every value is copied from the sealed ledger row of that model for the same priced contract and quote. "
        "Blank = not priced by that model; the status column gives the reason. Research and challenger rows carry zero allocation. "
        "SP+ is an unverified external benchmark and is never mixed into native model values.")


def _num(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if number == number else None


def _status(row):
    base = row.get("numeric_score_status") or "NOT_PRESENT"
    reason = row.get("status_reason") or row.get("ev_null_reason") or ""
    return f"{base}: {reason}" if reason and base != "SCORED_EV" else base


def _agreement(evs):
    if not evs:
        return "NO_SCORED_MODEL"
    positive = sum(e > 0 for e in evs)
    if positive == len(evs):
        return "ALL_POSITIVE"
    if positive == 0:
        return "ALL_NON_POSITIVE"
    return "MIXED"


def _group(rows):
    groups: dict = {}
    for row in rows:
        try:
            key = contract_key(row) + tuple(row.get(k) for k in ("quote_source", "event_id", "quote_id", "quote_as_of_utc"))
        except (KeyError, TypeError):
            key = ("UNKEYED", row.get("matchup"), row.get("market"), row.get("side"), row.get("line"), row.get("odds"))
        groups.setdefault(key, {})[row.get("model_version")] = row
    return list(groups.values())


def comparison(rows: list[dict]) -> list[dict]:
    table = []
    for versions in _group(rows):
        first = next(iter(versions.values()))
        item = {"Kickoff CT": first.get("tip"), "Matchup": first.get("matchup"), "Market": first.get("market"),
                "Side": first.get("side"), "Line": first.get("line") or None, "Odds": _num(first.get("odds")),
                "Quote UTC": first.get("quote_as_of_utc")}
        scored = []
        for version in ORDER:
            label = ROLES[version][0]
            row = versions.get(version)
            if row is None:
                item[f"{label} EV"] = item[f"{label} cond. EV"] = None
                item[f"{label} status"] = "NO_ROW_FOR_CONTRACT"
                continue
            ev = _num(row.get("ev"))
            item[f"{label} EV"] = ev
            item[f"{label} cond. EV"] = _num(row.get("conditional_ev"))
            item[f"{label} status"] = _status(row)
            if ev is not None:
                scored.append(ev)
        item["Models scored"] = len(scored)
        item["Models positive"] = sum(e > 0 for e in scored)
        item["Agreement"] = _agreement(scored)
        table.append(item)
    table.sort(key=lambda r: (r["Kickoff CT"] or "", r["Matchup"] or "", r["Market"] or "", r["Side"] or ""))
    table.append({"Matchup": "NOTE", "Agreement": NOTE})
    return table


def benchmark(rows: list[dict]) -> list[dict]:
    table = []
    for versions in _group([r for r in rows if r.get("market") == "Moneyline"]):
        first = next(iter(versions.values()))
        status = first.get("published_spplus_status") or "NO_PUBLISHED_MATCH"
        sp = _num(first.get("published_spplus_board_second_probability")) if status == "NORMALIZED_UNVERIFIED" else None
        item = {"Kickoff CT": first.get("tip"), "Matchup": first.get("matchup"), "Side": first.get("side"),
                "Odds": _num(first.get("odds")), "SP+ status": status,
                "SP+ win probability": sp,
                "SP+ margin": _num(first.get("published_spplus_board_second_margin")) if sp is not None else None,
                "SP+ ML EV (research)": _num(first.get("published_spplus_ml_ev_research")) if sp is not None else None,
                "SP+ source": first.get("published_spplus_source") if sp is not None else None,
                "SP+ kickoff": first.get("published_spplus_kickoff") if sp is not None else None}
        for version in ("EXISTING-W8PLUS-ML-UNCHANGED", *RESEARCH):
            label = ROLES[version][0]
            row = versions.get(version)
            p = _num(row.get("p_win")) if row else None
            item[f"{label} p_win"] = p
            item[f"{label} p_win − SP+"] = None if p is None or sp is None else p - sp
        table.append(item)
    table.sort(key=lambda r: (r["Kickoff CT"] or "", r["Matchup"] or "", r["Side"] or ""))
    table.append({"Matchup": "NOTE", "SP+ status": "Published SP+ is an unverified external benchmark: exact kickoff and team pairs "
                  "only, no publication-timestamp authentication, no scoring authority. Original published-SRS/SP+ archives were not recovered."})
    return table


def report_tables(rows: list[dict]) -> dict:
    return {COMPARISON_SHEET: comparison(rows), BENCHMARK_SHEET: benchmark(rows)}
