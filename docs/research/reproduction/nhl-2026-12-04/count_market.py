"""Representativeness of archived NHL Over 6.5 quotes. No forecast issuance inferred."""
from collections import Counter,defaultdict
from datetime import datetime,timezone
from hashlib import sha256
import json
import sys
from zipfile import ZipFile

import numpy as np

import count_phase as parent
from count_forward import HERE,PINS,local,records,table
from november_linkage import write_once

PLAN = "ce3d45c891ff202a6914a358a4f8bb22f662d2c255596be748186ed960bb0edd"
MARKET = "79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419"
PHASE = {
    "scores":"e633f000b5f305e30056014ec5383e4c865a4792982db4a3ff84722341d26273",
    "components":"25947b6a929af9b2b09f3f0682f2c95ea61e29ef265d2cb520629bedd23033f1",
    "ranges":"56bdcaf19337044270c570ce1624705cfa67977431fbdb0441cc1554e54f1ffc",
}
MODELS = parent.freq.ranking.MODELS
METRICS = ("brier","log_loss")


def fair(over,under):
    def implied(odds):
        a = 100 if odds=="EVEN" else int(odds)
        assert abs(a)>=100
        return (100 if a>0 else -a)/(100+abs(a))
    o,u = implied(over),implied(under)
    return o/(o+u)


def clubs():
    by_id = defaultdict(list)
    receipts = json.loads(local(HERE/"gs_v13_receipts.json",PINS["gs_v13_receipts.json"]))
    with ZipFile(HERE/"gs_v13_clubs.zip") as z:
        for rc in receipts:
            data = z.read(rc["file"])
            assert sha256(data).hexdigest()==rc["sha256"]
            for g in json.loads(data)["games"]:
                if g["gameType"] in (2,3):
                    by_id[str(g["id"])].append((g["awayTeam"]["abbrev"],g["homeTeam"]["abbrev"],
                                                g["gameDate"],g["startTimeUTC"]))
    assert len(by_id)==4198 and all(len(v)==2 and v[0]==v[1] for v in by_id.values())
    return {k:v[0] for k,v in by_id.items()}


def pair(q,r,identity):
    assert (q["away"],q["home"],q["date"],q["start_utc"])==identity
    assert all(q[k]==r[k] for k in ("year","game_id","date","week","phase"))
    assert int(q["observed"])==r["observed"] and float(q["anchor"])==r["anchor"]
    assert q["market"]=="OU" and q["side"]=="O" and q["other"]=="U"
    assert float(q["handicap"])==float(q["other_handicap"])==6.5
    assert q["forecast_issuance"]=="UNVERIFIED" and q["replay"]=="BLOCKED"
    assert all(q[k] for k in ("event_id","market_id","outcome_id","other_outcome_id",
                              "price_id","other_price_id","response_sha256"))
    clock = datetime.strptime(q["capture_utc"],"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
    assert clock<datetime.fromisoformat(q["cutoff_utc"])<=datetime.fromisoformat(q["start_utc"])
    p = fair(q["american"],q["other_american"])
    assert abs(p-float(q["market_fair"]))<1e-14
    return p


def index(rows):
    selected = [q for q in rows if q["market"]=="OU"]
    quotes = {q["game_id"]:q for q in selected}
    assert len(quotes)==len(selected)
    return quotes


def inputs():
    local(HERE/"../../decisions/2026-12-30-nhl-count-market-protocol.md",PLAN)
    checks = parent.run()
    for name,digest in PHASE.items():
        assert table(checks[name]).encode()==local(HERE/("count_phase_"+name+".csv"),digest)
    quotes = index(records(local(HERE/"anchor_market_pairs.csv",MARKET)))
    ids = clubs()
    assert Counter((q["year"],q["phase"]) for q in quotes.values())=={
        ("2024","R"):41,("2025","R"):26,("2025","P"):1}
    for year,games,_ in parent.freq.inputs():
        rates = {r["phase"]:r["rate"] for r in checks["scores"] if r["year"]==year}
        for r in games:
            gid = r["game_id"]
            r["prior"] = rates[r["phase"]]
            r["market"] = pair(quotes.pop(gid),r,ids[gid]) if gid in quotes else np.nan
        yield year,games,checks["scores"]
    assert not quotes


def losses(p,y):
    assert np.all(((0<p)&(p<1))|np.isnan(p)) and np.isin(y,[0,1]).all()
    return {"brier":(p-y)**2,"log_loss":-np.log(np.where(y==1,p,1-p))}


def split(delta,phase,matched):
    assert len(delta)==len(phase)==len(matched) and 0<matched.sum()<len(delta)
    full = delta.mean()
    selected,rest = delta[matched].mean(),delta[~matched].mean()
    left,right = matched.mean()*selected,(~matched).mean()*rest
    assert abs(full-left-right)<1e-13
    mix = sum(np.sum(matched&(phase==k))*delta[phase==k].mean() for k in sorted(set(phase)))/sum(matched)
    gap = selected-full
    assert abs(gap-(mix-full)-(selected-mix))<1e-13
    return dict(full=full,matched=selected,remaining=rest,weighted_matched=left,weighted_remaining=right,
                gap=gap,phase_mix=mix-full,within_phase=selected-mix)


def limits(values):
    full = values[0]
    xs = [x for x in values[1:] if x is not None]
    assert full is not None or not xs
    return dict(full=full,omitted=len(values)-1,missing=len(values)-1-len(xs),
                minimum=min(xs,default=None),maximum=max(xs,default=None),
                reversals=sum(x*full<0 for x in xs) if xs else None)


def analyze(year,games,original,out):
    def field(k):
        return np.array([r[k] for r in games])
    y,week,day,phase,market = map(field,("observed","week","date","phase","market"))
    matched = np.isfinite(market)
    prior,book = losses(field("prior"),y),losses(market,y)
    weeks = sorted(set(week))
    for model in MODELS:
        p = field(model)
        scored = losses(p,y)
        history = defaultdict(list)
        for omit in [""]+weeks:
            keep = week!=omit
            for metric in METRICS:
                d = scored[metric]-prior[metric]
                parts = split(d[keep],phase[keep],matched[keep])
                out["gaps"].append(dict(year=year,model=model,omitted=omit,metric=metric,
                                        games=sum(keep),quoted=sum(matched&keep),**parts))
                for k in ("gap","phase_mix","within_phase"):
                    history["all","gap",metric,k].append(parts[k])
            for segment in ("all","R","P"):
                group = keep if segment=="all" else keep&(phase==segment)
                for label,mask in (("full",group),("matched",group&matched),("remaining",group&~matched)):
                    def mean(a):
                        return a[mask].mean() if mask.any() else None
                    values = {}
                    for metric in METRICS:
                        delta = mean(scored[metric]-prior[metric])
                        vs_market = mean(scored[metric]-book[metric]) if label=="matched" else None
                        history[segment,label,metric,"vs_prior"].append(delta)
                        if label=="matched":
                            history[segment,label,metric,"vs_market"].append(vs_market)
                        values.update({metric:mean(scored[metric]),"prior_"+metric:mean(prior[metric]),
                            "market_"+metric:mean(book[metric]) if label=="matched" else None,
                            "vs_prior_"+metric:delta,"vs_market_"+metric:vs_market})
                    if omit:
                        continue
                    if segment!="all" and label=="full":
                        a, = [r for r in original if (r["year"],r["phase"],r["model"])==(year,segment,model)]
                        assert all(abs(values["vs_prior_"+m]-a["vs_phase_"+m])<1e-13 for m in METRICS)
                    out["scores"].append(dict(year=year,model=model,phase=segment,group=label,
                        games=sum(mask),dates=len(set(day[mask])),weeks=len(set(week[mask])),
                        overs=sum(y[mask]),observed=mean(y),predicted=mean(p),bias=mean(p-y),
                        prior=mean(field("prior")),market=mean(market) if label=="matched" else None,
                        market_bias=mean(market-y) if label=="matched" else None,**values))
        for (segment,label,metric,contrast),v in history.items():
            assert len(v)==len(weeks)+1
            out["ranges"].append(dict(year=year,model=model,phase=segment,group=label,metric=metric,
                                      contrast=contrast,**limits(v)))


def run():
    if not __debug__:
        raise RuntimeError("Assertions required")
    out = dict(scores=[],gaps=[],ranges=[])
    for year,games,original in inputs():
        analyze(year,games,original,out)
    assert [len(v) for v in out.values()]==[90,770,300]
    return out


if __name__=="__main__":
    for name,rows in run().items():
        body = table(rows)
        print(name,len(rows),sha256(body.encode()).hexdigest())
        if "--save" in sys.argv:
            write_once("count_market_"+name,body)
