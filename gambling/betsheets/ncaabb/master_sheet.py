"""NCAABB ``master_betsheet_pos_ev``: the standard short sheet (columns 1-24,
``claude/betsheet-standard.md``) plus NCAABB-specific additions, reshaped from an
already-scored ``run_ncaabb_daily`` betsheet (pipeline ``gambling.pipeline.ncaabb``).

Scoped-down first cut (item C, 2026-12-24 overnight build), not the full standard:
  - Reuses the existing shared-contract betsheet rows as-is -- nothing is rescored.
  - Signal Status is read straight from each row's own ``new_vs_previous`` field
    (every sport's shared-contract sheet already carries this; unlike NHL, no
    separate previous-run diff is computed here).
  - Columns 11 (External baseline EV, T-Rank) and 12-15 (cash/accounts, item D) and
    20 (Bet Status, item D) and 22-24 (look-back cash, item D) are not wired yet --
    each is a dash with its reason printed in ``master_betsheet_notes.json``, per the
    standard's own "unavailable values" rule. None of this is $0 or fabricated.
  - NOT done here (left for the full certification migration): run-folder/archive
    sealing (``run_archive.json``, SHA-256 manifest), the ``archive verify``/
    ``reproduce`` CLI, and the interactive filterable HTML. This writes a plain CSV
    and XLSX only.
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
from pathlib import Path
from typing import Optional

DASH = "\u2014"
STANDARD = ["Date", "Game Time CT", "Matchup", "Selection", "Market", "Model", "Model Role", "Segment/Tier",
            "EV Basis", "EV", "External baseline EV (T-Rank)", "Actual Cash P&L", "Cash P&L per Bet",
            "Historical Bet Count", "P&L Current To", "Full Kelly", "Adjusted Kelly", "Adjusted Kelly Basis",
            "Qualification", "Bet Status", "Signal Status", "Look-back Cash P&L (research)",
            "Look-back Cash P&L per Bet (research)", "Look-back Bet Count (research)"]
NCAABB_ADDITIONS = ["P(win)", "P(push)", "P(loss)", "Line", "American Odds", "Quote Source", "Quote Status",
                     "Away SRS", "Home SRS", "Away OSRS", "Home OSRS", "Away Def Allowance", "Home Def Allowance",
                     "D1 vs D1", "Season Week", "Rating As-Of Date", "Tip Time Source", "Score Time CT",
                     "Contract ID"]
LABELS = STANDARD + NCAABB_ADDITIONS
NOTES = {
    "External baseline EV (T-Rank)": "T-Rank external baseline not wired for NCAABB yet (item C follow-up)",
    "Actual Cash P&L": "accounts/cash wiring not built for NCAABB yet (item D)",
    "Cash P&L per Bet": "accounts/cash wiring not built for NCAABB yet (item D)",
    "Historical Bet Count": "accounts/cash wiring not built for NCAABB yet (item D)",
    "P&L Current To": "accounts/cash wiring not built for NCAABB yet (item D)",
    "Bet Status": "accounts/cash wiring not built for NCAABB yet (item D)",
    "Look-back Cash P&L (research)": "no archived-ledger segment join built for NCAABB yet (item D)",
    "Look-back Cash P&L per Bet (research)": "no archived-ledger segment join built for NCAABB yet (item D)",
    "Look-back Bet Count (research)": "no archived-ledger segment join built for NCAABB yet (item D)",
}


def _f(v) -> Optional[float]:
    try:
        return None if v in (None, "") else float(v)
    except (TypeError, ValueError):
        return None


def contract_id(r: dict) -> str:
    return "|".join([r.get("event_id", ""), r.get("market", ""), r.get("selection", ""),
                     r.get("line") or "", str(r.get("american_odds", "")), r.get("model_release_id", "")])


def positive(rows: list[dict]) -> list[dict]:
    return [r for r in rows if (_f(r.get("ev")) or 0) > 0]


def qualification(r: dict) -> str:
    authorized = r.get("release_wager_authorized")
    if authorized in (True, "True", "true", "1"):
        return "Production-qualified"
    role = (r.get("release_role") or r.get("recorded_role") or "").upper()
    if "RESEARCH" in role:
        return "Research"
    return "Challenger (not wager-authorized)"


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


def build(rows: list[dict], features_by_event: Optional[dict[str, dict]] = None) -> list[dict]:
    features_by_event = features_by_event or {}
    pos = positive(rows)
    out = []
    for r in pos:
        feat = features_by_event.get(r.get("event_id", ""), {})
        p_win = _f(r.get("p_win"))
        p_push = _f(r.get("p_push")) or 0.0
        values = {
            "Date": r.get("start_time_ct", "").split(" ")[0] if r.get("start_time_ct") else
                    (r.get("start_time_utc") or "")[:10],
            "Game Time CT": r.get("start_time_ct"), "Matchup": f"{r.get('away')} @ {r.get('home')}",
            "Selection": r.get("selection"), "Market": r.get("market"), "Model": r.get("model_release_id"),
            "Model Role": r.get("release_role") or r.get("recorded_role"), "Segment/Tier": r.get("original_tier"),
            "EV Basis": r.get("ev_basis"), "EV": _f(r.get("ev")),
            "External baseline EV (T-Rank)": None, "Actual Cash P&L": None, "Cash P&L per Bet": None,
            "Historical Bet Count": None, "P&L Current To": None,
            "Full Kelly": _f(r.get("full_kelly")), "Adjusted Kelly": _f(r.get("adjusted_kelly")),
            "Adjusted Kelly Basis": r.get("adjusted_kelly_method") or r.get("adjusted_kelly_certification"),
            "Qualification": qualification(r), "Bet Status": None, "Signal Status": r.get("new_vs_previous"),
            "Look-back Cash P&L (research)": None, "Look-back Cash P&L per Bet (research)": None,
            "Look-back Bet Count (research)": None,
            "P(win)": p_win, "P(push)": p_push, "P(loss)": None if p_win is None else round(1 - p_win - p_push, 12),
            "Line": r.get("line") or None, "American Odds": r.get("american_odds"),
            "Quote Source": r.get("bookmaker"), "Quote Status": r.get("quote_status"),
            "Away SRS": _f(feat.get("away_srs_pregame")), "Home SRS": _f(feat.get("home_srs_pregame")),
            "Away OSRS": _f(feat.get("away_osrs_pregame")), "Home OSRS": _f(feat.get("home_osrs_pregame")),
            "Away Def Allowance": _f(feat.get("away_def_allowance_pregame")),
            "Home Def Allowance": _f(feat.get("home_def_allowance_pregame")),
            "D1 vs D1": feat.get("d1_vs_d1"), "Season Week": feat.get("season_week"),
            "Rating As-Of Date": feat.get("rating_asof_date"), "Tip Time Source": feat.get("tip_time_source"),
            "Score Time CT": None, "Contract ID": contract_id(r),
        }
        out.append({k: (DASH if values[k] in (None, "") else values[k]) for k in LABELS})
    out.sort(key=lambda x: (x["Date"], str(x["Game Time CT"]), x["Matchup"], -(x["EV"] if isinstance(x["EV"], float) else 0)))
    return out


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _write_xlsx(path: Path, sheet: list[dict], notes: dict) -> str:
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
    wb.save(path)
    return "written"


def write(run_dir: Path, rows: list[dict], *, features_csv: Optional[Path] = None, run_id: str = "") -> dict:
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
         "scope": "scoped-down first cut (2026-12-24): reshapes existing betsheet rows; "
                  "not the full archive-sealing/reproduce-CLI/interactive-HTML standard",
         "signal_status_basis": "read from each row's own new_vs_previous field"},
        indent=2) + "\n", encoding="utf-8")
    xlsx_note = _write_xlsx(run_dir / "master_betsheet_pos_ev.xlsx", sheet, notes)
    return {"rows": len(sheet), "csv_sha256": _sha(csv_path) if sheet or csv_path.exists() else None,
            "xlsx": xlsx_note, "features_joined": len(features_by_event)}
