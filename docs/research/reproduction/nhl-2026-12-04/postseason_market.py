"""NHL-RESEARCH-REGULAR-MARKET-20261229-V1. Retrospective, no release issuance."""
from collections import Counter,defaultdict
from datetime import date,datetime
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from threadpoolctl import threadpool_limits

import count_forward as cf
import count_recency_market as rec
import market_coverage as coverage
import postseason_training as ps
import selected_market_provenance as quotes
from november_linkage import write_once
from count_forward import HERE,local,records,table,holm

PROTOCOL = "4f22cd4bc12e2f96fc3dde7d138e8904a788d913e68dee3ed625787cbcf0555f"
PRIOR = {"folds":"01463da5c584550a73b8c058dcf00fd828fea0caa72377b54a07ff67abc399d9",
         "metrics":"b40769bda99de1ee4163c19952508c106a06d4b3a24532652613603a7821a6d0",
         "tests":"e5df2cd67f407c47c32fe133ff62bdaad05f0eeabbb1a797ae08f93afb24a545"}
EDITION = "2aa1b68619ddc2e388079ead57aa7b0e0ceb7cdc8aa0e69b2186836b1671d2de"
GAMES = "f4b0cf68bd78b04eb68a5cd3cf6182dd9aef4487470958b241ec200afba3fc96"
BANDS = ("below45","45toBelow55","55plus")
MODELS = ("market","all","regular")
PAIRS = (("all","market"),("regular","market"),("regular","all"))


def fair(left,right):
    def implied(price):
        v = quotes.odds(price)
        return Fraction(100 if v>0 else -v,100+abs(v))
    a,b = implied(left),implied(right)
    return float(a/(a+b))


def band(q):
    assert 0<q<1
    return BANDS[int(q>=.45)+int(q>=.55)]


def filter_reason(year,status,phase,market,left,right):
    assert phase in ("R","P") and market in ps.MARKETS and year in (2023,2024,2025)
    assert status in ("ELIGIBLE","BLOCKED_TEAM","BLOCKED_TEAM_AND_LEAGUE","BLOCKED_LEAGUE")
    if year==2023:
        return "HISTORY_ONLY"
    if status!="ELIGIBLE":
        return status
    if phase=="P":
        return "POSTSEASON"
    if market=="ML":
        assert left is None and right is None
    elif market=="PL":
        assert left==-right and abs(left)==1.5
        if left!=-1.5:
            return "HOME_PLUS_1_5"
    else:
        assert left==right and left>0
        if left!=6.5:
            return "OTHER_TOTAL"
    return "RESEARCH_ONLY"


def link(rows):
    # Union by shared response OR calendar week within season, before separating markets.
    parent,seen = {},{}
    def root(i):
        while i!=parent[i]:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for row in rows:
        gid = row["game_id"]
        parent.setdefault(gid,gid)
        for key in ("week","response_sha256"):
            ref = (row["year"],key,row[key])
            other = seen.setdefault(ref,gid)
            i,j = root(gid),root(other)
            parent[max(i,j)] = min(i,j)
    return {gid:root(gid) for gid in parent}


def audit(root,master):
    flow,_ = cf.screen(root,master)
    by_game = {str(r["game_id"]):r for r in flow}
    assert len(by_game)==218
    clocks = rec.clocks.audit(root)
    assert table(clocks).encode()==local(HERE/"count_recency_clock.csv",rec.CLOCK)
    eligible = rec.eligible(clocks)
    assert len(eligible)==163
    assert eligible.keys()=={gid for gid,r in by_game.items() if r["year"]>2023 and r["status"]=="ELIGIBLE"}
    sides = quotes.read("selected_game_boards")
    pairs = quotes.assemble(sides)
    assert len(sides)==1308 and table(pairs).encode()==local(HERE/"selected_market_provenance.csv",rec.MARKETS)
    games = coverage.unique(records(local(HERE/"market_coverage_games.csv",GAMES)),("game_id","market"))
    editions = coverage.unique([e for e in records(local(HERE/"market_coverage_editions.csv",EDITION))
                                if e["edition"]=="selected"],("game_id","market"))
    assert len(games)==12594 and len(editions)==654
    teams = {r["game_id"]:(r["away"],r["home"]) for r in sides}
    rows = []
    data = master.set_index("game_id").to_dict("index")
    for q in pairs:
        gid,k = q["game_id"],q["market"]
        g,flow = data[int(gid)],by_game[gid]
        y = flow["year"]
        e = editions.pop((gid,k))
        m = games[gid,k]
        assert (g["away_abbr"],g["home_abbr"])==teams[gid]==(m["away"],m["home"])
        assert g["date"]==q["date"]==flow["date"]==m["date"] and g["season_end"]==y
        assert datetime.fromisoformat(g["start_time_utc"])==datetime.fromisoformat(q["start_utc"])
        assert q["original_url"].startswith("https://www.bovada.lv/")
        assert q["capture_utc"]==flow["capture"] and q["forecast_issuance"]=="UNVERIFIED"
        assert q["replay"]==m["replay"]=="BLOCKED" and e["issuance"]=="UNVERIFIED"
        for field in ("capture_utc","response_sha256","event_id","market_id","outcome_id","other_outcome_id",
                      "price_id","other_price_id"):
            assert q[field] and q[field]==e[field]
        assert (q["side"],q["other"])==coverage.MARKETS[k]
        assert q["price_id"]!=q["other_price_id"] and q["outcome_id"]!=q["other_outcome_id"]
        if gid in eligible:
            assert all(q[f]==eligible[gid][f] for f in ("capture_utc","response_sha256","event_id","date"))
            assert e["clock"]=="1" and not q["pending_league"] and q["team_clock"]==1
            if k=="OU":
                assert q["market_id"]==eligible[gid]["market_id"]
        week = coverage.monday(date.fromisoformat(q["date"]))
        assert week==m["week"]
        reason = filter_reason(y,flow["status"],g["game_type"],k,quotes.line(q["handicap"]),
                               quotes.line(q["other_handicap"]))
        if reason=="RESEARCH_ONLY":
            assert q["common_candidate"]==q["structural_candidate"]==q["contract_match"]==1
            assert e["structural_first"]==m["selected_s_first"]=="issuance"
        rows.append(dict(year=y,game_id=gid,away=teams[gid][0],home=teams[gid][1],date=q["date"],week=week,
            market=k,reason=reason,capture=q["capture_utc"],response_sha256=q["response_sha256"],
            event=q["event_id"],market_id=q["market_id"],price_id=q["price_id"],other_price_id=q["other_price_id"],
            handicap=q["handicap"],american=q["american"],other_american=q["other_american"],
            issuance=q["forecast_issuance"],replay=q["replay"]))
    assert not editions
    active = [r for r in rows if r["reason"]=="RESEARCH_ONLY"]
    groups = link(active)
    assert len(groups)==sum(r["market"]=="ML" for r in active)
    for r in rows:
        r["group"] = groups[r["game_id"]] if r["reason"]=="RESEARCH_ONLY" else ""
    return rows

def uncertainty(delta,groups,rng,draws=20000):
    delta = np.asarray(delta,float)
    assert len(groups)==len(delta) and np.isfinite(delta).all()
    labels,inv,n = np.unique(groups,return_inverse=True,return_counts=True)
    g = len(labels)
    sums = np.bincount(inv,weights=delta)
    result = dict(groups=g,omit_min=None,omit_max=None,low=None,high=None,p_raw=None,holm=None,
                  status="LIMITED_SUPPORT")
    if g<2:
        return result
    omitted = (delta.sum()-sums)/(len(delta)-n)
    result.update(omit_min=omitted.min(),omit_max=omitted.max())
    if g<12:
        return result
    if np.ptp(sums/n)<1e-15:
        result.update(status="ZERO_VARIATION")
        return result
    idx = rng.integers(g,size=(draws,g))
    sizes = n[idx].sum(axis=1)
    estimates = sums[idx].sum(axis=1)/sizes
    null = (sums-delta.mean()*n)[idx].sum(axis=1)/sizes
    assert np.allclose(null,estimates-delta.mean(),rtol=0,atol=1e-14)
    low,high = np.quantile(estimates,[.025,.975])
    raw = (1+(abs(null)>=abs(delta.mean())-1e-15).sum())/(draws+1)
    result.update(status="EXPLORATORY",low=low,high=high,p_raw=raw)
    return result


def adjust(tests):
    assert len(tests)==18
    vals = {i:1. if t["p_raw"] is None else t["p_raw"] for i,t in enumerate(tests)}
    for i,x in holm(vals).items():
        if tests[i]["p_raw"] is not None:
            tests[i]["holm"] = x


def evaluate(rows,master,base,alt):
    metrics,bands,tests,matched = [],[],[],[]
    scores = master.set_index("game_id")
    rng = np.random.default_rng(20261229)
    for year in (2024,2025):
        for k in ps.MARKETS:
            sample = sorted((r for r in rows if r["year"]==year and r["market"]==k
                             and r["reason"]=="RESEARCH_ONLY"),key=lambda r:r["game_id"])
            ids = [int(r["game_id"]) for r in sample]
            assert ids and len(set(ids))==len(ids)
            games = scores.loc[ids]
            assert games.season_end.eq(year).all() and games.game_type.eq("R").all()
            assert games.date.tolist()==[r["date"] for r in sample]
            obs = np.array([ps.a.outcomes(h,v)[k] for h,v in zip(games.home_goals,games.away_goals)])
            market = np.array([fair(r["american"],r["other_american"]) for r in sample])
            bins = np.array([band(v) for v in market])
            probs = dict(market=market,all=base.loc[ids,k].to_numpy(),regular=alt.loc[ids,k].to_numpy())
            groups = [r["group"] for r in sample]
            meta = dict(year=year,market=k,n=len(ids),first=games.date.min(),last=games.date.max(),
                        dates=games.date.nunique(),weeks=len({r["week"] for r in sample}),
                        responses=len({r["response_sha256"] for r in sample}))
            for i,r in enumerate(sample):
                matched.append(dict(game_id=r["game_id"],year=year,market=k,group=r["group"],band=bins[i],
                    market_probability=market[i],all_training=probs["all"][i],regular_training=probs["regular"][i],
                    event_observed=obs[i],issuance="UNVERIFIED",replay="BLOCKED"))
            brier,loss = {},{}
            for name,p in probs.items():
                assert ((p>0)&(p<1)).all()
                brier[name] = (p-obs)**2
                loss[name] = -np.log(np.where(obs==1,p,1-p))
                metrics.append(dict(**meta,groups=len(set(groups)),model=name,events=obs.sum(),observed=obs.mean(),
                    predicted=p.mean(),bias=(p-obs).mean(),brier=brier[name].mean(),log_loss=loss[name].mean()))
            for label in BANDS:
                select = bins==label
                def mean(arr):
                    return arr[select].mean() if select.any() else None
                bands.append(dict(year=year,market=k,band=label,n=select.sum(),market_mean=mean(market),
                    all_minus_market=mean(probs["all"]-market),regular_minus_market=mean(probs["regular"]-market),
                    actual_minus_market=mean(obs-market)))
            for left,right in PAIRS:
                delta = brier[left]-brier[right]
                tests.append(dict(year=year,market=k,n=len(ids),left=left,right=right,brier_change=delta.mean(),
                   log_change=(loss[left]-loss[right]).mean(),**uncertainty(delta,groups,rng)))
    adjust(tests)
    return dict(coverage=rows,matched=matched,metrics=metrics,bands=bands,tests=tests)


def run(home,save):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-29-nhl-postseason-market-protocol.md",PROTOCOL)
    root = home/"Documents/ChatGPT/Gambling/outputs"
    master,base,alt,reports = ps.reproduce(home/"Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip")
    for label,pin in PRIOR.items():
        assert reports[label].encode()==local(HERE/("postseason_training_"+label+".csv"),pin)
    rows = audit(root,master)
    print(Counter(r["reason"] for r in rows))
    results = evaluate(rows,master,base,alt)
    for label,items in results.items():
        for item in items:
            for key,v in item.items():
                if isinstance(v,(float,np.floating)):
                    item[key] = f"{v:.12f}"
        body = table(items)
        if save:
            write_once("postseason_market_"+label,body)
        else:
            print(label,len(items),sha256(body.encode()).hexdigest())
            if label in ("metrics","tests"):
                print(body)


if __name__=="__main__":
    with threadpool_limits(1):
        run(Path.home(),"--save" in sys.argv)
