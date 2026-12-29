"""Reconstruct only the feature histories needed for 2021-22 archived boards."""
from datetime import date, datetime, timedelta
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from threadpoolctl import threadpool_limits
import early_boards as e
from count_forward import HERE, local, records, table
from league_srs_clock import fit, end_report
from november_linkage import pin, write_once
from week_inputs import components
from week_source import SCRIPTS

REPORTS = "bd3b03e59d2bd7da735e182491fb6daed9e64b4857863d702d9edf07ac7e858d"
HISTORY = "6446e6e1942ce46d154112e002f69f4432c461ce4b35d1c6877947a4ea465212"
PRICES = "3de6861221d75a8a2d5782c7634648ec65b06a1ea52e2a779b9ab9b4d2a7ee8e"
SOURCE = "761bd9e1a345672f79edd2f150dc1aeca5b06b8c7ffcf633e29f0005ee337b3b"
NEW = "NHL_PRIOR_DATES_20261229T151121Z"


def near(rows,cap):
    last = max(g["date"] for g in rows)
    return [g for g in rows if g["game_type"]=="P" or g["date"]==last or
            datetime.fromisoformat(g["start_time_utc"])>=cap-timedelta(hours=48)]


def pending(rows,cap,ends):
    return {g["game_id"] for g in rows if ends[g["game_id"]]>cap}


def evaluate_side(game,side,history,prior,current,older,selected):
    team = game[side+"_abbr"]
    key = side+"_"
    if team not in prior:
        assert team=="SEA" and not game[key+"prior_season_srs"]
    else:
        assert abs(prior[team]-float(game[key+"prior_season_srs"]))<1e-8
    assert abs(current[team]-float(game[key+"pregame_srs"]))<1e-8
    assert abs(current[team]-older[team]-float(game[key+"srs_slope_7d"]))<1e-8
    assert abs(selected[team]-float(game[key+"model_srs"]))<1e-8
    team_games = []
    for g in history:
        for s,t in (("home","away"),("away","home")):
            if g[s+"_abbr"]==team:
                team_games.append((g["game_id"],int(g[s+"_goals"]),int(g[t+"_goals"])))
    assert len(team_games)==int(game[key+"games_before"])
    for n in (5,10):
        for j,m in enumerate(("gf","ga"),1):
            rate = np.mean([g[j] for g in team_games[-n:]])
            assert abs(rate-float(game[key+m+"_last"+str(n)]))<1e-8
    return team_games[-1][0]


def trace(root,dl):
    with ZipFile(dl/"NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip") as z:
        src = pin(z.read("scripts/rebuild_nhl.py"),SOURCE)
        assert b"Freeze regular-season ratings for playoffs" in src
        pin(z.read("nhl_validation/apply_dataset_conventions.py"),SCRIPTS["apply_dataset_conventions"])
    games,_ = e.v.history(root)
    e.v.verify_schedule(games)
    timeline = records(local(HERE/"early_boards_timeline.csv",HISTORY))
    prices = records(local(HERE/"early_boards_pairs.csv",PRICES))
    assert len(prices)==60 and all(p["replay"]=="BLOCKED" for p in prices)
    by = {g["game_id"]:g for g in games}
    previous = [g for g in games if g["season_end"]=="2021" and g["game_type"]=="R"]
    season = sorted((g for g in games if g["season_end"]=="2022"),key=lambda g:g["date"])
    assert len(previous)==868 and len(season)==1401
    groups = components(previous)
    assert len(set(groups.values()))==4
    prior = fit(previous,sorted(groups))
    teams = sorted(components(season))
    initial = np.array([prior.get(k,0.) for k in teams])
    assert set(teams)-set(groups)=={"SEA"}
    folders = [(root/"NHL_V13_SELECTION_CLOCK_20261229T140525Z",e.v.REPORTS),
               (root/e.CACHE/"ends",e.NEW_REPORTS),(root/NEW,REPORTS)]
    cache = {}
    for path,digest in folders:
        keys = e.check_folder(path,digest)
        assert not keys.intersection(cache)
        cache.update(dict.fromkeys(keys,path))
    refs = set()
    for y,ph in (("2021","R"),("2021","P"),("2022","R")):
        batch = [g for g in games if g["season_end"]==y and g["game_type"]==ph]
        last = max(g["date"] for g in batch)
        refs.update(g["game_id"] for g in batch if g["date"]==last)
    for r in timeline:
        refs.update(g["game_id"] for g in near([g for g in season if g["date"]<r["date"]],e.stamp(r["capture"])))
        refs.update([r["away_previous"],r["home_previous"]])
    assert all(i in refs for i,p in cache.items() if p.name==NEW)
    reports,ends = [],{}
    for i in sorted(refs):
        rep = end_report(cache[i],by[i])
        ends[i] = datetime.fromisoformat(rep["end_minute_utc"])+timedelta(minutes=1)
        reports.append({k:rep.get(k,"") for k in ("game_id","url","requested","received","sha256",
                                                  "start_utc","end_minute_utc")})
    out,clock = [],[]
    for day in sorted({r["date"] for r in timeline}):
        rows = [r for r in timeline if r["date"]==day]
        key, = set(r["capture"] for r in rows)
        cap = e.stamp(key)
        hist = [g for g in season if g["date"]<day]
        reg = [g for g in hist if g["game_type"]=="R"]
        window = near(hist,cap)
        late = pending(window,cap,ends)
        reg_late = {i for i in late if by[i]["game_type"]=="R"}
        for g in window:
            i = g["game_id"]
            clock.append(dict(date=day,capture=key,prior=i,prior_date=g["date"],phase=g["game_type"],
                              upper=ends[i].isoformat(),seconds=int((cap-ends[i]).total_seconds()),
                              pending=int(i in late)))
        assert all(ends[i]<cap for i in refs if by[i]["season_end"]=="2021")
        if by[rows[0]["game_id"]]["game_type"]=="P":
            assert len(reg)==1312 and all(ends[i]<cap for i in refs if by[i]["season_end"]=="2022"
                                          and by[i]["game_type"]=="R")
        full = fit(reg,teams,initial)
        cut = fit([g for g in reg if g["game_id"] not in reg_late],teams,initial)
        d = date.fromisoformat(day)-timedelta(days=7)
        old_day = max(g["date"] for g in hist if g["date"]<=d.isoformat())
        older = fit([g for g in reg if g["date"]<old_day],teams,initial)
        for r in rows:
            i = r["game_id"]
            g = by[i]
            early = g["game_type"]=="R" and 1<=int(g["analysis_week"])<=7
            assert early==(g["srs_input_regime"]=="previous_season")
            assert g["date"]==g["feature_cutoff_exclusive"]==day
            selected = dict(zip(teams,initial)) if early else full
            team_pending = set()
            for side in ("away","home"):
                j = evaluate_side(g,side,hist,prior,full,older,selected)
                assert j==r[side+"_previous"]
                if ends[j]>cap:
                    team_pending.add(j)
            assert int(r["both_ready"])==int(not team_pending)
            a,h = g["away_abbr"],g["home_abbr"]
            exact = sorted(p["market"] for p in prices if p["game_id"]==i and p["comparison"]=="EXACT")
            diff = (full[h]-full[a])-(cut[h]-cut[a])
            out.append(dict(game_id=i,date=day,capture=key,away=a,home=h,phase=g["game_type"],
                recorded_week=g["analysis_week"],regime=g["srs_input_regime"],slope_reference=old_day,
                prior_regular=len(reg),prior_playoff=len(hist)-len(reg),records_checked=len(window),
                league_pending=" ".join(sorted(late)),strength_pending=" ".join(sorted(reg_late)) if not early else "",
                team_pending=" ".join(sorted(team_pending)),strength_gap=selected[h]-selected[a],
                regular_gap_change=diff,model_gap_change=0 if early else diff,
                prior_components_equal=int(groups[a]==groups[h]) if early and a in groups and h in groups else "",
                complete=int(r["slate_size"]==r["covered"] and r["before_slate"]=="1"),
                feature_clock=int(not team_pending and (early or not reg_late)),
                all_previous_clear=int(not late and not team_pending),exact=" ".join(exact),
                issuance="UNVERIFIED",replay="BLOCKED"))
    return reports,clock,out


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    with threadpool_limits(limits=1):
        reports,clock,out = trace(Path.home()/"Documents/ChatGPT/Gambling/outputs",Path.home()/"Downloads")
    for k,rows in (("reports",reports),("clock",clock),("games",out)):
        write_once("earlier_league_"+k,table(rows))
