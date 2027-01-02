"""NHL-DAY0-OU-PRIOR-SEASONS-v1. Retrospective probability diagnostics only."""
from collections import defaultdict
from hashlib import sha256
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from threadpoolctl import threadpool_limits

import count_tie_market as parent
from count_forward import HERE,band,calibration,clustered,holm,local,records,table
import november_day0 as day0
import november_day0_sources as sources
from november_linkage import write_once

PROTOCOL = "159847d530eefff28dd521e9ba42d9f8e02b37ec9123f4c53a474e3ac54a24bb"
REPLAY = "3fa98901c2170d6abf0780aab03d1aa43176da7ac05fd0a2ed0f7c04178b85ba"
METHODS = ("market","DAY0","EXP","TIE_EXP")


def train(rows,year,targets):
    train = [r for r in rows if int(r["year"])<year and r["market"]=="OU"]
    assert set(int(r["year"]) for r in train)<=set(range(2021,year))
    assert len({r["game_id"] for r in train})*2==len(train)
    assert max(r["date"] for r in train)<min(r["date"] for r in targets)
    assert not {r["game_id"] for r in train}.intersection(str(r["game_id"]) for r in targets)
    body = day0.render(train,list(train[0]))
    with TemporaryDirectory() as tmp:
        path = Path(tmp)/"prior.csv"
        path.write_bytes(body)
        fitted = sources.router()["historical_segments"](path)
    return fitted,dict(year=year,games=len(train)//2,last=max(r["date"] for r in train),
                       first_target=min(r["date"] for r in targets),sha256=sha256(body).hexdigest())


def estimate(rt,params,line,prices):
    market = rt["no_vig"](*prices)
    pair = []
    for side,price,q in zip(("over","under"),prices,market,strict=True):
        segment = rt["total_segment"](side,line)
        row = rt["evaluate_prob"](price,"OU",side,segment,q,params)
        assert row["fitted_segment_count"]>0
        pair.append(row)
    rt["enforce_pair"](*pair)
    push = sum(r["p_push"] for r in pair)/2 if line.is_integer() else 0.
    conditional = pair[0]["coherent_conditional_p"]
    assert 0<conditional<1 and 0<=push<1
    assert not line.is_integer() or push>0
    return dict(DAY0=conditional,DAY0_over=conditional*(1-push),
                DAY0_under=pair[1]["coherent_conditional_p"]*(1-push),DAY0_push=push)


def project(root,downloads):
    local(HERE/"../../decisions/2026-12-29-nhl-integer-totals-protocol.md",PROTOCOL)
    _,rows,totals = parent.reproduce(root)
    assert table(rows).encode()==local(HERE/"count_tie_market_predictions.csv",REPLAY)
    _,controls,*_ = day0.inputs()
    training = sources.push_history(downloads,day0.build("accurate")[1])
    assert table(training).encode()==local(HERE/"november_day0_pushes.csv",
        "acbda0cf815552dfbe1c1da2f07b971c7717611a92ed1137e2d3b99265822f2a")
    rt = sources.router()
    sides = defaultdict(dict)
    for r in records(local(HERE/"selected_game_boards.csv",parent.parent.PINS["selected_game_boards.csv"])):
        if r["market"]=="Total":
            sides[int(r["game_id"])][r["side"]] = r
    assert len(sides)==218
    fits = []
    for year in (2023,2024,2025):
        fold = [r for r in rows if r["year"]==year]
        params,info = train(records(controls.read_bytes()),year,fold)
        fits.append(info)
        for r in fold:
            board = sides[r["game_id"]]
            assert all(float(q["handicap"])==r["line"] and q["capture_utc"]==r["capture"] for q in board.values())
            prices = [day0.price(board[s]["american"]) for s in "OU"]
            assert abs(rt["no_vig"](*prices)[0]-r["market"])<1e-12
            r.update(estimate(rt,params,r["line"],prices))
            r.update(goals=int(totals[r["game_id"]]),issuance="UNVERIFIED")
    assert len(rows)==len({r["game_id"] for r in rows})==175
    return fits,rows


def losses(rows,k):
    whole = [r for r in rows if float(r["line"]).is_integer()]
    decisive = [r for r in rows if r["goals"]!=r["line"]]
    out = dict(binary=np.array([-math.log(r[k] if r["goals"]>r["line"] else 1-r[k]) for r in decisive]))
    if k!="market":
        for r in rows:
            assert abs(sum(r[k+t] for t in ("_over","_under","_push"))-1)<1e-12
            assert abs(r[k+"_over"]/(1-r[k+"_push"])-r[k])<1e-12
            assert float(r["line"]).is_integer() or r[k+"_push"]==0
        out["three"] = np.array([-math.log(r[k+("_push" if r["goals"]==r["line"] else
            "_over" if r["goals"]>r["line"] else "_under")]) for r in rows])
        out["push"] = np.array([-math.log(r[k+"_push"] if r["goals"]==r["line"] else 1-r[k+"_push"]) for r in whole])
    return out


def evaluate(rows):
    metrics,bins,pushes,tests = [],[],[],[]
    primary = [r for r in rows if r["year"]>=2024]
    assert len(primary)==163 and len({r["date"] for r in primary})==30
    for group,sample in [("primary",primary)]+[(str(y),[r for r in rows if r["year"]==y]) for y in (2023,2024,2025)]:
        loss = {k:losses(sample,k) for k in METHODS}
        decisive = [r for r in sample if r["goals"]!=r["line"]]
        whole = [r for r in sample if float(r["line"]).is_integer()]
        obs = np.array([int(r["goals"]>r["line"]) for r in decisive])
        market = np.array([r["market"] for r in decisive])
        for k in METHODS:
            p = np.array([r[k] for r in decisive])
            intercept,slope = calibration(obs,p)
            metrics.append(dict(group=group,model=k,games=len(sample),decisive=len(p),whole=len(whole),
                over=obs.mean(),forecast=p.mean(),bias=np.mean(p-obs),brier=np.mean((p-obs)**2),
                intercept=intercept,slope=slope,**{t:loss[k][t].mean() if t in loss[k] and len(loss[k][t]) else None
                for t in ("binary","three","push")}))
            for bucket in ("below48","48to52","52plus"):
                mask = np.array([band(q)==bucket for q in market])
                bins.append(dict(group=group,model=k,band=bucket,n=int(mask.sum()),
                    model_minus_market=np.mean(p[mask]-market[mask]) if mask.any() else None,
                    observed_minus_market=np.mean(obs[mask]-market[mask]) if mask.any() else None))
            if k!="market":
                for line in (6,7):
                    subset = [r for r in whole if r["line"]==line]
                    pushes.append(dict(group=group,model=k,line=line,games=len(subset),
                        weeks=len({r["week"] for r in subset}),observed=sum(r["goals"]==line for r in subset),
                        expected=sum(r[k+"_push"] for r in subset) if subset else None))
        if group=="primary":
            for score,subset in [("binary",decisive),("three",sample),("push",whole)]:
                weeks = np.array([r["week"] for r in subset])
                for k in ("market","EXP","TIE_EXP"):
                    if score not in loss[k]:
                        continue
                    delta = loss["DAY0"][score]-loss[k][score]
                    stats = clustered(delta,weeks)
                    tests.append(dict(test=score+"_DAY0-"+k,n=len(delta),weeks=len(set(weeks)),
                        fragile=len(set(weeks))<12,mean=delta.mean(),
                        **{x:stats.get(x) for x in ("low","high","omit_min","omit_max","p_raw")}))
    assert len(tests)==7
    adj = holm({r["test"]:r["p_raw"] if r["p_raw"] is not None else 1. for r in tests})
    for r in tests:
        r["holm"] = adj[r["test"]] if r["p_raw"] is not None else None
    return dict(metrics=metrics,bins=bins,pushes=pushes,tests=tests)


if __name__=="__main__":
    with threadpool_limits(limits=1):
        fits,rows = project(*map(Path,sys.argv[1:]))
        results = dict(fits=fits,predictions=rows,**evaluate(rows))
        for key,data in results.items():
            write_once("integer_totals_"+key,table(data))
