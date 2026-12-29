"""Historical prior-season regulation distribution, holding tie conversion fixed."""
from pathlib import Path

import numpy as np
from scipy.special import softmax
from scipy.stats import poisson
from threadpoolctl import threadpool_limits

import tie_offset as t
from count_forward import HERE, holm, local, table
from november_linkage import write_once

VERSION = "NHL-COUNT-REG-SHAPE-v1"
PLAN = "c0012094af3efff773a3dda41f9d1f91090a13f3e0b8e351c269d1128ae69337"
FORECAST = "0f2f6d0942a2b6d1ae6fd6e5abf664f4a1a8c740c1a58d5873b65126b41138e7"
QUOTE = "6f8ff4bed18945c6732d804cfc3035a8530b9aead42a72aafc547b310ed43317"
N = np.arange(81)


def prior(reg):
    reg = np.asarray(reg)
    if (reg.ndim!=1 or not np.issubdtype(reg.dtype,np.integer) or not reg.size
            or np.any((reg<0)|(reg>80)) or not reg.mean()>0):
        raise ValueError("Expected training regulation counts")
    counts = np.bincount(reg,minlength=len(N))
    pseudo = poisson.pmf(N,reg.mean())
    pseudo /= pseudo.sum()
    return counts,(counts+pseudo)/(len(reg)+1)


def tilt(hist,offset,mu):
    hist,mu = np.asarray(hist),np.asarray(mu)
    if (hist.shape!=N.shape or not np.all(hist>0) or abs(hist.sum()-1)>1e-10
            or mu.ndim!=1 or not mu.size or not np.all((mu>1)&(mu<80))):
        raise ValueError("Invalid histogram or mean")
    logp = np.log(hist)
    cond = t.rule(offset)
    def reg(b):
        return softmax(logp+b[:,None]*N,axis=1)
    lo = np.full(len(mu),-32.)
    hi = -lo
    for _ in range(60):
        mid = (lo+hi)/2
        above = reg(mid)@(N+cond)>mu
        lo,hi = np.where(above,lo,mid),np.where(above,mid,hi)
    b = (lo+hi)/2
    raw = reg(b)
    moved = raw*cond
    final = np.zeros((len(mu),82))
    final[:,:-1] = raw-moved
    final[:,1:] += moved
    assert np.all(final>=0) and not np.any(final[:,0])
    assert np.max(abs(final.sum(axis=1)-1))<1e-10
    assert np.max(abs(final@np.arange(82)-mu))<1e-10
    return b,raw,final


def forecast(fits,rows,projected):
    rates = t.tie.inputs()
    goals,finish = t.tie.outcomes(rates)
    years = np.array([int(r["year"]) for r in rates])
    reg = goals-(finish!="REG").astype(int)
    fitted,results,pmf = [],[],{}
    for f in fits:
        yr,a = f["target"],f["offset"]
        train = reg[years==yr-1]
        assert len(train)==f["training_games"]==1400
        counts,hist = prior(train)
        for j,n in enumerate(counts):
            fitted.append(dict(version=VERSION,year=yr,trained=yr-1,cutoff=f["prior_end_upper"],
                               offset=a,regulation=j,count=n,smoothed=hist[j]))
        subset = [r for r in rows if r["year"]==yr]
        mu = np.array([r["mean"] for r in subset])
        b,reg1,final1 = tilt(hist,a,mu)
        base = np.array([projected[int(r["game_id"])][2] for r in subset])
        raw = poisson.pmf(N,np.array([r["reg_mean"] for r in subset])[:,None])
        _,reg0,final0 = tilt(poisson.pmf(N,train.mean()),a,mu)
        assert np.max(abs(reg0-raw))<1e-10 and np.max(abs(final0[:,:-1]-base))<1e-10
        cond = t.rule(a)
        for j,r in enumerate(subset):
            i = int(r["game_id"])
            assert i not in pmf
            pmf[i] = final1[j]
            _,_,_,score,mode = projected[i]
            tied = int(mode!="REG")
            total = score-tied
            rec = {k:r[k] for k in ("game_id","date","year","phase","week","role","mean")}
            rec.update(tilt=b[j],regulation=total,tied=tied,final=score)
            for key,q,p in (("offset",raw[j],base[j]),("shape",reg1[j],final1[j])):
                shift = q[6]*cond[6]
                over = q[7:].sum()
                assert abs(p[7:].sum()-over-shift)<1e-10
                assert abs(p[6]-q[6]+shift)<1e-10 and abs(p[7]-q[7]-shift)<1e-10
                values = dict(reg6=q[6],reg7=q[7],reg_over=over,tie33=shift,
                              six=p[6],seven=p[7],over=p[7:].sum(),tie=q@cond,
                              reg_nll=-np.log(q[total]),final_nll=-np.log(p[score]),
                              tie_brier=(q@cond-tied)**2,over_brier=(p[7:].sum()-(score>=7))**2)
                rec.update({key+"_"+k:v for k,v in values.items()})
            results.append(rec)
    assert len(pmf)==len(results)==2798
    return fitted,results,pmf


def report(rows):
    get = lambda k:np.array([r[k] for r in rows])
    reg,tied,y = get("regulation"),get("tied"),get("final")
    obs = dict(reg6=reg==6,reg7=reg==7,reg_over=reg>=7,tie33=(reg==6)&(tied==1),
               six=y==6,seven=y==7,over=y>=7,tie=tied)
    assert np.all(obs["over"]==(obs["reg_over"]|obs["tie33"]))
    groups = {"primary":np.ones(len(y),bool)}
    for k in ("year","phase"):
        groups.update({str(v):get(k)==v for v in sorted(set(get(k)))})
    losses = ("reg_nll","final_nll","tie_brier","over_brier")
    metrics = []
    for group,idx in groups.items():
        for key in ("actual","offset","shape"):
            r = dict(group=group,model=key,games=int(idx.sum()))
            for k in list(obs)+list(losses):
                if key=="actual":
                    r[k] = obs[k][idx].mean() if k in obs else None
                else:
                    r[k] = get(key+"_"+k)[idx].mean()
            metrics.append(r)
    tests = [t.test_pair(k,get("shape_"+k)-get("offset_"+k),get("week")) for k in losses]
    return metrics,tests


def market_report(quotes,pmf,projected):
    # Existing evaluator calls its baseline 'parent' and challenger 'offset'.
    pairs,ledger = [],[]
    for q in quotes:
        item = {k:v for k,v in q.items() if not k.startswith(("parent","offset"))}
        base = item.copy()
        for suffix,value in zip(("_over","_under","_push",""),
                                 t.market.sides(pmf[q["game_id"]],q["line"]),strict=True):
            item["parent"+suffix] = base["offset"+suffix] = q["offset"+suffix]
            item["offset"+suffix] = base["shape"+suffix] = value
        pairs.append(item)
        ledger.append(base)
    metrics,bins,tests = t.evaluate_market(pairs,projected)
    for r in metrics+bins:
        r["model"] = {"market":"market","parent":"offset","offset":"shape"}[r["model"]]
    for r in tests:
        r["pair"] = r["pair"].replace("vs_parent","vs_offset")
    return ledger,metrics,bins,tests


def run(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-29-nhl-regulation-shape-protocol.md",PLAN)
    local(HERE/"../../decisions/2026-12-29-nhl-tie-offset-protocol.md",t.PROTOCOL)
    with threadpool_limits(limits=1):
        fits,rows,projected = t.project(root)
        assert table(rows).encode()==local(HERE/"tie_offset_forecasts.csv",FORECAST)
        archive = t.market_rows(root,projected)
        assert table(archive).encode()==local(HERE/"tie_offset_quotes.csv",QUOTE)
        hist,results,pmf = forecast(fits,rows,projected)
        schedule,tests = report(results)
        quotes,metrics,bins,extra = market_report(archive,pmf,projected)
        tests.extend(extra)
        assert len(tests)==len({r["pair"] for r in tests})==7
        adj = holm({r["pair"]:r["p_raw"] if r["p_raw"] is not None else 1. for r in tests})
        for r in tests:
            r["holm"] = adj[r["pair"]] if r["p_raw"] is not None else None
    for k,data in (("histogram",hist),("forecasts",results),("schedule",schedule),("quotes",quotes),
                   ("market",metrics),("reliability",bins),("tests",tests)):
        write_once("regulation_shape_"+k,table(data))


if __name__=="__main__":
    run(Path.home()/"Documents/ChatGPT/Gambling/outputs")
