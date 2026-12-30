"""Phase effects in historical NHL Over 6.5 errors. No operational forecasts."""
from hashlib import sha256
import sys

import numpy as np

import count_frequency as freq
from count_forward import HERE,local,table
from november_linkage import write_once

PLAN = "8f77b67f6c7a37ff736cb484888cea3eda8213e540fa853f2b94f4404166761f"
PINS = {
    "summary":"d8dd441969c584af7733f000e6fd12679940ecf1fd04e4939d45e8a5d16afccb",
    "scores":"5d7a7085dcd792e4dbb4b6ed25b93b2b781c0c3bb616968509845bab2f3216fe",
    "weeks":"d1d61edb015b70605e3dec85cf22c4bba2e3110e4b67e4debe407af54a472925",
    "phases":"34e73183389d5276aee35c0825b71616da1e17e38e35bde312e8723af716c0b4",
}
PHASES = ("R","P")


def split(p,y,phase,rate):
    assert len(p)==len(y)==len(phase)>0 and set(phase)<=set(PHASES)
    assert np.isin(y,[0,1]).all() and np.all((p>0)&(p<1)) and 0<rate<1
    level = (p.mean()-y.mean())**2-(rate-y.mean())**2
    bv,bc,wv,wc = 0.,0.,0.,0.
    for k in set(phase):
        keep = phase==k
        x,z = p[keep],y[keep]
        dx,dz = x.mean()-p.mean(),z.mean()-y.mean()
        bv += keep.mean()*dx**2
        bc += keep.mean()*dx*dz
        wv += keep.mean()*x.var()
        wc += keep.mean()*np.mean((x-x.mean())*(z-z.mean()))
    delta = np.mean((p-y)**2-(rate-y)**2)
    assert abs(delta-level-(bv-2*bc)-(wv-2*wc))<1e-13
    assert abs(bv+wv-p.var())<1e-13
    return dict(bias_change=level,between_variance=bv,between_covariance=bc,between=bv-2*bc,
                within_variance=wv,within_covariance=wc,within=wv-2*wc,delta=delta)


def summary(p,y,prior,overall):
    assert 0<prior<1 and 0<overall<1
    a,metrics = freq.comparison(p,y,prior)
    d = {k:a[k] for k in ("observed","predicted","bias")}
    for name,(m,b) in metrics.items():
        base = (overall-y)**2 if name=="brier" else -np.log(np.where(y==1,overall,1-overall))
        d.update({name:m.mean(),"prior_"+name:b.mean(),"overall_"+name:base.mean(),
                  "vs_phase_"+name:(m-b).mean(),"phase_vs_all_"+name:(b-base).mean()})
    return d


def limits(base,omits):
    valid = [x for x in omits if x is not None]
    assert valid
    return dict(full=base,omissions=len(omits),missing=len(omits)-len(valid),
                minimum=min(valid),maximum=max(valid),reversals=sum(x*base<0 for x in valid),
                ties=valid.count(0.))


def run():
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-30-nhl-count-phase-protocol.md",PLAN)
    parent = freq.run()
    for name,digest in PINS.items():
        assert table(parent[name]).encode()==local(HERE/("count_frequency_"+name+".csv"),digest)
    rates = freq.ranking.tie.inputs()
    goals,_ = freq.ranking.tie.outcomes(rates)
    official = [dict(r,total=int(t)) for r,t in zip(rates,goals,strict=True)]
    out = dict(scores=[],components=[],ranges=[])
    for year,rows,ref in freq.inputs():
        last = [r for r in official if int(r["year"])==int(year)-1]
        assert max(r["date"] for r in last)<min(r["date"] for r in rows)
        group = lambda data,k:[r for r in data if r["phase"]==k]
        refs = {k:freq.prior(group(last,k),group(rows,k)) for k in PHASES}
        assert sum(a["prior_overs"] for a in refs.values())==ref["prior_overs"]
        y,phase,w = [np.array([r[k] for r in rows]) for k in ("observed","phase","week")]
        weeks = sorted(set(w))
        assert set(phase)==set(PHASES)
        for model in freq.ranking.MODELS:
            key = dict(year=year,model=model)
            p = np.array([r[model] for r in rows])
            past, = [a for a in parent["summary"] if all(a[k]==v for k,v in key.items())]
            history = []
            for omit in [""]+weeks:
                keep = w!=omit
                c = split(p[keep],y[keep],phase[keep],ref["rate"])
                out["components"].append(dict(**key,omitted=omit,games=sum(keep),
                    missing_phases=2-len(set(phase[keep])),**c))
                if not omit:
                    assert abs(c["delta"]-past["brier_change"])<1e-13
                vals = {("all",k):c[k] for k in ("bias_change","between","within","delta")}
                for k in PHASES:
                    mask = keep&(phase==k)
                    if not mask.any():
                        continue
                    stats = summary(p[mask],y[mask],refs[k]["rate"],ref["rate"])
                    for metric in ("brier","log_loss"):
                        for prefix in ("vs_phase_","phase_vs_all_"):
                            field = prefix+metric
                            vals[k,field] = stats[field]
                            stats["weighted_"+field] = stats[field]*sum(mask)/sum(keep)
                            vals["all",field] = vals.get(("all",field),0.)+stats["weighted_"+field]
                    if not omit:
                        out["scores"].append(dict(**key,phase=k,games=sum(mask),weeks=len(set(w[mask])),
                            overs=sum(y[mask]),**refs[k],all_rate=ref["rate"],**stats))
                assert abs(vals["all","vs_phase_brier"]+vals["all","phase_vs_all_brier"]-c["delta"])<1e-13
                history.append(vals)
            for (k,metric),base in history[0].items():
                values = [v.get((k,metric)) for v in history[1:]]
                out["ranges"].append(dict(**key,phase=k,metric=metric,**limits(base,values)))
    assert [len(r) for r in out.values()]==[20,385,160]
    return out


if __name__=="__main__":
    for name,rows in run().items():
        body = table(rows)
        print(name,len(rows),sha256(body.encode()).hexdigest())
        if "--save" in sys.argv:
            write_once("count_phase_"+name,body)
