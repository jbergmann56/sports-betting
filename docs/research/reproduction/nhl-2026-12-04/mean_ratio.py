"""Season-forward scaling of the original expanding goal means. Research only."""
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

import regulation_shape as shape
import tie_offset as t
from count_forward import HERE, holm, local, table
from november_linkage import write_once

PLAN = "0e014722cf7f0a4b73b357d99f1631d484f3801d9704a2544d49a3607d73d8f7"
VERSION = "NHL-COUNT-MEAN-RATIO-v1"


def ratio(years,forecast,actual,target):
    years,forecast,actual = map(np.asarray,(years,forecast,actual))
    if years.ndim!=1 or not years.shape==forecast.shape==actual.shape:
        raise ValueError("Misaligned histories")
    use = years==target-1
    m,y = forecast[use],actual[use]
    if not len(m) or not np.all(np.isfinite(m)&(m>1)) or not np.all(np.isfinite(y)&(y>0)):
        raise ValueError("Invalid preceding season")
    return y.sum()/m.sum()


def compute(fits,rows,projected):
    rates = t.tie.inputs()
    goals,_ = t.tie.outcomes(rates)
    year = np.array([int(r["year"]) for r in rates])
    forecast = np.array([float(r["EXP"]) for r in rates])
    training,outputs,result = [],[],{}
    for fit in fits:
        target = fit["target"]
        scale = ratio(year,forecast,goals,target)
        past = year==target-1
        assert past.sum()==fit["training_games"]==1400
        training.append(dict(version=VERSION,target=target,training=target-1,
                             cutoff=fit["prior_end_upper"],n=int(past.sum()),actual=int(goals[past].sum()),
                             prediction=forecast[past].sum(),scale=scale,tie_offset=fit["offset"]))
        original = forecast[year==target]
        subset = [r for r in rows if r["year"]==target]
        assert [r["game_id"] for r in subset]==[r["game_id"] for r in rates if int(r["year"])==target]
        assert np.array_equal(original,[r["mean"] for r in subset])
        _,p0,base = t.distribution(original,fit["offset"])
        scaled = original*scale
        _,p1,mass = t.distribution(scaled,fit["offset"])
        for j,r in enumerate(subset):
            i = int(r["game_id"])
            cutoff,_,parent,score,mode = projected[i]
            assert np.max(abs(base[j]-parent))<1e-12 and abs(p0[j]-r["offset_tie"])<1e-12
            assert cutoff.isoformat()==fit["prior_end_upper"]
            result[i] = (cutoff,parent,mass[j],score,mode)
            item = {k:r[k] for k in ("game_id","date","year","phase","week","role")}
            item.update(offset_mean=original[j],ratio_mean=scaled[j],offset_tie=p0[j],ratio_tie=p1[j],
                        final=score,tied=int(mode!="REG"))
            for k,q in (("offset",parent),("ratio",mass[j])):
                item.update({k+"_p6":q[6],k+"_p7":q[7],k+"_over65":q[7:].sum(),k+"_actual_mass":q[score]})
            outputs.append(item)
    assert len(result)==len(outputs)==2798
    return training,outputs,result


def schedule(rows,projected):
    # Reuse the parent evaluator with its first slot for the offset baseline.
    inputs = [dict(r,parent_tie=r["offset_tie"],offset_tie=r["ratio_tie"]) for r in rows]
    scores,tests = t.schedule_metrics(inputs,projected)
    obs = np.array([r["final"] for r in rows])
    errors = {}
    for k in ("offset","ratio"):
        errors[k] = np.array([r[k+"_mean"] for r in rows])-obs
    for r in scores:
        k = r["model"] = {"parent":"offset","offset":"ratio"}[r["model"]]
        idx = np.array([r["group"] in ("primary",str(g["year"]),g["phase"]) for g in rows])
        assert sum(idx)==r["n"]
        error = errors[k][idx]
        r.update(actual_mean=obs[idx].mean(),forecast_mean=(obs[idx]+error).mean(),
                 bias=error.mean(),mse=np.mean(error**2))
    tests.append(t.test_pair("mse",errors["ratio"]**2-errors["offset"]**2,[r["week"] for r in rows]))
    return scores,tests


def market(archive,projected):
    masses = {i:r[2] for i,r in projected.items()}
    ledger,metrics,bins,tests = shape.market_report(archive,masses,projected)
    quotes = []
    for q in ledger:
        quotes.append({k.replace("shape","ratio"):v for k,v in q.items()})
    for row in metrics+bins:
        if row["model"]=="shape":
            row["model"] = "ratio"
    return quotes,metrics,bins,tests


def run(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-29-nhl-mean-ratio-protocol.md",PLAN)
    local(HERE/"../../decisions/2026-12-29-nhl-tie-offset-protocol.md",t.PROTOCOL)
    with threadpool_limits(limits=1):
        fits,rows,parent = t.project(root)
        assert table(rows).encode()==local(HERE/"tie_offset_forecasts.csv",shape.FORECAST)
        archive = t.market_rows(root,parent)
        assert table(archive).encode()==local(HERE/"tie_offset_quotes.csv",shape.QUOTE)
        training,outputs,projected = compute(fits,rows,parent)
        scores,tests = schedule(outputs,projected)
        quotes,metrics,bins,extra = market(archive,projected)
        tests.extend(extra)
        assert len(tests)==len({r["pair"] for r in tests})==7
        adj = holm({r["pair"]:r["p_raw"] if r["p_raw"] is not None else 1. for r in tests})
        for r in tests:
            r["holm"] = adj[r["pair"]] if r["p_raw"] is not None else None
    for k,data in (("fits",training),("forecasts",outputs),("schedule",scores),("quotes",quotes),
                   ("market",metrics),("reliability",bins),("tests",tests)):
        write_once("mean_ratio_"+k,table(data))


if __name__=="__main__":
    run(Path.home()/"Documents/ChatGPT/Gambling/outputs")
