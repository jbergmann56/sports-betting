"""Research-only bridge from shared QuoteSide inputs to the checksum-pinned NFL R2 runner.

R2 supports its archived 2026 Weeks 11/12 history only. Never use this bridge
as a live feature source or supply its rows to an authority-enabled assembler.
"""
from __future__ import annotations

import csv
import json
import math
import subprocess
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from gambling.core.quotes import SIDES, complete_board
from gambling.models.base import (BLOCKED, EVALUATED, NOT_EVALUATED_BY_MODEL,
    PASS, QUALIFIED, RESEARCH_POSITIVE_EV, ScoreRow, binary_probability_row)
from gambling.modeldata.nfl_recovery import ARCHIVE, SHA256, RUNS, RELEASES, digest, pins_for, verified_members
from gambling.scoring.sheet import assemble, mark_new_vs_previous

TEAMS = dict(zip(
    "ARI ATL BAL BUF CAR CHI CIN CLE DAL DEN DET GB HOU IND JAX KC LA LAC LV MIA MIN NE NO NYG NYJ PHI PIT SEA SF TB TEN WAS".split(),
    ("Arizona Cardinals|Atlanta Falcons|Baltimore Ravens|Buffalo Bills|Carolina Panthers|Chicago Bears|Cincinnati Bengals|Cleveland Browns|Dallas Cowboys|Denver Broncos|Detroit Lions|Green Bay Packers|Houston Texans|Indianapolis Colts|Jacksonville Jaguars|Kansas City Chiefs|Los Angeles Rams|Los Angeles Chargers|Las Vegas Raiders|Miami Dolphins|Minnesota Vikings|New England Patriots|New Orleans Saints|New York Giants|New York Jets|Philadelphia Eagles|Pittsburgh Steelers|Seattle Seahawks|San Francisco 49ers|Tampa Bay Buccaneers|Tennessee Titans|Washington Commanders").split("|")))
ALIASES = {**{v:k for k,v in TEAMS.items()}, **{k:k for k in TEAMS}}
CT = ZoneInfo("America/Chicago")
ACTION = {"PASS": PASS, "PRODUCTION_QUALIFIED": QUALIFIED,
          "RESEARCH_POSITIVE_EV": RESEARCH_POSITIVE_EV}
FIELDS = ("game_key","event_id","matchup","tip_ct","bet","market","side",
          "line","odds","model","bookmaker","book_quote_utc","source_url")

def ts(value):
    d = datetime.fromisoformat(value.replace("Z","+00:00"))
    if d.tzinfo is None:
        raise ValueError("Timestamp has no timezone")
    return d.astimezone(timezone.utc)

def number(v):
    if v in ("",None):
        return None
    n = float(v)
    if not math.isfinite(n):
        raise ValueError("Nonfinite number")
    return n

def normalize(quotes, week, cutoff_utc):
    """Complete capture board, reject ambiguous keys, block unsafe/incomplete games."""
    if week not in RUNS:
        raise ValueError("R2 history not certified beyond archived weeks 11/12")
    cutoff = ts(cutoff_utc)
    raw = list(quotes)
    if not raw or any(q.sport != "NFL" or q.market not in SIDES or q.side not in SIDES[q.market] for q in raw):
        raise ValueError("Expected ordinary NFL main-market quotes")
    if len({q.key for q in raw}) != len(raw) or len({q.quote_id for q in raw}) != len(raw):
        raise ValueError("Duplicate quote side or ID")
    quotes = complete_board(raw)
    if len({q.quote_id for q in quotes}) != len(quotes):
        raise ValueError("Duplicate completed quote ID")
    by_event = defaultdict(list)
    for q in quotes:
        by_event[q.event_id].append(q)
    ready, blocked = {}, {}
    for eid, group in by_event.items():
        try:
            first = group[0]
            away, home = ALIASES[first.away], ALIASES[first.home]
            if away == home or len(group) != 6:
                raise ValueError("Invalid matchup or market coverage")
            start = ts(first.start_utc)
            date = start.astimezone(CT).date().isoformat()
            lo, hi = ("2026-11-19","2026-11-23") if week == 11 else ("2026-11-26","2026-11-30")
            if cutoff >= start:
                raise ValueError("Cutoff is at or after game start")
            if not lo <= date <= hi:
                raise ValueError("Game outside R2 archived week window")
            by_side = {(q.market,q.side):q for q in group}
            if any(not q.offered or q.bookmaker != "Bovada" for q in group):
                raise ValueError("Incomplete offered Bovada market")
            for q in group:
                if (ALIASES[q.away],ALIASES[q.home],ts(q.start_utc)) != (away,home,start):
                    raise ValueError("Inconsistent matchup metadata")
                if not ts(q.quote_as_of_utc) <= cutoff or ts(q.quote_as_of_utc) >= start:
                    raise ValueError("Quote is post-start or after cutoff")
                if number(q.american_odds) is None or abs(q.american_odds) < 100:
                    raise ValueError("Invalid American odds")
                sel = away if q.side == "Away" else home if q.side == "Home" else q.side
                if q.selection and ALIASES.get(q.selection,q.selection) != sel:
                    raise ValueError("Selection/side mismatch")
                if q.market == "Moneyline":
                    if q.line is not None:
                        raise ValueError("Unexpected moneyline handicap")
                elif number(q.line) is None:
                    raise ValueError("Missing handicap")
            if abs(by_side["Spread","Away"].line + by_side["Spread","Home"].line) > 1e-9:
                raise ValueError("Nonmirrored spread")
            if abs(by_side["Total","Over"].line - by_side["Total","Under"].line) > 1e-9:
                raise ValueError("Nonmirrored total")
            for q in group:
                sel = away if q.side == "Away" else home if q.side == "Home" else q.side
                bet = (f"{sel} ML" if q.market == "Moneyline" else
                       f"{sel} {q.line:+g}" if q.market == "Spread" else f"{sel} {q.line:g}")
                r = dict(game_key=f"NFL:BOVADA:{eid}",event_id=str(eid),matchup=f"{away} @ {home}",
                    tip_ct=start.astimezone(CT).strftime("%Y-%m-%d %H:%M CT"),bet=bet,
                    market=q.market,side=q.side,line=q.line,odds=q.american_odds,
                    model="CHAMPION",bookmaker=q.bookmaker,book_quote_utc=q.quote_as_of_utc,source_url=q.source)
                ready[q.quote_id] = r
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            blocked[eid] = str(exc)
    return quotes, ready, blocked

def _key(r):
    return (str(r["event_id"]),r["market"],r["bet"],number(r["line"]),number(r["odds"]))

def _adapt(quotes, ready, blocked, ledger):
    index = {}
    for r in ledger:
        key = (_key(r),r["role"])
        if key in index or r["authorization"] != "NOT_CERTIFIED":
            raise ValueError("Duplicate or nonresearch candidate row")
        index[key] = r
    roles = ("CHAMPION","CHALLENGER")
    expected = {(_key(r),role) for r in ready.values() for role in roles}
    if set(index) != expected:
        raise ValueError("Recovery ledger coverage or quoted price mismatch")
    scores = []
    for q in quotes:
        for role, release in zip(roles, RELEASES):
            common = dict(recorded_role=role,
                          adjusted_kelly_null_reason="UNAVAILABLE_JOINT_SCENARIOS_AND_EXPOSURE")
            if q.event_id in blocked:
                scores.append(ScoreRow(release,q.quote_id,BLOCKED,
                                       reason=blocked[q.event_id],**common))
                continue
            r = index[_key(ready[q.quote_id]),role]
            p = number(r["conditional_p"])
            if r["status"] == "NO_ORIGINAL_RULE_RECORD":
                if p is not None or r["tier"] or r["source_action"]:
                    raise ValueError("Unexpected unevaluated row fields")
                scores.append(ScoreRow(release,q.quote_id,NOT_EVALUATED_BY_MODEL,
                                       reason=r["status"],**common))
                continue
            common.update(original_tier=r["tier"] or None, model_signal=r["segment"] or None,
                model_action=r["source_action"],action_class=ACTION[r["source_action"]],
                legacy_ev=number(r["conditional_ev"]),legacy_full_kelly=number(r["full_kelly"]))
            if p is None:
                scores.append(ScoreRow(release,q.quote_id,EVALUATED,reason=r["status"],**common))
            else:
                # NFL ties refund, including moneyline. Never use R2 research push proxies.
                scores.append(binary_probability_row(release_id=release,quote_id=q.quote_id,
                    p_win=p,push_possible=number(r["p_push"]) != 0,**common))
    # Explicitly WITHHOLD the registry authority: R2 is not a certified live adapter.
    rows = mark_new_vs_previous(assemble(quotes,scores,None,releases=RELEASES),None)
    if any(r["status"] == "PRODUCTION_QUALIFIED" or r["release_wager_authorized"] for r in rows):
        raise AssertionError("Research bridge cannot authorize production")
    return rows

def run_capture_research(store, quotes, week, cutoff_utc, workdir):
    """Score a timestamped capture with pinned R2 inputs, in a fresh workspace.

    Returns shared-contract rows, raw candidate evidence in workdir, and gate report.
    No model_scores writes, no release changes, no research push proxy pricing.
    """
    quotes, ready, blocked = normalize(quotes,week,cutoff_utc)
    workdir = Path(workdir).resolve()
    workdir.mkdir(parents=True,exist_ok=False)
    ledger = []
    if ready:
        run_id = RUNS[week]
        members = verified_members(store.read_source(SHA256))
        desired = pins_for(week,members)
        actual = {p:(role,sha) for p,role,sha,_ in store.run_inputs(run_id)}
        if actual != desired:
            raise ValueError("R2 source pin mismatch")
        store.materialize_run(run_id,workdir)
        for path,(_,sha) in desired.items():
            if digest((workdir/path).read_bytes()) != sha:
                raise ValueError("Materialized source hash mismatch")
        quote_path = workdir/"capture_normalized.csv"
        with quote_path.open("w",newline="",encoding="utf-8") as f:
            w = csv.DictWriter(f,fieldnames=FIELDS)
            w.writeheader()
            w.writerows(ready.values())
        cmd = [sys.executable,"nfl_run_betsheet.py","--quotes",quote_path.name,
            "--history","inputs/history.csv","--runner","frozen/nfl_score_week11.py",
            "--models","inputs/models.json","--output","output","--season","2026",
            "--week",str(week),"--segment-archive","inputs/segment_archive.zip"]
        result = subprocess.run(cmd,cwd=workdir,capture_output=True,text=True,timeout=120)
        (workdir/"run.log").write_text(result.stdout+"\n"+result.stderr,encoding="utf-8")
        result.check_returncode()
        with (workdir/"output"/"ledger.csv").open(newline="",encoding="utf-8") as f:
            ledger = list(csv.DictReader(f))
    rows = _adapt(quotes,ready,blocked,ledger)
    report = dict(status="RESEARCH_ONLY_NOT_CERTIFIED",archive_sha256=SHA256,
        season=2026,week=week,cutoff_utc=cutoff_utc,quotes=len(quotes),
        eligible_quotes=len(ready),blocked_games=blocked,model_rows=len(rows),
        production_authorized=False,feature_freshness="UNCERTIFIED_R2_ARCHIVED_HISTORY")
    with (workdir/"shared_sheet.csv").open("w",newline="",encoding="utf-8") as f:
        w = csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (workdir/"bridge_report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    return rows, report
