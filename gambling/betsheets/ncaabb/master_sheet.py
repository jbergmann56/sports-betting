"""NCAABB ``master_betsheet_pos_ev``: the standard short sheet (columns 1-24,
``claude/betsheet-standard.md``) plus NCAABB-specific additions, reshaped from an
already-scored ``run_ncaabb_daily`` betsheet (pipeline ``gambling.pipeline.ncaabb``).

Scoped-down first cut (item C, 2026-12-24 overnight build; parity extension 2026-12-26):
  - Reuses the existing shared-contract betsheet rows as-is -- nothing is rescored.
  - Signal Status is read straight from each row's own ``new_vs_previous`` field
    (every sport's shared-contract sheet already carries this; unlike NHL, no
    separate previous-run diff is computed here).
  - Column 11 (T-Rank external baseline), 12-15 (cash), the separate 4W / Tracked YTD
    columns and the history/research text are filled ONLY from vetted optional keys
    already on each input row (``external_ev``, ``four_bets``, ``four_pnl``,
    ``year_bets``, ``year_pnl``, ``cash_as_of``, ``cash_start``, ``history_note``,
    ``comparison_note``), supplied by the caller (daily capture or the translated
    Phase 4 common rows). A missing/invalid value is a dash with its reason in
    ``master_betsheet_notes.json`` -- never $0, never inferred. Bet Status (20) and the
    look-back columns (22-24) have no vetted source yet and stay dashes; Bet Status is
    never inferred from a sheet row, signal or comparison. ``Original Row Status`` is a
    pass-through of an explicit ``original_row_status`` key only.
  - Shared rules (``verified_cash``, ``cash_window``, ``start_ct``, ``probabilities``, ``qualification``,
    ``manual_history``) live here and are imported by ``publish`` for the inline board, so both views cannot
    disagree; this module must not import ``publish`` (no circular import).
  - NOT done here: the interactive filterable HTML and the ``reproduce`` CLI. Run-folder
    sealing (``run_archive.json``) is done by the pipeline, not this module. This writes a
    plain CSV and XLSX (XLSX skipped when ``write(..., payload_only=True)``).
  - NCAABB additions (SRS/OSRS/Def Allowance, D1 vs D1, Season Week, Rating As-Of
    Date, Tip Time Source) are joined from the per-game feature-row inputs
    (``gambling.models.ncaabb.v4_live.feature_inputs_for_capture``), persisted to
    ``inputs/features.csv`` by the pipeline for exactly this purpose -- previously
    computed and thrown away after scoring.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from datetime import date, datetime
from pathlib import Path
from typing import Optional

DASH = "—"
STANDARD = ["Date", "Game Time CT", "Matchup", "Selection", "Market", "Model", "Model Role", "Segment/Tier",
            "EV Basis", "EV", "External baseline EV (T-Rank)", "Actual Cash P&L", "Cash P&L per Bet",
            "Historical Bet Count", "P&L Current To", "Full Kelly", "Adjusted Kelly", "Adjusted Kelly Basis",
            "Qualification", "Bet Status", "Signal Status", "Look-back Cash P&L (research)",
            "Look-back Cash P&L per Bet (research)", "Look-back Bet Count (research)"]
NCAABB_ADDITIONS = ["P(win)", "P(push)", "P(loss)", "Line", "American Odds", "Quote Source", "Quote Status",
                     "Away SRS", "Home SRS", "Away OSRS", "Home OSRS", "Away Def Allowance", "Home Def Allowance",
                     "D1 vs D1", "Season Week", "Rating As-Of Date", "Tip Time Source", "Score Time CT",
                     "Contract ID"]
# Appended after every earlier column (parity extension 2026-12-26); never reorders columns 1-24 or the additions.
COMMON_ADDITIONS = ["4W Bets", "4W P&L", "Tracked YTD Bets", "Tracked YTD P&L", "Verified Start", "History Note",
                    "Research Comparisons", "Original Row Status", "Probability Basis", "Manual Historical Detail"]
LABELS = STANDARD + NCAABB_ADDITIONS + COMMON_ADDITIONS
# 2026 tracked cash may not begin before this Central date (docs/betsheets/tracked-cash.md); earlier is never shown.
TRACKED_START_FLOOR = date(2026, 9, 19)
_BLOCKING = ("BLOCKED", "UNSCORED", "UNVERIFIED")
RESEARCH_PREFIX = "Research only: "

_NO_CASH = ("no vetted year_bets/year_pnl/cash_start on the row, or the value failed validation "
            "(count not a non-negative integer, non-finite dollars, start before 2026-09-19); never shown as $0")
NOTES = {
    "External baseline EV (T-Rank)": "no vetted external_ev supplied on the row (T-Rank not joined for this row)",
    "Actual Cash P&L": _NO_CASH,
    "Cash P&L per Bet": "needs verified year_pnl and a positive year_bets; never inferred",
    "Historical Bet Count": _NO_CASH,
    "P&L Current To": "no valid cash_as_of supplied on the row (must not precede cash_start)",
    "Bet Status": "no verified ticket-to-row link source; never inferred from the sheet row, signal or comparison",
    "Look-back Cash P&L (research)": "no archived-ledger segment join built for NCAABB yet (item D)",
    "Look-back Cash P&L per Bet (research)": "no archived-ledger segment join built for NCAABB yet (item D)",
    "Look-back Bet Count (research)": "no archived-ledger segment join built for NCAABB yet (item D)",
    "P(push)": "conditional-basis row without a supplied p_push; push probability is never assumed 0",
    "P(loss)": "not derivable: conditional/other basis without a supplied p_loss, missing p_win, or p_win+p_push > 1",
    "Line": "no line quoted (moneyline) or not supplied",
    "4W Bets": "no vetted four_bets supplied on the row, or the value failed validation",
    "4W P&L": "no vetted four_pnl supplied on the row, or the value failed validation; never shown as $0",
    "Tracked YTD Bets": "no vetted year_bets supplied on the row, or the value failed validation",
    "Tracked YTD P&L": "no vetted year_pnl supplied on the row, or the value failed validation; never shown as $0",
    "Verified Start": "no valid cash_start supplied (must be on/after 2026-09-19 Central)",
    "History Note": "no history_note supplied on the row",
    "Research Comparisons": "no comparison_note supplied on the row",
    "Original Row Status": "no explicit original_row_status on the row; never inferred from a comparison or signal",
    "Probability Basis": "row declared neither probability_basis nor ev_basis",
    "Manual Historical Detail": "no history_bets/history_stake/history_cash_pnl/history_pnl_per_bet/history_roi on the "
                                "row; these manual figures are never part of the official 4W/YTD windows",
}


def _blank(v) -> bool:
    return v is None or (isinstance(v, str) and not v.strip())


def _f(v) -> Optional[float]:
    if isinstance(v, bool) or _blank(v):
        return None
    try:
        out = float(v)
    except (TypeError, ValueError):
        return None
    return out if math.isfinite(out) else None


def _count(v) -> Optional[int]:
    f = _f(v)
    return int(f) if f is not None and f >= 0 and f == int(f) else None


def _text(v) -> Optional[str]:
    return None if _blank(v) else str(v).strip()


def _line_text(v) -> str:
    """Line as text for the contract ID: 0 / 0.0 is a real line, only None/blank is absent."""
    return "" if _blank(v) else str(v).strip()


def _line_value(v):
    """Line for the sheet: numeric when it parses (0 stays 0, never a dash), otherwise the supplied text."""
    f = _f(v)
    return f if f is not None else _text(v)


def contract_id(r: dict) -> str:
    return "|".join([str(r.get("event_id") or ""), str(r.get("market") or ""), str(r.get("selection") or ""),
                     _line_text(r.get("line")), str(r.get("american_odds", "")),
                     str(r.get("model_release_id") or "")])


def positive(rows: list[dict]) -> list[dict]:
    return [r for r in rows if (_f(r.get("ev")) or 0) > 0]


def _truthy(v) -> bool:
    return v is True or (isinstance(v, str) and v.strip().lower() in ("true", "1", "yes"))


def _upper(v) -> str:
    return str(v or "").strip().upper()


# Recorded row status -> qualification text. Model role is NOT folded in here (it has its own column), and no
# status other than a fully confirmed PRODUCTION_QUALIFIED is promoted or relabelled by role.
QUALIFICATION_BY_STATUS = {
    "QUALIFIED_NOT_WAGER_AUTHORIZED": "Qualified, not wager-authorized",
    "RESEARCH_POSITIVE_EV": "Research positive EV (no authorization)",
    "RESEARCH_ONLY": "Research only (no authorization)",
    "LEAN": "Lean (not qualified, not wager-authorized)",
    "PASS": "Pass (not qualified)",
    "EVALUATED_NO_ACTION": "Evaluated, no action (not qualified)",
    "NOT_EVALUATED_BY_MODEL": "Not evaluated by model",
    "QUOTE_NOT_OFFERED": "Quote not offered",
}
PRODUCTION_QUALIFIED_TEXT = "Production-qualified"
BLOCKED_TEXT = "Blocked/unverified (not wager-authorized)"


def qualification(r: dict) -> str:
    """The recorded row qualification. ``Production-qualified`` requires the status ``PRODUCTION_QUALIFIED``, a
    recorded ``CHAMPION`` role and a true ``release_wager_authorized`` flag together; a flag alone never promotes
    a Lean/Pass/QUALIFIED_NOT_WAGER_AUTHORIZED/research row. A scored ``RESEARCH_ONLY`` row says so and is not
    ``Blocked``; a blocked/unscored/unverified status or model status is always blocked."""
    status = _upper(r.get("status"))
    if any(w in " ".join((status, _upper(r.get("original_row_status")), _upper(r.get("model_status"))))
           for w in _BLOCKING):
        return BLOCKED_TEXT
    if status == "RESEARCH_ONLY":
        return QUALIFICATION_BY_STATUS[status]  # an unverified pasted quote is its own column, not a research block
    if any(w in _upper(r.get("quote_status")) for w in _BLOCKING):
        return BLOCKED_TEXT
    if status == "PRODUCTION_QUALIFIED":
        if (_upper(r.get("recorded_role")) == "CHAMPION" and _upper(r.get("release_role")) in ("", "CHAMPION")
                and _truthy(r.get("release_wager_authorized"))):
            return PRODUCTION_QUALIFIED_TEXT
        return "Production status not confirmed (needs recorded CHAMPION and authorization flag; not wager-authorized)"
    if status in QUALIFICATION_BY_STATUS:
        return QUALIFICATION_BY_STATUS[status]
    return (f"Recorded status {status} (not wager-authorized)" if status
            else "Status not recorded (not wager-authorized)")


def read_rows(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def _features_by_event(features_csv: Optional[Path]) -> dict[str, dict]:
    if not features_csv or not Path(features_csv).is_file():
        return {}
    out = {}
    for row in read_rows(features_csv):
        gid = (row.get("game_id") or "").removeprefix("BOVADA_")
        if gid:
            out[gid] = row
    return out


def _day(v) -> Optional[date]:
    text = _text(v)
    if text is None:
        return None
    try:
        return date.fromisoformat(text[:10])
    except ValueError:
        return None


def _utc_key(r: dict):
    """Sort key on the quoted UTC start; unparseable or offset-less values sort last, never assumed UTC."""
    raw = _text(r.get("start_time_utc"))
    if raw is not None:
        try:
            dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
            if dt.tzinfo is not None and dt.utcoffset() is not None:
                return (0, dt.timestamp(), "")
        except ValueError:
            pass
    return (1, 0.0, raw or "")


def start_ct(r: dict) -> Optional[str]:
    """Central start text: the row's own ``start_time_ct``, else derived from an offset-aware quoted UTC start.
    An offset-less UTC value is never assumed UTC (None). Shared by the master sheet and the inline board."""
    text = _text(r.get("start_time_ct"))
    if text:
        return text
    raw = _text(r.get("start_time_utc"))
    if raw is None:
        return None
    try:
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        if dt.tzinfo is None or dt.utcoffset() is None:
            return None
        from zoneinfo import ZoneInfo
        return dt.astimezone(ZoneInfo("America/Chicago")).strftime("%Y-%m-%d %I:%M %p CT")
    except Exception:  # bad text or tzdata missing: show nothing rather than a guessed offset
        return None


def cash_window(bets, pnl) -> Optional[tuple]:
    """``(bets, pnl)`` for one verified cash window, else None. Both values are required, a count of zero is
    blank even when the dollars are zero (no settled ticket is not a verified zero), and positive tickets with
    0.00 P&L are valid. Used identically by the master sheet and the inline board."""
    b, p = _count(bets), _f(pnl)
    if b is None or p is None or b == 0:
        return None
    return b, round(p, 2)


def per_bet(window: Optional[tuple]) -> Optional[float]:
    return None if window is None else round(window[1] / window[0], 10)


def verified_cash(r: dict) -> dict:
    """The one cash eligibility rule for a row: validated start/cutoff and the 4W / tracked-YTD windows.

    * ``start``: a valid ISO date on/after 2026-09-19 (Central), else None. A blank start leaves YTD as supplied
      (unlabelled); a supplied start that is invalid or earlier than the floor withholds YTD (``year_note``).
    * ``as_of``: the valid cutoff date, None when invalid or earlier than the verified start.
    * ``four`` / ``year``: ``(bets, pnl)`` or None; the four-week window is independent of the YTD start.
    """
    raw_start = _text(r.get("cash_start"))
    parsed = _day(raw_start)
    start = parsed if parsed is not None and parsed >= TRACKED_START_FLOOR else None
    as_of = _day(r.get("cash_as_of"))
    if as_of is not None and start is not None and as_of < start:
        as_of = None
    year = cash_window(r.get("year_bets"), r.get("year_pnl"))
    year_note = None
    if raw_start is not None and start is None:
        if year is not None:
            year_note = (f"Tracked YTD withheld: supplied start {raw_start} is before the tracked-cash start "
                         f"{TRACKED_START_FLOOR.isoformat()} (Central)" if parsed is not None else
                         f"Tracked YTD withheld: supplied start {raw_start!r} is not a valid date")
        year = None
    return {"start": start, "as_of": as_of, "four": cash_window(r.get("four_bets"), r.get("four_pnl")),
            "year": year, "year_note": year_note}


def manual_history(r: dict) -> Optional[str]:
    """Manual historical total bets / stake / cash P&L / P&L per bet / ROI as labelled text, exactly as supplied.
    These are separate from the official rolling windows and are never summed with them."""
    parts = [f"{label} {_text(r.get(key))}" for label, key in (
        ("bets", "history_bets"), ("stake", "history_stake"), ("cash P&L", "history_cash_pnl"),
        ("P&L per bet", "history_pnl_per_bet"), ("ROI", "history_roi")) if _text(r.get(key)) is not None]
    return ("Manual historical, not verified rolling cash (separate from 4W/YTD; do not sum): " + " · ".join(parts)
            if parts else None)


def probabilities(r: dict):
    """(basis label, P(win), P(push), P(loss)). A conditional row's P(win) is its P(win | decisive)
    (``p_win_given_decisive`` when present); its push/loss come only from the row, never as 1-p_win-p_push."""
    declared = _text(r.get("probability_basis")) or _text(r.get("ev_basis"))
    basis = declared.upper() if declared else None
    p_win, p_push_raw, p_loss_raw = _f(r.get("p_win")), _f(r.get("p_push")), _f(r.get("p_loss"))
    decisive = _f(r.get("p_win_given_decisive"))
    if basis is None and p_win is None and decisive is not None:
        basis = "CONDITIONAL_DECISIVE"
    if basis in (None, "UNCONDITIONAL"):
        p_push = p_push_raw if p_push_raw is not None else (0.0 if p_win is not None else None)
        loss = None if p_win is None else round(1 - p_win - p_push, 12)
        return basis, p_win, p_push, (None if loss is not None and loss < -1e-9 else loss)
    if basis.startswith("CONDITIONAL") and decisive is not None:
        p_win = decisive
    return basis, p_win, p_push_raw, p_loss_raw  # conditional / other declared basis: only what the row carries


def build(rows: list[dict], features_by_event: Optional[dict[str, dict]] = None) -> list[dict]:
    features_by_event = features_by_event or {}
    keyed = []
    for r in positive(rows):
        feat = features_by_event.get(r.get("event_id", ""), {})
        basis, p_win, p_push, p_loss = probabilities(r)
        cash = verified_cash(r)
        four, year = cash["four"] or (None, None), cash["year"] or (None, None)
        start, as_of, game_time = cash["start"], cash["as_of"], start_ct(r)
        comparison = _text(r.get("comparison_note"))
        if comparison and not comparison.lower().startswith("research"):
            comparison = RESEARCH_PREFIX + comparison
        values = {
            "Date": game_time.split(" ")[0] if game_time else None,
            "Game Time CT": game_time, "Matchup": f"{r.get('away')} @ {r.get('home')}",
            "Selection": r.get("selection"), "Market": r.get("market"), "Model": r.get("model_release_id"),
            "Model Role": r.get("release_role") or r.get("recorded_role"), "Segment/Tier": r.get("original_tier"),
            "EV Basis": r.get("ev_basis"), "EV": _f(r.get("ev")),
            "External baseline EV (T-Rank)": _f(r.get("external_ev")),
            "Actual Cash P&L": year[1], "Cash P&L per Bet": per_bet(cash["year"]),
            "Historical Bet Count": year[0],
            "P&L Current To": as_of.isoformat() if as_of is not None else None,
            "Full Kelly": _f(r.get("full_kelly")), "Adjusted Kelly": _f(r.get("adjusted_kelly")),
            "Adjusted Kelly Basis": r.get("adjusted_kelly_method") or r.get("adjusted_kelly_certification"),
            "Qualification": qualification(r), "Bet Status": None, "Signal Status": r.get("new_vs_previous"),
            "Look-back Cash P&L (research)": None, "Look-back Cash P&L per Bet (research)": None,
            "Look-back Bet Count (research)": None,
            "P(win)": p_win, "P(push)": p_push, "P(loss)": p_loss,
            "Line": None if _upper(r.get("market")) == "MONEYLINE" else _line_value(r.get("line")),
            "American Odds": r.get("american_odds"),
            "Quote Source": r.get("bookmaker"), "Quote Status": r.get("quote_status"),
            "Away SRS": _f(feat.get("away_srs_pregame")), "Home SRS": _f(feat.get("home_srs_pregame")),
            "Away OSRS": _f(feat.get("away_osrs_pregame")), "Home OSRS": _f(feat.get("home_osrs_pregame")),
            "Away Def Allowance": _f(feat.get("away_def_allowance_pregame")),
            "Home Def Allowance": _f(feat.get("home_def_allowance_pregame")),
            "D1 vs D1": feat.get("d1_vs_d1"), "Season Week": feat.get("season_week"),
            "Rating As-Of Date": feat.get("rating_asof_date"), "Tip Time Source": feat.get("tip_time_source"),
            "Score Time CT": None, "Contract ID": contract_id(r),
            "4W Bets": four[0], "4W P&L": four[1], "Tracked YTD Bets": year[0], "Tracked YTD P&L": year[1],
            "Verified Start": start.isoformat() if start is not None else None,
            "History Note": _text(r.get("history_note")),
            "Research Comparisons": comparison, "Original Row Status": _text(r.get("original_row_status")),
            "Probability Basis": basis, "Manual Historical Detail": manual_history(r),
        }
        row = {k: (DASH if _blank(values[k]) else values[k]) for k in LABELS}
        ev = row["EV"] if isinstance(row["EV"], float) else 0.0
        keyed.append(((_utc_key(r), row["Date"], str(row["Game Time CT"]), row["Matchup"], -ev,
                       row["Contract ID"]), row))
    keyed.sort(key=lambda kr: kr[0])
    return [row for _, row in keyed]


COMPARISON_SHEET = "research_comparisons"
COMPARISON_LABELS = [
    "Research Only", "Authority", "Date", "Game Time CT", "Matchup", "Selection", "Market", "Side", "Line",
    "American Odds", "Event ID", "Quote ID", "Quote As Of UTC", "Row Model", "Row EV",
    "V5 Shadow Status", "V5 Shadow Release", "V5 Shadow Snapshot ID", "V5 Shadow Model SHA256",
    "V5 Shadow Data Cutoff UTC", "V5 Shadow Tier", "V5 Shadow Probability", "V5 Shadow EV", "V5 Shadow Full Kelly",
    "T-Rank Status", "T-Rank Probability", "T-Rank External EV", "T-Rank Forecast As-Of UTC",
    "Comparison Bundle SHA256"]
_HEX64 = frozenset("0123456789abcdef")


def _bundle_sha(r: dict) -> Optional[str]:
    """The row's verified comparison bundle digest: exactly 64 lowercase hex, else None (row not a comparison)."""
    v = _text(r.get("comparison_bundle_sha256"))
    return v if v is not None and len(v) == 64 and set(v) <= _HEX64 else None


def build_comparisons(rows: list[dict]) -> list[dict]:
    """Research-only comparison rows for EVERY captured side carrying a verified ``comparison_bundle_sha256``
    (including V5-only positives and non-positive rows). Values are only the ``v5_shadow_*`` / ``trank_*`` /
    ``external_ev`` fields exactly as attached by ``capture_comparisons`` -- nothing is derived, interpolated or
    rescored, and absent values are dashes. No authority: this never feeds the master positive set or CSV."""
    keyed = []
    for r in rows:
        sha = _bundle_sha(r)
        if sha is None:
            continue
        game_time = start_ct(r)
        trank_ok = _upper(r.get("trank_forecast_status")) == "AVAILABLE_RESEARCH_BENCHMARK"
        values = {
            "Research Only": "Research only", "Authority": "None: not wager-authorized, no V4 change",
            "Date": game_time.split(" ")[0] if game_time else None, "Game Time CT": game_time,
            "Matchup": f"{r.get('away')} @ {r.get('home')}", "Selection": r.get("selection"),
            "Market": r.get("market"), "Side": r.get("side"), "Line": _line_value(r.get("line")),
            "American Odds": r.get("american_odds"), "Event ID": r.get("event_id"), "Quote ID": r.get("quote_id"),
            "Quote As Of UTC": r.get("quote_as_of_utc"), "Row Model": r.get("model_release_id"),
            "Row EV": _f(r.get("ev")),
            "V5 Shadow Status": r.get("v5_shadow_status"), "V5 Shadow Release": r.get("v5_shadow_release"),
            "V5 Shadow Snapshot ID": r.get("v5_shadow_snapshot_id"),
            "V5 Shadow Model SHA256": r.get("v5_shadow_model_sha256"),
            "V5 Shadow Data Cutoff UTC": r.get("v5_shadow_data_cutoff_utc"), "V5 Shadow Tier": r.get("v5_shadow_tier"),
            "V5 Shadow Probability": _f(r.get("v5_shadow_probability")), "V5 Shadow EV": _f(r.get("v5_shadow_ev")),
            "V5 Shadow Full Kelly": _f(r.get("v5_shadow_full_kelly")),
            "T-Rank Status": r.get("trank_forecast_status"),
            "T-Rank Probability": _f(r.get("trank_probability")),
            "T-Rank External EV": _f(r.get("external_ev")) if trank_ok else None,
            "T-Rank Forecast As-Of UTC": r.get("trank_forecast_as_of_utc"), "Comparison Bundle SHA256": sha}
        row = {k: (DASH if _blank(values[k]) else values[k]) for k in COMPARISON_LABELS}
        keyed.append(((_utc_key(r), row["Matchup"], str(row["Market"]), str(row["Side"]), str(row["Quote ID"])), row))
    keyed.sort(key=lambda kr: kr[0])
    return [row for _, row in keyed]


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _write_xlsx(path: Path, sheet: list[dict], notes: dict, comparisons: Optional[list[dict]] = None) -> str:
    try:
        from openpyxl import Workbook
    except ImportError:
        return "openpyxl not installed; CSV only"
    wb = Workbook()
    ws = wb.active
    ws.title = "master_betsheet_pos_ev"
    ws.append(LABELS)
    for r in sheet:
        ws.append([r[k] for k in LABELS])
    ws.freeze_panes = "A2"
    nb = wb.create_sheet("Notes")
    nb.append(["Column", "Why a dash"])
    for k, v in notes.items():
        nb.append([k, v])
    if comparisons:  # separate research-only sheet, added last; absent bundle => workbook is unchanged
        cs = wb.create_sheet(COMPARISON_SHEET)
        cs.append(COMPARISON_LABELS)
        for r in comparisons:
            cs.append([r[k] for k in COMPARISON_LABELS])
        cs.freeze_panes = "A2"
    wb.save(path)
    return "written"


def write(run_dir: Path, rows: list[dict], *, features_csv: Optional[Path] = None, run_id: str = "",
          payload_only: bool = False) -> dict:
    """Write the CSV and notes JSON (and the XLSX unless ``payload_only``). ``payload_only=True`` leaves any
    existing XLSX untouched; the CSV, notes and returned summary are otherwise identical."""
    run_dir = Path(run_dir)
    features_by_event = _features_by_event(features_csv)
    sheet = build(rows, features_by_event)
    csv_path = run_dir / "master_betsheet_pos_ev.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=LABELS)
        w.writeheader()
        w.writerows(sheet)
    notes = {k: v for k, v in NOTES.items() if any(r[k] == DASH for r in sheet)}
    (run_dir / "master_betsheet_notes.json").write_text(json.dumps(
        {"run_id": run_id, "unavailable_columns": notes,
         "scope": "scoped-down first cut (2026-12-24), parity extension 2026-12-26: reshapes existing betsheet "
                  "rows plus vetted optional cash/T-Rank/note keys; not the interactive-HTML/reproduce-CLI standard",
         "signal_status_basis": "read from each row's own new_vs_previous field",
         "probability_basis_note": "rows with a conditional probability_basis/ev_basis show P(win) given a "
                                   "decisive result; P(loss) is never derived as 1-P(win)-P(push) for them"},
        indent=2) + "\n", encoding="utf-8")
    xlsx_note = "skipped (payload_only)" if payload_only else _write_xlsx(
        run_dir / "master_betsheet_pos_ev.xlsx", sheet, notes, build_comparisons(rows))
    return {"rows": len(sheet), "csv_sha256": _sha(csv_path) if sheet or csv_path.exists() else None,
            "xlsx": xlsx_note, "features_joined": len(features_by_event)}
