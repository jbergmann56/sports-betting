"""``master_betsheet_pos_ev``: the short, readable positive-EV sheet of an NBA run.

A presentation of ``contract.positive_ev_view`` rows only; nothing is recomputed. For a row whose signal comes
from the frozen model (``ORIGINAL_MODEL``) EV and Kelly are the model's own; for a research-only signal they are
the research (broad V3) values and Adjusted Kelly is blank. "Qualified" means ``PRODUCTION_QUALIFIED``; every
other row is "Research". The two cash columns are the look-back (retrospective) figures of the row's release,
market and tier, and say so in their headers: settled tickets the release would qualify today, not wagers made
on its picks. Strict pre-bet cash stays in ``betsheet_v1``. There is no bet-status column: nothing can be
attributed to a row until a wager is placed.
"""
from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path
from typing import Optional

from gambling.pipeline.nba_board import TEAM_ABBR

NAME = "master_betsheet_pos_ev"
COLUMNS = ["Date", "Time CT", "Selection", "Model", "Segment", "EV", "D&T EV", "Hoops EV", "Cash P&L (look-back)",
           "P&L/Bet (look-back)", "Full Kelly", "Adj. Kelly", "Qualification"]
NOTE = ("Adjusted Kelly is an uncertified shadow-model calculation, not a recommended stake. Look-back cash covers "
        "past settled tickets this release, market and tier would qualify today; it is not the result of following "
        "these picks. Actual wager exposure is not matched to these rows.")
MISSING = "—"
SIGNED_PCT, PCT, MONEY = ("EV", "D&T EV", "Hoops EV"), ("Full Kelly", "Adj. Kelly"), ("Cash P&L (look-back)", "P&L/Bet (look-back)")

_ABBR: dict[str, str] = {}
for _code, _team in TEAM_ABBR.items():
    _ABBR.setdefault(_team, _code)          # the first code listed for a team is the usual one
_ABBR["Los Angeles Clippers"] = _ABBR["LA Clippers"]


def _num(v) -> Optional[float]:
    return None if v in (None, "") else float(v)


def _team(name: str) -> str:
    return _ABBR.get(name, name)


def _selection(r: dict) -> str:
    line = _num(r.get("line"))
    if r["market"] == "Total":
        return f"{_team(r['away'])}/{_team(r['home'])} {r['selection']} {line:g}"
    if r["market"] == "Spread":
        return f"{_team(r['selection'])} {line:+g}"
    return f"{_team(r['selection'])} ML"


def _when(r: dict) -> tuple[str, str]:
    """``2026-12-08 06:00 PM CT`` -> (``12/08``, ``6:00 PM``); blank for a board without start times."""
    try:
        t = datetime.strptime(str(r.get("start_time_ct")), "%Y-%m-%d %I:%M %p CT")
    except ValueError:
        return MISSING, MISSING
    return t.strftime("%m/%d"), t.strftime("%I:%M %p").lstrip("0")


def master_rows(positive: list[dict]) -> list[dict]:
    """One dict per positive-EV row, numbers kept as numbers (``None`` = not available), highest EV first."""
    out = []
    for r in positive:
        original = r["ev_signal_basis"] == "ORIGINAL_MODEL"
        date, time = _when(r)
        out.append({
            "Date": date, "Time CT": time, "Selection": _selection(r),
            "Model": r["model_release_id"].split("_")[1],
            "Segment": f"{'ML' if r['market'] == 'Moneyline' else r['market']} {r.get('original_tier') or MISSING}",
            "EV": _num(r.get("ev" if original else "research_ev")),
            "D&T EV": _num(r.get("nba_dunks_threes_ev")), "Hoops EV": _num(r.get("nba_hoops_ev")),
            "Cash P&L (look-back)": _num(r.get("cash_retro_pnl")),
            "P&L/Bet (look-back)": _num(r.get("cash_retro_pnl_per_bet")),
            "Full Kelly": _num(r.get("full_kelly" if original else "research_full_kelly")),
            "Adj. Kelly": _num(r.get("adjusted_kelly")) if original else None,
            "Qualification": "Qualified" if original and r.get("status") == "PRODUCTION_QUALIFIED" else "Research"})
    return sorted(out, key=lambda x: (x["Date"], -x["EV"]))


def _text(col: str, v) -> str:
    if v is None:
        return MISSING
    if col in SIGNED_PCT:
        return f"{v:+.2%}"
    if col in PCT:
        return f"{v:.2%}"
    if col in MONEY:
        return f"{'-' if v < 0 else ''}${abs(v):,.2f}"
    return str(v)


def write_master(run_dir: Path, positive: list[dict]) -> list[Path]:
    """Write ``master_betsheet_pos_ev.csv`` and, when openpyxl is installed, ``.xlsx``; return the paths."""
    rows = master_rows(positive)
    path = Path(run_dir) / f"{NAME}.csv"
    with open(path, "w", newline="", encoding="utf-8-sig") as f:      # BOM: Excel shows the dash correctly
        w = csv.writer(f, lineterminator="\n")
        w.writerow(COLUMNS)
        w.writerows([_text(c, r[c]) for c in COLUMNS] for r in rows)
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font
    except ImportError:
        return [path]
    wb = Workbook()
    ws = wb.active
    ws.title = "Positive EV"
    ws.append(COLUMNS)
    for cell in ws[1]:
        cell.font = Font(bold=True)
    formats = {**dict.fromkeys(SIGNED_PCT, "+0.00%;-0.00%;0.00%"), **dict.fromkeys(PCT, "0.00%"),
               **dict.fromkeys(MONEY, "$#,##0.00;-$#,##0.00")}
    for r in rows:
        ws.append([MISSING if r[c] is None else r[c] for c in COLUMNS])
        for cell, col in zip(ws[ws.max_row], COLUMNS):
            if col in formats and r[col] is not None:
                cell.number_format = formats[col]
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{ws.cell(row=ws.max_row, column=len(COLUMNS)).coordinate}"
    for i, col in enumerate(COLUMNS):
        width = max([len(col)] + [len(_text(col, r[col])) for r in rows])
        ws.column_dimensions[chr(ord("A") + i)].width = width + 3
    ws.append([])
    ws.append([NOTE])
    wb.save(path.with_suffix(".xlsx"))
    return [path, path.with_suffix(".xlsx")]


__all__ = ["COLUMNS", "NAME", "NOTE", "master_rows", "write_master"]
