"""D0-ML-CONTROL-01. Market-only intercepts with the historical Day-0 calendar."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import day0_seasonal as season
from day0_forward import HERE,calibration,clustered,csv_report,holm,local
from slate_composition import write_once

PLAN = "6acbc32d7e9cf1e7a9bd57cd7b602ec97897f7bcaf4fe69d7c7ca006c85a0edb"
PINS = {
    "history":"77778360dd7e1f7acdf435d780b07818ad597ec8423a258fcff31eb7c3d6f7b3",
    "metrics":"f712a5a7870bd29d06ddf19ba98cde9c04e5a876647a32dde1c325d44a859022",
    "contrasts":"16f35b170025b7c6f10a61b38940c1fb4f5bb2cbf5fc62e402e78ad115b9c013",
    "weeks":"e20919f1db2fe23f544dd0db1aafa283954d443e61d883f0c5e31153d02f7a4d",
    "checks":"3b358a16464a956a7de1f4e34462fa3455146bfa293b3d88acb8ddb2bec0f3df",
    "games":"657bc1fc8cce9910c4c42eb435775a610fff85ea911f8b637f447e7e2f5e44f6",
}
METHODS = ("market","A","B","M-A","M-B")
COMPARISONS = (("A","M-A"),("B","M-B"),("M-A","market"),("M-B","market"))
CHECK = ("game_id","day","season","week","role","market","y")


def verified_data(home,db):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE.parents[1]/"decisions/2026-12-29-nhl-day0-market-control-protocol.md",PLAN)
    data = season.prepare(home,db)
    outputs = season.render(data)
    assert outputs.keys()==PINS.keys()
    for name,rows in outputs.items():
        assert csv_report(rows).encode()==local(HERE/("day0_seasonal_"+name+".csv"),PINS[name])
    return data


def market_only(data):
    # Retain no Day-0 input. Reuse the same single-predictor routine with market log odds.
    return [{k:r[k] for k in CHECK}|{"normalized":r["market"]} for r in data]


def members(data,year,week):
    prior = [r["game_id"] for r in data if r["season"]==year-1]
    current = [r for r in data if r["season"]==year]
    _,additional = season.eligible(current,week)
    b = prior+[r["game_id"] for r in additional]
    assert len(set(b))==len(b)
    return prior,b


def fingerprint(ids):
    return sha256("\n".join(sorted(ids)).encode()).hexdigest()


def dual(data,year):
    control = market_only(data)
    model_fit,model_rows = season.rolling(data,year)
    other_fit,other_rows = season.rolling(control,year)
    changed = [r|dict(normalized=1-r["normalized"],original=.23,away_raw=.77) for r in data]
    assert market_only(changed)==control
    assert season.rolling(market_only(changed),year)==(other_fit,other_rows)
    check = season.perturb(control,year,(other_fit,other_rows))
    check.update(unchanged_after_model_change=len(other_rows))
    joined,history = [],[]
    for a,b in zip(model_rows,other_rows,strict=True):
        assert all(a[k]==b[k] for k in CHECK)
        assert b["normalized"]==a["market"]
        joined.append(a|{"M-A":b["A"],"M-B":b["B"]})
    for a,b in zip(model_fit,other_fit,strict=True):
        assert all(a[k]==b[k] for k in a if k not in ("b_A","b_B","residual_A","residual_B"))
        ids = members(data,year,a["week"])
        assert ids==members(control,year,b["week"])
        assert len(ids[0])==a["prior_games"] and len(ids[1])==a["prior_games"]+a["current_games"]
        assert not (set(ids[1]) & {r["game_id"] for r in joined if r["week"]==b["week"]})
        history.append(a|dict(b_MA=b["b_A"],b_MB=b["b_B"],residual_MA=b["residual_A"],
                              residual_MB=b["residual_B"],ids_A=fingerprint(ids[0]),ids_B=fingerprint(ids[1])))
    return joined,history,check


def describe(rows,period):
    y = np.array([r["y"] for r in rows])
    metrics,loss = [],{}
    for method in METHODS:
        p = np.array([r[method] for r in rows])
        assert np.all((p>0)&(p<1))
        loss[method] = -np.where(y,np.log(p),np.log1p(-p))
        intercept,slope = calibration(y,p)
        metrics.append(dict(period=period,method=method,games=len(rows),weeks=len({r["week"] for r in rows}),
                            observed=y.mean(),predicted=p.mean(),bias=(p-y).mean(),brier=((p-y)**2).mean(),
                            log_loss=loss[method].mean(),intercept=intercept,slope=slope))
    pieces = []
    for method in ("A","B"):
        base = loss["M-"+method]
        total = loss[method]-loss["market"]
        matched = loss[method]-base
        calibration_only = base-loss["market"]
        assert np.max(np.abs(total-matched-calibration_only))<1e-14
        pieces.append(dict(period=period,method=method,games=len(rows),total=total.mean(),
                           day0_vs_matched=matched.mean(),control_vs_market=calibration_only.mean()))
    return metrics,pieces,loss


def compare(rows,loss):
    assert len({r["game_id"] for r in rows})==len(rows)
    weeks = np.array([r["week"] for r in rows])
    years = np.array([r["season"] for r in rows])
    assert set(years)=={2024,2025}
    blocks = sorted(set(weeks))
    table,omissions = [],[]
    for first,second in COMPARISONS:
        delta = loss[first]-loss[second]
        result = dict(first=first,second=second,games=len(rows),weeks=len(blocks),difference=delta.mean(),
                      season_2024=delta[years==2024].mean(),season_2025=delta[years==2025].mean())
        if len(blocks)>=12:
            result.update(clustered(delta,weeks))
        table.append(result)
        if len(blocks)>1:
            for w in blocks:
                ix = weeks==w
                omissions.append(dict(first=first,second=second,week=w,games=ix.sum(),
                                      contribution=delta[ix].sum()/len(rows),omit=delta[~ix].mean()))
    adjusted = holm({i:r.get("p_raw",1.) for i,r in enumerate(table)})
    for i,r in enumerate(table):
        if "p_raw" in r:
            r["p_holm"] = adjusted[i]
    return table,omissions


def render(data):
    rows,history,checks,metrics,pieces = [],[],[],[],[]
    for year in (2024,2025):
        group,ledger,check = dual(data,year)
        rows.extend(group)
        history.extend(ledger)
        checks.append(check)
        group_metrics,parts,_ = describe(group,year)
        metrics.extend(group_metrics)
        pieces.extend(parts)
    assert len(rows)==2622 and len(history)==56
    overall,pool,loss = describe(rows,"pooled")
    tests,omitted = compare(rows,loss)
    games = [{k:r[k] for k in ("game_id","day","week","season","role")}|
             {m+"_loss":loss[m][i] for m in METHODS} for i,r in enumerate(rows)]
    return dict(history=history,checks=checks,games=games,metrics=metrics+overall,
                contrasts=tests,decomposition=pieces+pool,weeks=omitted)


if __name__=="__main__":
    data = verified_data(Path.home(),Path("C:/Github/Sports-Betting/data/gambling.sqlite"))
    for name,rows in render(data).items():
        write_once("day0_market_control_"+name,csv_report(rows))
