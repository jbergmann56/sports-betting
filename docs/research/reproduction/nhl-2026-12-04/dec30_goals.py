"""Pregame-only Dec 30 totals directions. No grading or distribution assumption."""
from datetime import datetime as dt, timedelta, timezone
from decimal import Decimal as D
import json
from pathlib import Path
import re
import sys

from count_forward import HERE,local,records,table
import dec30_editions as prior
import momentum_editions as me
from november_linkage import write_once

PLAN = "7451304dcdf16f80fe6e1ff622beab62aa30ee21cf3f58a7e7e3219d7239cb1f"
GAMES = "d06e330f59e26a807602a26d2653f1daa2bd90d6fe6ba1ee1cf590c7475c919b"
MOMENTUM = [
    ("NHL_DEC30_MOMENTUM_20261230T081220Z","5579198a1c46b86d5d5e54d1a16bb42e35fa5e73a08126b7a97ceca518f8e972"),
    ("NHL_DEC30_MOMENTUM_20261230T081238Z","2bb8fccdb5b0beabe6b256c889715dea8e1ae48a7649702957a6ef9d9c8862e1"),
]
MODELS = ("day0","v15","week8")


def direction(diff):
    if diff is None:
        return "ABSENT"
    assert diff.is_finite()
    return "OVER" if diff>0 else "UNDER" if diff<0 else "TIE"


def check_goals(a,h,total,visible,tol):
    assert min(a,h,total)>0 and abs(a+h-total)<=tol
    if visible is not None:
        assert all(abs(x-D(y))<=D(".05") for x,y in zip((a,h),visible,strict=True))
    return "DISPLAYED" if visible is not None else "EMBEDDED_ONLY"


def native_side(r,k):
    w,p,l = (D(r[k+"_"+s]) for s in ("over","push","under"))
    assert min(w,p,l)>=0 and abs(w+p+l-1)<D("1e-10")
    assert (p>0)==(D(r["line"])%1==0)
    return direction(w-l),p


def project(pair,edition,home,a,h,total,shown,stamp):
    assert 0<home<1
    if total is None:
        assert a is None and h is None and shown is None
        status,delta,conflict = "ABSENT",None,None
    else:
        status = check_goals(a,h,total,shown,D(".01") if edition!="momentum" else me.TOL)
        delta = total-D(pair["line"])
        conflict = int((h-a)*(home-D(".5"))<0)
    row = dict(game_id=pair["id"],away=pair["away"],home=pair["home"],start_utc=pair["start_utc"],
               edition=edition,received=stamp,hours_before=prior.horizon(pair["start_utc"],stamp),
               visibility=status,p_home=home,away_goals=a,home_goals=h,expected_total=total,
               displayed_away=shown[0] if shown else None,displayed_home=shown[1] if shown else None,
               goal_favorite_conflict=conflict,line=pair["line"],distance=delta,direction=direction(delta))
    for k in MODELS:
        row[k],row[k+"_push"] = native_side(pair,k)
    return row


def momentum(root,folder,digest,pairs):
    meta = prior.sources(root,folder,digest,"momentum.html")
    assert meta["url"].split("?")[0]=="https://www.renenunez.dev/nhl/games"
    path = root/folder
    soup = me.BeautifulSoup((path/"momentum.html").read_bytes(),"html.parser")
    items = me.index(me.predictions(soup),lambda r:r["projection"]["game_id"])
    games = me.index(json.loads((path/"score.json").read_bytes())["games"],lambda g:str(g["id"]))
    cards = me.index(re.findall(me.CARD," ".join(soup.stripped_strings)),lambda c:(c[3],c[5]))
    assert set(items)==set(games)==set(pairs) and len(cards)==len(pairs)==5
    rows = []
    received = meta["received"]
    for key,pair in pairs.items():
        a,h = pair["away"],pair["home"]
        p = items[key]["projection"]
        card = cards[a,h]
        start = dt.fromisoformat(pair["start_utc"])
        assert card[0]==start.astimezone(timezone(timedelta(hours=-8))).strftime("%I:%M %p").lstrip("0")
        assert p["game_date"]==prior.native.DAY and p["model_version"]=="nhl-poisson-v2.2"
        assert p["missing_input_count"]==0 and dt.fromisoformat(p["as_of"])<=dt.fromisoformat(received)
        row = dict(game_id=key,away=a,home=h,start_utc=pair["start_utc"],p_away=D(card[4])/100,
                   p_home=D(card[6])/100,away_expected_goals=card[1],home_expected_goals=card[2])
        times = [dt.fromisoformat(meta[k]) for k in ("received","official_received")]
        display = me.verify_pregame(games[key],items[key],row,card,times)
        assert display==prior.binary(row["p_away"],row["p_home"])
        raw = prior.binary(p["away_win_prob"],p["home_win_prob"])
        assert abs(p["away_lambda"]+p["home_lambda"]-p["model_total"])<=me.TOL
        row.update(version=p["model_version"],as_of=p["as_of"],raw_home=raw,
                   pure_home=p["pure_home_win_prob"],market_status=me.classify(p),
                   raw_away_goals=p["away_lambda"],raw_home_goals=p["home_lambda"],
                   total=p["model_total"],pure_total=p["pure_model_total"])
        rows.append(row)
    return rows,meta


def agreement(group,model):
    available = [x for x in group if x["direction"]!="ABSENT"]
    usable = [x for x in available if "TIE" not in (x["direction"],x[model])]
    n = len(usable)
    return dict(games=len(group),available=len(available),absent=len(group)-len(available),
                ties=len(available)-n,compared=n,agree=sum(x[model]==x["direction"] for x in usable) if n else None,
                conflicts=sum(x["goal_favorite_conflict"] for x in available) if available else None,
                mean_distance=sum(x["distance"] for x in available)/len(available) if available else None)


def run(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-30-nhl-external-goals-protocol.md",PLAN)
    earlier = prior.run(root)
    ml = earlier["dec30_editions_games"]
    assert table(ml).encode()==local(HERE/"dec30_editions_games.csv",GAMES)
    pairs = me.index(records(local(HERE/"dec30_export_pairs.csv",prior.PAIRS)),lambda r:r["id"])
    home = me.index(ml,lambda r:r["game_id"])
    assert pairs.keys()==home.keys()
    estimates,logs = [],[]
    for label,folder,digest in prior.PC:
        info,items,games,extras,cards,scores = prior.pc.load_page(root,"30",folder,digest)
        for key,r in pairs.items():
            t = extras[key]["totals"]
            visible = scores.get((r["away"],r["home"]))
            shown = visible[1:3] if visible else None
            means = (t["expectedAwayGoals"],t["expectedHomeGoals"],t["expectedTotal"]) if t else (None,None,None)
            estimates.append(project(r,label,home[key][label],*means,shown,info["received"]))
    first = None
    for folder,digest in MOMENTUM:
        rows,meta = momentum(root,folder,digest,pairs)
        if first is None:
            first = rows
        else:
            assert dt.fromisoformat(logs[0]["received"])<dt.fromisoformat(meta["received"])
            assert first==rows
        logs.append(meta)
    for r in first:
        key = r["game_id"]
        home[key]["momentum"] = r["p_home"]
        shown = r["away_expected_goals"],r["home_expected_goals"]
        estimates.append(project(pairs[key],"momentum",r["p_home"],r["raw_away_goals"],
                                 r["raw_home_goals"],r["total"],shown,logs[0]["received"]))
    summary = []
    for label in ("pre","day","momentum"):
        group = [r for r in estimates if r["edition"]==label]
        assert len(group)==len({r["game_id"] for r in group})==5
        for visibility in ("ALL","DISPLAYED","EMBEDDED_ONLY"):
            part = [r for r in group if visibility=="ALL" or r["visibility"]==visibility]
            for k in MODELS:
                summary.append(dict(edition=label,scope=visibility,model=k,**agreement(part,k)))
    comparisons = [prior.compare(ml,"momentum",k) for k in prior.NAMES]
    return dict(dec30_goals_games=estimates,dec30_goals_agreement=summary,
                dec30_goals_moneyline=comparisons,dec30_goals_sources=logs,momentum_dec30_pregame=first)


if __name__=="__main__":
    for name,rows in run(Path(sys.argv[1])).items():
        if "--save" in sys.argv:
            write_once(name,table(rows))
        else:
            print(name,len(rows))
