"""NHL-RESEARCH-ELAPSED-PHASE-20261229-V1. Historical base fits only."""
import ast
from collections import defaultdict
from datetime import date, timedelta
from hashlib import sha256
from io import BytesIO
import json
from math import fsum, log, sqrt
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
import pandas as pd
from scipy.stats import t
from threadpoolctl import threadpool_limits

import structural_anchor as a
import week_inputs as lineage
from november_linkage import write_once

DESIGN = "8734482070540d6d4acc72e9f21c97e50d6da4d635fb665946b0bfcaa9f97621"
SUMMARY = "7ee95b18a2303eccc596481baf441301e6b72f6c558c0af51af08e258df1d5e4"


def diagnostic(z,master,base,ids):
    # Same reviewed, byte-pinned functions as structural_anchor.refit. No router.
    model = z.read("nhl_validation/model_nhl.py")
    raw = z.read("nhl_validation/data/raw/modern_nhl_schedule.json")
    assert sha256(model).hexdigest()==a.MODEL and sha256(raw).hexdigest()==a.RAW
    raw = json.loads(raw)
    scope = {k:getattr(a,k) for k in ("np","pd","norm","logit","make_pipeline",
                                      "StandardScaler","LogisticRegression","Ridge")}
    for body,names in ((model,{"prior_stats","features","prob_dist"}),
                       (a.checked(z,"nhl_validation/segment_nhl.py"),{"warmup_2020","base_history"})):
        defs = [n for n in ast.parse(body).body if isinstance(n,ast.FunctionDef) and n.name in names]
        assert len(defs)==len(names)
        exec(compile(ast.Module(body=defs,type_ignores=[]),"<pinned NHL functions>","exec"),scope)
    d = pd.concat([scope["warmup_2020"](raw),master],ignore_index=True)
    d = d.sort_values(["date","game_id"]).reset_index(drop=True)
    assert len(d)==7751 and d.game_id.is_unique
    stats = scope["prior_stats"](raw)
    before = scope["features"](d,stats)
    alt = d.copy(deep=True)
    mask = alt.game_id.isin(ids)
    assert set(alt.loc[mask,"game_id"])==ids and len(ids)==370
    assert (alt.loc[mask,"game_type"]=="R").all()
    assert alt.loc[mask,"season_end"].max()==2023
    alt.loc[mask,"analysis_week"] = alt.loc[mask,"season_week"]
    after = scope["features"](alt,stats)
    changed = (before!=after).any(axis=1)
    assert changed.equals(mask) and (before.early!=after.early).equals(mask)
    assert (after.loc[d.game_id==2021020333,
                  ["prior_missing","away_strength","away_gf","away_ga"]].values==[1,0,3,3]).all()
    result,_ = scope["base_history"](alt,after)
    result = result.set_index("game_id").loc[base.index]
    assert result[["date","season_end","home_goals","away_goals"]].equals(
           base[["date","season_end","home_goals","away_goals"]])
    for y in a.SIZES:
        b = base[base.season_end==y]
        assert b[before.columns].equals(result.loc[b.index,before.columns])
        for frame in (result.loc[b.index],b):
            assert (frame.base_fit_through_season==y-1).all()
            assert (frame.base_calibration_through_season==y-1).all()
        assert d.loc[d.season_end<y,"date"].max()<b.date.min()
    return result


def paired(obs,p,q,weeks):
    assert len(p)==len(q)==len(obs)==len(weeks)
    assert set(obs)<={0,1} and all(np.isfinite(x).all() and ((x>0)&(x<1)).all() for x in (p,q))
    first,second = [np.where(obs==1,x,1-x) for x in (p,q)]
    diff = np.log(first)-np.log(second)
    ref = np.array([log(x/y) for x,y in zip(first,second)])
    assert np.max(np.abs(diff-ref))<1e-14
    stats = a.clustered(diff,weeks)
    blocks = defaultdict(list)
    for week,v in zip(weeks,ref):
        blocks[week].append(v)
    n,g = len(diff),len(blocks)
    assert g>1
    estimate = fsum(ref)/n
    se = sqrt(g/(g-1)*fsum((fsum(x)-estimate*len(x))**2 for x in blocks.values()))/n
    omitted = [(fsum(ref)-fsum(x))/(n-len(x)) for x in blocks.values()]
    assert abs(stats["omit_min"]-min(omitted))<1e-13 and abs(stats["omit_max"]-max(omitted))<1e-13
    if se>1e-15:
        assert abs(2*t.cdf(-abs(estimate)/se,g-1)-stats["p_raw"])<1e-9
        assert abs(estimate+t.ppf(.975,g-1)*se-stats["high"])<1e-13
    else:
        assert "p_raw" not in stats
    return dict(delta=estimate,**{k:stats.get(k) for k in ("low","high","omit_min","omit_max","p_raw")})


def compare(base,alt):
    reference = lineage.w.saved("structural_anchor_summary.csv",SUMMARY)
    rows,contrasts = [],[]
    for y,n in a.SIZES.items():
        sample = base[base.season_end==y]
        assert len(sample)==n and sample.index.is_unique
        dates = [date.fromisoformat(d) for d in sample.date]
        weeks = [(d-timedelta(days=d.weekday())).isoformat() for d in dates]
        events = [a.outcomes(h,v) for h,v in zip(sample.home_goals,sample.away_goals)]
        for market,(field,_) in a.FIELDS.items():
            obs = np.array([e[market] for e in events])
            p = sample[field].to_numpy()
            q = alt.loc[sample.index,field].to_numpy()
            info = dict(year=y,market=market,games=n,dates=len(set(dates)),weeks=len(set(weeks)),
                        fragile=len(set(weeks))<12)
            for name,x in (("original",p),("elapsed",q)):
                rows.append(dict(**info,model=name,observed=obs.mean(),predicted=x.mean(),bias=(x-obs).mean(),
                                 brier=((x-obs)**2).mean(),log_loss=-np.log(np.where(obs==1,x,1-x)).mean()))
            anchor, = [r for r in reference if int(r["year"])==y and r["market"]==market and r["model"]=="anchor"]
            for k in ("observed","predicted","bias","brier","log_loss"):
                assert abs(float(anchor[k])-rows[-2][k])<1e-8
            result = paired(obs,p,q,weeks)
            assert abs(result["delta"]-(rows[-1]["log_loss"]-rows[-2]["log_loss"]))<1e-13
            if y!=2025:
                result["p_raw"] = None
            contrasts.append(dict(**info,mean_absolute_move=abs(q-p).mean(),max_move=abs(q-p).max(),
                                  brier_change=rows[-1]["brier"]-rows[-2]["brier"],**result,holm=None))
    primary = [r for r in contrasts if r["year"]==2025]
    assert len(primary)==3
    adj = a.holm({i:r["p_raw"] if r["p_raw"] is not None else 1. for i,r in enumerate(primary)})
    for i,r in enumerate(primary):
        if r["p_raw"] is not None:
            r["holm"] = adj[i]
    return rows,contrasts


def run(package):
    if not __debug__:
        raise RuntimeError("Assertions required")
    a.local(a.HERE/"../../decisions/2026-12-29-nhl-elapsed-phase-protocol.md",DESIGN)
    assert sha256(package.read_bytes()).hexdigest()==a.SEGMENTS
    ids = {int(r["game_id"]) for r in lineage.w.saved("week_source_phase.csv",lineage.PHASE)}
    with threadpool_limits(limits=1),ZipFile(package) as z:
        master = pd.read_csv(BytesIO(a.checked(z,a.MASTER)))
        a.clocks(master)
        base,folds = a.refit(z,master)
        assert len(folds)==5 and all(x["fields"]==39 for x in folds)
        print("Original replay",len(base),max(x["max_error"] for x in folds))
        alt = diagnostic(z,master,base,ids)
        metrics,tests = compare(base,alt)
    for name,records in (("metrics",metrics),("tests",tests)):
        for r in records:
            for k,v in r.items():
                if isinstance(v,(float,np.floating)):
                    r[k] = f"{v:.12f}"
        write_once("elapsed_phase_"+name,a.table(records))


if __name__=="__main__":
    run(Path(sys.argv[1]))
