"""NHL-RESEARCH-REGULAR-TRAIN-20261229-V1. Structural training comparison only."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
import pandas as pd
from scipy.special import ndtr, logit
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits

import base_training as bt
import structural_anchor as a
from november_linkage import pin, write_once

DESIGN = "bff7e5ab8e2351110b80215baa85ed077b72307895d4789218f2033b8f994452"
DRAWS = 20000
SEED = 20261229
MARKETS = ("ML","PL","OU")


def mass(mean,sd,grid):
    assert sd>0 and np.isfinite(mean).all()
    delta = grid[None,:]-mean[:,None]
    z = np.maximum(ndtr((delta+.5)/sd)-ndtr((delta-.5)/sd),1e-15)
    return z/z.sum(axis=1,keepdims=True)


def forecasts(win,margin,total,ms,ts):
    # Positive margin mass is calibrated to the ML probability. No final ties.
    pos = np.arange(1,31)
    goals = np.arange(41)
    cover = win*mass(margin,ms,pos)[:,1:].sum(axis=1)
    over = mass(total,ts,goals)[:,7:].sum(axis=1)
    result = np.column_stack((win,cover,over))
    assert ((result>0)&(result<1)).all() and (cover<=win).all()
    return result


def roster(data,year,regular):
    eligible = data.game_type.eq("R") if regular else data.game_type.isin(["R","P"])
    train = eligible & data.season_end.lt(year)
    hold = eligible & data.season_end.eq(year)
    past = train & data.season_end.gt(2020)
    assert train.any() and hold.any() and data.loc[train,"date"].max()<data.loc[hold,"date"].min()
    return train,hold,past


def fit(data,x,regular):
    prior = pd.DataFrame(index=data.index,columns=["raw","home_goal_margin","total_goals"],dtype=float)
    outputs, ledger = [],[]
    for year in range(2021,2026):
        train,hold,past = roster(data,year,regular)
        assert prior.dropna().index.equals(data.index[past])
        vals = x.loc[train,bt.WIN].to_numpy()
        mu,_,scale = bt.scale(vals)
        if regular:
            assert mu[bt.WIN.index("playoff")]==0 and scale[bt.WIN.index("playoff")]==1
        model = LogisticRegression(C=.1,max_iter=2000).fit((vals-mu)/scale,data.loc[train,"home_win"])
        raw = model.predict_proba((x.loc[hold,bt.WIN].to_numpy()-mu)/scale)[:,1]
        prior.loc[hold,"raw"] = raw
        win = raw
        if past.any():
            old = logit(prior.loc[past,"raw"].to_numpy().clip(.001,.999))
            mapping = LogisticRegression(C=10,max_iter=2000).fit(old[:,None],data.loc[past,"home_win"])
            win = mapping.predict_proba(logit(raw.clip(.001,.999))[:,None])[:,1]
        values = {}
        for k,cols in (("home_goal_margin",bt.MARGIN),("total_goals",bt.TOTAL)):
            fitted,warm = bt.ridge(x.loc[train,cols].to_numpy(),data.loc[train,k].to_numpy(),x.loc[hold,cols].to_numpy())
            residual = (data.loc[past,k]-prior.loc[past,k]).to_numpy() if past.any() else warm
            values[k] = (fitted+residual.mean(),residual.std(ddof=1))
            prior.loc[hold,k] = fitted
        margin,ms = values["home_goal_margin"]
        total,ts = values["total_goals"]
        result = forecasts(win,margin,np.maximum(.1,total),ms,ts)
        outputs.append(pd.DataFrame(result,columns=MARKETS,index=data.loc[hold,"game_id"]))
        ledger.append(dict(year=year,training="regular" if regular else "all",train_n=train.sum(),
                           through=data.loc[train,"date"].max(),first=data.loc[hold,"date"].min(),
                           calibration_n=past.sum(),residual_n=len(residual),forecast_n=hold.sum(),
                           margin_sd=ms,total_sd=ts))
    return pd.concat(outputs),ledger


def blocks(dates,width):
    assert width in (1,2)
    days = pd.DatetimeIndex(dates)
    assert not days.hasnans and days.is_monotonic_increasing
    start = days[0]-pd.Timedelta(days=days[0].weekday())
    return np.asarray((days-start).days//(width*7))


def resample(delta,keys,rng,draws=DRAWS):
    # Sample whole occupied blocks jointly across markets. Ratio of sums weights games equally.
    labels,inv,n = np.unique(keys,return_inverse=True,return_counts=True)
    g = len(labels)
    assert g>1 and delta.shape==(len(keys),3) and np.isfinite(delta).all()
    sums = np.zeros((g,3))
    np.add.at(sums,inv,delta)
    effect = delta.mean(axis=0)
    centered = sums-n[:,None]*effect
    index = rng.integers(0,g,size=(draws,g))
    denom = n[index].sum(axis=1)[:,None]
    dist = sums[index].sum(axis=1)/denom
    null = centered[index].sum(axis=1)/denom
    assert np.allclose(null,dist-effect,atol=1e-14,rtol=0)
    lo,hi = np.quantile(dist,[.025,.975],axis=0)
    p = (1+(abs(null)>=abs(effect)-1e-15).sum(axis=0))/(1+draws)
    return g,lo,hi,p


def compare(data,base,alt):
    assert base.index.is_unique and alt.index.is_unique
    metrics,tests = [],[]
    rng = np.random.default_rng(SEED)
    for year in (2024,2025):
        sample = data[(data.season_end==year)&data.game_type.eq("R")]
        ids = sample.game_id
        assert len(ids)==1312 and ids.is_unique
        obs = np.array([[r[k] for k in MARKETS] for r in
                        (a.outcomes(h,v) for h,v in zip(sample.home_goals,sample.away_goals))])
        p,q = (df.loc[ids,list(MARKETS)].to_numpy() for df in (base,alt))
        assert p.shape==q.shape==obs.shape and all(((z>0)&(z<1)).all() for z in (p,q))
        diff = (q-obs)**2-(p-obs)**2
        loss = lambda z:-np.log(np.where(obs==1,z,1-z))
        for j,k in enumerate(MARKETS):
            metrics.append(dict(year=year,market=k,n=len(ids),events=obs[:,j].sum(),
                observed=obs[:,j].mean(),all_mean=p[:,j].mean(),regular_mean=q[:,j].mean(),
                all_bias=(p-obs)[:,j].mean(),regular_bias=(q-obs)[:,j].mean(),
                mean_move=abs(q-p)[:,j].mean(),max_move=abs(q-p)[:,j].max(),
                all_brier=((p-obs)**2)[:,j].mean(),regular_brier=((q-obs)**2)[:,j].mean(),
                all_log=loss(p)[:,j].mean(),regular_log=loss(q)[:,j].mean(),
                log_change=(loss(q)-loss(p))[:,j].mean()))
        for width in (1,2):
            g,lo,hi,raw = resample(diff,blocks(sample.date,width),rng)
            for j,k in enumerate(MARKETS):
                tests.append(dict(year=year,market=k,width=width,blocks=g,brier_change=diff[:,j].mean(),
                                  low=lo[j],high=hi[j],p_raw=raw[j],holm=None))
    for width in (1,2):
        family = {i:r["p_raw"] for i,r in enumerate(tests) if r["width"]==width}
        assert len(family)==6
        for i,value in a.holm(family).items():
            tests[i]["holm"] = value
    return metrics,tests


def reproduce(path):
    if not __debug__:
        raise RuntimeError("Assertions required")
    a.local(a.HERE/"../../decisions/2026-12-29-nhl-postseason-training-protocol.md",DESIGN)
    pin(path.read_bytes(),a.SEGMENTS)
    with ZipFile(path) as z:
        master = pd.read_csv(BytesIO(a.checked(z,a.MASTER)))
        a.clocks(master)
        ref,rows = a.refit(z,master)
        assert len(rows)==5 and all(r["fields"]==39 for r in rows)
        saved = pd.read_csv(BytesIO(a.checked(z,a.BASE)))
        data,rates = bt.prepare(json.loads(pin(z.read(bt.SCHEDULE),bt.RAW)),master,saved)
    x = bt.features(data,rates)
    use = data.season_end.gt(2020)
    bt.check(x.loc[use],saved[x.columns])
    base,folds = fit(data,x,False)
    assert base.index.equals(ref.index)
    gap = bt.check(base,ref[[a.FIELDS[m][0] for m in MARKETS]])
    archived = bt.check(base,saved[[a.FIELDS[m][0] for m in MARKETS]])
    print("full replay, independent, archived",max(r["max_error"] for r in rows),gap,archived)
    alt,regular = fit(data,x,True)
    assert alt.index.tolist()==data.loc[use & data.game_type.eq("R"),"game_id"].tolist()
    assert (regular[-1]["train_n"],regular[-1]["calibration_n"])==(5886,4804)
    metrics,tests = compare(data,base,alt)
    reports = {}
    for label,items in (("folds",folds+regular),("metrics",metrics),("tests",tests)):
        for r in items:
            for k,v in r.items():
                if isinstance(v,(float,np.floating)):
                    r[k] = f"{v:.12f}"
        reports[label] = a.table(items)
    return master,base,alt,reports


def run(path,save):
    _,_,_,reports = reproduce(path)
    for label,body in reports.items():
        if save:
            write_once("postseason_training_"+label,body)
        else:
            print(body,sha256(body.encode()).hexdigest())


if __name__=="__main__":
    with threadpool_limits(1):
        run(Path(sys.argv[1]),"--save" in sys.argv)
