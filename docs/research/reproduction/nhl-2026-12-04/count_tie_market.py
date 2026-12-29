"""Fixed tie-adjusted totals comparison on the original archived Bovada selection."""
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

import numpy as np
from threadpoolctl import threadpool_limits

import count_forward as parent
import count_tie as tie
from count_forward import HERE, VERSIONS, band, calibration, clustered, holm, local, table

PROTOCOL = "33bf56e76e86976b0da236e6668747a898738710baee0c4d958286a0bd62f3e7"
SCREEN = "f80b1b9fec0249b8d9b86bee7832d24b3301e3eca6411f1678c7716ea2683026"
PARENT = "5fc6bc93486d45f36913c17b1beb5348a8c8248d6f3e33cdb1a4709181451d86"
TIE = "fa1d3878bca82c87f28dd709c5e0e35d4c4ff00a23691a6b037463c8198f2c78"
METHODS = ("market","EXP","TIE_EXP","ONE","TIE_ONE")


def counts(flow):
    groups = sorted({(r["year"],r["population"]) for r in flow})
    rows = []
    for year,population in groups:
        c = Counter(r["status"] for r in flow if (r["year"],r["population"])==(year,population))
        rows.append(dict(year=year,population=population,boards=sum(c.values()),
                         team_only=c["BLOCKED_TEAM"],league_only=c["BLOCKED_LEAGUE"],
                         both=c["BLOCKED_TEAM_AND_LEAGUE"],eligible=c["ELIGIBLE"]))
    return rows


def sides(pmf,line):
    assert line > 0 and 2*line == int(2*line) and line < len(pmf)-1
    under = float(sum(pmf[:math.ceil(line)]))
    push = float(pmf[int(line)]) if float(line).is_integer() else 0.
    over = 1-under-push
    assert min(over,under)>0 and push>=0 and abs(sum(pmf[math.floor(line)+1:])-over)<1e-10
    return over,under,push,over/(1-push)


def reproduce(root):
    local(HERE/"../../decisions/2026-12-29-nhl-count-tie-market-protocol.md",PROTOCOL)
    master = parent.count.inputs(root)[0]
    d = master[master.season_end.between(2022,2025)]
    assert len(d)==5599 and (d.total_goals==d.home_goals+d.away_goals).all()
    flow,boards = parent.screen(root,d)
    assert table(flow).encode() == local(HERE/"count_forward_screen.csv",SCREEN)
    fits,means = parent.train(d,flow)
    manifest = json.loads(local(HERE/"count_forward_fits.json",tie.FITS))
    assert fits==manifest["folds"] and manifest["prediction_sha256"]==PARENT
    projected = parent.project(flow,boards,means)
    assert table(projected).encode()==local(HERE/"count_forward_predictions.csv",PARENT)
    rates = tie.inputs()
    forecasts,vectors = tie.forecasts(rates)
    assert table(forecasts).encode()==local(HERE/"count_tie_predictions.csv",TIE)
    indices = {int(r["game_id"]):i for i,r in enumerate(rates)}
    assert len(projected)==len({r["game_id"] for r in projected})==175
    for r in projected:
        i = indices[r["game_id"]]
        assert r["date"]==rates[i]["date"] and r["week"]==rates[i]["week"]
        for k in VERSIONS:
            m,_,_,mass = vectors[k]
            assert abs(m[i]-r[k+"_mu"])<1e-13
            key = "TIE_"+k
            a,b,p,q = sides(mass[i],r["line"])
            r.update({key+"_over":a,key+"_under":b,key+"_push":p,key:q})
    return counts(flow), projected, d.set_index("game_id").total_goals


def summarize(rows,group,metrics,bins,pushes):
    line = np.array([r["line"] for r in rows])
    y = np.array([r["goals"] for r in rows])
    valid = y!=line
    weeks = np.array([r["week"] for r in rows])
    actual = (y[valid]>line[valid]).astype(int)
    market = np.array([r["market"] for r in rows])[valid]
    binary,three = {},{}
    for k in METHODS:
        p = np.array([r[k] for r in rows])[valid]
        assert len(p)>0 and np.all((p>0)&(p<1))
        binary[k] = -np.where(actual,np.log(p),np.log1p(-p))
        intercept,slope = calibration(actual,p)
        if k!="market":
            probability = [r[k+("_over" if t>l else "_under" if t<l else "_push")]
                           for r,t,l in zip(rows,y,line,strict=True)]
            assert min(probability)>0
            three[k] = -np.log(probability)
            for label in ("below48","48to52","52plus"):
                mask = np.array([band(q)==label for q in market])
                bins.append(dict(group=group,model=k,band=label,n=int(mask.sum()),
                    model_minus_market=np.mean(p[mask]-market[mask]) if mask.any() else None,
                    actual_minus_market=np.mean(actual[mask]-market[mask]) if mask.any() else None))
            for l in (6,7):
                mask = line==l
                if mask.any():
                    q = np.array([r[k+"_push"] for r in rows])[mask]
                    pushes.append(dict(group=group,model=k,line=l,n=int(mask.sum()),
                        observed=int(sum(y[mask]==l)),expected=q.sum(),
                        observed_rate=np.mean(y[mask]==l),expected_rate=q.mean()))
        metrics.append(dict(group=group,model=k,games=len(rows),decisive=len(p),pushes=int(sum(~valid)),
            weeks=len(set(weeks)),decisive_weeks=len(set(weeks[valid])),fragile=len(set(weeks[valid]))<12,
            observed_over=actual.mean(),mean_p=p.mean(),bias=np.mean(p-actual),brier=np.mean((p-actual)**2),
            log_loss=binary[k].mean(),intercept=intercept,slope=slope,
            three_loss=three[k].mean() if k!="market" else None))
    return binary,three,weeks[valid],weeks

def evaluate(rows,totals):
    data = [dict(r,goals=int(totals[r["game_id"]])) for r in rows]
    primary = [r for r in data if r["year"] in (2024,2025)]
    assert len(primary)==163 and len({r["date"] for r in primary})==30
    metrics,bins,pushes,tests = [],[],[],[]
    def group(subset,key):
        return summarize(subset,key,metrics,bins,pushes)
    binary,three,decisive,all_weeks = group(primary,"primary")
    assert len(decisive)==156
    for year in (2023,2024,2025):
        group([r for r in data if r["year"]==year],str(year))
    for pop in ("complete_date","partial_date"):
        group([r for r in primary if r["population"]==pop],pop)
    for whole in (True,False):
        group([r for r in primary if r["line"].is_integer()==whole],"whole" if whole else "half")
    for k in VERSIONS:
        adjusted = "TIE_"+k
        for family,ref,loss,weeks in (("binary",k,binary,decisive),("binary","market",binary,decisive),
                                      ("three",k,three,all_weeks)):
            delta = loss[adjusted]-loss[ref]
            stats = clustered(delta,weeks)
            tests.append(dict(test=family+"_"+adjusted+"-"+ref,n=len(weeks),weeks=len(set(weeks)),
                fragile=len(set(weeks))<12,mean=delta.mean(),
                **{field:stats.get(field) for field in ("low","high","omit_min","omit_max","p_raw")}))
    assert len(tests)==6
    adj = holm({r["test"]:r["p_raw"] if r["p_raw"] is not None else 1. for r in tests})
    for r in tests:
        r["holm"] = adj[r["test"]] if r["p_raw"] is not None else None
    return dict(metrics=metrics,bins=bins,pushes=pushes,tests=tests)


def reports(root):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    with threadpool_limits(limits=1):
        flow,rows,totals = reproduce(root)
        result = dict(flow=table(flow),predictions=table(rows))
        result.update({name:table(data) for name,data in evaluate(rows,totals).items()})
    return result


if __name__=="__main__":
    for name,body in reports(Path(sys.argv[1])).items():
        path = HERE/f"count_tie_market_{name}.csv"
        if path.exists():
            assert path.read_text(encoding="utf8")==body, path
        else:
            with path.open("x",encoding="utf8",newline="") as f:
                f.write(body)
        print(path.name,sha256(body.encode()).hexdigest())
