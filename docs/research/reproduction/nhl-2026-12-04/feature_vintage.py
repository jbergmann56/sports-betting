"""Independent input verification. No executable archive imports, odds, model probabilities or grading."""
from collections import Counter, defaultdict
from datetime import date, timedelta
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from statistics import mean
import sys
from zipfile import ZipFile

import numpy as np

import oct27_authority as rollout
import oct28_seasonal as seasonal
import october_cohort as cohort
from october_cohort import read_csv, render
from november_linkage import pin, write_once

HERE = Path(__file__).resolve().parent
PROTOCOL = "153c7877c89f1e6450bf43bc28a5054e9397ed1ce979b7bb7e792e55d8749f91"
CACHE = "NHL_FEATURE_VINTAGE_20261229T192127Z"
RECEIPTS = "15f85affe2ee8d72d8d14536e9ed505c640a80347d143f9fdcc356d78b3e6552"
D27, D28, D29, LAST = "2026-10-27", "2026-10-28", "2026-10-29", "2026-11-19"
HIST = "NHL_2026_27_COMPLETE_346_GAMES_THROUGH_NOV18.csv"
FEAT = "NHL_2026_27_PRE_GAME_346_PLUS_NOV19_FEATURES.csv"
SIDES = ("away","home")
day = date.fromisoformat


def digest(b):
    return sha256(b).hexdigest()


def key(r):
    return r["date"],r["away"],r["home"]


def by_game(rows):
    out = {key(r):r for r in rows}
    if not out or len(out)!=len(rows):
        raise ValueError("empty or ambiguous matchup")
    return out


def archive(data, downloads):
    binary = (data/"nhl_inline/v11/NHL_BETSHEET_AUTHORITY_V11.zip").read_bytes()
    with ZipFile(BytesIO(pin(binary,"9a07e822a91341d8a4f48825e48bba278ca67a7af401f8a69953f88c35ef879a"))) as z:
        def take(name,h):
            b = pin(z.read("NHL_BETSHEET_AUTHORITY_V11/source_archives/"+name+".zip"),h)
            with ZipFile(BytesIO(b)) as package:
                d = {n:package.read(n) for n in package.namelist()}
                assert len(d)==len(package.namelist())
                return d
        v = take("NHL_PHASE1_2_V15_RESEARCH_REPRO_20261119","2ef0676a730092d2841752040a63581fce8cab1f49139b6b54b8ec5cc7f85e2b")
        w = take("NHL_WEEK8_NOV19_REPRODUCIBILITY","dbc3f406002b335263827f31a8d2152bdf55b9b1302b3664518c20c9ae2c4464")
    for k in (HIST,FEAT):
        assert w[k]==v[k]
    with ZipFile(BytesIO(pin((downloads/"NHL_MODEL_CURRENT_AUTHORITATIVE.zip").read_bytes(),
            "4e0861ff5003608f8373d7b1ae8f3c26dbea2ef587dfb3f0814733dca4735255"))) as z:
        raw = pin(z.read("nhl_validation/data/raw/modern_nhl_schedule.json"),
                  "79ddbe13affd746bb33044494258bcd51a80018c38f933072cca6338daa260e8")
    return v,w,json.loads(raw)


def league(root):
    folder = root/CACHE
    meta = json.loads(pin((folder/"receipts.json").read_bytes(),RECEIPTS))
    fixtures, sources, dates, ids = {},[],set(),set()
    for start,r in sorted(meta.items()):
        assert r["status"]==200 and r["url"]=="https://api-web.nhle.com/v1/schedule/"+start
        week = json.loads(pin((folder/(start+".json")).read_bytes(),r["sha256"]))["gameWeek"]
        assert len(week)==7
        sources.append(dict(start=start,**r))
        for i,d in enumerate(week):
            stamp = d["date"]
            assert day(stamp)==day(start)+timedelta(days=i) and stamp not in dates
            dates.add(stamp)
            if stamp>LAST:
                continue
            for g in d["games"]:
                assert g["gameType"]==2 and g["id"] not in ids
                ids.add(g["id"])
                k = (stamp,*(g[s+"Team"]["abbrev"] for s in SIDES))
                assert k not in fixtures
                fixtures[k] = g
    assert len(meta)==8 and len(dates)==56 and min(dates)=="2026-09-29"
    assert len(ids)==len(fixtures)==358 and len({k[0] for k in fixtures})==52
    return fixtures,sources


def schedule_check(fixtures,results,features):
    if fixtures.keys()!=features.keys() or results.keys()!={k for k in fixtures if k[0]<LAST}:
        raise ValueError("slate keys differ")
    ledger = []
    for k,g in sorted(fixtures.items()):
        f = features[k]
        if k[0]<LAST:
            r = results[k]
            assert g["gameState"] in ("OFF","FINAL")
            assert g["gameOutcome"]["lastPeriodType"]==r["outcome"]==f["outcome"]
            for side in SIDES:
                assert g[side+"Team"]["score"]==int(r[side+"_goals"])==float(f[side+"_goals"])
            assert not f["event_id"] and r["source"]==f["source"]
            if "/gamecenter/" in r["source"]:
                assert "/"+str(g["id"])+"/" in r["source"]
        else:
            assert not any(f[n] for n in ("away_goals","home_goals","outcome"))
        ledger.append(dict(game_id=g["id"],date=k[0],away=k[1],home=k[2],start=g["startTimeUTC"],
                           final_check=f["outcome"] or "EXCLUDED_FORECAST_DATE",
                           source="archive" if k[0]<D29 else "transcription" if k[0]<LAST else "forecast",
                           league_id_link="DATE_ORDERED_TEAMS"))
    return ledger


def vintages(files,inner,w,results,fixtures,downloads,recovered):
    original = json.loads(inner.read("sources/ORIGINAL_SCORING_MANIFEST.json"))
    receipt = json.loads(files["PRE_GAME_RESEARCH_RECEIPT.json"])
    inputs = json.loads(files["SCORING_MANIFEST.json"])["input_sha256"]
    summary = json.loads(w["NHL_NOV19_WEEK8_SOURCE_AND_MODEL_AUDIT.json"])
    raw = pin(files["CURRENT_SEASON_RESULTS_THROUGH_OCT27.csv"],inputs["results_history"])
    assert len(read_csv(raw))==198
    prior = raw.splitlines(keepends=True)
    h25 = pin(b"".join(prior[:185]).replace(b"\r\n",b"\n"),original["history_sha256"])
    h26 = pin(b"".join(prior[:188]).replace(b"\r\n",b"\n"),receipt["prior_results_sha256"])
    with ZipFile(downloads/rollout.PACKAGE) as outer, rollout.archive(outer,rollout.ROLLOUT,
             "c6fadc43611f616b348b8e03983606901cca043d66277f045c00da50ba978e91") as early:
        name, = [n for n in early.namelist() if n.endswith("V15_HISTORY_THROUGH_2026_10_25.csv")]
        assert h25==early.read(name)
    add = []
    for k in sorted((k for k in results if k[0]==D28),key=lambda k:fixtures[k]["id"]):
        r = results[k]
        a,h = int(r["away_goals"]),int(r["home_goals"])
        add.append(dict(r,total_goals=a+h,home_goal_margin=h-a))
    assert len(add)==4 and list(add[0])==list(read_csv(raw)[0])
    h28 = pin(raw+render(add).split("\n",1)[1].replace("\n","\r\n").encode(),summary["archive_csv_sha256"])
    assert len(read_csv(h28))==summary["source_archive_games"]==202
    check = by_game(read_csv(h28))
    assert set(check)=={k for k in results if k[0]<D29}
    for k,r in check.items():
        assert all(r[n]==s for n,s in results[k].items())
        a,h = int(r["away_goals"]),int(r["home_goals"])
        assert int(r["total_goals"])==a+h and int(r["home_goal_margin"])==h-a
    tail = pin(w["nhl_2026_27_reconciled_oct29_nov18_scores_input.txt"],summary["source_sha256"])
    other = {}
    for line in tail.decode().splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        d,a,x,h,y,end = line.split()
        k = ("2026-"+d,a,h)
        assert k not in other and k[0]>=D29
        other[k] = (x,y,end)
    assert len(other)==summary["source_new_games"]==144 and set(other)|set(check)==set(results)
    assert all(tuple(results[k][n] for n in ("away_goals","home_goals","outcome"))==v for k,v in other.items())
    recovered.update({"CURRENT_SEASON_RESULTS_THROUGH_OCT"+str(i)+".csv":b
                      for i,b in enumerate((h25,h26,raw,h28),25)})
    return [dict(last_date=max(r["date"] for r in read_csv(b)),games=len(read_csv(b)),size=len(b),
                 sha256=digest(b),source=source) for b,source in (
                 (h25,"Oct27 original manifest and rollout"),(h26,"Oct28 prior receipt"),
                 (raw,"Oct28 score manifest"),(h28,"Nov19 Week8 source audit"))]


def prior_ratings(modern):
    games = [g for g in modern if g["season"]==2026 and g["game_type"]=="R" and g["game_state"] in ("OFF","FINAL")]
    assert len(games)==len({g["game_id"] for g in games})==1312
    teams = sorted({g[s+"_team_abbr"] for s in SIDES for g in games})
    assert len(teams)==32
    a = np.zeros((len(games)+1,len(teams)))
    b = np.zeros(len(games)+1)
    for i,g in enumerate(games):
        a[i,teams.index(g["home_team_abbr"])]=1
        a[i,teams.index(g["away_team_abbr"])]=-1
        b[i]=g["home_score"]-g["away_score"]
    a[-1]=1
    result,_,rank,_ = np.linalg.lstsq(a,b,rcond=None)
    assert rank==32 and abs(sum(result))<1e-10
    return dict(zip(teams,result,strict=True))


def state(log,stamp):
    if log and log[-1][0]>=stamp:
        raise ValueError("same-day or future input")
    elapsed = (day(stamp)-day(log[-1][0])).days if log else None
    fields = dict(games_before=len(log),days_since_game=elapsed,back_to_back=int(elapsed==1) if log else None,
                  history_through=log[-1][0] if log else None)
    for n in (5,10):
        for i,field in enumerate(("gf","ga"),1):
            fields[f"{field}_last{n}"] = mean(float(r[i]) for r in log[-n:]) if log else None
    return fields


def generate(games,targets,priors):
    """Batch all same-date games together. The current game is never in its own input."""
    teams = sorted(priors)
    indices = {t:i for i,t in enumerate(teams)}
    dates = defaultdict(list)
    for k in targets:
        dates[k[0]].append(k)
    if not set(games)<=set(targets):
        raise ValueError("unknown game in results")
    logs, previous, snapshots = defaultdict(list),{},{}
    system = 5*np.eye(len(teams))
    rhs = 5*np.array([priors[t] for t in teams],dtype=float)
    for stamp, batch in sorted(dates.items()):
        if len({t for k in batch for t in k[1:]})!=2*len(batch):
            raise ValueError("team played twice on a date")
        rating = np.linalg.solve(system,rhs)
        rating -= rating.mean()
        cutoff = day(stamp)-timedelta(days=7)
        old = max((d for d in previous if d<=cutoff),default=None)
        previous[day(stamp)] = rating
        for k in batch:
            for team in k[1:]:
                i = indices[team]
                snapshots[k,team] = dict(state(logs[team],stamp),abbr=team,prior_season_srs=priors[team],
                    pregame_srs=rating[i],srs_slope_7d=rating[i]-previous[old][i] if old else None)
        for k in batch:
            if k not in games:
                continue
            _,a,h = k
            x,y = (int(games[k][s+"_goals"]) for s in SIDES)
            logs[a].append((stamp,x,y))
            logs[h].append((stamp,y,x))
            row = np.zeros(len(teams))
            row[indices[h]], row[indices[a]] = 1,-1
            system += np.outer(row,row)
            rhs += (y-x)*row
    return snapshots



def features_check(games,features,priors,built):
    # Rerun with the schedule truncated on each target date and the day's results removed.
    for d in sorted({k[0] for k in features}):
        prefix = generate({k:r for k,r in games.items() if k[0]<d},[k for k in features if k[0]<=d],priors)
        assert all(prefix[k,t]==built[k,t] for k in features if k[0]==d for t in k[1:])
    grouped = defaultdict(list)
    for (k,t),values in built.items():
        r = features[k]
        side = "away" if k[1]==t else "home"
        week = 1+(day(k[0])-day("2026-09-29")).days//7
        assert r["season_week"]==r["analysis_week"]==str(week) and r["feature_cutoff_exclusive"]==k[0]
        assert r["rating_feature_regime"]==("WEEKS1_7_PRIOR" if week<=7 else "WEEK8_CURRENT_SRS")
        assert r["season_end"]=="2027" and r["game_type"]=="R"
        for name,x in values.items():
            saved = r[side+"_"+name]
            if x is None or isinstance(x,str):
                assert saved==(x or "")
                err = None if x is None else 0
            else:
                err = abs(float(saved)-x)
                assert err<1e-12
            grouped[name].append(err)
    return [dict(field=n,team_games=len(g),populated=sum(x is not None for x in g),
                 missing=g.count(None),max_abs_difference=max(x for x in g if x is not None),
                 prefix_equal=len(g)) for n,g in sorted(grouped.items())]


def derive(k,states,prior):
    d,a,h = k
    x,y = states[k,a],states[k,h]
    assert x["games_before"] and y["games_before"]
    env = (y["gf_last10"]+x["gf_last10"]+y["ga_last10"]+x["ga_last10"])/2
    return dict(away_history=x["games_before"],home_history=y["games_before"],
                away_rest=x["days_since_game"],home_rest=y["days_since_game"],
                away_GF10=x["gf_last10"],home_GF10=y["gf_last10"],
                away_GA10=x["ga_last10"],home_GA10=y["ga_last10"],raw10_env=env,
                scoring_accel=(y["gf_last5"]+x["gf_last5"]+y["ga_last5"]+x["ga_last5"])/2-env,
                home_match_env=(y["gf_last10"]+x["ga_last10"])/2,away_match_env=(x["gf_last10"]+y["ga_last10"])/2,
                srs_sum=prior[a]+prior[h],abs_srs_diff=abs(prior[a]-prior[h]),
                rest_diff=y["days_since_game"]-x["days_since_game"],
                b2b_count=x["back_to_back"]+y["back_to_back"],
                week1_7=int((day(d)-day("2026-09-29")).days<49),postseason=0)


def check_shared(k,states,prior,ref):
    values = derive(k,states,prior)
    common = values.keys() & ref.keys()
    assert {"srs_sum","abs_srs_diff","raw10_env","b2b_count"}<=common
    for name in common:
        if abs(float(ref[name])-values[name])>1e-12:
            raise ValueError((k,name))
    return len(common)


def original_factor(pair,over,under):
    """Check both archived rows and reproduce the frozen engine's decimal serialization."""
    def component(x):
        if abs(x)<100:
            raise ValueError("invalid saved term")
        return 1/(1+(x/100 if x>0 else -100/x))
    if (pair["away"]+"@"+pair["home"]!=over["game"].replace(" ","") or
            over["game"]!=under["game"] or over["game_id"]!=under["game_id"] or
            (over["selection"],under["selection"])!=("Over","Under") or
            over["market"]!=under["market"] or over["market"]!="OU" or
            pair["date"]!=D27 or under["date"]!=D27 or over["date"]!=D27 or
            float(pair["total"])!=over["line"] or over["line"]!=under["line"]):
        raise ValueError("different contract")
    saved = []
    for k,r in (("over_price",over),("under_price",under)):
        if float(pair[k])!=r["american_odds"]:
            raise ValueError("different quote")
        saved.append(component(float(pair[k])))
    for r,x in zip((over,under),saved,strict=True):
        if not abs(x/sum(saved)-r["no_vig_p"])<1e-15:
            raise ValueError("inconsistent archived covariate")
    return saved[0]/sum(saved)


def compare(files,inner,v,w,fixtures,games,built,prior,recovered):
    archive = json.loads(inner.read("sources/ORIGINAL_SCORED_LEDGER.json"))
    refs = seasonal.unique([r for r in archive if r["model"]==cohort.V15 and r["selection"]=="Over"],
                           lambda r:r["game"].replace(" ",""))
    unders = seasonal.unique([r for r in archive if r["model"]==cohort.V15 and r["selection"]=="Under"],
                             lambda r:r["game"].replace(" ",""))
    names = json.loads(inner.read("sources/JOINT_MODEL_MANIFEST.json"))["sha256"]
    pairs = read_csv(pin(inner.read("sources/USER_QUOTED_10_GAMES.csv"),names["USER_QUOTED_10_GAMES.csv"]))
    quotes = seasonal.unique(pairs,lambda r:r["away"]+"@"+r["home"])
    assert quotes.keys()==refs.keys()==unders.keys()
    assert digest(files["score_next_slate.py"])==digest(v["score_next_slate_original.py"])=="9068f17e2248aa5d658a8b2fef9beb33bf4645bdccf3aee5665d27908bd8d2ff"
    joint = read_csv(inner.read("sources/JOINT_10_GAME_PROBABILITIES.csv"))
    assert len(refs)==len(joint)==10 and {r["game"] for r in joint}==set(refs)
    original = {k:r for k,r in games.items() if k[0]<"2026-10-26"}
    old = generate(original,[k for k in fixtures if k in original or k[0]==D27],prior)
    b = v["NHL_OU_CONDITIONAL_COUNT_V6.joblib"]
    assert b==inner.read("sources/FROZEN_V15_COUNT_MODEL.joblib")==files["V15_CONDITIONAL_COUNT_V6.joblib"]
    assert digest(b)==cohort.COUNT
    assert v["PRIOR_SRS_FROZEN.csv"]==files["PRIOR_SRS_FROZEN.csv"]
    fixed = {r["team_abbr"]:float(r["srs"]) for r in read_csv(v["PRIOR_SRS_FROZEN.csv"])}
    assert fixed.keys()==prior.keys()
    comparisons = []
    candidate,printed = [],[]
    for r in joint:
        ref = refs[r["game"]]
        k = D27,*r["game"].split("@")
        assert ref["date"]==r["date"]==D27 and str(fixtures[k]["id"])==str(ref["game_id"])
        values = derive(k,old,fixed)
        after = derive(k,built,fixed)
        # Frozen covariates from the original export only. Never infer prices or score the revised inputs.
        x = tuple(values[n] for n in seasonal.FEATURES[:10])+(float(ref["line"]),float(ref["no_vig_p"]))
        mu = float(r["v15_frozen_full_goal_mean"])
        assert abs(seasonal.reconstruct(b,x)-mu)<1e-12
        candidate.append(dict(date=D27,game=r["game"],mean_goals=mu,**values,
                              market_total_line=x[-2],market_no_vig_over_p=x[-1]))
        printed.append(candidate[-1].copy())
        candidate[-1]["market_no_vig_over_p"] = original_factor(quotes[r["game"]],ref,unders[r["game"]])
        changed = [n for n in values if abs(values[n]-after[n])>1e-12]
        comparisons.append(dict(date=D27,game_id=ref["game_id"],game=r["game"],evidence="EXACT_FILE_AND_MEAN",
                 common_fields=18,different_inputs="|".join(changed),changed_count=len(changed),
                 covered_through="2026-10-25",original_away_rest=values["away_rest"],
                 complete_away_rest=after["away_rest"],original_away_count=values["away_history"],
                 complete_away_count=after["away_history"],timing="STALE_INPUT" if changed else "NO_TEAM_CHANGE"))
    payload = pin(render(candidate).encode(),names["matchup_feature_audit.csv"])
    recovered["OCT27_matchup_feature_audit.csv"] = payload
    shifts = [abs(a["market_no_vig_over_p"]-b["market_no_vig_over_p"]) for a,b in zip(printed,candidate,strict=True)]
    identity = dict(ledger_format=digest(render(printed).encode()),expected=names["matchup_feature_audit.csv"],
                    frozen_format=digest(payload),size=len(payload),rounding_changes=sum(x!=0 for x in shifts),
                    maximum_shift=max(shifts))
    for stamp,body,nfields in ((D28,files["matchup_feature_audit.csv"],18),
                               (LAST,v["NHL_V15_NOV19_FEATURE_INPUTS.csv"],10)):
        group = read_csv(body)
        assert len(group)==len({r["game"] for r in group})==sum(k[0]==stamp for k in fixtures)
        for r in group:
            name = r["game"].replace(" ","")
            k = stamp,*name.split("@")
            n = check_shared(k,built,fixed,r)
            assert n==nfields
            comparisons.append(dict(date=stamp,game_id=fixtures[k]["id"],game=name,evidence="DIRECT_FEATURE_MATCH",
                    common_fields=n,different_inputs="",changed_count=0,covered_through=D27 if stamp==D28 else "2026-11-18",
                    original_away_rest="",complete_away_rest=built[k,k[1]]["days_since_game"],
                    original_away_count="",complete_away_count=built[k,k[1]]["games_before"],timing="RECEIPT_UNVERIFIED"))
    structural = by_game(read_csv(w["NHL_NOV19_WEEK8_FEATURES_AND_FROZEN_BASE_FORECASTS.csv"]))
    assert structural.keys()=={k for k in fixtures if k[0]==LAST}
    for k,r in structural.items():
        for side,team in zip(SIDES,k[1:],strict=True):
            for short,full in (("strength","pregame_srs"),("prior_strength","prior_season_srs"),
                               ("slope","srs_slope_7d"),("rest","days_since_game"),("b2b","back_to_back"),
                               ("gf","gf_last10"),("ga","ga_last10")):
                assert abs(float(r[side+"_"+short])-built[k,team][full])<1e-12,(k,side,full)
    return comparisons,[identity]


def audit(root,data,downloads,output=None):
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    pin((HERE/"../../decisions/2026-12-29-nhl-feature-vintage-protocol.md").read_text(encoding="utf8").encode(),PROTOCOL)
    v,w,modern = archive(data,downloads)
    results,features = by_game(read_csv(v[HIST])),by_game(read_csv(v[FEAT]))
    fixtures,sources = league(root)
    ledger = schedule_check(fixtures,results,features)
    files,_,_,_ = cohort.freeze(root)
    seasonal.check_history(root,files)
    priors = prior_ratings(modern)
    built = generate(results,features,priors)
    checks = features_check(results,features,priors,built)
    recovered = {}
    with ZipFile(BytesIO(files["NHL_PROSPECTIVE_FREEZE_2026_10_27_DAY0_V15_JOINT.zip"])) as inner:
        history = vintages(files,inner,w,results,fixtures,downloads,recovered)
        comparisons,identity = compare(files,inner,v,w,fixtures,results,built,priors,recovered)
    if output is not None:
        output.update(recovered)
    return {name:render(rows) for name,rows in dict(sources=sources,history=history,checks=checks,
                                      games=ledger,comparison=comparisons,identity=identity).items()}


if __name__=="__main__":
    archive_files = {}
    reports = audit(*map(Path,sys.argv[1:4]),output=archive_files)
    if "--recover" in sys.argv:
        directory = Path(sys.argv[1])/CACHE/"recovered"
        directory.mkdir(exist_ok=True)
        for name,payload in archive_files.items():
            path = directory/name
            if not path.exists():
                with path.open("xb") as stream:
                    stream.write(payload)
            pin(path.read_bytes(),digest(payload))
    for name,body in reports.items():
        if "--save" in sys.argv:
            write_once("feature_vintage_"+name,body)
        else:
            print(name,digest(body.encode()))
