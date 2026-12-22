"""betsheet_run_v1 writer for NFL (migration step F3).

Rows come straight from the frozen REV2-CAL scorer through ``assemble`` (one row per quoted side x release); this
module only adds provenance, the accounts cash / open-exposure blocks and the NFL extension, then writes
``betsheet_v1.csv`` / ``.json`` / ``.xlsx`` and ``betsheet_v1_positive_ev.csv``. It never re-scores, re-tiers or
sizes anything (NFL sizing is unchanged), and it never fills a price, probability or start time that the scorer or
the board did not supply.

Each slate-cutoff row carries its stale (FROZEN_ASOF_FALLBACK) counterpart as ``nfl_comparison_*``; the stale
releases also appear as rows of their own, marked ``nfl_feature_cutoff=FROZEN_ASOF_FALLBACK``.
An external baseline (nfelo, step F6) is accepted only as ``nfl_baseline_*`` with authorization
``EXTERNAL_BASELINE_NOT_AUTHORIZED``; with none supplied ``nfl_baseline_status`` is NOT_SUPPLIED and the rest stay blank.
``baseline`` maps quote_id -> dict(source, status, p_win).
"""
from __future__ import annotations

import hashlib
import json
from decimal import Decimal
from pathlib import Path
from typing import Mapping, Optional

from gambling.betsheets import contract as c
from gambling.betsheets.v1_common import _cash, _chrono, _exposure, _retro, _sha, _write_csv, write_xlsx

POSITIVE_COLUMNS = ["ev_signal_basis"] + c.NFL_V1_COLUMNS
SHORT_LABELS = ["Date", "Game Time CT", "Matchup", "Selection", "Market", "Model", "Model Role", "Segment/Tier",
                "EV Basis", "EV", "nfelo EV", "Actual Cash P&L", "Cash P&L per Bet", "Historical Bet Count",
                "P&L Current To", "Full Kelly", "Adjusted Kelly", "Adjusted Kelly Basis", "Qualification", "Bet Status", "Signal Status",
                "Look-back Cash P&L (research)", "Look-back P&L per Bet (research)", "Look-back Bet Count (research)",
                # sport-specific additions (the standard allows them; columns 1-24 are never removed or renamed)
                "Stale-champion EV", "Stale-champion tier", "nfelo p(win)", "nfelo status",
                "Odds", "Contract ID", "Full Kelly Basis", "Release Adjusted Kelly", "nfelo EV Basis"]
DASH = "\u2014"


def qualification(row: Mapping) -> str:
    """Production-qualified / Challenger / Research / Shadow / Pass / Not evaluated, from the scorer's own status."""
    st = row.get("status")
    if st in ("NOT_EVALUATED_BY_MODEL", "UNSCORED", "BLOCKED", "QUOTE_NOT_OFFERED"):
        return "Not evaluated"
    if st == "PRODUCTION_QUALIFIED":
        return "Production-qualified"
    if st in ("QUALIFIED_NOT_WAGER_AUTHORIZED", "RESEARCH_POSITIVE_EV"):
        return {"CHALLENGER": "Challenger", "SHADOW": "Shadow"}.get(row.get("release_role"), "Research")
    return "Pass"


def bet_status(actual: Optional[Mapping]) -> str:
    """Per-contract ledger links are not built for NFL: the status is UNKNOWN with the coverage end, never NOT_BET."""
    if actual is None:
        return "UNKNOWN: ACCOUNTS_DB_NOT_SUPPLIED"
    to = (actual.get("exposure") or {}).get("coverage_to")
    return f"UNKNOWN: account export ends {to}; per-contract ledger link not implemented for NFL"


def contract_id(row: Mapping) -> str:
    """A priced side shared across releases. Quote provenance and signal history remain separate."""
    def number(value):
        if c._blank(value):
            return None
        n = Decimal(str(value))
        return format(n.normalize(), "f") if n else "0"

    terms = ["NFL", row.get("bookmaker"), str(row["event_id"]), row["market"], row["side"],
             number(row.get("line")), number(row.get("american_odds"))]
    payload = json.dumps(terms, separators=(",", ":")).encode()
    return "NFL:" + hashlib.sha256(payload).hexdigest()


def _signal_key(r: Mapping) -> tuple:
    return (str(r.get("event_id")), r.get("market"), r.get("side"), r.get("model_release_id"))


def _same(a, b) -> bool:
    if c._blank(a) and c._blank(b):
        return True
    try:
        return abs(float(a) - float(b)) < 1e-9
    except (TypeError, ValueError):
        return str(a) == str(b)


def signal_status(rows: list[dict], previous: Optional[list]) -> None:
    """NEW / EXISTING / CHANGED / REMOVED / NOT_A_SIGNAL / NO_PREVIOUS_SHEET against the previous run (in place)."""
    if previous is None:
        for r in rows:
            r["nfl_signal_status"] = "NO_PREVIOUS_SHEET"
        return
    now = {_signal_key(r): r for r in c.positive_ev_view(rows)}
    before = {_signal_key(r): r for r in c.positive_ev_view(previous)}
    for r in rows:
        k = _signal_key(r)
        if k in now:
            p, n = before.get(k), now[k]
            r["nfl_signal_status"] = ("NEW" if p is None else
                                      "EXISTING" if all(_same(n.get(f), p.get(f)) for f in
                                                        ("line", "american_odds", "ev_signal_basis")) else "CHANGED")
        else:
            r["nfl_signal_status"] = "REMOVED" if k in before else "NOT_A_SIGNAL"


def _cutoff_of(release_id: str, slate_releases: set) -> str:
    return "SLATE_BOUNDARY" if release_id in slate_releases else "FROZEN_ASOF_FALLBACK"


def build_v1(rows: list[dict], *, board: Mapping, run_id: str, week: int, slate_boundary: Optional[str],
             pairs: Mapping[str, str], slate_releases: set, actual: Optional[dict] = None,
             retro: Optional[dict] = None, baseline: Optional[Mapping] = None,
             previous: Optional[list] = None, links: Optional[dict] = None) -> list[dict]:
    """``pairs`` maps each slate release id to its stale comparison release id; ``previous`` is the earlier run's
    betsheet_v1 rows for the same week (None: no previous sheet)."""
    from gambling.pipeline.nfl_view import apply_links
    by_key = {(r["quote_id"], r["model_release_id"]): r for r in rows}
    exposure = _exposure(actual)
    per_game = board.get("games") or {}
    out = []
    for src in rows:
        r = dict.fromkeys(c.NFL_V1_COLUMNS)
        r.update({k: (None if src[k] == "" else src[k]) for k in c.CORE_COLUMNS})
        g = per_game.get(str(src["event_id"]), {})
        r["start_time_status"] = "KNOWN" if not c._blank(r["start_time_utc"]) else "UNKNOWN_NOT_SUPPLIED"
        start_src = g.get("start_source")
        r.update(contract_id=contract_id(src), run_id=run_id, source_kind=board["source_kind"],
                 quote_freshness=g.get("freshness") or "HISTORICAL_OR_UNVERIFIED",
                 board_sha256=board.get("raw_sha256"),
                 start_time_source=start_src if r["start_time_status"] == "KNOWN" else "UNKNOWN_NOT_SUPPLIED")
        r.update(_cash(r, actual))
        r.update(_retro(r, retro))
        r.update(exposure)
        rel = src["model_release_id"]
        r["nfl_week"] = week
        r["nfl_qualification"] = qualification(src)
        r["nfl_bet_status"] = bet_status(actual)
        apply_links(r, links)
        r["nfl_feature_cutoff"] = _cutoff_of(rel, slate_releases)
        r["nfl_slate_boundary"] = slate_boundary if rel in slate_releases else None
        r["nfl_quote_freshness_game"] = g.get("freshness")
        r["nfl_start_time_conflict"] = json.dumps(g["start_conflict"], sort_keys=True) if g.get("start_conflict") else None
        cmp_rel = pairs.get(rel)
        other = by_key.get((src["quote_id"], cmp_rel)) if cmp_rel else None
        if other is not None:
            r.update(nfl_comparison_release_id=cmp_rel, nfl_comparison_tier=other["original_tier"],
                     nfl_comparison_status=other["model_status"], nfl_comparison_p_win=other["p_win"],
                     nfl_comparison_ev=other["ev"], nfl_comparison_full_kelly=other["full_kelly"])
        b = baseline.get(src["quote_id"]) if baseline else None
        if b is None:
            r["nfl_baseline_status"] = "NOT_SUPPLIED"
        else:
            r.update(nfl_baseline_source=b["source"], nfl_baseline_status=b["status"])
            if b.get("p_win") is not None:
                r.update(nfl_baseline_p_win=b["p_win"], nfl_baseline_authorization=c.NFL_BASELINE_AUTHORIZATION)
        for k in c.NFL_V1_COLUMNS:
            if r[k] == "":
                r[k] = None
        out.append(r)
    signal_status(out, previous)
    problems = c.validate_v1(out)
    if problems:
        raise c.ContractError(f"betsheet_run_v1 (NFL) validation failed ({len(problems)}): {problems[:5]}")
    return out


def write_v1(run_dir: Path, rows: list[dict], *, board: Mapping, run_id: str, week: int,
             slate_boundary: Optional[str], pairs: Mapping[str, str], slate_releases: set,
             actual: Optional[dict] = None, retro: Optional[dict] = None, baseline: Optional[Mapping] = None,
             previous: Optional[list] = None, links: Optional[dict] = None) -> dict:
    run_dir = Path(run_dir)
    built = sorted(build_v1(rows, board=board, run_id=run_id, week=week, slate_boundary=slate_boundary, pairs=pairs,
                            slate_releases=slate_releases, actual=actual, retro=retro, baseline=baseline,
                            previous=previous, links=links),
                   key=_chrono)
    positive = c.positive_ev_view(built)
    _write_csv(run_dir / "betsheet_v1.csv", built, c.NFL_V1_COLUMNS)
    _write_csv(run_dir / "betsheet_v1_positive_ev.csv", positive, POSITIVE_COLUMNS)
    (run_dir / "betsheet_v1.json").write_bytes(json.dumps(
        {"contract": c.CONTRACT, "sport": "NFL", "run_id": run_id, "columns": c.NFL_V1_COLUMNS, "rows": built},
        default=str, indent=1).encode("utf-8"))
    info = {"contract": c.CONTRACT, "sport": "NFL", "run_id": run_id, "week": week, "rows": len(built),
            "positive_ev_rows": len(positive), "positive_ev_contracts": len({r["contract_id"] for r in positive})}
    note = write_xlsx(run_dir / "betsheet_v1.xlsx", positive, built, info, c.NFL_V1_COLUMNS, POSITIVE_COLUMNS)
    current_to = ((actual or {}).get("exposure") or {}).get("coverage_to")
    short = write_short_sheet(run_dir, built, positive, info, current_to)
    from gambling.pipeline.nfl_view import render
    interactive = run_dir / "betsheet_interactive.html"
    interactive.write_text(render(built, previous, links), encoding="utf-8")
    out = {"contract": c.CONTRACT, "rows": len(built), "positive_ev_rows": len(positive), "short_sheet": short,
           "interactive_sha256": _sha(interactive), "positive_ev_contracts": info["positive_ev_contracts"],
           "positive_by_basis": {b: sum(r["ev_signal_basis"] == b for r in positive)
                                 for b in ("ORIGINAL_MODEL", "RESEARCH_BROAD_V3")},
           "signal_status": {k: sum(r["nfl_signal_status"] == k for r in built) for k in c.NFL_SIGNAL_STATUSES},
           "validation_problems": 0, "csv_sha256": _sha(run_dir / "betsheet_v1.csv"),
           "json_sha256": _sha(run_dir / "betsheet_v1.json"),
           "positive_ev_csv_sha256": _sha(run_dir / "betsheet_v1_positive_ev.csv"),
           "xlsx_sha256": None if note else _sha(run_dir / "betsheet_v1.xlsx")}
    if note:
        out["xlsx_note"] = note
    return out


def _n(v):
    try:
        return None if v in (None, "") else float(v)
    except (TypeError, ValueError):
        return None


def baseline_ev(r: Mapping) -> Optional[float]:
    """nfelo EV at the Bovada price, display only: Moneyline, or a half-point Spread (no push), pregame values only."""
    p, odds, line = _n(r.get("nfl_baseline_p_win")), _n(r.get("american_odds")), _n(r.get("line"))
    if p is None or odds is None:
        return None
    if r.get("market") == "Spread" and (line is None or line == int(line)):
        return None
    if r.get("market") not in ("Moneyline", "Spread"):
        return None
    b = odds / 100 if odds > 0 else 100 / -odds
    return round(p * b - (1 - p), 6)


def adjusted_kelly(r: Mapping) -> tuple:
    """(value, basis): the release's recorded value, else a display-only uncalibrated 1/4 x Full Kelly shadow."""
    adj, full = _n(r.get("adjusted_kelly")), _n(r.get("full_kelly"))
    if adj is not None:
        cert = r.get("adjusted_kelly_certification") or "UNLABELLED"
        tag = "; not wager-authorized" if r.get("release_role") != "CHAMPION" else ""
        return adj, f"Release value ({cert}){tag}"
    if full is not None:
        return round(0.25 * full, 6), "Uncalibrated shadow (1/4 x Full Kelly, display only, release value unavailable)"
    return None, DASH


def short_rows(built: list[dict], positive: list[dict], pnl_current_to: Optional[str] = None) -> list[dict]:
    """The short sheet is a filter over the v1 rows: every positive-EV signal plus signals removed since the previous
    run. Nothing is re-scored; unavailable values show a dash (never zero).
    ``pnl_current_to``: the last weekly P&L summary cutoff (UTC), shown in Central time on every row."""
    from gambling.pipeline.nba_master import _current_to
    current_to = _current_to(pnl_current_to)
    keep = {_signal_key(r): r for r in positive}
    keep.update({_signal_key(r): dict(r, ev_signal_basis="REMOVED_SINCE_PREVIOUS")
                 for r in built if r["nfl_signal_status"] == "REMOVED"})
    out = []
    for r in built:
        k = _signal_key(r)
        if k not in keep:
            continue
        r = keep[k]
        t = (r.get("start_time_ct") or "")
        try:
            from datetime import datetime
            d = datetime.strptime(t, "%Y-%m-%d %I:%M %p CT")
            date, time = d.strftime("%m/%d"), d.strftime("%I:%M %p").lstrip("0")
        except ValueError:
            date, time = None, None
        line = _n(r.get("line"))
        mkt = "ML" if r["market"] == "Moneyline" else r["market"]
        sel = (r["selection"] if r["market"] == "Moneyline" else
               f"{r['selection']} {line:+g}" if r["market"] == "Spread" and line is not None else
               f"{r['selection']} {line:g}" if line is not None else r["selection"])
        adj, basis = adjusted_kelly(r)
        conditional = r.get("ev_basis") == "CONDITIONAL_DECISIVE"
        nfelo = baseline_ev(r)
        row = {"Date": date, "Game Time CT": time, "Matchup": f"{r['away']} @ {r['home']}",
               "Selection": sel + ("" if r["market"] != "Moneyline" else " ML"), "Market": r["market"],
               "Model": r["model_release_id"], "Model Role": (r.get("release_role") or "").title() or None,
               "Segment/Tier": f"{mkt} {r.get('original_tier') or 'NONE'}",
               "EV Basis": ("Removed since previous run" if r["ev_signal_basis"] == "REMOVED_SINCE_PREVIOUS" else
                            "Conditional on a decisive result (frozen)" if conditional else
                            "Native tier (frozen)" if r["ev_signal_basis"] == "ORIGINAL_MODEL" else
                            "Broad V3 calibrated (research)"),
               "EV": r.get("ev") if r["ev_signal_basis"] != "RESEARCH_BROAD_V3" else r.get("research_ev"),
               "nfelo EV": nfelo, "Actual Cash P&L": r.get("cash_pnl"),
               "Cash P&L per Bet": r.get("cash_pnl_per_bet"), "Historical Bet Count": r.get("cash_n_bets"),
               "P&L Current To": current_to,
               "Full Kelly": r.get("full_kelly"), "Adjusted Kelly": adj, "Adjusted Kelly Basis": basis,
               "Qualification": r.get("nfl_qualification"), "Bet Status": r.get("nfl_bet_status"),
               "Signal Status": r.get("nfl_signal_status"),
               "Look-back Cash P&L (research)": r.get("cash_retro_pnl"),
               "Look-back P&L per Bet (research)": r.get("cash_retro_pnl_per_bet"),
               "Look-back Bet Count (research)": r.get("cash_retro_n_bets"),
               "Stale-champion EV": r.get("nfl_comparison_ev"), "Stale-champion tier": r.get("nfl_comparison_tier"),
               "nfelo p(win)": r.get("nfl_baseline_p_win"), "nfelo status": r.get("nfl_baseline_status"),
               "nfelo EV Basis": (None if nfelo is None else "Provisional binary, tie unknown"
                                  if r["market"] == "Moneyline" else "Half-point spread"),
               "Contract ID": r.get("contract_id") or contract_id(r), "Odds": r.get("american_odds"),
               "Full Kelly Basis": r.get("full_kelly_basis"), "Release Adjusted Kelly": r.get("adjusted_kelly")}
        out.append({lab: (DASH if c._blank(row.get(lab)) else row[lab]) for lab in SHORT_LABELS})
    return out


_HTML = """<!doctype html><meta charset="utf-8"><title>NFL positive-EV signals</title>
<style>body{font:13px system-ui;margin:16px}table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:3px 6px}
th{cursor:pointer;background:#f3f3f3}#s{margin:8px 0}</style>
<h3>NFL Week __WEEK__ positive-EV signals (run __RUN__)</h3>
<div>Role <select id=role><option value="">All</option></select> Qualification <select id=qual><option value="">All</option></select>
<label><input type=checkbox id=newonly> confirmed-new only</label></div><div id=s></div><table id=t></table>
<script>const D=__DATA__,H=Object.keys(D[0]||{});let sortk=null,asc=true;
const el=i=>document.getElementById(i);
for(const [id,k] of [["role","Model Role"],["qual","Qualification"]])
 for(const v of [...new Set(D.map(r=>r[k]))].sort())el(id).add(new Option(v,v));
function num(v){const n=parseFloat(v);return isNaN(n)?null:n}
function draw(){let R=D.filter(r=>(!el("role").value||r["Model Role"]==el("role").value)&&
 (!el("qual").value||r["Qualification"]==el("qual").value)&&(!el("newonly").checked||r["Signal Status"]=="NEW"));
 if(sortk)R.sort((a,b)=>{let x=a[sortk],y=b[sortk];const nx=num(x),ny=num(y);if(nx!==null&&ny!==null){x=nx;y=ny}
 return (x>y?1:x<y?-1:0)*(asc?1:-1)});
 const active=R.filter(r=>r["Signal Status"]!=="REMOVED");
 const uniq=new Set(active.map(r=>r["Contract ID"])).size;
 const isConditional=r=>r["EV Basis"].startsWith("Conditional");
 const conditional=active.filter(isConditional).length;
 el("s").textContent=`${active.length} signals, ${uniq} unique contracts, ${conditional} conditional, ${R.length-active.length} removed`;
 for(const [name,flag] of [["conditional",true],["unconditional",false]]){
   const values=active.filter(r=>isConditional(r)===flag).map(r=>num(r.EV)).filter(n=>n!==null);
   if(values.length)el("s").textContent+=" | mean "+name+" EV "+(values.reduce((a,b)=>a+b,0)/values.length).toFixed(4);
 }
 el("t").innerHTML="<tr>"+H.map(h=>`<th data-k="${h}">${h}</th>`).join("")+"</tr>"+
 R.map(r=>"<tr>"+H.map(h=>`<td>${r[h]}</td>`).join("")+"</tr>").join("");
 document.querySelectorAll("th").forEach(t=>t.onclick=()=>{asc=sortk==t.dataset.k?!asc:true;sortk=t.dataset.k;draw()})}
["role","qual","newonly"].forEach(i=>el(i).onchange=draw);draw();</script>"""


def write_short_sheet(run_dir: Path, built: list[dict], positive: list[dict], info: Mapping,
                      pnl_current_to: Optional[str] = None) -> dict:
    rows = short_rows(built, positive, pnl_current_to)
    labels = SHORT_LABELS
    _write_csv(run_dir / "master_betsheet_pos_ev.csv", rows, labels)
    html = (_HTML.replace("__DATA__", json.dumps(rows).replace("</", "<\\/"))
            .replace("__WEEK__", str(info["week"])).replace("__RUN__", str(info["run_id"])))
    (run_dir / "master_betsheet_pos_ev.html").write_text(html, encoding="utf-8")
    note = write_xlsx(run_dir / "master_betsheet_pos_ev.xlsx", rows, rows, info, labels, labels)
    return {"rows": len(rows), "csv_sha256": _sha(run_dir / "master_betsheet_pos_ev.csv"),
            "html_sha256": _sha(run_dir / "master_betsheet_pos_ev.html"), "xlsx_note": note}


__all__ = ["build_v1", "write_v1", "short_rows", "write_short_sheet", "qualification", "signal_status"]
