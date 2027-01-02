"""Decompose archived three-category losses versus Bovada. No live inputs."""
from math import fsum, isfinite, log
from pathlib import Path
import sys

from margin_bovada import (HERE, MARKET, MODELS, ROLES, aligned, local, records,
                           scores, table, validate, write_once)

PLAN = "98dea430635dad71906265589d0dbda2523e1ad35679be3fad5446f0396a54ba"
SUMMARY = "0ad71280d6a064af52c22dc373d9cb5b3ff755c2d4c28799c74892e057dca968"
CUTS = "378a02b1b4af0c02dc3faaa7815da3046fa8c54b3095a7b7d6ac1aca68b51456"


def split(probs, cell):
    """Return winner loss and the extra margin loss, both per physical game."""
    joint = scores(probs,cell)[1]
    assert isfinite(joint), "Zero probability on observed outcome"
    loss, one, cover = probs
    win = one+cover
    binary = -log(win if cell else loss)
    if cell:
        # Form each conditional probability directly to avoid cancellation.
        margin = -log((cover if cell==2 else one)/win)
    else:
        margin = 0.
    assert abs(binary+margin-joint)<1e-12
    return binary,margin,joint


def components(group, source):
    triples = []
    for g in group:
        status,vec = g[source]
        assert status=="valid", (source,g["game"],status)
        triples.append(split(vec[:3],g["cell"]))
    n = len(group)
    wins = sum(g["cell"]!=0 for g in group)
    assert n>0
    a,b,c = (fsum(col) for col in zip(*triples))
    assert abs((a+b-c)/n)<1e-12
    return dict(winner=a/n, margin=b/n, joint=c/n, given_win=b/wins if wins else None)


def compare(group, model):
    assert model in MODELS
    x,y = components(group,model),components(group,MARKET)
    n = len(group)
    wins = sum(g["cell"]!=0 for g in group)
    row = dict(n=n,home_wins=wins,one=sum(g["cell"]==1 for g in group),
               multi=sum(g["cell"]==2 for g in group),blocks=len({g["block"] for g in group}))
    for k in x:
        row["model_"+k],row["market_"+k] = x[k],y[k]
        row[k+"_delta"] = x[k]-y[k] if x[k] is not None else None
    assert abs(row["joint_delta"]-row["winner_delta"]-row["margin_delta"])<1e-12
    if wins:
        assert abs(row["margin_delta"]-wins/n*row["given_win_delta"])<1e-12
    return row


def reconcile(rows, prior):
    def key(r):
        return r["season"],r["model"],r.get("omitted","")
    expected = [x for x in prior if x["metric"]=="log"]
    index = {key(r):r for r in expected}
    assert len(rows)==len(index)==len(expected)
    for row in rows:
        ref = index.pop(key(row))
        assert row["role"]==ref["role"]
        for field in ("n","blocks","removed"):
            assert row.get(field)==(int(ref[field]) if field in ref else None)
        for field, name in (("joint_delta","delta"),("model_joint","model_mean"),("market_joint","market_mean")):
            assert abs(row[field]-float(ref[name]))<1e-12
    assert not index


def compute(games):
    validate(games)
    summary,omissions = [],[]
    for season in ROLES:
        subset = [g for g in games if g["season"]==season]
        blocks = sorted({g["block"] for g in subset})
        assert len(blocks)>1
        for model in MODELS:
            key = dict(season=season,role=ROLES[season][0],model=model)
            base = dict(**key,**compare(subset,model))
            cuts = []
            for block in blocks:
                keep = [g for g in subset if g["block"]!=block]
                cuts.append(dict(**key,omitted=block,removed=len(subset)-len(keep),**compare(keep,model)))
            assert sum(c["removed"] for c in cuts)==len(subset)
            for field in ("winner_delta","margin_delta","joint_delta","given_win_delta"):
                values = [r[field] for r in cuts if r[field] is not None]
                base[field+"_min"] = min(values,default=None)
                base[field+"_max"] = max(values,default=None)
                base[field+"_negative"] = sum(v<0 for v in values)
                base[field+"_undefined"] = len(cuts)-len(values)
            summary.append(base)
            omissions.extend(cuts)
    return summary,omissions


def reports(root):
    local(HERE/"../../decisions/2026-12-31-nhl-margin-bovada-results.md",PLAN)
    summary,cuts = compute(aligned(root))
    reconcile(summary,records(local(HERE/"margin_bovada.csv",SUMMARY)))
    reconcile(cuts,records(local(HERE/"margin_bovada_blocks.csv",CUTS)))
    return {"margin_parts":table(summary),"margin_parts_blocks":table(cuts)}


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    assert len(sys.argv)==2 or (len(sys.argv)==3 and sys.argv[2]=="--save")
    for name,body in reports(Path(sys.argv[1])).items():
        print(name,len(body.splitlines())-1)
        if len(sys.argv)==3:
            write_once(name,body)
