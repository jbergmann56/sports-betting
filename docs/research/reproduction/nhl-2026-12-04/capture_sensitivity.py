"""Descriptive sensitivity of historical comparisons to the archived Bovada capture."""
from fractions import Fraction
from math import log, isclose
from statistics import mean, median

from capture_sensitivity_lock import FIELDS, MARKETS, ORIGINAL, SEASONS, write_once
from count_forward import HERE, local, records, table
from structural_calibration import implied

LOCK = "6c90c15fc0b6f5995212f19f9e9b0676613775d6490eb38d33df8f1d4e5053a6"
MODELS = ("anchor", "prior", "update")


def fair(q, prefix):
    left, right = (implied(q[prefix+f]) for f in ("american","other_american"))
    return left/(left+right)


def loss(p, y):
    assert 0 < p < 1 and y in (0,1)
    return -log(p if y else 1-p)


def paired(q, r):
    assert q["status"]=="EARLIEST" and q["season"] in SEASONS[1:]
    assert all(q["selected_"+f]==r[f] for f in FIELDS)
    assert all(q[f]==r[f] for f in ("game_id","market","date","season","away","home","block","replay"))
    assert q["issuance"]==r["forecast_issuance"]=="UNVERIFIED" and r["replay"]=="BLOCKED"
    early, later = fair(q,"early_"),fair(q,"selected_")
    assert abs(float(later)-float(r["market_fair"]))<1e-14
    y = int(r["observed"])
    out = {k:q[k] for k in ("game_id","market","date","season","block","early_capture_utc",
        "selected_capture_utc","early_response_sha256","selected_response_sha256","issuance","replay")}
    out.update(week=r["week"],role=r["role"],elapsed_seconds=int(q["elapsed_seconds"]),observed=y,
               early=float(early),selected=float(later),move=float(later-early),absolute=float(abs(later-early)),
               early_loss=loss(early,y),selected_loss=loss(later,y),market_change=loss(later,y)-loss(early,y))
    for m in MODELS:
        p = Fraction(r[m])
        out[m] = r[m]
        out[m+"_cross"] = int((p-early)*(p-later)<0)
        out[m+"_equal"] = int(p in (early,later))
        out[m+"_vs_early"] = loss(p,y)-out["early_loss"]
        out[m+"_vs_selected"] = loss(p,y)-out["selected_loss"]
        out[m+"_change"] = out[m+"_vs_selected"]-out[m+"_vs_early"]
        assert isclose(out[m+"_change"],-out["market_change"],abs_tol=1e-14)
    return out


def summarize(group, season, market):
    blocks = sorted({r["block"] for r in group})
    assert len({r["game_id"] for r in group})==len(group)
    out = dict(season=season,market=market,games=len(group),dates=len({r["date"] for r in group}),
               weeks=len({r["week"] for r in group}),groups=len(blocks),
               median_seconds=median(r["elapsed_seconds"] for r in group) if group else None,
               flat=sum(r["move"]==0 for r in group))
    for m in MODELS:
        for k in ("_cross","_equal"):
            out[m+k] = sum(r[m+k] for r in group)
    for key in ["move","absolute","early_loss","selected_loss","market_change"]+[
            m+k for m in MODELS for k in ("_vs_early","_vs_selected","_change")]:
        out[key] = mean(r[key] for r in group) if group else None
        loo = [mean(r[key] for r in group if r["block"]!=b) for b in blocks] if len(blocks)>=3 else []
        out[key+"_min"] = min(loo,default=None)
        out[key+"_max"] = max(loo,default=None)
    return out


def reports():
    if not __debug__:
        raise RuntimeError("Assertions required")
    locked = records(local(HERE/"capture_sensitivity_lock.csv",LOCK))
    scored = records(local(HERE/"anchor_market_pairs.csv",ORIGINAL))
    index = {(r["game_id"],r["market"]):r for r in scored}
    assert len(index)==len(scored)==326
    pairs = [paired(q,index[q["game_id"],q["market"]]) for q in locked]
    summary = [summarize([r for r in pairs if (r["season"],r["market"])==(s,m)],s,m)
               for s in SEASONS[1:] for m in MARKETS]
    assert sum(r["games"] for r in summary)==len(locked)
    return dict(pairs=table(pairs),summary=table(summary))


if __name__=="__main__":
    for suffix,body in reports().items():
        write_once(suffix,body)
