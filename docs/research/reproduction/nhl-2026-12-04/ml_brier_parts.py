"""Historical home ML Brier differences in the two locked puck-line groups."""
from math import fsum
from pathlib import Path
import sys

from ml_line_orientation import audit
from ml_pair_coverage import (HERE, ROLES, MODELS, MARKET, NAMES, FULL, local, records,
                              sample, table, validate, write_once)

PLAN = "fa29f1f5574a5ab4ca7a5de22aeb6f96e31a8255e359a2ff3fc5e87af1fbd88f"
SUMMARY = "48baadc5139c71722057ca2a5f713982c0c4c712ba25935c4eb290fc3b67994e"
CUTS = "5a47e2ae2995dc7298841ea64cf466ca4b7ca059753459b6432fde498a292fdd"
LABELS = {"all":"all","paired":"-1.5","remaining":"+1.5"}


def terms(p,y):
    n = len(p)
    assert len(y)==n and n>0
    assert all(0<=a<=1 for a in p) and all(b in (0,1) for b in y)
    mean,actual = fsum(p)/n,fsum(y)/n
    err = [a-b for a,b in zip(p,y)]
    bias = mean-actual
    var = fsum((a-mean)**2 for a in p)/n
    cov = fsum((a-mean)*(b-actual) for a,b in zip(p,y))/n
    centered = fsum((v-bias)**2 for v in err)/n
    brier = fsum(v*v for v in err)/n
    assert abs(brier-bias**2-centered)<1e-12
    assert abs(centered-var-actual*(1-actual)+2*cov)<1e-12
    return dict(mean=mean,bias=bias,variance=var,covariance=cov,centered=centered,brier=brier)


def compare(games,model):
    assert model in MODELS
    y = [g["won"] for g in games]
    a,b = [terms([g[k] for g in games],y) for k in (model,MARKET)]
    row = dict(n=len(y),home_wins=sum(y),observed=sum(y)/len(y),
               blocks=len({g["block"] for g in games}),
               **{"model_"+k:v for k,v in a.items()},**{"market_"+k:v for k,v in b.items()})
    row.update(mean_term=a["bias"]**2-b["bias"]**2,
               variance_term=a["variance"]-b["variance"],
               covariance_term=-2*(a["covariance"]-b["covariance"]),
               centered_gap=a["centered"]-b["centered"],gap=a["brier"]-b["brier"])
    assert abs(row["gap"]-row["mean_term"]-row["centered_gap"])<1e-12
    assert abs(row["centered_gap"]-row["variance_term"]-row["covariance_term"])<1e-12
    return row


def compute(games):
    validate(games)
    assert all(type(g["paired"]) is bool for g in games)
    summary,cuts = [],[]
    for season in ROLES:
        cohort = [g for g in games if g["season"]==season]
        blocks = sorted({g["block"] for g in cohort})
        assert len(blocks)>1
        for model in MODELS:
            per = {label:[] for label in LABELS}
            for omit in [""]+blocks:
                keep = [g for g in cohort if g["block"]!=omit]
                group = [keep,[g for g in keep if g["paired"]],[g for g in keep if not g["paired"]]]
                rows = []
                for label,subset in zip(LABELS,group,strict=True):
                    row = dict(season=season,role=ROLES[season][0],sample=label,home_line=LABELS[label],
                               model=model,omitted=omit,**compare(subset,model))
                    per[label].append(row)
                    rows.append(row)
                for k in ("model_mean","market_mean","model_brier","market_brier","gap","observed"):
                    assert abs(rows[0][k]*rows[0]["n"]-fsum(x[k]*x["n"] for x in rows[1:]))<1e-12
            for rows in per.values():
                base,others = rows[0],rows[1:]
                assert sum(base["n"]-r["n"] for r in others)==base["n"]
                changed = [r for r in others if r["n"]<base["n"]]
                assert len(changed)==base["blocks"]
                s = dict(**base,unchanged=len(others)-len(changed))
                for key in ("gap","mean_term","variance_term","covariance_term","centered_gap"):
                    values = [r[key] for r in changed]
                    s[key+"_min"] = min(values)
                    s[key+"_max"] = max(values)
                    s[key+"_negative"] = sum(v<0 for v in values)
                summary.append(s)
                cuts.extend(others)
    return summary,cuts


def reconcile(rows,reference):
    def key(x):
        return tuple(x[k] for k in ("season","role","model","sample","omitted"))
    old = {key(x):x for x in reference}
    assert len(old)==len(reference)==len(rows)
    for r in rows:
        ref = old.pop(key(r))
        assert all(r[k]==int(ref[k]) for k in ("n","home_wins","blocks"))
    assert not old


def reports(root):
    local(HERE/"../../decisions/2026-12-31-nhl-ml-line-orientation-results.md",PLAN)
    signs = {r["game_id"]:r for r in audit(root)}
    games = sample(root)
    for g in games:
        sign = signs.pop(g["game"])
        assert sign["category"]==("home_minus" if g["paired"] else "home_plus")
        assert float(sign["p"])==g[MARKET]
    assert not signs
    summary,cuts = compute(games)
    reconcile(summary,records(local(HERE/"ml_pair_coverage.csv",SUMMARY)))
    reconcile(cuts,records(local(HERE/"ml_pair_coverage_blocks.csv",CUTS)))
    market = {(x["year"],x["model"]):x for x in records(local(HERE/"anchor_market_summary.csv",FULL))
              if x["market"]=="ML"}
    for row in summary:
        if row["sample"]!="all":
            continue
        for k,src in (("model",row["model"]),("market",MARKET)):
            ref = market[str(int(ROLES[row["season"]][1])+1),NAMES[src]]
            assert abs(float(ref["predicted"])-row[k+"_mean"])<1e-12
            assert abs(float(ref["brier"])-row[k+"_brier"])<1e-12
    return {"ml_brier_parts":table(summary),"ml_brier_parts_blocks":table(cuts)}


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    assert len(sys.argv)==2 or (len(sys.argv)==3 and sys.argv[2]=="--save")
    for name,body in reports(Path(sys.argv[1])).items():
        print(name,len(body.splitlines())-1)
        if len(sys.argv)==3:
            write_once(name,body)
