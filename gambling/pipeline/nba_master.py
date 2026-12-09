"""``master_betsheet_pos_ev``: the short positive-EV NBA sheet (CSV, XLSX and an interactive HTML view).

A presentation of ``betsheet_run_v1`` rows; nothing is recomputed. Columns follow the NBA betsheet authoritative
field list (2026-12-08, docs/betsheets/nba-authoritative-fields.md):

* EV and Full Kelly of a native-tier signal are the frozen model's own; for a research signal they are the broad V3
  values (``EV Basis`` says which). Adjusted Kelly is shown only for production-qualified rows.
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

NAME = "master_betsheet_pos_ev"
COLUMNS = ["Date", "Game Time CT", "Matchup", "Selection", "Market", "Model", "Model Role", "Segment/Tier", "EV Basis",
           "EV", "D&T EV", "Hoops EV", "Actual Cash P&L", "Cash P&L per Bet", "Historical Bet Count", "Full Kelly",
           "Adjusted Kelly", "Qualification", "Bet Status", "Signal Status",
           "Look-back Cash P&L (research)", "Look-back P&L per Bet (research)", "Look-back Bet Count (research)"]
NOTE = ("Adjusted Kelly is the release's recorded calculation (certification in betsheet_v1), not a recommended "
        "stake. Actual Cash P&L counts only wagers linked to this release, market and tier before they were placed. "
        "Look-back columns are retrospective research: settled tickets the current release would qualify today, not "
        "the result of following these picks, and never added to actual cash.")
MISSING = "—"
SIGNED_PCT, PCT = ("EV", "D&T EV", "Hoops EV"), ("Full Kelly", "Adjusted Kelly")
MONEY = ("Actual Cash P&L", "Cash P&L per Bet", "Look-back Cash P&L (research)", "Look-back P&L per Bet (research)")
COUNT = ("Historical Bet Count", "Look-back Bet Count (research)")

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


def _row(r: dict, *, off_board: bool = False) -> dict:
    native = r.get("ev_signal_basis") == "ORIGINAL_MODEL" or (
        r.get("ev_signal_basis") is None and _num(r.get("ev")) is not None)
    date, time = _when(r)
    tier = r.get("original_tier") or "NONE"
    mkt = "ML" if r["market"] == "Moneyline" else r["market"]
    return {
        "Date": date, "Game Time CT": time, "Matchup": f"{_team(r['away'])} @ {_team(r['home'])}",
        "Selection": _selection(r) + (" (off board)" if off_board else ""), "Market": r["market"],
        "Model": _model(r), "Model Role": (r.get("release_role") or MISSING).title(),
        "Segment/Tier": f"{mkt} {tier}" if native else f"{mkt} {tier}; broad V3 {r.get('research_tier') or MISSING}",
        "EV Basis": "Native tier (frozen)" if native else "Broad V3 calibrated (research)",
        "EV": _num(r.get("ev" if native else "research_ev")),
        "D&T EV": _num(r.get("nba_dunks_threes_ev")), "Hoops EV": _num(r.get("nba_hoops_ev")),
        "Actual Cash P&L": _num(r.get("cash_pnl")), "Cash P&L per Bet": _num(r.get("cash_pnl_per_bet")),
        "Historical Bet Count": _num(r.get("cash_n_bets")),
        "Full Kelly": _num(r.get("full_kelly" if native else "research_full_kelly")),
        # only a wager-authorized champion signal carries a model-authorized Adjusted Kelly; challenger/research
        # values stay in betsheet_v1 with their certification label
        "Adjusted Kelly": _num(r.get("adjusted_kelly")) if native and r.get("nba_qualification") ==
        "Production-qualified" else None,
        "Qualification": r.get("nba_qualification") or MISSING,
        "Bet Status": r.get("nba_bet_status") or MISSING,
        "Signal Status": r.get("nba_signal_status") or MISSING,
        "Look-back Cash P&L (research)": _num(r.get("cash_retro_pnl")),
        "Look-back P&L per Bet (research)": _num(r.get("cash_retro_pnl_per_bet")),
        "Look-back Bet Count (research)": _num(r.get("cash_retro_n_bets")),
        "_start": r.get("start_time_utc") or "9999", "_role": r.get("release_role") or "",
        "_contract": "|".join(str(r.get(k)) for k in ("event_id", "market", "side", "line")),
    }


def master_rows(positive: list[dict], removed: Optional[list[dict]] = None,
                all_rows: Optional[list[dict]] = None) -> list[dict]:
    """Positive-EV rows plus signals REMOVED since the previous run; chronological, then highest EV first."""
    out = [_row(r) for r in positive]
    for r in all_rows or []:
        if r.get("nba_signal_status") == "REMOVED":
            out.append(_row(r))
    out += [_row({**r, "nba_signal_status": "REMOVED"}, off_board=True) for r in removed or []]
    return sorted(out, key=lambda x: (x["_start"], x["Signal Status"] == "REMOVED", -(x["EV"] or -1e9)))


def unavailable_reasons(rows: list[dict], v1_rows: list[dict]) -> list[str]:
    """One line per column that has unavailable values, with the recorded reasons."""
    def reasons(col: str) -> str:
        vals = sorted({str(r.get(col)) for r in v1_rows if r.get(col) not in (None, "")})
        return "; ".join(v[:160] for v in vals[:3]) or "not recorded"
    out = []
    checks = [("D&T EV", "nba_dunks_threes_status"), ("Hoops EV", "nba_hoops_status"),
              ("Actual Cash P&L", "cash_coverage"), ("Adjusted Kelly", "adjusted_kelly_null_reason"),
              ("Look-back Cash P&L (research)", "cash_retro_basis")]
    for col, src in checks:
        if any(r[col] is None for r in rows):
            out.append(f"{col} unavailable: {reasons(src)}")
    if any(r["Adjusted Kelly"] is None and r["Qualification"] != "Production-qualified" for r in rows):
        out.append("Adjusted Kelly is shown only for production-qualified rows; challenger and research values are "
                   "in betsheet_v1 with their certification label")
    return out


def _text(col: str, v) -> str:
    if v is None:
        return MISSING
    if col in SIGNED_PCT:
        return f"{v:+.2%}"
    if col in PCT:
        return f"{v:.2%}"
    if col in MONEY:
        return f"{'-' if v < 0 else ''}${abs(v):,.2f}"
    if col in COUNT:
        return f"{v:g}"
    return str(v)


def write_master(run_dir: Path, positive: list[dict], *, removed: Optional[list[dict]] = None,
                 all_rows: Optional[list[dict]] = None) -> list[Path]:
    """Write ``master_betsheet_pos_ev.csv``, ``.html`` and, when openpyxl is installed, ``.xlsx``."""
    rows = master_rows(positive, removed, all_rows)
    notes = unavailable_reasons(rows, all_rows if all_rows is not None else positive)
    path = Path(run_dir) / f"{NAME}.csv"
    with open(path, "w", newline="", encoding="utf-8-sig") as f:      # BOM: Excel shows the dash correctly
        w = csv.writer(f, lineterminator="\n")
        w.writerow(COLUMNS)
        w.writerows([_text(c, r[c]) for c in COLUMNS] for r in rows)
    paths = [path, write_html(Path(run_dir) / f"{NAME}.html", rows, notes)]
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
    formats = {**dict.fromkeys(SIGNED_PCT, "+0.00%;-0.00%;0.00%"), **dict.fromkeys(PCT, "0.00%"),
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
body{font:13px system-ui,sans-serif;margin:16px;color:#1b1b1b}table{border-collapse:collapse;width:100%}
th,td{padding:4px 6px;border-bottom:1px solid #ddd;text-align:left;white-space:nowrap}th{cursor:pointer;background:#f4f4f4;position:sticky;top:0}
td.n{text-align:right;font-variant-numeric:tabular-nums}.bar{display:flex;gap:14px;flex-wrap:wrap;margin:8px 0}
.stat{color:#555}.removed td{color:#999;text-decoration:line-through}.notes{color:#555;margin-top:10px;white-space:normal}
</style></head><body><h3>NBA positive-EV bet sheet</h3>
<div class="bar"><label>Model <select id="role"></select></label><label>Qualification <select id="qual"></select></label>
<label><input type="checkbox" id="new"> New signals only</label></div>
<div class="bar stat" id="stats"></div><table><thead><tr id="head"></tr></thead><tbody id="body"></tbody></table>
<div class="notes" id="notes"></div><script>
const COLS=__COLS__,ROWS=__ROWS__,NOTES=__NOTES__,NUM=__NUM__;
let sortCol="Game Time CT",dir=1;
function opts(id,key){const s=document.getElementById(id),c={};ROWS.forEach(r=>c[r[key]]=(c[r[key]]||0)+1);
 s.innerHTML='<option value="">All ('+ROWS.length+')</option>'+Object.keys(c).sort().map(k=>'<option>'+k+'</option>').join('');
 s.onchange=draw;[...s.options].slice(1).forEach(o=>o.text=o.value+' ('+c[o.value]+')');}
function val(r,c){return c==="Game Time CT"?r._start:r[c];}
function draw(){const role=document.getElementById('role').value,q=document.getElementById('qual').value,nw=document.getElementById('new').checked;
 let v=ROWS.filter(r=>(!role||r["Model Role"]===role)&&(!q||r.Qualification===q)&&(!nw||r["Signal Status"]==="NEW"));
 v.sort((a,b)=>{const x=val(a,sortCol),y=val(b,sortCol);if(x===null)return 1;if(y===null)return -1;return (x>y?1:x<y?-1:0)*dir;});
 const live=v.filter(r=>r["Signal Status"]!=="REMOVED"),ev=live.map(r=>r.EV).filter(x=>x!==null);
 document.getElementById('stats').textContent=live.length+' signals | '+new Set(live.map(r=>r._contract)).size+' unique contracts | mean EV '+(ev.length?(100*ev.reduce((a,b)=>a+b,0)/ev.length).toFixed(2)+'%':'—')+(v.length>live.length?' | '+(v.length-live.length)+' removed':'');
 document.getElementById('body').innerHTML=v.map(r=>'<tr class="'+(r["Signal Status"]==="REMOVED"?'removed':'')+'">'+COLS.map(c=>'<td class="'+(NUM[c]?'n':'')+'">'+fmt(c,r[c])+'</td>').join('')+'</tr>').join('');}
function fmt(c,x){if(x===null||x===undefined)return '—';const k=NUM[c];if(k==='spct')return (x>0?'+':'')+(100*x).toFixed(2)+'%';if(k==='pct')return (100*x).toFixed(2)+'%';
 if(k==='money')return (x<0?'-':'')+'$'+Math.abs(x).toFixed(2);if(k==='count')return String(x);return String(x).replace(/&/g,'&amp;').replace(/</g,'&lt;');}
document.getElementById('head').innerHTML=COLS.map(c=>'<th>'+c+'</th>').join('');
[...document.querySelectorAll('th')].forEach((th,i)=>th.onclick=()=>{const c=COLS[i];dir=(sortCol===c)?-dir:(NUM[c]?-1:1);sortCol=c;draw();});
document.getElementById('new').onchange=draw;opts('role','Model Role');opts('qual','Qualification');
document.getElementById('notes').innerHTML=NOTES.map(n=>'<div>'+n.replace(/&/g,'&amp;').replace(/</g,'&lt;')+'</div>').join('');draw();
</script></body></html>"""


def write_html(path: Path, rows: list[dict], notes: list[str]) -> Path:
    """Self-contained sortable/filterable view (shared-contract interactive standard, 2026-11-29)."""
    kinds = {**dict.fromkeys(SIGNED_PCT, "spct"), **dict.fromkeys(PCT, "pct"), **dict.fromkeys(MONEY, "money"),
             **dict.fromkeys(COUNT, "count")}
    data = [{**{c: r[c] for c in COLUMNS}, "_start": r["_start"], "_contract": r["_contract"]} for r in rows]
    page = (_HTML.replace("__COLS__", json.dumps(COLUMNS)).replace("__ROWS__", json.dumps(data).replace("</", "<\\/"))
            .replace("__NOTES__", json.dumps([NOTE] + notes).replace("</", "<\\/")).replace("__NUM__", json.dumps(kinds)))
    Path(path).write_text(page, encoding="utf-8")
    return Path(path)


__all__ = ["COLUMNS", "NAME", "NOTE", "master_rows", "unavailable_reasons", "write_html", "write_master"]
