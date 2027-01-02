"""Historical ML scores split by matched home -1.5 coverage. No live records."""
from math import fsum, log
from pathlib import Path
import sys

from kelly_margin import fair
from margin_bovada import (BLOCKS, CONTRACTS, HERE, MARKET, MODELS, ROLES, aligned,
                           local, records, table, validate, write_once)

PLAN = "8023d952ee0a8c40d2831bfda3bdd239e9cf56e36ca11c4b9e01107f96da9fca"
FULL = "0171c6d02940e52b9850235f5dbe2137d0a0e2851df7237b4985feb16f270f78"
PAIRED = "403388abe55c6430b94b5f6b255c1a2c977def3b02de7d749eff3bc029eeb1ea"
NAMES = dict(anchor="Anchor_probability",prior="NHL-ANCHOR-PRIOR-v1",
             update="NHL-ANCHOR-UPDATE-v1",market_fair="Bovada proportional no-vig")


def sample(root):
    local(HERE/"../../decisions/2026-12-31-nhl-margin-parts-results.md",PLAN)
    paired = {g["game"]:g for g in aligned(root)}
    blocks = {r["block"]:r for r in records(local(HERE/"edition_blocks_blocks.csv",BLOCKS))}
    games = []
    for r in records(local(HERE/"anchor_market_pairs.csv",CONTRACTS)):
        if r["market"]!="ML":
            continue
        gid,season = r["game_id"],r["season"]
        assert (r["role"],r["fit_through"])==ROLES[season]
        assert (r["side"],r["other"])==("H","A")
        assert float(r[MARKET])==fair(r["american"],r["other_american"])
        b = blocks[r["block"]]
        assert season==b["season"] and r["week"] in b["weeks"].split("|")
        assert r["date"] in b["days"].split("|") and r["capture_utc"][:8] in b["capture_days"].split("|")
        other = paired.pop(gid,None)
        if other is not None:
            assert other["block"]==r["block"] and int(other["cell"]>0)==int(r["observed"])
        games.append(dict(game=gid,season=season,block=r["block"],week=r["week"],date=r["date"],
                          capture_day=r["capture_utc"][:8],response=r["response_sha256"],
                          paired=other is not None,won=int(r["observed"]),
                          **{k:float(r[k]) for k in NAMES}))
    assert not paired and len(games)==163
    validate(games)
    return games


def mean_loss(games,source):
    values = []
    for g in games:
        p = g[source]
        assert 0<p<1 and g["won"] in (0,1)
        values.append(-log(p if g["won"] else 1-p))
    return fsum(values)/len(values) if values else None


def score(group, season, label, model, omitted):
    a,b = mean_loss(group,model), mean_loss(group,MARKET)
    return dict(season=season,role=ROLES[season][0],sample=label,model=model,omitted=omitted,
                n=len(group),home_wins=sum(g["won"] for g in group),
                blocks=len({g["block"] for g in group}),responses=len({g["response"] for g in group}),
                dates=len({g["date"] for g in group}),status="OK" if group else "EMPTY",
                model_loss=a,market_loss=b,delta=a-b if group else None)


def reconcile(all_games, paired, other):
    for field in ("n","home_wins"):
        assert all_games[field]==paired[field]+other[field]
    for field in ("model_loss","market_loss","delta"):
        total = fsum(r["n"]*r[field] for r in (paired,other) if r["n"])
        assert abs(total-all_games["n"]*all_games[field])<1e-12


def benchmark(all_games, paired, references):
    full,partial = references
    season,model = all_games["season"],all_games["model"]
    year = str(int(ROLES[season][1])+1)
    for source,key in ((model,"model_loss"),(MARKET,"market_loss")):
        ref = full[year,NAMES[source]]
        assert (all_games["n"],all_games["blocks"])==(int(ref["games"]),int(ref["groups"]))
        assert abs(all_games[key]-float(ref["log_loss"]))<1e-12
    ref = partial[season,model]
    assert paired["n"]==int(ref["n"]) and paired["home_wins"]==int(ref["home_wins"])
    for key,field in (("model_loss","model_winner"),("market_loss","market_winner"),("delta","winner_delta")):
        assert abs(paired[key]-float(ref[field]))<1e-12


def compute(games,references=None):
    validate(games)
    assert all(type(g["paired"]) is bool for g in games)
    summary,cuts = [],[]
    for season in ROLES:
        group = [g for g in games if g["season"]==season]
        blocks = sorted({g["block"] for g in group})
        assert len(blocks)>1
        for model in MODELS:
            base,omissions = [],[]
            for omitted in [""]+blocks:
                keep = [g for g in group if g["block"]!=omitted]
                a = score(keep,season,"all",model,omitted)
                p = score([g for g in keep if g["paired"]],season,"paired",model,omitted)
                if not omitted and references is not None:
                    benchmark(a,p,references)
                r = score([g for g in keep if not g["paired"]],season,"remaining",model,omitted)
                reconcile(a,p,r)
                (omissions if omitted else base).extend([a,p,r])
            for row in base:
                subset = [c for c in omissions if c["sample"]==row["sample"]]
                vals = [c["delta"] for c in subset if c["n"]]
                assert sum(row["n"]-c["n"] for c in subset)==row["n"]
                summary.append(dict(**row,omit_min=min(vals,default=None),omit_max=max(vals,default=None),
                                    lower=sum(v<0 for v in vals),higher=sum(v>0 for v in vals),
                                    equal=sum(v==0 for v in vals),empty=len(subset)-len(vals),
                                    unchanged=sum(c["n"]==row["n"] for c in subset)))
            cuts.extend(omissions)
    return summary,cuts


def reports(root):
    full = {(r["year"],r["model"]):r for r in records(local(HERE/"anchor_market_summary.csv",FULL))
            if r["market"]=="ML"}
    partial = {(r["season"],r["model"]):r for r in records(local(HERE/"margin_parts.csv",PAIRED))}
    assert len(full)==8 and len(partial)==6
    summary,cuts = compute(sample(root),(full,partial))
    assert len(summary)==18 and len(cuts)==162
    return {"ml_pair_coverage":table(summary),"ml_pair_coverage_blocks":table(cuts)}


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    assert len(sys.argv)==2 or (len(sys.argv)==3 and sys.argv[2]=="--save")
    for name,body in reports(Path(sys.argv[1])).items():
        print(name,len(body.splitlines())-1)
        if len(sys.argv)==3:
            write_once(name,body)
