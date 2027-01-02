"""Fixed historical recalibration study. No native holdout, quotes or production updates."""
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from threadpoolctl import threadpool_limits

import count_distribution as schedule
import count_tie as parent
from count_forward import HERE, PINS, clustered, count, holm, local, official, records, table

PROTOCOL = "944a5a423d95c4288e948e63c9902463612973c5b3e938fbe05fa8306aa44299"
PARENT = "fa1d3878bca82c87f28dd709c5e0e35d4c4ff00a23691a6b037463c8198f2c78"
VARIANTS = ("PRIOR","POOL","DECAY60")
COMPARISONS = (("PRIOR","EXP"),("POOL","EXP"),("DECAY60","EXP"),("POOL","PRIOR"),("DECAY60","POOL"))


def inputs(root):
    local(HERE/"../../decisions/2026-12-29-nhl-count-recency-protocol.md",PROTOCOL)
    fits = json.loads(local(HERE/"count_forward_fits.json",schedule.FITS))
    overlap = records(local(HERE/"count_forward_predictions.csv",fits["prediction_sha256"]))
    master = count.inputs(root)[0]
    d = master[master.season_end.between(2022,2025)]
    assert len(d)==5599 and (d.home_goals+d.away_goals==d.total_goals).all()
    official(d,local(HERE/"gs_v13_receipts.json",PINS["gs_v13_receipts.json"]))
    schedule.chronology(d)
    rates = parent.inputs()
    assert table(schedule.predict(d,fits,overlap)).encode()==local(HERE/"count_distribution_rates.csv",parent.RATES)
    predictions,_ = parent.forecasts(rates)
    assert table(predictions).encode()==local(HERE/"count_tie_predictions.csv",PARENT)
    y,ends = parent.outcomes(rates)
    master = d.set_index("game_id").to_dict("index")
    for r,g in zip(predictions,y,strict=True):
        row = master[int(r["game_id"])]
        assert r["date"]==row["date"] and g==row["total_goals"]
        r["year"] = int(r["year"])
        r["analysis_week"] = int(row["analysis_week"])
        r["role"] = row["validation_role"]
        assert r["role"]==("holdout_2025" if r["year"]==2025 else "development")
        assert (r["phase"]=="P")==(r["analysis_week"]>=91)
    return predictions,y,ends


def adjust(years,days,means,y):
    """Apply only past *unadjusted* forecasts and outcomes at least three dates old."""
    assert len(years)==len(days)==len(means)==len(y)
    assert np.all(np.diff(days)>=0) and np.all(np.diff(years)>=0)
    audit = []
    targets = np.flatnonzero(years>=2024)
    scaled = {k:np.full(len(years),np.nan) for k in VARIANTS}
    for day in np.unique(days[targets]):
        batch = np.flatnonzero(days==day)
        year = int(years[batch[0]])
        assert np.all(years[batch]==year)
        first = np.searchsorted(years,year-1)
        split = np.searchsorted(years,year)
        stop = np.searchsorted(days,day-3,side="right")
        assert first<split<=stop<=batch[0] and years[first]==year-1
        for k in VARIANTS:
            last = split if k=="PRIOR" else stop
            ages = day-days[first:last]
            assert min(ages)>=3
            weights = np.exp2(-ages/60.) if k=="DECAY60" else np.ones(len(ages))
            observed = np.sum(weights*y[first:last])
            exposure = np.sum(weights*means[first:last])
            ratio = (600.+observed)/(600.+exposure)
            assert np.isfinite(ratio) and ratio>0 and np.isnan(scaled[k][batch]).all()
            scaled[k][batch] = means[batch]*ratio
            volume = weights.sum()
            prior = weights[:split-first].sum()/volume
            audit.append(dict(date=date.fromordinal(int(day)).isoformat(),year=year,model=k,
                games_today=len(batch),history_through=date.fromordinal(int(days[last-1])).isoformat(),
                prior_games=split-first,current_games=last-split,weight=volume,
                effective_n=volume**2/np.sum(weights**2),prior_share=prior,current_share=1-prior,
                weighted_goals=observed,weighted_parent=exposure,multiplier=ratio))
    for k in VARIANTS:
        assert np.isfinite(scaled[k][targets]).all()
    return audit,targets,{"EXP":means[targets],**{k:v[targets] for k,v in scaled.items()}}


def project(rows,y):
    years = np.array([r["year"] for r in rows])
    days = np.array([date.fromisoformat(r["date"]).toordinal() for r in rows])
    means = np.array([r["EXP_mean"] for r in rows])
    audit,idx,adjusted = adjust(years,days,means,y)
    assert len(audit)==456*3 and len(idx)==2798
    output = [{key:rows[i][key] for key in ("game_id","date","year","role","phase","analysis_week","week")}
              for i in idx]
    distributions = {}
    for k,m in adjusted.items():
        reg,tie,mass = parent.distribution(m)
        distributions[k] = m,tie,mass
        for j,r in enumerate(output):
            r.update({k+"_mean":m[j],k+"_reg":reg[j],k+"_tie":tie[j],
                      k+"_six":mass[j,6],k+"_seven":mass[j,7]})
            if k=="EXP":
                assert all(abs(r[k+"_"+f]-rows[idx[j]][k+"_"+f])<1e-13
                           for f in ("mean","reg","tie","six","seven"))
    return audit,idx,output,distributions

def evaluate(rows,vectors,y,ends):
    years = np.array([r["year"] for r in rows])
    regular = np.array([r["phase"]=="R" for r in rows])
    early = np.array([r["analysis_week"]<=7 for r in rows])
    weeks = np.array([r["week"] for r in rows])
    groups = {"primary":np.ones(len(rows),dtype=bool),"2024":years==2024,"2025":years==2025}
    for name,mask in list(groups.items()):
        for label,subset in (("regular",regular),("playoffs",~regular),("first7",regular&early),
                             ("later",regular&~early)):
            groups[name+"_"+label] = mask&subset
    metrics,tests,losses = [],[],{}
    for k,(mu,tie,mass) in vectors.items():
        assert min(y)>0 and max(y)<mass.shape[1]
        probs = mass[np.arange(len(rows)),y]
        assert (probs>0).all()
        losses[k] = -np.log(probs)
        for key,mask in groups.items():
            blocks = len(set(weeks[mask]))
            err = mu[mask]-y[mask]
            metrics.append(dict(group=key,model=k,games=int(mask.sum()),weeks=blocks,fragile=blocks<12,
                observed=y[mask].mean(),forecast=mu[mask].mean(),bias=err.mean(),rmse=np.sqrt(np.mean(err**2)),
                log_loss=losses[k][mask].mean(),observed6=np.mean(y[mask]==6),predicted6=mass[mask,6].mean(),
                observed7=np.mean(y[mask]==7),predicted7=mass[mask,7].mean(),
                observed_tie=np.mean(ends[mask]!="REG"),predicted_tie=tie[mask].mean()))
    for a,b in COMPARISONS:
        delta = losses[a]-losses[b]
        stats = clustered(delta,weeks)
        tests.append(dict(pair=a+"-"+b,n=len(rows),weeks=len(set(weeks)),fragile=len(set(weeks))<12,
            mean=delta.mean(),**{key:stats.get(key) for key in ("low","high","omit_min","omit_max","p_raw")}))
    assert len(tests)==5
    adjusted = holm({r["pair"]:r["p_raw"] if r["p_raw"] is not None else 1. for r in tests})
    for r in tests:
        r["holm"] = adjusted[r["pair"]] if r["p_raw"] is not None else None
    return metrics,tests


def reports(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    with threadpool_limits(limits=1):
        rows,y,ends = inputs(root)
        audit,idx,projected,vectors = project(rows,y)
        output = dict(history=table(audit),predictions=table(projected))
        metrics,tests = evaluate(projected,vectors,y[idx],ends[idx])
        output.update(metrics=table(metrics),tests=table(tests))
    return output


if __name__=="__main__":
    for suffix,body in reports(Path(sys.argv[1])).items():
        path = HERE/f"count_recency_{suffix}.csv"
        if path.exists():
            assert path.read_text(encoding="utf8")==body,path
        else:
            with path.open("x",encoding="utf8",newline="") as f:
                f.write(body)
        print(path.name,sha256(body.encode()).hexdigest())
