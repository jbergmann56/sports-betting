"""Reconcile archived ML benchmark and pregame receipts without transferring timestamps."""
from collections import Counter
import sqlite3
from contextlib import closing
from io import BytesIO
import json
import math
from pathlib import Path
from statistics import mean
import sys
from zipfile import ZipFile

import numpy as np

import nov19_recovery as nov
import nov22_parity as src
from count_forward import records, table
from november_linkage import num, pin, write_once

BASE = "NHL_BETSHEET_AUTHORITY_V11/"
MEMBERS = {
    "21": ("NHL_2026-11-21_SCORING_REPRODUCIBILITY", "fc97701f3e15f319d2fbe59957ab9232a7de9c53b8dc85172f54f9463dd9267e"),
    "22": ("NHL_2026-11-22_MODEL_REPLAY_AUDIT_PACKAGE", src.PACKAGE),
    "23": ("NHL_NOV23_MODEL_REPLAY_AND_2026_PNL_AUDIT", "a61ed4a603b87be62c8fd73a8c55d741dce86ede6dbf36d8740acf7d4e536162"),
}
LABELS = {"day0":"Day-0 Champion", "week8":"Week 8 Structural"}
VERSIONS = {"day0":"NHL-ML-DAY0-V1-2026-10-25", "week8":"Legacy SegmentChampion (research)"}


def select(z, part):
    n, = [n for n in z.namelist() if part in n]
    return z.read(n)


def close(a,b):
    assert abs(float(a)-float(b)) < 1e-12, (a,b)


def official(root, history):
    receipt = json.loads(pin((root/src.LATE/"receipt.json").read_bytes(),
               "ff706cbab779b748d4ad1ccb0b052df5afb40ed703abace2de5e77bc2909f921"))
    data = pin((root/src.LATE/"2026-11-18.json").read_bytes(),receipt["sha256"])
    games = {}
    for day in json.loads(data)["gameWeek"]:
        d = day["date"]
        if d[-2:] not in MEMBERS:
            continue
        for g in day["games"]:
            assert g["gameType"] == 2 and g["gameState"] == "OFF"
            a,h = g["awayTeam"],g["homeTeam"]
            k = (d,a["abbrev"],h["abbrev"])
            assert k not in games and a["score"] != h["score"]
            final = (a["score"],h["score"],g["gameOutcome"]["lastPeriodType"])
            if d.endswith("21"):
                assert history[k] == final
            if d.endswith("22"):
                history[k] = final
            games[k] = (g["id"],g["startTimeUTC"],int(final[1]>final[0]))
    assert len({g[0] for g in games.values()}) == len(games) == 26
    return games


def verify_external_db(pkg):
    blob = pin(pkg.read(BASE+"benchmarks/external.sqlite"),
               "6cca430cd1b8639b555df8c81481aabd4d89ee041151eb268d5ba0bc19966ac7")
    generator = pkg.read(BASE+"pipeline/benchmark_history.py")
    assert b"hashlib.sha256(json.dumps(board,sort_keys=True).encode()).hexdigest()" in generator
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(blob)
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA query_only=ON")
        actual = list(db.execute("SELECT * FROM external_cohort"))
    expected = []
    for j in MEMBERS:
        d = "2026-11-"+j
        board = json.loads(pkg.read(BASE+"fixtures/"+d+"/board.json"))
        sha = src.digest(json.dumps(board,sort_keys=True).encode())
        for g in board:
            expected.append(("PuckCast",d,g["away"]+" @ "+g["home"],float(g["puckcast_home_p"]),
                             None,"ARCHIVED_TIMING_UNKNOWN","https://puckcast.ai/predictions",sha))
    assert len(expected)==26 and sorted(expected)==sorted(actual)


def check_dates(z, d, messages, quotes, board, week):
    for term in (b"pl_early_composite",b"ou_late_over_consensus",b"segment_router",b"v0.1",b"v0_1"):
        assert not any(term in z.read(n).lower() for n in z.namelist() if n.endswith((".csv",".md",".py",".log",".json")))
    if d.endswith("22"):
        return
    first = d.endswith("21")
    stamp = messages[0 if first else 2]["ended"]
    script = z.read("build_nov21_data.py" if first else "prepare_nov23.py")
    offset = 420000 if first else 523000
    assert (str(offset)+"+i").encode() in script
    assert [g["event_id"] for g in board] == list(range(offset,offset+len(board)))
    assert all(g["event_last_modified_utc"] is None and g["quote_last_modified_utc"] is None for g in board)
    assert all(stamp < q["start_utc"] and not q.get("outcome_id") for q in quotes)
    if first:
        assert all(q["quote_status"] == "BOVADA_WEB_VISIBLE_NO_BOOK_NATIVE_TIMESTAMP" for q in quotes)
        assert all(r["source"] == "pasted Bovada NHL event API" and r["feature_asof"] == "2026-11-18" for r in week)
        script = z.read("run_nov21_week8.py")
        assert b"feature_asof='2026-11-18'" in script and b"STAGING_358_THROUGH_NOV19" in script
        assert stamp < messages[1]["ended"] < min(q["start_utc"] for q in quotes)
        assert "third-party odds aggregator" in messages[1]["text"]
        chat = messages[0]["text"].replace("\\","").replace("\u2212","-")
        positive = records(select(z,"INTERNAL_POSITIVE_WITH_EXTERNAL.csv"))
        assert len(positive) == 45
        for r in positive:
            bet = r["selection"]+{"ML":" ML","PL":"","OU":" "+r["line"]}[r["market"]]
            model = {"Week 8 Structural":"Week 8","Day-0 Champion":"Day-0","V15 Conditional Count":"V15"}[r["model"]]
            segment = f'{r["game"]} \u2014 {bet} ({int(r["american_odds"]):+d}) | {model} | '
            assert chat.count(segment) == 1, segment
            tail = chat.split(segment)[1].splitlines()[0].split("|")
            assert tail[1].strip() == f'{float(r["internal_ev"]):+.2%}'
    else:
        assert b"now=datetime.datetime.now(datetime.timezone.utc)" in script
        assert b"'capture_observed_utc':now.strftime" in script
        assert "7:24 AM CT" in messages[2]["text"]
        for q in quotes:
            assert q["capture_observed_utc"] == "2026-11-23T13:24:33Z"
            assert stamp < q["capture_observed_utc"] < q["start_utc"]
            assert q["source_url"] == "https://www.bovada.lv/sports/hockey"


def check_cutoff(rows, past, old):
    teams = sorted(old)
    def rating(cutoff):
        games = [dict(away_abbr=a,home_abbr=h,away_goals=x,home_goals=y)
                 for (d,a,h),(x,y,_) in past.items() if d<cutoff]
        return src.fit(games,teams,np.array([old[t] for t in teams]))
    current = rating("2026-11-21")
    stale = rating("2026-11-19")
    previous = rating(max(d for d,_,_ in past if d <= "2026-11-14"))
    out = []
    for g in rows:
        for side in ("away","home"):
            team = g[side]
            values = src.state(past,"2026-11-21",team)
            last = values.pop("history_through")
            assert last == g[side+"_history_through"]
            values.update(prior_season_srs=old[team],pregame_srs=current[team],srs_slope_7d=current[team]-previous[team])
            error = max(abs(float(g[side+"_"+key])-v) for key,v in values.items())
            assert error < 1e-10
            out.append(dict(team=team,asof_label="2026-11-18",history_through=last,feature_error=error,
                            srs_saved=g[side+"_pregame_srs"],srs_through_18=stale[team],srs_through_19=current[team]))
    assert len(out) == len({r["team"] for r in out}) == 28
    return out


def match_terms(q, g, earlier):
    group = [r for r in q if r["game_id"] == g["game_id"]]
    assert len(group) == 6
    counts = {}
    for market in ("ML","PL","OU"):
        n = 0
        for side in ("away","home"):
            name = ("Over" if side=="away" else "Under") if market=="OU" else g[side]
            row, = [r for r in group if r["market"]==market and r["selection"].split()[0]==name]
            line,odds = nov.terms(g,side,market)
            assert (line,odds) == (num(row["line"]),int(row["odds"]))
            if earlier:
                original, = [r for r in earlier if r["market"]==market and r["side"]==name]
                n += line==num(original["line"]) and odds==original["american"]
        counts[market+"_terms_equal"] = n if earlier else None
    return counts


def market(earlier, away, home):
    if not earlier:
        return None
    assert len(earlier)==6 and len({r["observed"] for r in earlier})==1
    prices = {r["side"]:r["american"] for r in earlier if r["market"]=="ML"}
    assert set(prices)=={away,home}
    return src.router()["no_vig"](prices[away],prices[home])[1]


def v15(past, g, day, binary, prior, totals):
    line = g["quote_away"]["total_line"]
    prices = [g["quote_"+side]["total_price"] for side in ("away","home")]
    vector = src.vector(past,day,g["away"],g["home"],prior,line,prices)
    mu = src.reconstruct(binary,vector)
    over,under,push = src.probabilities(mu,line)
    errors = []
    for side,p,price in zip(("Over","Under"),(over,under),prices,strict=True):
        r, = [r for r in totals if r["game_id"]==g["game_id"] and r["selection"]==side]
        assert r["model_version"]=="NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22"
        assert int(r["american_odds"])==price and float(r["line"])==line and float(r["authorized_stake_usd"])==0
        errors.extend(abs(float(r[k])-x) for k,x in (("expected_goals",mu),("model_p_win",p),
                      ("model_p_loss",1-p-push),("model_p_push",push)))
    assert max(errors)<1e-12
    return max(errors)


def scores(y,p):
    assert y in (0,1) and 0<p<1
    return (y-p)**2, -math.log(p if y else 1-p)


def game_rows(pkg,z,d,obs,past,binary,prior,paired,games,messages):
    fixture = BASE+"fixtures/"+d+"/"
    for n,token in (("board.json","BOARD.json"),("expected.csv","INTERNAL_ALL"),("results.csv","STAGING")):
        assert pkg.read(fixture+n)==select(z,token)
    stage = records(pkg.read(fixture+"results.csv"))
    assert len(stage)==len(past)
    assert {(r["date"],r["away"],r["home"]):(int(r["away_goals"]),int(r["home_goals"]),r["outcome"])
            for r in stage} == past
    board = json.loads(pkg.read(fixture+"board.json"))
    q = records(select(z,"84_QUOTES" if d.endswith("21") else "MARKET_SIDES"))
    archive = records(pkg.read(fixture+"expected.csv"))
    week = records(select(z,"FROZEN_WEEK8"))
    day = records(select(z,"DAY0_FROZEN"))
    totals = records(select(z,"V15_REPLAY"))
    external = records(select(z,"PUCKCAST"))
    assert len(week)==len(archive)==18*len(board) and len(day)==12*len(board)
    assert len(q)==len(board)*6 and len(totals)==len(external)==len(board)*2
    assert all(r["feature_cutoff_exclusive"]==d and r["authorization"]=="NOT_AUTHORIZED" for r in week)
    assert all(r["source_label"]=="BetUS direct page" and r["evidence"]=="BOVADA_PUBLIC_PAGE_UNTIMESTAMPED" for r in day)
    assert all(float(r["authorized_stake_usd"])==0 and not r["momentum_ev"] for r in archive)
    check_dates(z,d,messages,q,board,week)
    result = []
    for g in board:
        a,h = g["away"],g["home"]
        match = a+" @ "+h
        gid,start,y = games[d,a,h]
        assert g["game_id"]=="NHL:"+d+":"+a+"@"+h
        earlier = [r for r in obs if r["nhl_id"]==gid]
        assert bool(earlier)==(not d.endswith("23"))
        matches = match_terms(q,g,earlier)
        probabilities = {}
        for side in (h,a):
            pc, = [r for r in external if r["game"]==match and r["selection"]==side]
            assert pc["model"]=="PuckCast v2.0" and pc["forecast_published"]==d+" 03:17 ET"
            close(pc["home_p"],g["puckcast_home_p"])
            close(pc["model_pwin"],float(pc["home_p"]) if side==h else 1-float(pc["home_p"]))
            for key,label in LABELS.items():
                r, = [r for r in archive if r["game"]==match and r["market"]=="ML" and r["selection"]==side and r["model"]==label]
                assert r["forecast_version"]==VERSIONS[key]
                if key=="day0":
                    orig, = [t for t in day if t["game_id"]==g["game_id"] and t["selection"]==side and t["model"]==VERSIONS[key]]
                    close(orig["model_p_win"],r["p_win"])
                else:
                    orig, = [t for t in week if t["matchup"]==match and t["family"]=="ML" and t["selection"]==side and t["model"]==VERSIONS[key]]
                    close(orig["probability_win"],r["p_win"])
                if side==a:
                    close(1-float(r["p_win"]),probabilities[key])
                    continue
                probabilities[key] = float(r["p_win"])
                stored, = [x for x in paired if x["date"]==d and x["game"]==match and x["internal_model"]==label]
                assert stored["evidence"]=="ARCHIVED_TIMING_UNKNOWN" and int(stored["home_win"])==y
                assert stored["provider"]=="PuckCast"
                for method,p in (("internal",probabilities[key]),("external",float(pc["home_p"]))):
                    close(stored[method+"_home_p"],p)
                    for metric,value in zip(("brier","logloss"),scores(y,p),strict=True):
                        close(stored[method+"_"+metric],value)
                close(stored["absolute_probability_gap"],abs(probabilities[key]-float(pc["home_p"])))
        result.append(dict(date=d,game=a+"-"+h,nhl_id=gid,start=start,home_win=y,**probabilities,
                           puckcast=float(g["puckcast_home_p"]),earlier_market=market(earlier,a,h),
                           independent_receipt=earlier[0]["observed"] if earlier else "",
                           **matches,v15_replay_error=v15(past,g,d,binary,prior,totals),
                           issuance="UNVERIFIED",enrollment="BLOCKED"))
    return result


def metrics(rows):
    out = []
    for sample in ("archive","earlier_receipt"):
        subset = [r for r in rows if sample=="archive" or r["earlier_market"] is not None]
        dates = sorted({r["date"] for r in subset})
        methods = [*LABELS,"puckcast"]+(["earlier_market"] if sample!="archive" else [])
        for mode in ["games","dates",*dates]:
            data = [r for r in subset if r["date"]!=mode]
            def average(fn):
                if mode=="dates":
                    return mean(mean(fn(r) for r in data if r["date"]==d) for d in dates)
                return mean(fn(r) for r in data)
            for model in methods:
                b,l = [average(lambda r:scores(r["home_win"],r[model])[i]) for i in (0,1)]
                out.append(dict(sample=sample,weight_or_omitted=mode,model=model,games=len(data),
                                date_count=len({r["date"] for r in data}),brier=b,logloss=l,
                                mean_p_minus_outcome=average(lambda r:r[model]-r["home_win"]),
                                brier_minus_day0=average(lambda r:scores(r["home_win"],r[model])[0]-
                                                         scores(r["home_win"],r["day0"])[0])))
    return out


def run(root,downloads,data):
    if not __debug__:
        raise RuntimeError("Assertions required")
    messages = json.loads(pin((root/"NHL_NOV21_23_LINEAGE_20261229T121402Z/messages.json").read_bytes(),
                          "f9bac81f1d341c583ef05e9009b0a83897c1687213c91b0946000dee26a8b450"))
    file = data/"nhl_inline/v11/NHL_BETSHEET_AUTHORITY_V11.zip"
    with ZipFile(BytesIO(pin(file.read_bytes(),nov.V11))) as pkg:
        verify_external_db(pkg)
        def child(j):
            name,sha = MEMBERS[j]
            return ZipFile(BytesIO(pin(pkg.read(nov.PREFIX+name+".zip"),sha)))
        paired = records(pkg.read(BASE+"benchmarks/paired.csv"))
        expected = records(pkg.read(BASE+"benchmarks/metrics.csv"))
        assert len(paired)==52 and len(expected)==2
        with child("22") as z:
            history,old_games,binary,prior = src.evidence(root,z)
            quotes = src.clocks(root,old_games)
            old,_,_ = src.ratings(downloads,history,z)
        games = official(root,history)
        rows = []
        for j in MEMBERS:
            d = "2026-11-"+j
            past = {k:v for k,v in history.items() if k[0]<d}
            with child(j) as z:
                if j=="21":
                    ratings = check_cutoff(records(select(z,"FEATURES_ASOF")),past,old)
                rows.extend(game_rows(pkg,z,d,quotes,past,binary,prior,paired,games,messages))
        assert len({r["nhl_id"] for r in rows}) == len(rows) == 26
        computed = metrics(rows)
        main = {r["model"]:r for r in computed if r["sample"]=="archive" and r["weight_or_omitted"]=="games"}
        for key,label in LABELS.items():
            saved, = [r for r in expected if r["internal_model"]==label]
            for k in ("brier","logloss"):
                close(main[key][k],saved["internal_"+k])
                close(main["puckcast"][k],saved["external_"+k])
            close(mean(abs(r[key]-r["puckcast"]) for r in rows),saved["absolute_probability_gap"])
        for name,part in (("games",rows),("metrics",computed),("cutoff",ratings)):
            write_once("nov_benchmark_"+name,table(part))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
