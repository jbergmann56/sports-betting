"""Season-by-season NHL adaptive totals replication under the frozen earlier-season protocol."""
from collections import defaultdict
from datetime import date, datetime
from math import log
from pathlib import Path
from statistics import mean
import json
import sys

import adaptive_v2 as shadow
from november_day0 import HERE
from november_linkage import pin, write_once
from count_forward import table

PROTOCOL = "9a37bc917d5391336a6b4865f14d4d2ae52dba3e793ecd90360642bed6ea1d2c"
ROLES = {2022:"OOS discovery",2023:"schema/specification selection",2024:"forward validation",
         2025:"frozen final test"}
SAMPLES = ("late_regular","early_regular","playoffs","whole")


def validate(master,schedule):
    official = [g for g in schedule if g["game_type"] in ("R","P") and 2021<=g["season"]<=2025]
    lookup = {str(g["game_id"]):g for g in official}
    assert len(master)==len(official)==len(lookup)==len({x["game_id"] for x in master})==6551
    years = defaultdict(list)
    for x in master:
        g = lookup[x["game_id"]]
        y = int(x["season_end"])
        assert g["game_state"]=="OFF" and y==g["season"] and x["game_type"]==g["game_type"]
        assert x["validation_role"]==("holdout_2025" if y==2025 else "development")
        assert (g["away_team_abbr"],g["home_team_abbr"])==(x["away_abbr"],x["home_abbr"])
        assert (g["away_score"],g["home_score"])==(int(x["away_goals"]),int(x["home_goals"]))
        assert int(x["total_goals"])==g["away_score"]+g["home_score"]
        assert (datetime.fromisoformat(g["game_time"]).date()-date.fromisoformat(x["date"])).days in (0,1)
        if x["game_type"]=="P":
            assert str(g["playoff_round"])==x["playoff_round"]
        years[y].append(x)
    for games in years.values():
        first = min(date.fromisoformat(x["date"]) for x in games)
        for x in games:
            w = int(x["analysis_week"])
            elapsed = (date.fromisoformat(x["date"])-first).days//7+1
            assert int(x["season_week"])==elapsed and (w>=90)==(x["game_type"]=="P")
            if x["source_week"]:
                assert x["week_origin"]=="recorded_source_week" and int(x["source_week"])==w
            elif x["game_type"]=="P":
                assert x["week_origin"]=="reconstructed_90_plus_official_round"
                assert w==90+int(x["playoff_round"])
            else:
                assert x["week_origin"]=="reconstructed_elapsed_season_week" and w==elapsed
    return years


def initialize(history,season):
    assert max(g["date"] for g in history)<min(g["date"] for g in season)
    assert not {x["game_id"] for x in history}&{x["game_id"] for x in season}
    return sum(int(x["total_goals"])>6.5 for x in history),len(history)


def forecast(w,first,prior,lower):
    # Earlier labels need no current results. Treat every active block as one cutoff.
    if w<=7:
        return prior,[]
    conflict = [g for g in lower if g["date"]>=first]
    if conflict:
        return None,conflict
    return (100*prior+sum(int(g["total_goals"])>6.5 for g in lower))/(100+len(lower)),[]


def season_rows(y,history,season,benchmark,archive):
    hits,n = initialize(history,season)
    prior = hits/n
    groups = defaultdict(list)
    for x in season:
        groups[int(x["analysis_week"])].append(x)
    rows,excluded,lower = [],[],[]
    for w,group in sorted(groups.items()):
        first,last = min(x["date"] for x in group),max(x["date"] for x in group)
        p,bad = forecast(w,first,prior,lower)
        phase = "playoffs" if w>=90 else ("early_regular" if w<=7 else "late_regular")
        for item in bad:
            excluded.append(dict(season=y,affected_block=w,start=first,affected_games=len(group),
                conflicting_game=item["game_id"],league_date=item["date"],input_block=item["analysis_week"],
                origin=item["week_origin"],same_date=int(item["date"]==first)))
        for x in group:
            gid = x["game_id"]
            if y>=2023:
                ref = benchmark[gid]
                assert (ref["date"],ref["analysis_week"],ref["week_origin"])==(x["date"],str(w),x["week_origin"])
                assert abs(float(ref["RateBenchmark_probability"])-prior)<5.01e-11
            if y==2025:
                assert p is not None and float(archive[gid]["adaptive_shadow_p_over_6_5"])==p
                assert float(archive[gid]["champion_p_over_6_5"])==prior
        if y==2025:
            p = float(archive[group[0]["game_id"]]["adaptive_shadow_p_over_6_5"])
        rows.append(dict(season=y,role=ROLES[y],evidence="V2_ARCHIVE" if y==2025 else "V1_RECONSTRUCTION",
            phase=phase,block=w,first=first,last=last,prior_year=y-1,prior_end=max(x["date"] for x in history),
            prior_games=n,prior_overs=hits,prior_p=prior,games=len(group),
            supplied=sum(bool(x["source_week"]) for x in group),
            earlier_inputs=len(lower) if w>=8 else 0,
            last_input=max(x["date"] for x in lower) if w>=8 else None,
            conflict_count=len(bad),status="BLOCKED_DATE_OVERLAP" if bad else "DATE_SCREENED",
            adaptive_p=p,overs=None if bad else sum(int(x["total_goals"])>6.5 for x in group),
            issuance="UNVERIFIED",replay="BLOCKED"))
        # Exclusion only affects evaluation. Later updates may use now-completed games.
        lower.extend(group)
    return rows,excluded


def measures(r,key):
    rate = r["overs"]/r["games"]
    p = r[key]
    assert 0<p<1
    return dict(probability=p,rate=rate,bias=p-rate,brier=rate*(1-p)**2+(1-rate)*p*p,
                loss=-rate*log(p)-(1-rate)*log(1-p))


def summarize(blocks):
    out = []
    for y in ROLES:
        for sample in SAMPLES:
            group = [r for r in blocks if r["season"]==y and (sample=="whole" or r["phase"]==sample)]
            valid = [r for r in group if r["status"]=="DATE_SCREENED"]
            assert len(valid)>1
            for weighting in ("games","blocks"):
                def wt(r):
                    return r["games"] if weighting=="games" else 1
                def avg(rows,fn):
                    return sum(wt(r)*fn(r) for r in rows)/sum(wt(r) for r in rows)
                def delta(row):
                    return measures(row,"adaptive_p")["loss"]-measures(row,"prior_p")["loss"]
                omitted = [avg([r for r in valid if r["block"]!=b["block"]],delta) for b in valid]
                item = dict(season=y,role=ROLES[y],sample=sample,weighting=weighting,
                    games=sum(r["games"] for r in valid),blocks=len(valid),excluded_blocks=len(group)-len(valid),
                    excluded_games=sum(r["games"] for r in group if r["status"]!="DATE_SCREENED"),
                    first=min(r["first"] for r in valid),last=max(r["last"] for r in valid),
                    rate=avg(valid,lambda r:r["overs"]/r["games"]))
                for k,label in (("prior_p","fixed"),("adaptive_p","adaptive")):
                    for field in ("probability","bias","brier","loss"):
                        item[label+"_"+field] = avg(valid,lambda r:measures(r,k)[field])
                item.update(delta=avg(valid,delta),omit_min=min(omitted),omit_max=max(omitted))
                out.append(item)
    return out


def balanced(results):
    out = []
    for scope,years in (("earlier",(2022,2023,2024)),("validation_and_test",(2024,2025)),
                        ("all",(2022,2023,2024,2025))):
        for sample in SAMPLES:
            for weighting in ("games","blocks"):
                rows = [x for x in results if x["season"] in years and x["weighting"]==weighting and x["sample"]==sample]
                assert len(rows)==len(years)
                out.append(dict(scope=scope,roles=" / ".join(ROLES[y] for y in years),seasons=len(years),
                    sample=sample,within_season=weighting,**{k:mean(x[k] for x in rows) for k in
                    ("rate","fixed_probability","adaptive_probability","fixed_bias","adaptive_bias",
                     "fixed_brier","adaptive_brier","fixed_loss","adaptive_loss","delta")}))
    return out


def price_context(root,years,schedule,blocks):
    from datetime import timedelta, timezone
    from league_srs_clock import end_report
    pin((HERE/"../../decisions/2026-12-29-nhl-adaptive-archive-protocol.md").read_bytes().replace(
        b"\r\n",b"\n"),"3aefbb5380e934a57149e6a218836a8dfa280cd743749f52965ecb2bbd9f3966")
    starts = {str(x["game_id"]):datetime.fromisoformat(x["game_time"]) for x in schedule
              if x["season"] in (2022,2023,2024,2025) and x["game_type"] in ("R","P")}
    folder = root/"NHL_ADAPTIVE_ARCHIVE_20261229T131617Z"
    ids = sorted(p.stem for p in folder.glob("*.json"))
    assert len(ids)==10
    pin(b"".join((folder/(gid+".json")).read_bytes() for gid in ids),
        "6ae55cf4d5a1458d4de805dd65205a5445c472442f6e73c89dda27f7b2897b4b")
    reports = {i:end_report(folder,dict(game_id=i,start_time_utc=starts[i].isoformat())) for i in ids}
    clocks = list(reports.values())
    reports.update(shadow.reports(root,starts))
    last = {}
    for y in (2023,2024,2025):
        gid = max((g["game_id"] for g in years[y-1]),key=starts.get)
        if y==2025:
            assert gid=="2023030417"
            reports[gid] = end_report(root/"NHL_V2_PRIOR_20261229T125830Z",
                                      dict(game_id=gid,start_time_utc=starts[gid].isoformat()))
        last[y] = datetime.fromisoformat(reports[gid]["end_minute_utc"])+timedelta(minutes=1)
    paired = shadow.saved("selected_game_boards.csv",shadow.original.BOARDS)
    sides = {(x["game_id"],x["side"]):x for x in paired if x["market"]=="Total"}
    assert len(paired)==1308 and len(sides)==436
    games = {x["game_id"]:x for group in years.values() for x in group}
    weekly = {(x["season"],x["block"]):x for x in blocks}
    ledger = []
    for gid in sorted({i for i,side in sides}):
        a,b = sides[gid,"O"],sides[gid,"U"]
        assert all(a[k] and a[k]==b[k] for k in ("season","league_date","away","home","cutoff_utc","game_start_utc",
            "capture_utc","response_sha256","original_url","book_event_id","book_start_ms","market_id","handicap"))
        assert all(a[k] and b[k] and a[k]!=b[k] for k in ("price_id","outcome_id"))
        g = games[gid]
        y,w = int(g["season_end"]),int(g["analysis_week"])
        assert (a["league_date"],a["away"],a["home"])==(g["date"],g["away_abbr"],g["home_abbr"])
        assert a["season"]==g["season_label"]
        stamp = datetime.strptime(a["capture_utc"],"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
        assert starts[gid]==datetime.fromisoformat(a["game_start_utc"])
        assert last[y]<stamp<min(starts[gid],datetime.fromisoformat(a["cutoff_utc"]),
                                 datetime.fromtimestamp(int(a["book_start_ms"])/1000,timezone.utc))
        t = weekly[y,w]
        needed = [x["game_id"] for x in years[y] if int(x["analysis_week"])<w] if w>=8 else []
        assert len(needed)==t["earlier_inputs"]
        close = shadow.timing(stamp,needed,starts,reports) if not t["conflict_count"] else []
        missing = sum(r["timing"]!="FINISHED" for r in close)
        same = float(a["handicap"])==6.5
        status = ("BLOCKED_DATE_OVERLAP" if t["conflict_count"] else "BLOCKED_HISTORY" if missing else
                  "REFERENCE_ONLY" if same else "DIFFERENT_LINE")
        keep = status=="REFERENCE_ONLY"
        prices = [float(shadow.num(x["american"])) for x in (a,b)]
        assert all(abs(p)>=100 for p in prices)
        left,right = map(shadow.implied,prices)
        ledger.append(dict(season=y,role=ROLES[y],game_id=gid,date=g["date"],block=w,capture=a["capture_utc"],
            response=a["response_sha256"],event=a["book_event_id"],market_id=a["market_id"],
            over_price_id=a["price_id"],under_price_id=b["price_id"],line=a["handicap"],
            prior_end_upper=last[y].isoformat(),recent=len(close) if not t["conflict_count"] else None,
            missing=missing if not t["conflict_count"] else None,status=status,
            market=left/(left+right) if keep else None,fixed=t["prior_p"] if keep else None,
            adaptive=t["adaptive_p"] if keep else None,y=int(int(g["total_goals"])>=7) if keep else None,
            issuance="UNVERIFIED",replay="BLOCKED"))
    assert len(ledger)==218 and len({x["response"] for x in ledger})==len({x["capture"] for x in ledger})==35
    return ledger,clocks


def relative(ledger):
    results = []
    for season in (2023,2024,2025):
        for scope in ("all","activated"):
            rows = [r for r in ledger if r["season"]==season and r["status"]=="REFERENCE_ONLY"
                    and (scope=="all" or r["block"]>=8)]
            captures = sorted({x["response"] for x in rows})
            assert len(rows)==len({x["game_id"] for x in rows}) and len(captures)>1
            for method in ("fixed","adaptive","market"):
                def loss(x,k):
                    return -log(x[k] if x["y"] else 1-x[k])
                def diff(x):
                    return loss(x,method)-loss(x,"market")
                omit = [mean(diff(x) for x in rows if x["response"]!=key) for key in captures]
                results.append(dict(season=season,scope=scope,method=method,games=len(rows),
                    first=min(x["date"] for x in rows),last=max(x["date"] for x in rows),
                    dates=len({x["date"] for x in rows}),responses=len(captures),
                    probability=mean(x[method] for x in rows),rate=mean(x["y"] for x in rows),
                    bias=mean(x[method]-x["y"] for x in rows),brier=mean((x[method]-x["y"])**2 for x in rows),
                    loss=mean(loss(x,method) for x in rows),delta=mean(map(diff,rows)),
                    equal_response_delta=mean(mean(diff(x) for x in rows if x["response"]==key) for key in captures),
                    omit_min=min(omit),omit_max=max(omit)))
    return results


def run(root,dl):
    if not __debug__:
        raise RuntimeError("Assertions required")
    pin((HERE/"../../decisions/2026-12-29-nhl-adaptive-earlier-protocol.md").read_bytes().replace(
        b"\r\n",b"\n"),PROTOCOL)
    shadow.original_rule(root)
    spec = json.loads(pin((root/"GAMBLING_PROJECT_SETTINGS_EXPORT_20261128/source_texts/14_NHL_TOTAL_MODEL_SPEC_V1.json").read_bytes(),
        "9e3bb0cbfaaf5605da5d1a7bf7758ae1b79e788259d107db2af9f0be1b582012"))
    assert {int(k):v for k,v in spec["validation_design"].items()}==ROLES
    master,schedule,v2,preds = shadow.original.archive(root,dl)
    train,test,_ = shadow.original.chronology(root,master,schedule)
    shadow.original.fields(v2,test,preds,shadow.original.distribution(train))
    years = validate(master,schedule)
    benchmark = {x["game_id"]:x for x in preds if x["track"]=="OU_outcome"}
    assert len(benchmark)==4198
    archive = {x["game_id"]:x for x in v2}
    blocks,conflicts = [],[]
    for y in ROLES:
        rows,bad = season_rows(y,years[y-1],years[y],benchmark,archive)
        blocks.extend(rows)
        conflicts.extend(bad)
    assert sum(x["games"] for x in blocks)==5599
    metrics = summarize(blocks)
    ledger,clocks = price_context(root,years,schedule,blocks)
    for name,data in (("blocks",blocks),("conflicts",conflicts),("metrics",metrics),("balanced",balanced(metrics)),
                      ("boards",ledger),("reports",clocks),("relative",relative(ledger))):
        write_once("adaptive_earlier_"+name,table(data))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
