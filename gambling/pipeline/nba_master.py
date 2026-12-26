"""``master_betsheet_pos_ev``: the short positive-EV NBA sheet (CSV, XLSX and an interactive HTML view).

A presentation of ``betsheet_run_v1`` rows; nothing is recomputed. Columns follow the NBA betsheet authoritative
field list (2026-12-08, docs/betsheets/nba-authoritative-fields.md):

* EV and Full Kelly of a native-tier signal are the frozen model's own; for a research signal they are the broad V3
  values (``EV Basis`` says which). A research signal is shown once per contract, as V3 research, with each frozen
  release's own tier in Segment/Tier.
* Adjusted Kelly: the release's recorded value where one exists, otherwise an uncalibrated 1/4-Kelly shadow;
  ``Adjusted Kelly Basis`` says which.
* Actual Cash P&L / per bet / Historical Bet Count are strict pre-bet attribution only (``cash_*``). The look-back
  (retrospective) figures are separate, labelled research columns and are never added to them.
* Qualification, Bet Status and Signal Status are three separate fields (model authority, account ledger, change
  versus the previous run). Signals that disappeared since the previous run are listed as REMOVED.
* An unavailable value shows a dash; the reason for every unavailable column is written under the table.
"""
from __future__ import annotations

import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Optional

from gambling.pipeline.nba_board import TEAM_ABBR
from gambling.accounts.cash_windows import FIELDS, HEADERS

NAME = "master_betsheet_pos_ev"
COLUMNS = ["Date", "Game Time CT", "Matchup", "Selection", "American Odds", "Market", "Model", "Model Role", "Segment/Tier", "EV Basis",
           "EV", "Forecast Card EV", "Actual Cash P&L", "Cash P&L per Bet", "Historical Bet Count", "P&L Current To", "Full Kelly",
           "Adjusted Kelly", "Adjusted Kelly Basis", "Qualification", "Bet Status", "Signal Status",
           *HEADERS, "D&T EV", "Look-back Cash P&L (research)", "Look-back P&L per Bet (research)", "Look-back Bet Count (research)"]
NOTE = ("4W covers the last four complete Monday–Sunday weeks in Central time. Tracked YTD begins "
        "September 19, 2026 CT or September 20 where opening-day evidence is absent. "
        "See YTD start CT for the verified period. Later years start January 1. "
        "Only reconciled original tickets count. Repeated cohorts overlap. A dash means unavailable. "
        "Adjusted Kelly: the release's recorded calculation where one exists (see Adjusted Kelly Basis); otherwise an "
        "uncalibrated shadow of 1/4 x Full Kelly. Neither is a recommended stake. Actual Cash P&L counts only wagers linked to this release, market and tier before they were placed, as of P&L Current To: the cutoff of the last weekly P&L summary (Tuesday Bovada export). "
        "Look-back columns are retrospective research: settled tickets the current release would qualify today, not "
        "the result of following these picks, and never added to actual cash.")
MISSING = "—"
SIGNED_PCT, PCT = ("EV", "Forecast Card EV", "D&T EV"), ("Full Kelly", "Adjusted Kelly")
MONEY = ("4W P&L ($)", "YTD P&L ($)", "Actual Cash P&L", "Cash P&L per Bet", "Look-back Cash P&L (research)", "Look-back P&L per Bet (research)")
COUNT = ("4W bets", "YTD bets", "Historical Bet Count", "Look-back Bet Count (research)")

_ABBR: dict[str, str] = {}
for _code, _team in TEAM_ABBR.items():
    _ABBR.setdefault(_team, _code)          # the first code listed for a team is the usual one
_ABBR["Los Angeles Clippers"] = _ABBR["LA Clippers"]


def _num(v) -> Optional[float]:
    try:
        return None if v in (None, "") else float(v)
    except (TypeError, ValueError):
        return None


def _team(name: str) -> str:
    return _ABBR.get(name, name)


def _selection(r: dict) -> str:
    if not r.get("selection"):
        return r.get("side") or MISSING
    line = _num(r.get("line"))
    if r["market"] == "Total":
        return f"{r['selection']} {line:g}" if line is not None else r["selection"]
    if r["market"] == "Spread":
        return f"{_team(r['selection'])} {line:+g}" if line is not None else _team(r["selection"])
    return f"{_team(r['selection'])} ML"


def _when(r: dict) -> tuple[str, str]:
    """``2026-12-08 06:00 PM CT`` -> (``12/08``, ``6:00 PM``); dashes for a board without start times."""
    try:
        t = datetime.strptime(str(r.get("start_time_ct")), "%Y-%m-%d %I:%M %p CT")
    except ValueError:
        return MISSING, MISSING
    return t.strftime("%m/%d"), t.strftime("%I:%M %p").lstrip("0")


def _model(r: dict) -> str:
    short = r["model_release_id"].split("_")[1] if "_" in r["model_release_id"] else r["model_release_id"]
    return f"{short} ({r['model_release_id']})"


# Interim Adjusted Kelly for signals without a certified sizing model (user decision 2026-12-09): a fixed fraction
# of Full Kelly, labelled uncalibrated, until a calibrated V3 shrinkage is approved.
SHADOW_FRACTION = 0.25
SHADOW_BASIS = "Shadow: 1/4 x Full Kelly (uncalibrated)"


def adjusted_kelly(r: dict, native: bool) -> tuple[Optional[float], str]:
    """(value, basis). Production rows: the release's own recorded value. Challenger rows with a recorded value:
    shown as not wager-authorized. Everything else: the uncalibrated 1/4-Kelly shadow."""
    if r.get("status_reason") == "PARTIAL_BOARD_RESEARCH_ONLY":
        return None, "Unavailable: incomplete board"
    recorded = _num(r.get("adjusted_kelly"))
    if native and recorded is not None:
        if r.get("nba_qualification") == "Production-qualified":
            return recorded, f"Release value ({r.get('adjusted_kelly_certification') or 'recorded'})"
        return recorded, "Release value, not wager-authorized"
    full = _num(r.get("full_kelly" if native else "research_full_kelly"))
    if full is None:
        return None, MISSING
    return max(full, 0.0) * SHADOW_FRACTION, SHADOW_BASIS


def _current_to(v) -> Optional[str]:
    """The last weekly P&L summary's cutoff in Central time, e.g. 12/07/2026 11:42 PM CT."""
    if not v:
        return None
    from datetime import datetime
    from zoneinfo import ZoneInfo
    t = datetime.fromisoformat(str(v).replace("Z", "+00:00")).astimezone(ZoneInfo("America/Chicago"))
    return t.strftime("%m/%d/%Y %I:%M %p CT")


def _windows(r, off_board):
    values = {}
    for k, name in zip(FIELDS, HEADERS):
        value = r.get("nba_cash_" + k)
        if off_board:
            value = "OFF_BOARD" if k.endswith("_status") else None
        if k.endswith(("_bets", "_pnl", "_id")):
            value = _num(value)
            if value is not None and not k.endswith("_pnl"):
                value = int(value)
        values[name] = value if value != "" else None
    return values


def _row(r: dict, *, off_board: bool = False) -> dict:
    native = r.get("ev_signal_basis") == "ORIGINAL_MODEL" or (
        r.get("ev_signal_basis") is None and _num(r.get("ev")) is not None)
    date, time = _when(r)
    tier = r.get("original_tier") or "NONE"
    mkt = "ML" if r["market"] == "Moneyline" else r["market"]
    v3 = r.get("research_release_id") or "NBA_V3_FULL_MARKET_20261122"
    adj, adj_basis = adjusted_kelly(r, native)
    partial = r.get("status_reason") == "PARTIAL_BOARD_RESEARCH_ONLY"
    frozen = ", ".join(r.get("_frozen_tiers") or [f"{tier}"])
    return {
        **_windows(r, off_board),
        "Date": date, "Game Time CT": time, "Matchup": f"{_team(r['away'])} @ {_team(r['home'])}",
        "American Odds": _num(r.get("american_odds")),
        "Selection": _selection(r) + (" (off board)" if off_board else ""), "Market": r["market"],
        "Model": _model(r) if native else f"V3 ({v3})",
        "Model Role": (r.get("release_role") or MISSING).title() if native else "Research",
        "Segment/Tier": f"{mkt} {tier}" if native else (f"V3 {mkt} · partial board" if partial else f"V3 broad {mkt} (frozen tier: {frozen})"),
        "EV Basis": "Native tier (frozen)" if native else "Broad V3 calibrated (research)",
        "Evidence": "Provisional" if partial or r.get("source_kind") == "USER_PASTED" else (r.get("quote_freshness") or MISSING),
        "EV": _num(r.get("ev" if native else "research_ev")),
        "Forecast Card EV": _num(r.get("nba_forecastcard_ev")),
        "D&T EV": _num(r.get("nba_dunks_threes_ev")),
        "Actual Cash P&L": _num(r.get("cash_pnl")), "Cash P&L per Bet": _num(r.get("cash_pnl_per_bet")),
        "Historical Bet Count": _num(r.get("cash_n_bets")),
        "P&L Current To": _current_to(r.get("cash_current_to_utc")),
        "Full Kelly": _num(r.get("full_kelly" if native else "research_full_kelly")),
        "Adjusted Kelly": adj, "Adjusted Kelly Basis": adj_basis,
        "Qualification": r.get("nba_qualification") or MISSING,
        "Bet Status": r.get("nba_bet_status") or MISSING,
        "Signal Status": r.get("nba_signal_status") or MISSING,
        "Look-back Cash P&L (research)": _num(r.get("cash_retro_pnl")),
        "Look-back P&L per Bet (research)": _num(r.get("cash_retro_pnl_per_bet")),
        "Look-back Bet Count (research)": _num(r.get("cash_retro_n_bets")),
        "_start": r.get("start_time_utc") or "9999", "_role": r.get("release_role") or "",
        "_contract": "|".join(str(r.get(k)) for k in ("event_id", "market", "side", "line")),
    }


def _is_research(r: dict) -> bool:
    return r.get("ev_signal_basis") not in (None, "", "ORIGINAL_MODEL")


_STATUS_RANK = {"CHANGED": 3, "EXISTING": 2, "NEW": 1}


def _merge_research(rows: list[dict]) -> list[dict]:
    """A broad V3 research signal is one signal per contract, not one per frozen release. Show it once, as V3
    research, with each release's frozen tier.

    The V3 probability can differ slightly by release (12/25: LAL -1 was +2.22% on the R3 row, +2.18% on R4), and the
    per-release Signal Status can differ when only one release's row signalled before (R3 CHANGED, R4 NEW after the
    line moved). Neither splits the contract: the champion (R4) row's values are shown when present, and the status is
    the most informative one (CHANGED, then EXISTING, then NEW)."""
    groups, order, out = {}, [], []
    for r in rows:
        if not _is_research(r):
            out.append(("row", r))
            continue
        key = tuple(str(r.get(k)) for k in ("event_id", "market", "side", "line", "american_odds"))
        if key not in groups:
            groups[key] = []
            out.append(("group", key))
        groups[key].append(r)
    merged_rows = []
    for kind, item in out:
        if kind == "row":
            merged_rows.append(item)
            continue
        members = groups[item]
        tiers = [f"{m['model_release_id'].split('_')[1] if '_' in m['model_release_id'] else m['model_release_id']} "
                 f"{m.get('research_tier') or m.get('original_tier') or 'NONE'}" for m in members]
        rep = next((m for m in members if str(m.get("model_release_id", "")).startswith("NBA_R4")), members[0])
        status = max((m.get("nba_signal_status") for m in members), key=lambda v: _STATUS_RANK.get(v, 0))
        merged_rows.append({**rep, "nba_signal_status": status, "_frozen_tiers": tiers})
    return merged_rows


def master_rows(positive: list[dict], removed: Optional[list[dict]] = None,
                all_rows: Optional[list[dict]] = None, pnl_current_to: Optional[str] = None) -> list[dict]:
    """Positive-EV rows plus signals REMOVED since the previous run; chronological, then highest EV first.
    ``pnl_current_to``: the run's last weekly P&L summary cutoff (UTC), shown on every row."""
    rows = list(positive) + [r for r in all_rows or [] if r.get("nba_signal_status") == "REMOVED"]
    out = [_row(r) for r in _merge_research(rows)]
    out += [_row({**r, "nba_signal_status": "REMOVED"}, off_board=True) for r in _merge_research(removed or [])]
    if pnl_current_to:
        for r in out:
            r["P&L Current To"] = _current_to(pnl_current_to)
    return sorted(out, key=lambda x: (x["_start"], x["Signal Status"] == "REMOVED", -(x["EV"] or -1e9)))


def unavailable_reasons(rows: list[dict], v1_rows: list[dict]) -> list[str]:
    """One line per column that has unavailable values, with the recorded reasons."""
    def reasons(col: str) -> str:
        vals = sorted({str(r.get(col)) for r in v1_rows if r.get(col) not in (None, "")})
        return "; ".join(v[:160] for v in vals[:3]) or "not recorded"
    out = []
    checks = [("Forecast Card EV", "nba_forecastcard_status"), ("D&T EV", "nba_dunks_threes_status"),
              ("Actual Cash P&L", "cash_coverage"),
              ("4W P&L ($)", "nba_cash_4w_status"), ("YTD P&L ($)", "nba_cash_ytd_status"),
              ("Look-back Cash P&L (research)", "cash_retro_basis")]
    for col, src in checks:
        if any(r[col] is None for r in rows):
            out.append(f"{col} unavailable: {reasons(src)}")
    if any(r["Model Role"] == "Research" for r in rows):
        out.append("Research signals show research in Model Role and V3 as the model: their probability comes from the "
                   "broad V3 layer, shown once per contract; Segment/Tier lists the frozen releases' own tier for it")
    return out


def _text(col: str, v) -> str:
    if v is None:
        return MISSING
    if col == "American Odds":
        return f"{v:+g}"
    if col in SIGNED_PCT:
        return f"{v:+.2%}"
    if col in PCT:
        return f"{v:.2%}"
    if col in MONEY:
        return f"{'-' if v < 0 else ''}${abs(v):,.2f}"
    if col in COUNT:
        return f"{v:g}"
    return str(v)


def _pair(row, label):
    n, pnl = row[label + " bets"], row[label + " P&L ($)"]
    if row[label + " coverage"] in ("VERIFIED", "VERIFIED_TRACKED") and n is not None and pnl is not None:
        return dict(bets=n, pnl=pnl)
    return None


def write_inline(path, positive, all_rows):
    """Eight-column private delivery, with the same money and tier as the short sheet."""
    import hashlib
    template = Path(__file__).resolve().parents[2] / "docs/betsheets/all-sports-inline.html"
    rows = []
    active = _merge_research(positive)
    others = [dict(r, ev_signal_basis="ORIGINAL_MODEL") for r in all_rows or [] if (_num(r.get("ev")) or 0) <= 0
              and (_num(r.get("research_ev")) or 0) <= 0]
    for r in active + others:
        v = _row(r)
        external = v["Forecast Card EV"]
        details = [
            f"{v['Model']} · {v['EV Basis']} · {r.get('ev_basis') or MISSING}",
            f"{v['Qualification']} · original tier {r.get('original_tier')} · {v['Evidence']}",
            f"{r.get('model_status')} · {r.get('status_reason') or MISSING} · {v['Adjusted Kelly Basis']}",
            f"Quote {r.get('quote_id')} · {r.get('quote_as_of_utc')} · {r.get('quote_status')}",
            f"Prior signal line {r.get('nba_prior_line') or MISSING} · odds {r.get('nba_prior_odds') or MISSING} "
            f"· EV {_text('EV', _num(r.get('nba_prior_ev')))} · {r.get('nba_prior_basis') or MISSING}",
            f"{r.get('new_vs_previous')} · {v['Signal Status']} · {v['Bet Status']}",
            f"4W {v['4W start CT'] or MISSING} to {v['4W end CT'] or MISSING} CT · {v['4W coverage'] or MISSING}",
            f"YTD from {v['YTD start CT'] or MISSING} CT · {v['YTD coverage'] or MISSING}",
            f"Cash through {_current_to(v['Cash cutoff UTC']) or MISSING} · {v['Cash cohort'] or MISSING} "
            f"· import {v['Cash import']} · link run {v['Cash link run']}",
            r.get("nba_forecastcard_status") or "Forecast Card unavailable for this run",
            r.get("nba_dunks_threes_status") or MISSING,
            f"ESPN BPI EV {_text('EV', _num(r.get('nba_espn_bpi_ev')))} · {r.get('nba_espn_bpi_status') or MISSING}",
        ]
        rows.append(dict(utc=r.get("start_time_utc"), time=f"{v['Date']} {v['Game Time CT']} CT",
                         game=v["Matchup"], contract=v["_contract"], bet=v["Selection"], market=v["Market"],
                         odds=v["American Odds"], model=v["Model"].split()[0], tier=v["Segment/Tier"],
                         ev=v["EV"], external=external, full=v["Full Kelly"], adjusted=v["Adjusted Kelly"],
                         diagnostic=v["Adjusted Kelly"] is not None, role=v["Model Role"], status=v["Qualification"],
                         signal=v["Signal Status"], movement=r.get("new_vs_previous"), betStatus=v["Bet Status"],
                         four=_pair(v, "4W"), year=_pair(v, "YTD"), details=details,
                         comparison="Positive Forecast Card only" if external and external > 0 else "Other / unavailable"))
    rows.sort(key=lambda r: (r["utc"] or "~", r["game"]))
    dates = sorted({r["time"].split()[0] for r in rows})
    starts = sorted({str(r["nba_cash_ytd_start_ct"]) for r in all_rows or positive
                     if r.get("nba_cash_ytd_start_ct") and str(r["nba_cash_ytd_start_ct"]).startswith("2026-09-")})
    coverage = " · Tracked YTD from " + ", ".join(starts) + " CT" if starts else ""
    meta = dict(title="NBA · " + " / ".join(dates), subtitle="Central time · American odds · original signals" + coverage,
                benchmark="Forecast Card", rows=rows, showRole=True, comparisonFilter=True,
                note="* Diagnostic Kelly. " + NOTE)
    payload = json.dumps(meta, ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace("<", "\\u003c")
    identity = "|".join(sorted({str(r.get("run_id") or r.get("start_time_utc")) for r in all_rows or positive}))
    root = "nba-" + hashlib.sha256(identity.encode()).hexdigest()[:16]
    markup = template.read_text(encoding="utf-8").replace("sports-board", root)
    style = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>NBA betsheet</title><style>body{font:14px system-ui;margin:20px;--background:#fff;--border:#dde3ee;
--secondary:#eef3fa;--foreground:#172638;--secondary-foreground:#172638;--muted-foreground:#556476;
--green:#04734d;color:var(--foreground)}button,select{font:inherit;padding:5px;cursor:pointer}
button{background:white;color:#164787;border:1px solid var(--border);border-radius:5px}
select{margin-top:4px}h3{font-size:22px;margin:0 0 5px}small{display:block}</style>"""
    path.write_text(style + markup.replace("__PAYLOAD__", payload), encoding="utf-8")
    return path


def write_master(run_dir: Path, positive: list[dict], *, removed: Optional[list[dict]] = None,
                 all_rows: Optional[list[dict]] = None, pnl_current_to: Optional[str] = None) -> list[Path]:
    """Write ``master_betsheet_pos_ev.csv``, ``.html`` and, when openpyxl is installed, ``.xlsx``."""
    rows = master_rows(positive, removed, all_rows, pnl_current_to)
    notes = unavailable_reasons(rows, all_rows if all_rows is not None else positive)
    path = Path(run_dir) / f"{NAME}.csv"
    with open(path, "w", newline="", encoding="utf-8-sig") as f:      # BOM: Excel shows the dash correctly
        w = csv.writer(f, lineterminator="\n")
        w.writerow(COLUMNS)
        w.writerows([_text(c, r[c]) for c in COLUMNS] for r in rows)
    paths = [path, write_html(Path(run_dir) / f"{NAME}.html", rows, notes)]
    paths.append(write_inline(Path(run_dir) / "nba_inline.html", positive, all_rows))
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font
    except ImportError:
        return paths
    wb = Workbook()
    ws = wb.active
    ws.title = "Positive EV"
    ws.append(COLUMNS)
    for cell in ws[1]:
        cell.font = Font(bold=True)
    formats = {"American Odds": "+0;-0;0", **dict.fromkeys(SIGNED_PCT, "+0.00%;-0.00%;0.00%"), **dict.fromkeys(PCT, "0.00%"),
               **dict.fromkeys(MONEY, "$#,##0.00;-$#,##0.00"), **dict.fromkeys(COUNT, "0")}
    for r in rows:
        ws.append([MISSING if r[c] is None else r[c] for c in COLUMNS])
        for cell, col in zip(ws[ws.max_row], COLUMNS):
            if col in formats and r[col] is not None:
                cell.number_format = formats[col]
    ws.freeze_panes = "A2"
    from openpyxl.utils import get_column_letter
    ws.auto_filter.ref = f"A1:{get_column_letter(len(COLUMNS))}{max(ws.max_row, 1)}"
    for i, col in enumerate(COLUMNS, 1):
        width = max([len(col)] + [len(_text(col, r[col])) for r in rows])
        ws.column_dimensions[get_column_letter(i)].width = min(width + 3, 60)
    ws.append([])
    ws.append([NOTE])
    for n in notes:
        ws.append([n])
    wb.save(path.with_suffix(".xlsx"))
    return paths + [path.with_suffix(".xlsx")]


_HTML = """<!DOCTYPE html><html><head><meta charset="utf-8"><title>NBA positive-EV bet sheet</title><style>
body{font:13px system-ui,sans-serif;margin:16px;color:#18344b}
h3{font-size:20px}select,button{border:1px solid #acbdcc;border-radius:6px;background:white;padding:5px}
button{background:#155954;color:white;cursor:pointer}tr:hover{background:#edf9f6}
.bar{align-items:center}.stat{padding:10px;background:#eef5fa;border-radius:6px}
.wrap{overflow:auto;max-height:70vh}table{border-collapse:collapse;width:100%}
th,td{padding:4px 6px;border-bottom:1px solid #ddd;text-align:left;white-space:nowrap}th{cursor:pointer;background:#f4f4f4;position:sticky;top:0}
td.n{text-align:right;font-variant-numeric:tabular-nums}.bar{display:flex;gap:14px;flex-wrap:wrap;margin:8px 0}
.stat{color:#555}.removed td{color:#999;text-decoration:line-through}.notes{color:#555;margin-top:10px;white-space:normal}
</style></head><body><h3>NBA positive-EV bet sheet</h3>
<div class="bar"><label>Model <select id="role"></select></label><label>Qualification <select id="qual"></select></label>
<label>Tier <select id="tier"></select></label><label>Market <select id="market"></select></label>
<label>Sort by <select id="sort"><option>Game Time CT</option><option>EV</option><option>Actual Cash P&amp;L</option>
<option>4W P&amp;L ($)</option><option>YTD P&amp;L ($)</option><option>Cash P&amp;L per Bet</option></select></label>
<label><input type="checkbox" id="new"> New signals only</label>
<label><input type="checkbox" id="baseline"> Positive Forecast Card only</label>
<label><input type="checkbox" id="detail"> Show details</label>
<label><input type="checkbox" id="cash" checked> Historical cash</label>
<button id="reset">Reset filters</button></div>
<div class="bar stat" id="stats"></div><div class="wrap"><table><thead><tr id="head"></tr></thead><tbody id="body"></tbody></table></div>
<div class="notes" id="notes"></div><script>
const COLS=__COLS__,ROWS=__ROWS__,NOTES=__NOTES__,NUM=__NUM__;
let sortCol="Game Time CT",dir=1;
const el=id=>document.getElementById(id);
const filters={role:"Model Role",qual:"Qualification",tier:"Segment/Tier",market:"Market"};
for(const [id,key] of Object.entries(filters)){
 const counts=new Map();
 for(const row of ROWS) counts.set(row[key],(counts.get(row[key])||0)+1);
 el(id).add(new Option("All ("+ROWS.length+")",""));
 for(const [label,n] of [...counts].sort()) el(id).add(new Option(label+" ("+n+")",label));
}
function val(r,c){return c==="Game Time CT"?r._start:r[c];}
function draw(){
 const columns=(el("detail").checked?Object.keys(ROWS[0]||{}).filter(c=>!c.startsWith("_")):COLS)
    .filter(c=>el("cash").checked||!/(P&L|Bet Count|^4W |^YTD |^Cash )/.test(c));
 const v=ROWS.filter(r=>Object.entries(filters).every(([id,c])=>!el(id).value||r[c]===el(id).value)
   &&(!el("new").checked||r["Signal Status"]==="NEW")&&(!el("baseline").checked||r["Forecast Card EV"]>0));
 el("head").replaceChildren();
 for(const c of columns){
   const th=document.createElement("th");th.textContent=c;
   th.onclick=()=>{dir=sortCol===c?-dir:(NUM[c]?-1:1);sortCol=c;el("sort").value=c;draw();};
   el("head").append(th);
 }
 v.sort((a,b)=>{const x=val(a,sortCol),y=val(b,sortCol);if(x===y)return 0;if(x===null)return 1;if(y===null)return -1;return (x>y?1:x<y?-1:0)*dir;});
 const live=v.filter(r=>r["Signal Status"]!=="REMOVED"),ev=live.map(r=>r.EV).filter(x=>x!==null);
 document.getElementById('stats').textContent=live.length+' / '+ROWS.filter(r=>r["Signal Status"]!=="REMOVED").length+' signals | '+new Set(live.map(r=>r._contract)).size+' unique contracts | mean EV '+(ev.length?(100*ev.reduce((a,b)=>a+b,0)/ev.length).toFixed(2)+'%':'—')+(v.length>live.length?' | '+(v.length-live.length)+' removed':'');
 document.getElementById('body').innerHTML=v.map(r=>'<tr class="'+(r["Signal Status"]==="REMOVED"?'removed':'')+'">'+columns.map(c=>'<td class="'+(NUM[c]?'n':'')+'">'+fmt(c,r[c])+'</td>').join('')+'</tr>').join('');}
function fmt(c,x){if(x===null||x===undefined)return '—';const k=NUM[c];if(k==='odds')return (x>0?'+':'')+x;if(k==='spct')return (x>0?'+':'')+(100*x).toFixed(2)+'%';if(k==='pct')return (100*x).toFixed(2)+'%';
 if(k==='money')return (x<0?'-':'')+'$'+Math.abs(x).toFixed(2);if(k==='count')return String(x);return String(x).replace(/&/g,'&amp;').replace(/</g,'&lt;');}
for(const item of document.querySelectorAll("select,input"))item.onchange=draw;
el("sort").onchange=()=>{sortCol=el("sort").value;dir=NUM[sortCol]?-1:1;draw();};
el("reset").onclick=()=>{
 for(const s of document.querySelectorAll("select"))s.selectedIndex=0;
 for(const i of document.querySelectorAll("input"))i.checked=i.defaultChecked;
 sortCol="Game Time CT";dir=1;draw();
};
document.getElementById('notes').innerHTML=NOTES.map(n=>'<div>'+n.replace(/&/g,'&amp;').replace(/</g,'&lt;')+'</div>').join('');draw();
</script></body></html>"""


def write_html(path: Path, rows: list[dict], notes: list[str], *, compact=False) -> Path:
    """Self-contained sortable/filterable view (shared-contract interactive standard, 2026-11-29)."""
    kinds = {"American Odds": "odds", **dict.fromkeys(SIGNED_PCT, "spct"), **dict.fromkeys(PCT, "pct"), **dict.fromkeys(MONEY, "money"),
             **dict.fromkeys(COUNT, "count")}
    data = [{**{c: r[c] for c in COLUMNS}, "Evidence": r.get("Evidence", MISSING), "_start": r["_start"], "_contract": r["_contract"]} for r in rows]
    columns = COLUMNS + ["Evidence"]
    if compact:
        columns = ["Date", "Game Time CT", "Matchup", "Selection", "American Odds", "Model", "Segment/Tier",
                   "EV", "Forecast Card EV", "Full Kelly", "Adjusted Kelly", "Actual Cash P&L", "Cash P&L per Bet",
                   "Qualification", "Evidence", "Signal Status"]
    page = (_HTML.replace("__COLS__", json.dumps(columns)).replace("__ROWS__", json.dumps(data).replace("</", "<\\/"))
            .replace("__NOTES__", json.dumps([NOTE] + notes).replace("</", "<\\/")).replace("__NUM__", json.dumps(kinds)))
    Path(path).write_text(page, encoding="utf-8")
    return Path(path)


__all__ = ["COLUMNS", "NAME", "NOTE", "SHADOW_BASIS", "SHADOW_FRACTION", "adjusted_kelly", "master_rows", "unavailable_reasons", "write_html", "write_master"]
