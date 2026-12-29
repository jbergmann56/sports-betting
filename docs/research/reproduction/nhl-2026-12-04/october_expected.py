"""Check the dated ten-game total input only. No composite evaluation or selection."""
from collections import defaultdict
from pathlib import Path

import numpy as np
import count_forward as f
import original_v2_totals as old
import v13_selections as archive
from november_linkage import write_once

TIMING = "c67a153e506cbf5f981b290a4da64c6e108863c1c8254812651c765d931bf42d"
LINEAGE = "b3c2a0cbe1332c615724016070ec6b1f4ac6721f4723b8264bd5532e1745f59d"


def expected(home,away):
    """Each input contains (goals for, goals against) in earlier league games."""
    if min(len(home),len(away))<10:
        raise ValueError("Full ten-game inputs required for verification")
    hgf,hga = np.mean(home[-10:],axis=0)
    agf,aga = np.mean(away[-10:],axis=0)
    return (hgf+aga)/2+(agf+hga)/2


def audit(root,dl):
    official,_ = archive.history(root)
    archive.verify_schedule(official)
    _,_,_,predictions = old.archive(root,dl)
    prior = {r["game_id"]:r for r in predictions if r["track"]=="OU_outcome"}
    lineage = f.records(f.local(f.HERE/"short_history_lineage.csv",LINEAGE))
    phase = {r["game_id"]:r["phase"] for r in lineage}
    assert len(prior)==4198 and prior.keys()==phase.keys()
    master,unified,*_ = f.count.inputs(root)
    late = master[master.game_id.isin([int(i) for i in phase if phase[i]=="Week 8+ regular"])]
    feature = f.features(late).set_axis(late.game_id).raw10_env
    v15 = unified.set_index("game_id")
    history = defaultdict(list)
    verified = {}
    for g in sorted(official,key=lambda r:(r["date"],r["game_id"])):
        if int(g["season_end"])<2023 or g["game_type"]!="R":
            continue
        i = g["game_id"]
        x = prior[i]
        assert x["phase"]==phase[i] and x["date"]==g["date"]
        assert (x["home_abbr"],x["away_abbr"])==(g["home_abbr"],g["away_abbr"])
        teams = {s:history[g["season_end"],g[s+"_abbr"]] for s in ("home","away")}
        for s,rows in teams.items():
            assert len(rows)==int(x[s+"_games_before"])
            assert not rows or rows[-1][0]<g["date"]
        if x["phase"]=="Week 8+ regular":
            assert 8<=int(x["analysis_week"])<=28
            for s,rows in teams.items():
                assert rows[-1][0]==x[s+"_history_through"]
                pair = np.mean([r[1:] for r in rows[-10:]],axis=0)
                for j,k in enumerate(("gf","ga")):
                    assert abs(pair[j]-float(x[s+"_"+k+"_last10"]))<1e-8
                    assert abs(pair[j]-v15.at[int(i),s+"_pregame_"+k+"10"])<1e-8
            mean = expected(*[[r[1:] for r in teams[s][-10:]] for s in ("home","away")])
            assert abs(mean-feature.at[int(i)])<1e-8
            assert abs(mean-(float(x["attack_total"])+float(x["defense_total"]))/2)<1e-8
            verified[i] = dict(game_id=i,season=g["season_end"],date=g["date"],week=x["analysis_week"],
                               expected=round(mean,8),earlier_forecast=x["total_forecast"],
                               differs=int(abs(mean-float(x["total_forecast"]))>1e-7))
        for s,t in (("home","away"),("away","home")):
            teams[s].append((g["date"],int(g[s+"_goals"]),int(g[t+"_goals"])))
    assert len(verified)==len(late)==2958
    clocks = f.records(f.local(f.HERE/"opener_clocks.csv",TIMING))
    seen = set()
    snapshots = []
    for r in clocks:
        i = r["game_id"]
        if i not in verified:
            continue
        key = i,r["capture"],r["response"]
        assert key not in seen and verified[i]["date"]==r["date"]
        seen.add(key)
        assert not r["empty"] and r["issuance"]=="UNVERIFIED" and r["replay"]=="BLOCKED"
        snapshots.append(dict(game_id=i,date=r["date"],edition=r["edition"],capture=r["capture"],
                              response=r["response"],previous_results_complete=r["team_history_ready"],
                              issuance=r["issuance"],replay=r["replay"]))
    assert len(snapshots)==172 and len({r["game_id"] for r in snapshots})==163
    return list(verified.values()),snapshots


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    values, clocks = audit(Path.home()/"Documents/ChatGPT/Gambling/outputs",Path.home()/"Downloads")
    write_once("october_expected_inputs",f.table(values))
    write_once("october_expected_timing",f.table(clocks))
