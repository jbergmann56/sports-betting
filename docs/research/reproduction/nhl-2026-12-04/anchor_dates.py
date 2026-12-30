"""Retrospective NHL Brier components within and between dates. No model fitting."""
from collections import defaultdict
from datetime import date, timedelta
from hashlib import sha256
from math import fsum, sqrt
import sys

import anchor_brier as prior
from count_forward import HERE, local, records, table
from november_linkage import write_once

PLAN = "5736d4fa4fa894db7e17b80cb6a61d77642a93b3c1dca54cb581275de6630268"
PINS = dict(summary="336f7640bcf8b839f5a2b2647fcdb92833fd00aa3fbf4ce9ce3c09cb973c9dfd",
            omissions="858b24edb2a0d7a1e56b595aa28c04fb482edbb127b468458e5e321b9fcc6ebd")
METRICS = ("brier","bias","bias_sq","within","between","within_var","within_cov",
           "between_var","between_cov","within_sd","between_sd","var","cov")


def mean(xs):
    return fsum(xs)/len(xs)


def moments(group):
    assert group
    x,y = zip(*group)
    assert all(0<=p<=1 for p in x) and set(y)<={0,1}
    a,b = mean(x),mean(y)
    n = len(group)
    return dict(games=n,predicted=a,observed=b,var=fsum((p-a)**2 for p in x)/n,
                cov=fsum((p-a)*(z-b) for p,z in group)/n,brier=fsum((p-z)**2 for p,z in group)/n)


def calendar(rows):
    assert len({r["game_id"] for r in rows})==len(rows)>0
    by_date = defaultdict(list)
    for r in rows:
        day = date.fromisoformat(r["date"])
        assert (day-timedelta(days=day.weekday())).isoformat()==r["week"]
        by_date[r["date"]].append((r["p"],r["y"]))
    return [dict(date=d,week=(date.fromisoformat(d)-timedelta(days=date.fromisoformat(d).weekday())).isoformat(),
                 **moments(group)) for d,group in sorted(by_date.items())]


def decompose(rows,dates):
    assert rows and len(rows)==sum(x["games"] for x in dates)
    direct = moments([(r["p"],r["y"]) for r in rows])
    n = len(rows)
    def weighted(f):
        return fsum(x["games"]*f(x) for x in dates)/n
    a,b = direct["predicted"],direct["observed"]
    vw,cw = weighted(lambda x:x["var"]),weighted(lambda x:x["cov"])
    vb = weighted(lambda x:(x["predicted"]-a)**2)
    cb = weighted(lambda x:(x["predicted"]-a)*(x["observed"]-b))
    within,between = vw-2*cw,vb-2*cb
    unc = b*(1-b)
    err = direct["brier"]-(unc+(a-b)**2+within+between)
    assert max(abs(err),abs(weighted(lambda x:x["brier"])-direct["brier"]),
               abs(vw+vb-direct["var"]),abs(cw+cb-direct["cov"]))<1e-12
    return dict(**direct,dates=len(dates),weeks=len({x["week"] for x in dates}),
                singles=sum(x["games"]==1 for x in dates),bias=a-b,bias_sq=(a-b)**2,
                uncertainty=unc,within_var=vw,within_cov=cw,within_sd=sqrt(vw),within=within,
                between_var=vb,between_cov=cb,between_sd=sqrt(vb),between=between,residual=err)


def difference(a,b):
    assert all(a[k]==b[k] for k in ("games","dates","weeks","observed","uncertainty"))
    change = {k:a[k]-b[k] for k in METRICS}
    assert abs(change["brier"]-fsum(change[k] for k in ("bias_sq","within","between")))<1e-12
    return change


def ranges(full,dropped):
    assert dropped
    result = {}
    for k in METRICS:
        values = [r[k] for r in dropped]
        result.update({k:full[k],"min_"+k:min(values),"max_"+k:max(values),
                       "reversals_"+k:sum(x*full[k]<0 for x in values),"ties_"+k:values.count(0.)})
    return result


def inputs():
    local(HERE/"../../decisions/2026-12-29-nhl-anchor-dates-protocol.md",PLAN)
    parent = prior.run()
    for name,pin in PINS.items():
        assert table(parent[name]).encode()==local(HERE/("anchor_brier_"+name+".csv"),pin)
    scores = {(r["year"],r["market"],r["model"],r.get("omitted","")):r
              for k in PINS for r in parent[k]}
    assert len(scores)==693
    return records(local(HERE/"anchor_season_games.csv",prior.GAMES)),scores


def run():
    if not __debug__:
        raise RuntimeError("Assertions required")
    games,parent = inputs()
    calendar_rows,summary,omissions,deltas,checks = [],[],[],[],[]
    for year,n,days in (("2024",1400,232),("2025",1398,224)):
        for market in ("ML","PL","OU"):
            group = [r for r in games if r["year"]==year and r["market"]==market]
            assert len(group)==n
            base = dict(year=year,market=market)
            for name,label in prior.NAMES.items():
                rset = [dict(game_id=r["game_id"],date=r["date"],week=r["week"],p=float(r[name]),
                             y=int(r["observed"])) for r in group]
                daily = calendar(rset)
                assert len(daily)==days
                calendar_rows.extend(dict(**base,model=label,**r) for r in daily)
                for scope in ("full","multi"):
                    key = dict(**base,model=label,scope=scope)
                    dates = [r for r in daily if scope=="full" or r["games"]>1]
                    included = {r["date"] for r in dates}
                    rows = [r for r in rset if r["date"] in included]
                    full = decompose(rows,dates)
                    summary.append(dict(**key,**full))
                    if scope=="multi":
                        continue
                    fixed = {}
                    for week in [""]+sorted({r["week"] for r in dates}):
                        out = decompose([r for r in rows if r["week"]!=week],
                                        [r for r in dates if r["week"]!=week]) if week else full
                        old = parent.pop((year,market,label,week))
                        assert all(abs(old[k]-out[k])<1e-12 for k in
                                   ("games","weeks","predicted","observed","bias","brier","uncertainty"))
                        assert abs(old["forecast_sd"]**2-out["var"])<1e-12
                        fixed[week] = out
                        if week:
                            omissions.append(dict(**key,omitted=week,**out))
                    checks.append(dict(**key,comparison="level",**ranges(full,[v for w,v in fixed.items() if w])))
                    if name=="anchor":
                        anchor = fixed
                    else:
                        d = {w:difference(v,anchor[w]) for w,v in fixed.items()}
                        checks.append(dict(**key,comparison="minus_anchor",
                                           **ranges(d[""],[v for w,v in d.items() if w])))
                        deltas.extend(dict(**key,omitted=w,games=fixed[w]["games"],**v) for w,v in d.items())
            subset = [r for r in summary if r["year"]==year and r["market"]==market and r["scope"]=="multi"]
            for r in subset[1:]:
                deltas.append(dict(**base,model=r["model"],scope="multi",omitted="",games=r["games"],
                                   **difference(r,subset[0])))
    assert not parent
    assert tuple(map(len,(calendar_rows,summary,omissions,deltas,checks)))==(4104,36,675,474,30)
    return dict(calendar=calendar_rows,summary=summary,omissions=omissions,differences=deltas,ranges=checks)


if __name__=="__main__":
    for name,rows in run().items():
        body = table(rows)
        print(name,len(rows),sha256(body.encode()).hexdigest())
        if "--save" in sys.argv:
            write_once("anchor_dates_"+name,body)
