"""Trace phase-sensitive historical inputs. No market scoring, selection or refitting."""
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
from statistics import mean
from zipfile import ZipFile
import sys

import numpy as np
from threadpoolctl import threadpool_limits

import week_source as w
from champion_registry_lineage import REGISTRY, MEMBERS
from league_srs_clock import fit

PHASE = "3f257b542fb2d45da3b3e0a237f79f38c7f7c992f8394c449f3aa64900cf78e8"
SIDES = ("away","home")
MARKETS = ("ML","PL","OU")


def components(games):
    # Isolate comparisons supported by an actual chain of regular-season opponents.
    adj = defaultdict(set)
    for r in games:
        a,h = r["away_abbr"],r["home_abbr"]
        adj[a].add(h)
        adj[h].add(a)
    left,groups = set(adj),{}
    while left:
        queue,seen = [min(left)],set()
        while queue:
            t = queue.pop()
            if t not in seen:
                seen.add(t)
                queue.extend(adj[t]-seen)
        left -= seen
        label = "|".join(sorted(seen))
        for team in seen:
            groups[team] = label
    return groups


def team_rates(games,team):
    gf,ga = [],[]
    for r in games:
        for key,opp in (SIDES,SIDES[::-1]):
            if r[key+"_abbr"]==team:
                gf.append(int(r[key+"_goals"]))
                ga.append(int(r[opp+"_goals"]))
    if not gf:
        return None
    return len(gf),mean(gf),mean(ga)


def side_inputs(r,key,prior,ratings,older,history,groups,stats):
    t = r[key+"_abbr"]
    recent = history[t][-10:]
    assert len(recent)==10 and recent[-1]["date"]==r[key+"_history_through"]<r["date"]
    assert len(history[t])==int(r[key+"_games_before"])
    _,gf,ga = team_rates(recent,t)
    prev = stats.get(t)
    assert (prev is None)==(t not in prior)==(not r[key+"_prior_season_srs"])
    if not prev:
        assert (r["game_id"],t)==("2021020333","SEA")
    early = int(r["analysis_week"])<=7
    selected = "prior" if early else "recent"
    slope = ratings[t]-older[t]
    expected = dict(pregame_srs=ratings[t],srs_slope_7d=slope,gf_last10=gf,ga_last10=ga,
                    prior_strength=prior.get(t,0.),strength=prior[t] if early else ratings[t],
                    slope=0 if early else slope,gf=prev[1] if early else gf,ga=prev[2] if early else ga)
    if prev:
        expected["prior_season_srs"] = prior[t]
    assert r[key+"_srs_source_season"]==str(int(r["season_end"])-int(early))
    assert r[key+"_model_srs"]==r[key+"_strength"]
    errors = [abs(float(r[key+"_"+field])-v) for field,v in expected.items()]
    assert max(errors)<1e-8,(r["game_id"],key,expected)
    return dict(game_id=r["game_id"],season_end=r["season_end"],date=r["date"],side=key,team=t,
                week=r["analysis_week"],elapsed=r["season_week"],original_source=selected,
                prior_component=groups.get(t,""),prior_games=prev[0] if prev else 0,
                prior_srs=prior.get(t,""),prior_gf=prev[1] if prev else "",prior_ga=prev[2] if prev else "",
                current_srs=ratings[t],slope_7d=slope,recent_gf=gf,recent_ga=ga,
                recent_ids="|".join(x["game_id"] for x in recent),through=recent[-1]["date"],
                max_error=max(errors))


def reconstruct(base,schedule,ids):
    regular = defaultdict(list)
    for s in schedule:
        if s["season"]==2020 and s["game_type"]=="R" and s["game_state"] in ("FINAL","OFF"):
            regular[2020].append({k+"_"+a:s[k+"_"+b] for k in SIDES
                                  for a,b in (("abbr","team_abbr"),("goals","score"))})
    for r in sorted(base,key=lambda r:(r["date"],r["game_id"])):
        if r["game_type"]=="R":
            regular[int(r["season_end"])].append(r)
    assert [len(regular[y]) for y in (2020,2021,2022)]==[1082,868,1312]
    detail = []
    for year in (2021,2022,2023):
        previous = regular[year-1]
        groups = components(previous)
        prior = fit(previous,sorted(groups))
        for label in set(groups.values()):
            assert abs(sum(prior[t] for t in label.split("|")))<1e-9
        stats = {t:team_rates(previous,t) for t in prior}
        teams = sorted(components(regular[year]))
        initial = np.array([prior.get(t,0.) for t in teams])
        targets = {r["date"] for r in regular[year] if r["game_id"] in ids}
        days = defaultdict(list)
        for r in regular[year]:
            if r["date"]<=max(targets):
                days[r["date"]].append(r)
        history,done,by_day = defaultdict(list),[],{}
        for day,batch in sorted(days.items()):
            when = date.fromisoformat(day)
            ratings = fit(done,teams,initial)
            for r in batch:
                if r["game_id"] not in ids:
                    continue
                old = max(k for k in by_day if k<=when-timedelta(days=7))
                for key in SIDES:
                    v = side_inputs(r,key,prior,ratings,by_day[old],history,groups,stats)
                    v.update(league_games_before=len(done),slope_reference=str(old))
                    detail.append(v)
            by_day[when] = ratings
            done.extend(batch)
            for r in batch:
                for k in SIDES:
                    history[r[k+"_abbr"]].append(r)
    assert Counter(r["game_id"] for r in detail)=={i:2 for i in ids}
    return detail


def eligible(r,m):
    if m=="ML":
        return r["ml_eligible"]=="1"
    if m=="PL":
        return r["pl_eligible"]=="1" and float(r["pl_away"])!=int(r["home_goal_margin"])
    assert m=="OU"
    return (r["over_roi_eligible"]==r["under_roi_eligible"]=="1"
            and float(r["total_line"])!=int(r["total_goals"]))


def cohorts(base,pred,registry,ids,warm):
    assert warm==1200
    assert len(pred)==len({(r["game_id"],r["track"]) for r in pred})==13604
    assert len(base)==len({r["game_id"] for r in base})==6551
    rows = []
    for year in range(2021,2026):
        past = [r for r in base if int(r["season_end"])<year]
        test = [r for r in base if int(r["season_end"])==year]
        assert not past or max(r["date"] for r in past)<min(r["date"] for r in test)
        assert all(int(r["base_fit_through_season"])==year-1 and
                   r["base_calibration_through_season"]==(str(year-1) if year>2021 else "") for r in test)
        for market in MARKETS:
            for track in (market+"_outcome",market+"_price"):
                def included(r):
                    return track.endswith("_outcome") or eligible(r,market)
                history = [r for r in past if included(r)]
                held = [r for r in test if included(r)]
                if year>=2023:
                    actual = {r["game_id"] for r in pred if r["track"]==track
                              and int(r["season_end"])==year and r["target"]!=""}
                    assert actual=={r["game_id"] for r in held},(year,track,len(actual),len(held))
                if year==2025:
                    for node in registry:
                        if node["track"]==track and node["level"]=="1":
                            assert sum(("Playoffs" if r["game_type"]=="P" else
                                        "Weeks 1-7" if r["early"]=="1" else "Week 8+ regular")
                                       ==node["segment"] for r in history)==int(node["oos_training_games"])
                count = lambda rs:sum(r["game_id"] in ids for r in rs)
                rows.append(dict(year=year,track=track,base_fit=warm+len(past),sensitive_fit=count(past),
                                 prior_fold_calibration=len(past),sensitive_calibration=count(past),
                                 base_targets=len(test),sensitive_targets=count(test),
                                 segment_fit=len(history) if year>=2023 else "",
                                 sensitive_segment_fit=count(history) if year>=2023 else "",
                                 segment_targets=len(held) if year>=2023 else "",
                                 sensitive_segment_targets=count(held) if year>=2023 else ""))
    return rows


def run(root,dl):
    if not __debug__:
        raise RuntimeError("Assertions required")
    master,schedule,_,pred = w.earlier.shadow.original.archive(root,dl)
    w.earlier.validate(master,schedule)
    with ZipFile(dl/"NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip") as z:
        for name,digest in w.SCRIPTS.items():
            w.pin(z.read("nhl_validation/"+name+".py"),digest)
        base = w.records(w.pin(z.read("outputs/nhl_segments_2025/NHL_BASE_OOS_PSEUDO_HISTORY_2021_2025.csv"),w.BASE))
        registry = w.records(w.pin(z.read(REGISTRY),MEMBERS[REGISTRY]))
    phase = w.saved("week_source_phase.csv",PHASE)
    ids = {r["game_id"] for r in phase}
    assert len(ids)==len(phase)==370
    source = {r["game_id"]:r for r in master}
    for r in base:
        g = source[r["game_id"]]
        assert all(g[k]==r[k] for k in ("date","away_abbr","home_abbr","season_end","analysis_week",
                                         "season_week","game_type","away_goals","home_goals"))
        assert (r["game_id"] in ids)==(r["game_type"]=="R" and
                (int(r["analysis_week"])<=7)!=(int(r["season_week"])<=7))
    warm = sum(g["season"]==2020 and g["game_type"] in ("R","P")
               and g["game_state"] in ("OFF","FINAL") for g in schedule)
    with threadpool_limits(limits=1):
        detail = reconstruct(base,schedule,ids)
    rows = cohorts(base,pred,registry,ids,warm)
    for r in detail:
        for k,v in r.items():
            if isinstance(v,(float,np.floating)):
                r[k] = f"{v:.8f}" if k!="max_error" else f"{v:.2g}"
    w.write_once("week_inputs_sides",w.table(detail))
    w.write_once("week_inputs_folds",w.table(rows))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
