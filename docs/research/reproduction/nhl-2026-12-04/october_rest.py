"""Verify original pregame team inputs without classifying any segment."""
from collections import defaultdict
from datetime import date
from pathlib import Path
from zipfile import ZipFile

import original_v2_totals as original
import v13_selections as archive
import week_source as w
from october_expected import TIMING
from count_forward import HERE, local

SIDES = ("away","home")


def inputs(history, day):
    if not history:
        return dict(history_through="",games_before=0,wins_before=0,win_pct_before="",
                    days_since_game="",back_to_back="",gf_last10="",ga_last10="",
                    gf_last5="",ga_last5="",rest=3,b2b=0)
    delta = (date.fromisoformat(day)-date.fromisoformat(history[-1][0])).days
    if delta<1:
        raise ValueError("History must precede the league date")
    won = sum(a>b for _,_,a,b in history)
    result = dict(history_through=history[-1][0],games_before=len(history),wins_before=won,
                  win_pct_before=won/len(history),days_since_game=delta,back_to_back=int(delta==1),
                  rest=min(5,delta),b2b=int(delta==1))
    for n in (5,10):
        past = history[-n:]
        for j,field in enumerate(("gf","ga"),2):
            result[field+"_last"+str(n)] = sum(x[j] for x in past)/len(past)
    return result


def check(r,side,features,transformed):
    for k,v in features.items():
        if not transformed and k in ("rest","b2b"):
            continue
        x = r[side+"_"+k]
        ok = x==v if isinstance(v,str) else x!="" and abs(float(x)-v)<1e-8
        assert ok,(r["game_id"],side,k,x,v)


def trace(games,master,base,preds):
    earlier = {r["game_id"]:r for r in master}
    original_rows = {r["game_id"]:r for r in base}
    forecast = {r["game_id"]:r for r in preds if r["track"]=="PL_outcome"}
    assert len(earlier)==len(original_rows)==len(games)==6551 and len(forecast)==4198
    history = defaultdict(list)
    out = {}
    for g in sorted(games,key=lambda r:(r["date"],r["game_id"])):
        if g["game_type"]!="R":
            continue
        i,year,day = g["game_id"],int(g["season_end"]),g["date"]
        b = original_rows[i]
        for r in [earlier[i],b]+([forecast[i]] if year>=2023 else []):
            assert all(r[k]==g[k] for k in ("date","season_end","away_abbr","home_abbr","analysis_week"))
            assert r["feature_cutoff_exclusive"]==day
        early = 1<=int(g["analysis_week"])<=7
        assert early==(b["early"]=="1")
        for side,opp in (SIDES,SIDES[::-1]):
            team = g[side+"_abbr"]
            past = history[year,team]
            if early:
                values = inputs(past,day)
                for r in (g,earlier[i],b):
                    check(r,side,values,r is b)
                if year>=2023:
                    check(forecast[i],side,values,True)
                status = "EMPTY" if not past else "SHORT" if len(past)<10 else "FULL"
                out[i,side] = dict(game_id=i,season_end=year,date=day,analysis_week=g["analysis_week"],
                    side=side,team=team,previous=past[-1][1] if past else "",status=status,
                    games=len(past),days=values["days_since_game"],raw_b2b=values["back_to_back"],
                    base_rest=values["rest"],base_b2b=values["b2b"],win_rate=values["win_pct_before"],
                    recent_ids="|".join(x[1] for x in past[-10:]),
                    raw_net10=values["gf_last10"]-values["ga_last10"] if past else "",
                    prior_missing=int(g[side+"_prior_season_srs"]==""),
                    track="PL_outcome" if year>=2023 else "base_only")
            past.append((day,i,int(g[side+"_goals"]),int(g[opp+"_goals"])))
    assert len(out)==3936
    return out


def snapshots(rows,clocks):
    out = []
    for c in clocks:
        i = c["game_id"]
        if (i,"home") not in rows:
            continue
        assert c["issuance"]=="UNVERIFIED" and c["replay"]=="BLOCKED"
        for side in SIDES:
            r = rows[i,side]
            assert c[side+"_previous"]==r["previous"] and c["date"]==r["date"]
            assert (side in c["empty"].split())==(r["status"]=="EMPTY")
            state = "PENDING" if side in c["pending"].split() else r["status"]
            out.append(dict(game_id=i,edition=c["edition"],capture=c["capture"],response=c["response"],
                            side=side,previous=r["previous"],available_history=state,
                            issuance=c["issuance"],replay=c["replay"]))
    assert len(out)==158
    return out


def run(root,dl):
    if not __debug__:
        raise RuntimeError("Assertions required")
    games,_ = archive.history(root)
    archive.verify_schedule(games)
    m,_,_,p = original.archive(root,dl)
    with ZipFile(dl/"NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip") as z:
        src = w.pin(z.read("nhl_validation/model_nhl.py"),w.SCRIPTS["model_nhl"])
        assert b"_days_since_game'].fillna(3).clip(1,5)" in src and b"_back_to_back'].fillna(False)" in src
        base = w.records(w.pin(z.read("outputs/nhl_segments_2025/NHL_BASE_OOS_PSEUDO_HISTORY_2021_2025.csv"),w.BASE))
    rows = trace(games,m,base,p)
    clocks = snapshots(rows,w.records(local(HERE/"opener_clocks.csv",TIMING)))
    w.write_once("october_rest_inputs",w.table(list(rows.values())))
    w.write_once("october_rest_clocks",w.table(clocks))


if __name__=="__main__":
    run(Path.home()/"Documents/ChatGPT/Gambling/outputs",Path.home()/"Downloads")
