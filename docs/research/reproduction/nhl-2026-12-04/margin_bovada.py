"""Descriptive historical home margin scores versus aligned, two-sided Bovada prices."""
from math import fsum, isfinite
from pathlib import Path
import sys

from kelly_margin import CONTRACTS, matched
from margin_coverage import HERE, MODELS, ROLES, local, records, sample, table, write_once
from margin_joint import scores

PLAN = "17b1613d74ce308fe5103ef27f32811a675632bbd43d5a7740fa8840d957b516"
BLOCKS = "0857ac786cd811ff28b19088aa2885134c9ae1bca716f873015db8b41863cf51"
MARKET = "market_fair"


def aligned(root):
    local(HERE/"../../decisions/2026-12-30-nhl-margin-joint-results.md",PLAN)
    prior = {g["game"]:g for g in sample(root) if g["paired"]}
    games = matched(root)
    blocks = {b["block"]:b for b in records(local(HERE/"edition_blocks_blocks.csv",BLOCKS))}
    rows = records(local(HERE/"anchor_market_pairs.csv",CONTRACTS))
    lookup = {(q["game_id"],q["market"]):q for q in rows}
    assert len(lookup)==326 and len(prior)==len(games)==95
    for g in games:
        gid = g["game"]
        original = prior.pop(gid)
        assert all(original[k]==g[k] for k in ("cell","season","week",*MODELS))
        ml,pl = [lookup[gid,k] for k in ("ML","PL")]
        assert all(ml[k]==pl[k] for k in ("week","block","event_id","response_sha256","capture_utc","date"))
        block = blocks[ml["block"]]
        assert block["season"]==g["season"] and g["week"] in block["weeks"].split("|")
        assert ml["date"] in block["days"].split("|")
        assert ml["capture_utc"][:8] in block["capture_days"].split("|")
        g.update(block=ml["block"],response=ml["response_sha256"],capture_day=ml["capture_utc"][:8])
    assert not prior
    return games


def validate(games):
    assert len(games)==len({g["game"] for g in games})
    index = {}
    for g in games:
        assert g["season"] in ROLES and g["block"]
        for key in ("week","response","capture_day"):
            assert g[key]
            value = (g["season"],g["block"])
            assert index.setdefault((key,g[key]),value)==value


def single(group,model,metric):
    pairs = []
    excluded = zero = 0
    for g in group:
        if any(g[k][0]!="valid" for k in (model,MARKET)):
            excluded += 1
            continue
        a,b = [scores(g[k][1][:3],g["cell"])[metric] for k in (model,MARKET)]
        zero += int(not (isfinite(a) and isfinite(b)))
        pairs.append((a,b))
    n = len(pairs)
    row = dict(eligible=len(group),invalid=excluded,n=n,infinite_loss=zero,
               blocks=len({g["block"] for g in group}),
               responses=len({g["response"] for g in group}))
    for i,key in enumerate(("model_mean","market_mean")):
        row[key] = fsum(pair[i] for pair in pairs)/n if n else None
    row["delta"] = fsum(a-b for a,b in pairs)/n if n and not zero else None
    return row


def compare(games):
    validate(games)
    summary,cuts = [],[]
    for season in ROLES:
        group = [g for g in games if g["season"]==season]
        blocks = sorted({g["block"] for g in group})
        assert len(blocks)>1
        for model in MODELS:
            for i,metric in enumerate(("brier","log")):
                key = dict(season=season,role=ROLES[season][0],model=model,metric=metric)
                base = single(group,model,i)
                rows = []
                for block in blocks:
                    keep = [g for g in group if g["block"]!=block]
                    rows.append(dict(**key,omitted=block,removed=len(group)-len(keep),
                                     **single(keep,model,i)))
                assert sum(r["removed"] for r in rows)==len(group)
                vals = [r["delta"] for r in rows if r["delta"] is not None]
                summary.append(dict(**key,**base,omit_min=min(vals,default=None),omit_max=max(vals,default=None),
                                    lower=sum(d<0 for d in vals),higher=sum(d>0 for d in vals),
                                    equal=sum(d==0 for d in vals),undefined=len(rows)-len(vals)))
                cuts.extend(rows)
    return summary,cuts


def reports(root):
    rows,cuts = compare(aligned(root))
    assert len(rows)==12 and len(cuts)==96
    assert all(r["eligible"]==(41 if r["season"]=="2023-24" else 54) and r["blocks"]==8 for r in rows)
    return {"margin_bovada":table(rows),"margin_bovada_blocks":table(cuts)}


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    assert len(sys.argv)==2 or (len(sys.argv)==3 and sys.argv[2]=="--save")
    for name,body in reports(Path(sys.argv[1])).items():
        print(name,len(body.splitlines())-1)
        if len(sys.argv)==3:
            write_once(name,body)
