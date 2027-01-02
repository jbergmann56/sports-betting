"""Check archived PL selection counts and physical overlap, without running a selection rule."""
from collections import Counter,defaultdict
from datetime import date,datetime
from decimal import Decimal
from itertools import product
from pathlib import Path
import json
import sqlite3
import sys

import archive_residual as ar
import market_coverage as market
import pl_cohort_lineage as pl
from slate_composition import HERE,local,csv_report,write_once,monday,clock

PLAN="9252f5f4656dfb461cc8659786af0d2fc49160d8f8c9be0f91fd98f952eed80b"
# NHL Model messages b949ca2e, 0ad394d5, ef30bdf1. Claims, never row labels.
YEARS=("2023","2024","2025")
V2=(49,40,21)
V3=(56,40,22)
AGREE=(21,10,4)
REPORTED=(44,50)
DB=Path("C:/Github/Sports-Betting/data/gambling.sqlite")


def registered():
    db=sqlite3.connect(DB.as_uri()+"?mode=ro",uri=True)
    try:
        db.execute("BEGIN")
        rows=db.execute("select r.release_id,r.registered_utc,r.artifact_status,s.effective_from_utc,"
                        "s.role,s.scoring_authority,s.wagering_authorized from model_releases r join "
                        "model_release_status s using(release_id) where r.release_id like 'NHL_PL_%' "
                        "order by r.release_id").fetchall()
        assert [(r[0],*r[4:]) for r in rows]==[("NHL_PL_DAY0_V1_20261025","CHAMPION",1,0),
                                                ("NHL_PL_V1","CHALLENGER",0,0)]
        artifacts=db.execute("select location,sha256,bytes from model_release_artifacts where "
                             "release_id=? order by location",(rows[0][0],)).fetchall()
        assert len(artifacts)==2
        for path,h,n in artifacts:
            raw=(HERE.parents[3]/path).read_bytes()
            assert len(raw)==n and ar.sha(raw)==h
            if path.endswith(".json"):
                d=json.loads(raw)
                assert d["wagering_authorized"] is False
        return rows
    finally:
        db.close()


def original_pairs(root):
    # Reconcile each of the selected and alternate boards to the actual response.
    groups=market.observed()
    wanted={(b["capture_utc"],b["response_sha256"],b["event_id"]):(b,p)
            for (gid,m),items in groups.items() if m=="PL" for b,p in items}
    assert len(wanted)==272
    found=set()
    for s in ar.pinned("summer_coupons_sources"):
        stamp,digest=s["capture_utc"],s["response_sha256"]
        raw=(root/s["cache_file"]).read_bytes()
        doc=ar.summer.body(raw,digest,s["cdx_digest"])
        cap=ar.summer.alt.utc(stamp)
        assert cap<datetime.fromisoformat(s["request_utc"])<=datetime.fromisoformat(s["retrieved_utc"])
        for e in (e for block in doc for e in block.get("events",[])):
            key=(stamp,digest,str(e["id"]))
            if key not in wanted:
                continue
            b,p=wanted[key]
            assert key not in found and cap<datetime.fromisoformat(b["cutoff_utc"])
            assert ar.summer.alt.teams(e)==(b["away"],b["home"])
            for q in ar.summer.alt.prices(e,cap)["Puck Line"]:
                prefix={"H":"","A":"other_"}[q["side"]]
                assert q["market_id"]==p["market_id"]
                for k in ("side","outcome_id","price_id","handicap","american"):
                    name=prefix+k if k!="side" else ("other" if prefix else "side")
                    if k=="american":
                        assert market.odds(q[k])==market.odds(p[name])
                    elif k=="handicap":
                        assert Decimal(q[k])==Decimal(p[name])
                    else:
                        assert q[k]==p[name]
            found.add(key)
    assert wanted.keys()==found
    return groups


def contract(r,p):
    assert p["side"]=="H" and p["other"]=="A"
    if not r["pl_away"]:
        return "NO_MASTER_PAIR"
    if Decimal(p["other_handicap"])!=Decimal(r["pl_away"]):
        return "OPPOSITE_HANDICAP"
    if (Decimal(r["pl_price_home"]),Decimal(r["pl_price_away"]))!=(
            market.odds(p["american"]),market.odds(p["other_american"])):
        return "DIFFERENT_PRICES"
    return "SAME_NUMBERS_ONLY"


def trace(home):
    x=pl.read(home/"Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip",pl.ARCHIVE,
              "outputs/nhl_rebuild_2025/NHL_DB_CLEAN_REBUILT_2025.csv",pl.MASTER)
    root=home/"Documents/ChatGPT/Gambling/outputs"
    y=pl.read(root/"NHL_RESEARCH_20261205_RECOVERED/NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip",
              pl.V3,"NHL_HISTORICAL_MARKET_MASTER_ML_DIRECT_V3.csv",pl.DIRECT)
    assert x.keys()==y.keys() and all(x[k]["analysis_week"]==y[k]["analysis_week"] for k in x)
    groups=original_pairs(root)
    games={g["game_id"]:g for slate in clock.index().values() for g in slate.values()}
    assert games.keys()=={k for k,r in y.items() if r["season_end"] in YEARS}
    assert len(games)==4198
    first={yr:min(date.fromisoformat(r["date"]) for r in y.values() if r["season_end"]==yr) for yr in YEARS}
    rows,editions=[],[]
    for gid,g in sorted(games.items()):
        r=y[gid]
        yr=r["season_end"]
        day=date.fromisoformat(r["date"])
        state=pl.compare(x[gid],r)
        assert state in ("PL_PRESENT","ML_ONLY","NEITHER")
        assert (r["date"],r["away_abbr"],r["home_abbr"])==(g["date"],g["away_abbr"],g["home_abbr"])
        assert datetime.fromisoformat(r["start_time_utc"])==datetime.fromisoformat(g["start_time_utc"])
        week=int(r["analysis_week"])
        assert week>=1
        elapsed=1+(day-first[yr]).days//7
        base=dict(game_id=gid,season_end=yr,role=r["validation_role"],day=r["date"],week=monday(day),
                  away=r["away_abbr"],home=r["home_abbr"],analysis_week=week,elapsed_week=elapsed,
                  state=state,pl_source=r["pl_source"],pl_snapshot=r["pl_snapshot"],
                  ml_book=r["ml_direct_selected_book"],ml_snapshot=r["ml_snapshot"])
        matches=[]
        for b,p in groups.get((gid,"PL"),[]):
            assert (b["away"],b["home"],b["date"])==(base["away"],base["home"],base["day"])
            assert datetime.fromisoformat(b["scheduled_utc"])==datetime.fromisoformat(g["start_time_utc"])
            status=contract(r,p)
            matches.append(status)
            editions.append(dict(**base,edition=b["edition"],capture=b["capture_utc"],cutoff=b["cutoff_utc"],
                event=b["event_id"],response_sha256=b["response_sha256"],market_id=p["market_id"],
                away_outcome_id=p["other_outcome_id"],home_outcome_id=p["outcome_id"],
                away_price_id=p["other_price_id"],home_price_id=p["price_id"],agreement=status,
                original_forecast="UNVERIFIED",replay="BLOCKED"))
        rows.append(dict(**base,captures=len(matches),same_line=int(any(
            m in ("DIFFERENT_PRICES","SAME_NUMBERS_ONLY") for m in matches)),
            same_prices=int("SAME_NUMBERS_ONLY" in matches)))
    assert len(editions)==272 and sum(bool(r["captures"]) for r in rows)==218
    return rows,editions


def summarize(rows):
    for label,key in (("all",None),("recorded","analysis_week"),("elapsed","elapsed_week")):
        for yr in YEARS:
            for state in ("PL_PRESENT","ML_ONLY","NEITHER"):
                part=[r for r in rows if r["season_end"]==yr and r["state"]==state and
                      (not key or r[key]<=7)]
                quoted=[r for r in part if r["captures"]]
                yield dict(window=label,season_end=yr,state=state,games=len(part),
                    weeks=len({r["week"] for r in part}),quoted_games=len(quoted),
                    quoted_weeks=len({r["week"] for r in quoted}),captures=sum(r["captures"] for r in quoted),
                    same_line=sum(r["same_line"] for r in quoted),same_terms=sum(r["same_prices"] for r in quoted))


def span(n,p,m):
    # Any n distinct games drawn from p retained and m ML-only rows.
    return max(0,n-m),min(p,n)


def joint(a,b,k,p,m,x,y):
    # k common games, x and y retained. Partition both unions by price source.
    # z common retained. The remaining k-z are common ML-only.
    if min(a,b,k,p,m,x,y)<0 or x>a or y>b or k>min(a,b):
        return range(0)
    low=max(0,x+y-p,k-(a-x),k-(b-y))
    high=min(x,y,k,m-(a-x)-(b-y)+k)
    return range(low,high+1)


def allocations(counts,caps,total):
    ranges=[range(lo,hi+1) for lo,hi in (span(n,*c) for n,c in zip(counts,caps,strict=True))]
    return [a for a in product(*ranges) if sum(a)==total]


def bounds(summary):
    rows=[]
    for label in ("recorded","elapsed"):
        cells={(r["season_end"],r["state"]):r for r in summary if r["window"]==label}
        caps=[(cells[y,"PL_PRESENT"]["games"],cells[y,"ML_ONLY"]["games"]) for y in YEARS]
        books=[(cells[y,"PL_PRESENT"]["quoted_games"],cells[y,"ML_ONLY"]["quoted_games"]) for y in YEARS]
        lines=[cells[y,"PL_PRESENT"]["same_line"] for y in YEARS]
        # The chat gives the season counts for the 35 agreements but not the one conflict.
        possible=defaultdict(set)
        for conflict in range(3):
            overlap=[n+int(conflict==i) for i,n in enumerate(AGREE)]
            assert sum(overlap)==36
            for xs,ys in product(allocations(V2,caps,REPORTED[0]),allocations(V3,caps,REPORTED[1])):
                ranges=[joint(a,b,k,p,m,x,y) for a,b,k,(p,m),x,y in zip(V2,V3,overlap,caps,xs,ys,strict=True)]
                for zs in product(*ranges):
                    for name,counts,obs in (("V2",V2,xs),("V3",V3,ys),("common",overlap,zs),
                            ("union",[a+b-k for a,b,k in zip(V2,V3,overlap)],
                             [x+y-z for x,y,z in zip(xs,ys,zs)])):
                        totals=[]
                        for year,n,s,(p,m),line in zip(YEARS,counts,obs,books,lines,strict=True):
                            vals=(n,s,n-s,min(p,s)+min(m,n-s),min(line,s))
                            possible[name,year].add(vals)
                            totals.append(vals)
                        possible[name,"all"].add(tuple(map(sum,zip(*totals))))
        assert len(possible)==16
        for (model,season),vals in sorted(possible.items()):
            n=V2 if model=="V2" else V3 if model=="V3" else None
            simple=[span(a,p,m) for a,(p,m) in zip(n,caps)] if n else []
            if simple:
                lo,hi=(tuple(map(sum,zip(*simple))) if season=="all" else simple[YEARS.index(season)])
            else:
                lo,hi="",""
            rows.append(dict(window=label,model=model,season_end=season,
                season_counts_only_min=lo,season_counts_only_max=hi,
                selections_min=min(v[0] for v in vals),selections_max=max(v[0] for v in vals),
                retained_min=min(v[1] for v in vals),retained_max=max(v[1] for v in vals),
                ml_only_min=min(v[2] for v in vals),ml_only_max=max(v[2] for v in vals),
                bovada_game_ceiling=max(v[3] for v in vals),same_line_ceiling=max(v[4] for v in vals),
                verified_membership="UNAVAILABLE"))
    return rows


def audit(home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-29-nhl-pl-cohort-protocol.md",PLAN)
    registered()
    rows,editions=trace(home)
    summary=list(summarize(rows))
    return dict(coverage=summary,editions=editions,bounds=bounds(summary))


if __name__=="__main__":
    for name,rows in audit(Path.home()).items():
        data=csv_report(rows)
        print(name,len(rows),ar.sha(data.encode()))
        if "--save" in sys.argv:
            write_once("pl_selection_"+name,data)
