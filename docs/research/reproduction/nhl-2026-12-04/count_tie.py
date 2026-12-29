"""NHL-COUNT-TIE-{EXP,ONE}-v1. Historical score distributions only."""
from collections import defaultdict
from datetime import date, timedelta
from hashlib import sha256
import json
from math import comb
from zipfile import ZipFile

import numpy as np
from scipy.optimize import brentq
from scipy.special import i0e
from scipy.stats import poisson

from count_distribution import FITS
from count_forward import HERE, PINS, VERSIONS, clustered, count, holm, local, records, table

PROTOCOL = "2ba7ddae6fffb9c0246fac7ed9d3ba607d9a54d82cd1bc9b3fdaf5e60cae1f3d"
RATES = "d12a5aadd7b451a8dadeca47fa6d97f493a6b71735d5a48b52ac8e8e6cab345d"


def inputs():
    local(HERE/"../../decisions/2026-12-29-nhl-count-tie-protocol.md", PROTOCOL)
    fits = json.loads(local(HERE/"count_forward_fits.json", FITS))["folds"]
    rates = records(local(HERE/"count_distribution_rates.csv", RATES))
    assert len(rates) == len({r["game_id"] for r in rates}) == 4198
    for name, f in fits.items():
        y = int(name.split("/")[1])
        assert f["last"] == y-1 and f["first"] == (2022 if "-EXP-" in name else y-1)
        assert all(f["first"] <= int(str(i)[:4])+1 < y for i in f["train_ids"])
    for r in rates:
        day = date.fromisoformat(r["date"])
        assert (day-timedelta(days=day.weekday())).isoformat() == r["week"]
        assert int(r["year"]) == int(r["game_id"][:4])+1
    return rates


def outcomes(rates):
    games = defaultdict(dict)
    receipts = json.loads(local(HERE/"gs_v13_receipts.json", PINS["gs_v13_receipts.json"]))
    with ZipFile(HERE/"gs_v13_clubs.zip") as archive:
        for rc in receipts:
            team = rc["file"].split("_")[0]
            body = count.checked(archive.read(rc["file"]),rc["sha256"])
            for g in json.loads(body)["games"]:
                if g["gameType"] not in (2,3):
                    continue
                gid = str(g["id"])
                p = g["periodDescriptor"]
                finish = g["gameOutcome"]["lastPeriodType"]
                assert g["gameState"] == "OFF" and finish == p["periodType"]
                assert ((finish == "REG" and p["number"] == 3)
                        or (finish == "OT" and p["number"] >= 4)
                        or (finish == "SO" and p["number"] == 5 and g["gameType"] == 2))
                a,h = g["awayTeam"],g["homeTeam"]
                assert team in (a["abbrev"],h["abbrev"]) and team not in games[gid]
                margin = abs(a["score"]-h["score"])
                assert margin > 0 and (finish == "REG" or margin == 1)
                games[gid][team] = (g["gameDate"],g["gameType"],a["abbrev"],h["abbrev"],
                                    a["score"],h["score"],finish,p["number"])
    assert set(games) == {r["game_id"] for r in rates}
    totals, finishes = [], []
    for r in rates:
        clubs = games[r["game_id"]]
        assert len(clubs) == 2 and len(set(clubs.values())) == 1
        day,phase,_,_,a,h,finish,_ = next(iter(clubs.values()))
        assert day == r["date"] and phase == {"R":2,"P":3}[r["phase"]]
        totals.append(a+h)
        finishes.append(finish)
    return np.array(totals),np.array(finishes)


def distribution(means, limit=80):
    """Exact on 0..limit. Bound discarded mass and first moment after relocating ties."""
    m = np.asarray(means,dtype=float)
    if m.ndim != 1 or not np.isfinite(m).all() or min(m) <= 1:
        raise ValueError("Need finite final means strictly above one")
    r = np.array([brentq(lambda u: u+i0e(u)-v,v-1,v,xtol=1e-14) for v in m])
    tie = i0e(r)
    n = np.arange(limit+1)
    q = np.array([comb(j,j//2)/2**j if j%2==0 else 0. for j in range(limit+1)])
    pmf = poisson.pmf(n[None,:],r[:,None])
    moved = pmf*q
    final = pmf-moved
    final[:,1:] += moved[:,:-1]
    # Final > limit implies regulation >= limit. E[N 1(N>=L)] = r P(N>=L-1).
    bound = poisson.sf(limit-1,r)
    moment_bound = r*poisson.sf(limit-2,r)+bound
    assert max(moment_bound) < 1e-12 and max(bound) < 1e-12
    assert np.all(final>=0) and np.all(final[:,0]==0)
    assert max(abs(final.sum(axis=1)-1)+bound) < 1e-10
    assert max(abs((final*n).sum(axis=1)-m)+moment_bound) < 1e-10
    assert max(abs(moved.sum(axis=1)-tie)+bound) < 1e-10
    return r,tie,final


def forecasts(rows):
    output = [dict(game_id=r["game_id"],year=r["year"],date=r["date"],phase=r["phase"],week=r["week"])
              for r in rows]
    vectors = {}
    for k in VERSIONS:
        means = np.array([float(row[k]) for row in rows])
        reg,tie,mass = distribution(means)
        odd = mass[:,1::2].sum(axis=1)
        assert np.max(np.abs(odd-((1-np.exp(-2*reg))/2+tie))) < 1e-10
        for i,row in enumerate(output):
            row.update({k+"_mean":means[i],k+"_reg":reg[i],k+"_tie":tie[i],
                        k+"_six":mass[i,6],k+"_seven":mass[i,7],k+"_odd":odd[i]})
        vectors[k] = means,tie,odd,mass
    return output,vectors

def evaluate(rows, vectors, goals, finishes):
    years = np.array([int(r["year"]) for r in rows])
    phases = np.array([r["phase"] for r in rows])
    primary = np.isin(years,[2024,2025])
    weeks = np.array([r["week"] for r in rows])
    groups = {"primary":primary, **{str(y):years==y for y in (2023,2024,2025)}}
    for key, mask in list(groups.items()):
        for phase in ("R","P"):
            groups[key+"_"+phase] = mask & (phases==phase)
    metrics,tests = [],[]
    for k,(m,tie,odd,mass) in vectors.items():
        assert min(goals)>0 and max(goals)<mass.shape[1]
        prob = mass[np.arange(len(goals)),goals]
        assert np.all(prob>0)
        loss = -np.log(prob)
        parent_loss = -poisson.logpmf(goals,m)
        p6,p7 = mass[:,6],mass[:,7]
        for key,mask in groups.items():
            blocks = len(set(weeks[mask]))
            metrics.append(dict(group=key,method=k,games=int(mask.sum()),weeks=blocks,fragile=blocks<12,
                mean_goals=goals[mask].mean(),mean_forecast=m[mask].mean(),
                parent_loss=parent_loss[mask].mean(),loss=loss[mask].mean(),
                observed6=np.mean(goals[mask]==6),parent6=poisson.pmf(6,m[mask]).mean(),forecast6=p6[mask].mean(),
                observed7=np.mean(goals[mask]==7),parent7=poisson.pmf(7,m[mask]).mean(),forecast7=p7[mask].mean(),
                overtime=int(sum(finishes[mask]=="OT")),shootout=int(sum(finishes[mask]=="SO")),
                observed_tie=np.mean(finishes[mask]!="REG"),forecast_tie=tie[mask].mean(),
                observed_odd=np.mean(goals[mask]%2),parent_odd=np.mean((1-np.exp(-2*m[mask]))/2),
                forecast_odd=odd[mask].mean()))
        for label,delta in (("loss",loss-parent_loss),("six",p6-(goals==6)),("seven",p7-(goals==7))):
            values = delta[primary]
            stats = clustered(values,weeks[primary])
            g = len(set(weeks[primary]))
            tests.append(dict(test=k+"_"+label,n=len(values),weeks=g,fragile=g<12,mean=values.mean(),
                              **{f:stats.get(f) for f in ("low","high","omit_min","omit_max","p_raw")}))
    assert len(tests)==6
    adj = holm({r["test"]:r["p_raw"] if r["p_raw"] is not None else 1. for r in tests})
    for r in tests:
        r["holm"] = adj[r["test"]] if r["p_raw"] is not None else None
    return metrics,tests


def reports():
    if not __debug__:
        raise RuntimeError("Assertions required")
    rows = inputs()
    predictions,vectors = forecasts(rows)
    exported = table(predictions)
    metrics,tests = evaluate(rows,vectors,*outcomes(rows))
    return {"predictions":exported,"metrics":table(metrics),"tests":table(tests)}


if __name__ == "__main__":
    for suffix,body in reports().items():
        path = HERE/f"count_tie_{suffix}.csv"
        if path.exists():
            assert path.read_text(encoding="utf8")==body, path
        else:
            with path.open("x",encoding="utf8",newline="") as stream:
                stream.write(body)
        print(path.name,sha256(body.encode()).hexdigest())
