"""Fixed home margin scores for the two inspected NHL seasons. No live inputs."""
from collections import defaultdict
from math import fsum, isfinite, log, sqrt
from pathlib import Path
import sys

from scipy.stats import t
from count_forward import holm
from margin_coverage import HERE, MODELS, ROLES, local, sample, table, write_once

PLAN = "d40307efab27c0030ec481ee5d9946d2dfd9736507ec976fb8ee3460636a1243"
PAIRS = (("prior","anchor"), ("update","anchor"), ("update","prior"))


def scores(probs, cell):
    assert len(probs) == 3 and cell in (0,1,2)
    assert all(isfinite(p) and 0 <= p <= 1 for p in probs)
    assert abs(fsum(probs)-1) < 1e-12
    brier = fsum((p-int(cell==i))**2 for i,p in enumerate(probs))
    return brier, -log(probs[cell]) if probs[cell] else float("inf")


def contrast(deltas, weeks):
    assert len(deltas) == len(weeks) > 0
    groups = defaultdict(list)
    for d,w in zip(deltas,weeks):
        assert w and isfinite(d)
        groups[w].append(d)
    n, g = len(deltas), len(groups)
    assert g > 1
    total = fsum(deltas)
    mean = total/n
    cuts = [dict(omitted=w,removed=len(groups[w]),games=n-len(groups[w]),
                 delta=(total-fsum(groups[w]))/(n-len(groups[w]))) for w in sorted(groups)]
    ss = fsum(fsum(x-mean for x in group)**2 for group in groups.values())
    se = sqrt(ss*g/(g-1))/n
    lo = hi = raw = None
    if se > 1e-15:
        width = float(t.ppf(.975,g-1))*se
        lo,hi = mean-width, mean+width
        raw = float(2*t.sf(abs(mean/se),g-1))
    return dict(delta=mean,se=se,low=lo,high=hi,p_raw=raw,
                omit_min=min(c["delta"] for c in cuts),omit_max=max(c["delta"] for c in cuts),
                omit_negative=sum(c["delta"]<0 for c in cuts)), cuts


def compare(games):
    assert len(games) == len({g["game"] for g in games})
    assert all(g["season"] in ROLES and g["week"] for g in games)
    rows, omissions = [], []
    for season in ROLES:
        cohort = [g for g in games if g["season"] == season]
        weeks = [g["week"] for g in cohort]
        assert len(set(weeks)) > 1
        losses = {}
        for model in MODELS:
            losses[model] = []
            for g in cohort:
                status, vec = g[model]
                assert status == "valid", (model, g["game"], status)
                losses[model].append(scores(vec[:3],g["cell"]))
        for i,metric in enumerate(("brier","log")):
            for first,second in PAIRS:
                key = dict(season=season,role=ROLES[season][0],metric=metric,first=first,second=second)
                x,y = ([v[i] for v in losses[k]] for k in (first,second))
                n = len(cohort)
                zero = [sum(not isfinite(v[1]) for v in losses[k]) for k in (first,second)]
                row = dict(**key,games=n,weeks=len(set(weeks)),first_zero=zero[0],second_zero=zero[1],
                           first_mean=fsum(x)/n,second_mean=fsum(y)/n)
                if i == 1 and any(zero):
                    stats = dict.fromkeys(("delta","se","low","high","p_raw","omit_min","omit_max","omit_negative"))
                    row["status"] = "INFINITE_LOG_LOSS"
                else:
                    stats,cuts = contrast([a-b for a,b in zip(x,y)],weeks)
                    omissions.extend(dict(**key,**c) for c in cuts)
                    row["status"] = "OK" if stats["p_raw"] is not None else "ZERO_VARIANCE"
                rows.append(dict(**row,**stats))
    assert len(rows) == 12
    adjusted = holm({i:r["p_raw"] if r["p_raw"] is not None else 1. for i,r in enumerate(rows)})
    for i,r in enumerate(rows):
        r["holm"] = adjusted[i] if r["p_raw"] is not None else None
    return rows, omissions


def reports(root):
    local(HERE/"../../decisions/2026-12-30-nhl-margin-coverage-results.md", PLAN)
    rows,cuts = compare(sample(root))
    return {"margin_joint":table(rows),"margin_joint_weeks":table(cuts)}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    assert len(sys.argv)==2 or (len(sys.argv)==3 and sys.argv[2]=="--save")
    for name,body in reports(Path(sys.argv[1])).items():
        print(name,len(body.splitlines())-1)
        if len(sys.argv)==3:
            write_once(name,body)
