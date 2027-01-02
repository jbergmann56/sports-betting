"""Opener inputs and chronological structural sensitivity, research only."""
from collections import defaultdict
from datetime import date, datetime, timezone, timedelta
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from threadpoolctl import threadpool_limits
import count_forward as f
import count_v6_training as c
import edition_market_provenance as editions
import original_v2_totals as v2
from count_forward import HERE, local, records, table
from november_linkage import pin, write_once

PROTOCOL = "d27e3c9ebccdf63c770c52afe2bab39b354165b83ed95c5511ae98c9232a8ed0"
PAIRS = "c01d044e0fd7a91fc0f2ea065faea65f1b85bf35bd840b3ddb80929848b227fb"
PARENT = "5fc6bc93486d45f36913c17b1beb5348a8c8248d6f3e33cdb1a4709181451d86"
MODEL = "NHL-COUNT-STRUCT-HISTORY-v1"
SIDES = ("away","home")


def original(root, binary, d):
    stats, weights = c.frozen(binary)
    x = c.build(d)
    np.testing.assert_allclose(x.median(), stats[:,0], atol=1e-10, rtol=0)
    empty = d.away_games_before.eq(0) | d.home_games_before.eq(0)
    assert empty.sum() == 81
    for j in range(12):
        expected = empty if j in (0,1,2,3,6,7) else np.zeros(len(x),dtype=bool)
        assert np.array_equal(x.iloc[:,j].isna(), expected)
    with ZipFile(root.parent/c.AUTH) as outer:
        raw = pin(outer.read(c.PREFIX+"NHL_original_V15_daily_scorer.zip"), c.V15)
    with ZipFile(BytesIO(raw)) as z:
        def read(name, key):
            return records(pin(z.read("v15_frozen/"+name+".csv"),key))
        src = pin(z.read("v15_frozen/score_next_slate.py"),
                  "9068f17e2248aa5d658a8b2fef9beb33bf4645bdccf3aee5665d27908bd8d2ff").decode()
        assert "if len(h)==0:raise ValueError('No genuine current season team history: '+team)" in src
        assert "state={t:team_state(t)" in src and "Missing non-imputed matchup feature" in src
        history = read("HISTORY_THROUGH_2026_10_23","cad53d405e70f4e6190969eb10fa678828fc9cdb9a4df45a88d6cffeafcd1663")
        features = read("OCT24_MATCHUP_FEATURE_AUDIT","ebd544ad163490ca673d5a691202ad83791062695cc9bce867ae2e9c1ef25654")
        frozen = read("OCT24_FROZEN_TOTALS","65d567512ce43b800bc6767c24cffa05a615f7e3df8a09208fc6990a4d363a9c")
        ratings = read("PRIOR_SRS_FROZEN","717d8b0cd167a6ebfc0c3baa2e6541ee9ad8a70a5a142d0ee2245b02edc8acea")
    assert len(history)==len({(r["date"],r["away"],r["home"]) for r in history})==167
    assert min(r["date"] for r in history)=="2026-09-29" and max(r["date"] for r in history)=="2026-10-23"
    priors = {r["team_abbr"]:float(r["srs"]) for r in ratings}
    quotes = {(r["game"],r["selection"]):r for r in frozen}
    assert len(priors)==32 and len(frozen)==len(quotes)==24 and len(features)==12
    out = []
    for row in features:
        game = row["game"]
        assert row["date"]=="2026-10-24"
        away,home = game.split("@")
        before = {}
        for side, club in zip(SIDES,(away,home),strict=True):
            past = sorted((r for r in history if club in (r["away"],r["home"])),key=lambda r:r["date"])
            assert len(past)==len({r["date"] for r in past})==int(row[side+"_history"])>0
            days = (date.fromisoformat(row["date"])-date.fromisoformat(past[-1]["date"])).days
            assert days==int(row[side+"_rest"])>0
            scores = [(int(r["away_goals"]),int(r["home_goals"]))[::1 if club==r["away"] else -1] for r in past]
            gf,ga = np.mean(scores[-10:],axis=0)
            assert abs(gf-float(row[side+"_GF10"]))<1e-10 and abs(ga-float(row[side+"_GA10"]))<1e-10
            before[side]=(gf,ga,days,np.mean(scores[-5:],axis=0).sum())
        a,b = before["away"],before["home"]
        env = (a[0]+a[1]+b[0]+b[1])/2
        over,under = [quotes[game,k] for k in ("Over","Under")]
        assert over["total"]==under["total"] and over["freeze_utc"]==under["freeze_utc"]
        assert all(datetime.fromisoformat(r["freeze_utc"])<datetime.fromisoformat(r["start_utc"]) for r in (over,under))
        o,u = [f.price(int(float(r["odds"]))) for r in (over,under)]
        values = [env,(a[3]+b[3])/2-env,(b[0]+a[1])/2,(a[0]+b[1])/2,priors[home]+priors[away],
                  abs(priors[home]-priors[away]),b[2]-a[2],int(a[2]==1)+int(b[2]==1),1,0,float(over["total"]),o/(o+u)]
        np.testing.assert_allclose(values,[float(row[k]) for k in c.FEATURES],atol=1e-10,rtol=0)
        mu = np.exp(((np.array(values)-stats[:,1])/stats[:,3])@weights[:-1]+weights[-1])
        err = max(abs(mu-float(val)) for val in (row["mean_goals"],over["v15_mu"],under["v15_mu"]))
        assert err<1e-10
        out.append(dict(game=game,away_n=row["away_history"],home_n=row["home_history"],
                        features_verified=len(values),mean_abs_error=err))
    return out


def history_flags(priors, capture):
    missing = [s for s,r in priors.items() if not r["previous_game_id"]]
    pending = [s for s,r in priors.items() if r["previous_game_id"] and
               datetime.fromisoformat(r["end_minute_utc"])+timedelta(minutes=1)>capture]
    return " ".join(sorted(missing)), " ".join(sorted(pending))


def v2_terms(scores, audit):
    frozen = {r["game_id"]:r for r in scores}
    timing = {(r["game_id"],r["capture"],r["response"]):r for r in audit}
    assert len(timing)==len(audit)
    out = []
    for r in records(local(HERE/"edition_market_pairs.csv",PAIRS)):
        if r["market"]!="OU" or r["season"]!="2024-25":
            continue
        key = r["game_id"],r["capture_utc"],r["response_sha256"]
        g, t = frozen[r["game_id"]],timing[key]
        assert (g["away"],g["home"],g["date"])==(r["away"],r["home"],r["date"])
        status = "NO_ARCHIVED_TRACK"
        if g["price_available"]=="True":
            status = "DIFFERENT_LINE"
            if float(g["quoted_line"])==float(r["handicap"]):
                status = "LINE_ONLY"
                if (float(g["over_odds"]),float(g["under_odds"]))==(
                    editions.selected.odds(r["american"]),editions.selected.odds(r["other_american"])):
                    status = editions.EXACT
        assert status == r["price_contract"], (key,status,r["price_contract"])
        out.append(dict(**t,away=g["away"],home=g["home"],v2_price_status=status,
                        v2_line=g["quoted_line"],v2_over=g["over_odds"],v2_under=g["under_odds"],
                        archive_over=r["american"],archive_under=r["other_american"],
                        over_outcome=r["outcome_id"],under_outcome=r["other_outcome_id"],
                        url=r["original_url"],retrieved=r["retrieved_utc"]))
    return out


def time_audit(root, d, dl):
    master,schedule,scores,preds = v2.archive(root,dl)
    train,test,end = v2.chronology(root,master,schedule)
    fields = v2.fields(scores,test,preds,v2.distribution(train))
    assert table(fields).encode()==local(HERE/"original_v2_fields.csv",
        "a77f50ed5ccb710c1082766a22720639c0a6d3305aa7a340a03e9b11016c0fef")
    editions.check_raw(root)
    assert table(editions.build()).encode()==local(HERE/"edition_market_pairs.csv",PAIRS)
    pairs = [r for r in records(local(HERE/"edition_market_pairs.csv",PAIRS)) if r["market"]=="OU"]
    lookup = {}
    prior = defaultdict(dict)
    for g in d.sort_values(["date","game_id"]).to_dict("records"):
        gid = str(g["game_id"])
        for s in SIDES:
            key = g["season_end"],g[s+"_abbr"]
            lookup[gid,s] = prior[key].get("game_id","")
            assert (not lookup[gid,s]) == (g[s+"_games_before"]==0)
            prior[key] = dict(game_id=gid)
    games = {str(g["game_id"]):g for g in d.to_dict("records")}
    dates = defaultdict(list)
    for gid,g in games.items():
        dates[g["date"]].append(gid)
    clocks = {}
    for r in records(local(HERE/"all_editions_previous_game_clock.csv",f.PINS["all_editions_previous_game_clock.csv"])):
        gid,s = r["game_id"],r["side"]
        assert r["previous_game_id"] == lookup[gid,s] and games[gid][s+"_abbr"]==r["team"]
        if (gid,s) in clocks:
            assert clocks[gid,s]["end_minute_utc"]==r["end_minute_utc"]
        clocks[gid,s]=r
    out = []
    for r in pairs:
        gid = r["game_id"]
        cap = datetime.strptime(r["capture_utc"],"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
        assert cap < datetime.fromisoformat(games[gid]["start_time_utc"])
        assert cap.timestamp()*1000 < int(r["book_start_ms"])
        assert r["side"]=="O" and r["other"]=="U" and r["handicap"]==r["other_handicap"]
        missing,pending = history_flags({s:clocks[gid,s] for s in SIDES},cap)
        assert int(not pending)==int(r["team_clock"])
        assert r["date"]==games[gid]["date"]
        opens = sum(any(not lookup[i,s] for s in SIDES) for i in dates[r["date"]])
        target = r["season"]=="2024-25" and float(r["handicap"])==6.5
        if target:
            assert end<cap
        out.append(dict(game_id=gid,date=r["date"],edition=r["edition"],capture=r["capture_utc"],
                        response=r["response_sha256"],event=r["event_id"],market=r["market_id"],
                        over_id=r["price_id"],under_id=r["other_price_id"],line=r["handicap"],
                        away_previous=lookup[gid,"away"],home_previous=lookup[gid,"home"],
                        empty=missing,pending=pending,team_history_ready=int(not missing and not pending),
                        games_on_date=len(dates[r["date"]]),opener_games_on_date=opens,
                        v2_reference_ready=int(target),issuance=r["forecast_issuance"],replay=r["replay"]))
    assert len(out)==264 and all(r["issuance"]=="UNVERIFIED" and r["replay"]=="BLOCKED" for r in out)
    return out, v2_terms(scores,out)


def usable(frame):
    return (frame.away_games_before>0) & (frame.home_games_before>0)


def refit(d, flow, boards, clocks):
    _, baseline = f.train(d,flow)
    parent = f.project(flow,boards,baseline)
    assert table(parent).encode()==local(HERE/"count_forward_predictions.csv",PARENT)
    frame = d.set_index("game_id",drop=False)
    x = f.features(frame)
    assert len(x.columns)==10 and np.array_equal(x.notna().all(axis=1),usable(frame))
    chosen = {int(r["game_id"]):r for r in clocks if r["edition"]=="selected"}
    rows, parameters = [], []
    for year in (2024,2025):
        before = frame.season_end.between(2022,year-1)
        train = frame[before & usable(frame)]
        selected = [r for r in parent if r["year"]==year and not r["openers"]]
        ids = [r["game_id"] for r in selected]
        assert len(set(ids))==len(ids) and usable(frame.loc[ids]).all()
        assert train.date.max()<frame.loc[ids].date.min() and (train.season_end<year).all()
        tx = x.loc[train.index]
        test = x.loc[ids]
        stats, beta, steps = c.fit(tx,train.total_goals)
        mu = np.exp(((test.to_numpy()-stats[:,1])/stats[:,3])@beta[:-1]+beta[-1])
        parameters.append(dict(model=MODEL,year=year,n=len(train),excluded=int(before.sum())-len(train),
                               through=train.date.max(),training_sha=f.digest(tx.assign(goals=train.total_goals)),
                               test_sha=f.digest(test),features="|".join(x.columns),iterations=steps,
                               centers=json.dumps(stats[:,1].tolist()),scales=json.dumps(stats[:,3].tolist()),
                               coefficients=json.dumps(beta[:-1].tolist()),intercept=beta[-1],alpha=10))
        for r,rate in zip(selected,mu,strict=True):
            i = r["game_id"]
            q = chosen[i]
            assert q["capture"]==r["capture"] and q["team_history_ready"] and q["date"]==r["date"]
            g = frame.loc[i]
            o,u,p = f.probabilities(rate,r["line"])
            assert min(o,u)>0 and p>=0 and abs(o+u+p-1)<1e-12
            record = {k:r[k] for k in ("game_id","year","date","week","capture","line","market","EXP_mu","EXP")}
            rows.append(dict(record,response=q["response"],away_n=int(g.away_games_before),
                             home_n=int(g.home_games_before),HISTORY_mu=rate,HISTORY_push=p,HISTORY=o/(1-p)))
    return rows,parameters


def blocks(rows):
    labels = {r["week"]:r["week"] for r in rows}
    seen = {}
    for r in rows:
        w = r["week"]
        other = seen.setdefault(r["response"],w)
        a,b = sorted((labels[w],labels[other]))
        if a!=b:
            labels = {k:(a if value==b else value) for k,value in labels.items()}
    return np.array([labels[r["week"]] for r in rows])


def analyze(rows, totals):
    assert len(set(r["game_id"] for r in rows))==len(rows)
    groups = {"primary":rows}
    for year in (2024,2025):
        groups[str(year)] = [r for r in rows if r["year"]==year]
    for short in (False,True):
        groups["short" if short else "full"] = [r for r in rows if (min(r["away_n"],r["home_n"])<10)==short]
    metrics,bins,tests = [],[],[]
    for label, group in groups.items():
        decisive = [r for r in group if totals[r["game_id"]]!=r["line"]]
        y = np.array([float(totals[r["game_id"]]>r["line"]) for r in decisive])
        market = np.array([r["market"] for r in decisive])
        keys = blocks(decisive)
        losses = {}
        for model in ("market","EXP","HISTORY"):
            p = np.array([r[model] for r in decisive])
            if not len(p):
                assert label!="primary"
                metrics.append(dict(group=label,model=model,games=len(group),decisive=0,pushes=len(group),
                                    blocks=0,observed=None,predicted=None,bias=None,brier=None,
                                    log_loss=None,intercept=None,slope=None))
                for band in ("below48","48to52","52plus"):
                    bins.append(dict(group=label,model=model,band=band,n=0,
                                     predicted_minus_market=None,observed_minus_market=None))
                continue
            assert np.all((p>0)&(p<1))
            intercept,slope = f.calibration(y,p)
            losses[model] = -np.where(y,np.log(p),np.log1p(-p))
            metrics.append(dict(group=label,model=model,games=len(group),decisive=len(p),pushes=len(group)-len(p),
                                blocks=len(set(keys)),observed=y.mean(),predicted=p.mean(),bias=(p-y).mean(),
                                brier=np.mean((p-y)**2),log_loss=losses[model].mean(),intercept=intercept,slope=slope))
            for band in ("below48","48to52","52plus"):
                mask = np.array([f.band(q)==band for q in market])
                bins.append(dict(group=label,model=model,band=band,n=int(mask.sum()),
                                 predicted_minus_market=(p-market)[mask].mean() if mask.any() else None,
                                 observed_minus_market=(y-market)[mask].mean() if mask.any() else None))
        if label=="primary":
            for a,b in (("HISTORY","EXP"),("HISTORY","market"),("EXP","market")):
                diff = losses[a]-losses[b]
                summary = f.clustered(diff,keys)
                tests.append(dict(pair=a+"-"+b,n=len(diff),blocks=len(set(keys)),fragile=len(set(keys))<12,
                                  delta=diff.mean(),**{k:summary.get(k) for k in ("low","high","p_raw","omit_min","omit_max")}))
    adj = f.holm({r["pair"]:r["p_raw"] if r["p_raw"] is not None else 1. for r in tests})
    for t in tests:
        t["holm"] = adj[t["pair"]] if t["p_raw"] is not None else None
    return metrics,bins,tests


def run(root,dl):
    local(HERE/"../../decisions/2026-12-29-nhl-opener-protocol.md",PROTOCOL)
    master,_,_,binary,*_ = c.inputs(root)
    d = master[master.season_end.between(2022,2025)]
    original_rows = original(root,binary,d)
    clocks,terms = time_audit(root,d,dl)
    with threadpool_limits(limits=1):
        flow,boards = f.screen(root,d)
        forecasts,params = refit(d,flow,boards,clocks)
        metrics,bins,tests = analyze(forecasts,d.set_index("game_id").total_goals)
    for key,rows in (("features",original_rows),("clocks",clocks),("fits",params),("predictions",forecasts),
                     ("metrics",metrics),("bands",bins),("tests",tests)):
        write_once("opener_"+key,table(rows))
    write_once("opener_v2_terms",table(terms))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Verification requires assertions")
    run(Path.home()/"Documents/ChatGPT/Gambling/outputs",Path.home()/"Downloads")
