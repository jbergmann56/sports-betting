"""Season-forward conditional tie offsets, historical research only."""
from datetime import datetime, timedelta, timezone
from math import comb
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.special import expit, logit, gammaln
from scipy.stats import poisson
from threadpoolctl import threadpool_limits

import count_tie as tie
import count_tie_market as market
from count_forward import HERE, band, calibration, clustered, holm, local, records, table
from league_srs_clock import end_report
from november_linkage import pin, write_once
from opener_history import blocks

PROTOCOL = "3d62c9132a9b37a6bccaeacc32fe0d42932f4605313763a93597da2fc9cd4a9a"
MARKET = "3fa98901c2170d6abf0780aab03d1aa43176da7ac05fd0a2ed0f7c04178b85ba"
SELECTED = "531df201fb37b68933a05bc342ba65a29109bb82073ebd78350a4f28aab20058"
SCHEDULE = "604a13e8975fc72729fded2796e6bb439f95ecf2be4606d22f7d0dd3da3a0861"
END = {
    2024: ("NHL_ADAPTIVE_ARCHIVE_20261229T131617Z","2022030415",
           "9525518c8dcfc6428c9e2a9dd335c594a26b0c51094f5b0e2049ecbb0ca281eb"),
    2025: ("NHL_V2_PRIOR_20261229T125830Z","2023030417",
           "9a70939626285251a2d70e3c920cd15136fc8aafd25198cbc7079791fcb2944d")
}
VERSION = "NHL-COUNT-TIE-OFFSET-v1"


def rule(offset):
    if not np.isfinite(offset):
        raise ValueError("Invalid log odds")
    p = np.zeros(81)
    p[0] = 1.
    for n in range(2,len(p),2):
        p[n] = expit(logit(comb(n,n//2)/2**n)+offset)
    return p


def fit(final, tied):
    final = np.asarray(final)
    tied = np.asarray(tied,dtype=bool)
    if final.shape!=tied.shape or final.ndim!=1 or not np.issubdtype(final.dtype,np.integer):
        raise ValueError("Expected paired integer counts and tie indicators")
    reg = final-tied.astype(int)
    if np.any((final<1)|(reg>80)|(tied & (reg%2!=0))):
        raise ValueError("Inconsistent finish")
    valid = (reg>0)&(reg%2==0)
    n = reg[valid]
    hits = int(tied[valid].sum())
    if not 0<hits<len(n):
        raise ValueError("No finite offset")
    prior = logit(rule(0.)[n])
    offset = brentq(lambda a:expit(prior+a).sum()-hits,-40,40,xtol=1e-14)
    assert abs(rule(offset)[n].sum()-hits)<1e-9
    return offset,len(n),hits


def distribution(mu, offset):
    mu = np.asarray(mu,dtype=float)
    if mu.ndim!=1 or not mu.size or not np.all(np.isfinite(mu)&(mu>1)):
        raise ValueError("Invalid final means")
    p = rule(offset)
    n = np.arange(len(p))
    logfact = gammaln(n+1)
    def calc(rate):
        return np.exp(np.log(rate[:,None])*n-rate[:,None]-logfact)
    low,high = mu-1,mu.copy()
    for _ in range(52):
        rate = (low+high)/2
        above = rate+calc(rate)@p>mu
        low = np.where(above,low,rate)
        high = np.where(above,rate,high)
    rate = (low+high)/2
    mass = calc(rate)
    moved = mass*p
    final = mass-moved
    final[:,1:] += moved[:,:-1]
    tail = poisson.sf(79,rate)
    assert np.max(tail+rate*poisson.sf(78,rate))<1e-12
    assert np.all(final>=0) and np.all(final[:,0]==0)
    assert np.max(abs(final.sum(axis=1)-1))<1e-10
    assert np.max(abs(final@n-mu))<1e-10
    assert np.max(abs(rate+moved.sum(axis=1)-mu))<1e-10
    return rate,moved.sum(axis=1),final


def season_cutoff(root,year,schedule):
    label,i,key = END[year]
    folder = root/label
    last = max((g for g in schedule if int(g[:4])+2==year),key=lambda j:schedule[j]["start_time_utc"])
    assert i==last
    pin((folder/(i+".json")).read_bytes(),key)
    report = end_report(folder,schedule[i])
    return datetime.fromisoformat(report["end_minute_utc"])+timedelta(minutes=1)


def project(root):
    rates = tie.inputs()
    parent,vec = tie.forecasts(rates)
    assert table(parent).encode()==local(HERE/"count_tie_predictions.csv",market.TIE)
    goals,finish = tie.outcomes(rates)
    schedule = {r["game_id"]:r for r in records(local(HERE/"historical_market_recovery_index.csv",SCHEDULE))}
    assert schedule.keys()=={r["game_id"] for r in rates}
    years = np.array([int(r["year"]) for r in rates])
    days = np.array([r["date"] for r in rates])
    mu,base,_,mass = vec["EXP"]
    _,p0,f0 = distribution(mu,0.)
    assert np.max(abs(p0-base))<1e-12 and np.max(abs(f0-mass))<1e-12
    fits,outputs = [],[]
    projected = {}
    for year in END:
        train = years==year-1
        idx = np.flatnonzero(years==year)
        assert max(days[train])<min(days[idx]) and train.sum()==1400
        cutoff = season_cutoff(root,year,schedule)
        assert all(cutoff<datetime.fromisoformat(schedule[rates[i]["game_id"]]["start_time_utc"]) for i in idx)
        a,n,hits = fit(goals[train],finish[train]!="REG")
        fits.append(dict(version=VERSION,target=year,trained=year-1,training_games=int(train.sum()),
                         prior_end_upper=cutoff.isoformat(),eligible=n,ties=hits,offset=a,odds_multiplier=np.exp(a),
                         test_games=len(idx)))
        means,prob,final = distribution(mu[idx],a)
        for j,i in enumerate(idx):
            r = rates[i]
            out = dict(game_id=r["game_id"],date=r["date"],year=year,phase=r["phase"],week=r["week"],
                       role="holdout_2025" if year==2025 else "development",mean=mu[i],reg_mean=means[j],
                       parent_tie=base[i],offset_tie=prob[j])
            for key,pmf in (("parent",mass[i]),("offset",final[j])):
                out.update({key+"_six":pmf[6], key+"_seven":pmf[7], key+"_over65":pmf[7:].sum()})
            outputs.append(out)
            projected[int(r["game_id"])] = (cutoff,mass[i],final[j],goals[i],finish[i])
    assert len(outputs)==len(projected)==2798
    return fits,outputs,projected


def test_pair(name, delta, keys):
    assert len(delta)==len(keys) and np.isfinite(delta).all()
    g = len(set(keys))
    stats = clustered(delta,keys)
    return dict(pair=name,n=len(delta),blocks=g,fragile=g<12,mean=delta.mean(),
                **{k:stats.get(k) for k in ("low","high","omit_min","omit_max","p_raw")})


def schedule_metrics(rows,projected):
    pairs = [projected[int(r["game_id"])] for r in rows]
    y = np.array([r[3] for r in pairs])
    actual = np.array([r[4]!="REG" for r in pairs])
    weeks = [r["week"] for r in rows]
    groups = {"primary":np.ones(len(y),dtype=bool)}
    for k in ("year","phase"):
        for label in sorted({r[k] for r in rows}):
            groups[str(label)] = np.array([r[k]==label for r in rows])
    losses,metrics = {},[]
    for j,k in enumerate(("parent","offset"),1):
        mass = np.array([r[j] for r in pairs])
        prob = np.array([r[k+"_tie"] for r in rows])
        losses[k] = dict(tie=(prob-actual)**2,count=-np.log(mass[np.arange(len(y)),y]),
                         over65=(mass[:,7:].sum(axis=1)-(y>=7))**2)
        for label,m in groups.items():
            metrics.append(dict(group=label,model=k,n=int(m.sum()),ties=int(actual[m].sum()),obs=actual[m].mean(),
                estimate=prob[m].mean(),tie_brier=losses[k]["tie"][m].mean(),nll=losses[k]["count"][m].mean(),
                obs6=np.mean(y[m]==6),p6=mass[m,6].mean(),obs7=np.mean(y[m]==7),p7=mass[m,7].mean(),
                obs65=np.mean(y[m]>=7),over65=mass[m,7:].sum(axis=1).mean(),brier65=losses[k]["over65"][m].mean()))
    return metrics,[test_pair(k,losses["offset"][k]-losses["parent"][k],weeks) for k in losses["parent"]]


def market_rows(root, projected):
    _, archive, totals = market.reproduce(root)
    assert table(archive).encode()==local(HERE/"count_tie_market_predictions.csv",MARKET)
    selected = {int(r["game_id"]):r for r in records(local(HERE/"selected_market_provenance.csv",SELECTED))
                if r["market"]=="OU"}
    rows = []
    for r in archive:
        if r["year"]==2023:
            continue
        i = r["game_id"]
        b = selected[i]
        cutoff,base,mass,score,_ = projected[i]
        assert b["capture_utc"]==r["capture"] and int(totals[i])==score
        cap = datetime.strptime(r["capture"],"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
        assert cutoff<cap<datetime.fromisoformat(b["cutoff_utc"])
        assert float(b["handicap"])==r["line"]==float(b["other_handicap"])
        assert b["side"]=="O" and b["other"]=="U" and b["forecast_issuance"]=="UNVERIFIED"
        out = dict(game_id=i,date=r["date"],week=r["week"],year=r["year"],response=b["response_sha256"],
                   capture=r["capture"],event=b["event_id"],market_id=b["market_id"],
                   over_id=b["price_id"],under_id=b["other_price_id"],calibration_end_upper=cutoff.isoformat(),
                   line=r["line"],market=r["market"],issuance="UNVERIFIED")
        for k,q in (("parent",base),("offset",mass)):
            for suffix,p in zip(("_over","_under","_push",""),market.sides(q,r["line"]),strict=True):
                if k=="parent":
                    assert abs(p-r["TIE_EXP"+suffix])<1e-12
                out[k+suffix] = p
        rows.append(out)
    assert len(rows)==len({r["game_id"] for r in rows})==163
    return rows


def evaluate_market(rows, projected):
    y = np.array([projected[r["game_id"]][3] for r in rows])
    line = np.array([r["line"] for r in rows])
    dec = line!=y
    actual = (y>line).astype(int)
    assert dec.sum()==156
    groups = {"primary":np.ones(len(y),bool),"integer":line%1==0,"half":line%1!=0}
    for name in (2024,2025):
        groups[str(name)] = np.array([r["year"]==name for r in rows])
    for value in sorted(set(line)):
        groups["line_"+str(value)] = line==value
    metrics,bins = [],[]
    binary,three = {},{}
    mkt = np.array([r["market"] for r in rows])
    for k in ("market","parent","offset"):
        p = np.array([r[k] for r in rows])
        assert np.all((p>0)&(p<1))
        binary[k] = -np.log(np.where(actual,p,1-p))
        if k!="market":
            a,b,q = (np.array([r[k+"_"+side] for r in rows]) for side in ("over","under","push"))
            assert np.max(abs(a+b+q-1))<1e-12 and np.all(q[line%1!=0]==0)
            three[k] = -np.log(np.where(dec,np.where(actual,a,b),q))
            for name in ("below48","48to52","52plus"):
                mask = dec & np.array([band(v)==name for v in mkt])
                bins.append(dict(model=k,band=name,n=int(mask.sum()),avg_market=mkt[mask].mean(),
                                 actual=actual[mask].mean(),estimate=p[mask].mean()))
        for name,mask in groups.items():
            use = dec & mask
            intercept,slope = calibration(actual[use],p[use]) if use.any() else (None,None)
            metrics.append(dict(group=name,model=k,games=int(mask.sum()),decisive=int(use.sum()),
                pushes=int((mask & ~dec).sum()),predicted_pushes=q[mask].sum() if k!="market" else None,
                observed=actual[use].mean() if use.any() else None,forecast=p[use].mean() if use.any() else None,
                intercept=intercept,slope=slope,brier=np.mean((p[use]-actual[use])**2) if use.any() else None,
                conditional=binary[k][use].mean() if use.any() else None,
                three=three[k][mask].mean() if k!="market" else None))
    keys = blocks(rows)
    tests = [test_pair("three",three["offset"]-three["parent"],keys)]
    for ref in ("parent","market"):
        tests.append(test_pair("conditional_vs_"+ref,(binary["offset"]-binary[ref])[dec],keys[dec]))
    return metrics,bins,tests


def run(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-29-nhl-tie-offset-protocol.md",PROTOCOL)
    with threadpool_limits(limits=1):
        fits,forecasts,projected = project(root)
        scores,tests = schedule_metrics(forecasts,projected)
        quotes = market_rows(root,projected)
        prices,bins,extra = evaluate_market(quotes,projected)
        tests.extend(extra)
        assert len(tests)==6
        adj = holm({r["pair"]:r["p_raw"] if r["p_raw"] is not None else 1. for r in tests})
        for t in tests:
            t["holm"] = adj[t["pair"]] if t["p_raw"] is not None else None
    for key,rows in (("fits",fits),("forecasts",forecasts),("schedule",scores),("quotes",quotes),
                     ("market",prices),("reliability",bins),("tests",tests)):
        write_once("tie_offset_"+key,table(rows))


if __name__=="__main__":
    run(Path.home()/"Documents/ChatGPT/Gambling/outputs")
