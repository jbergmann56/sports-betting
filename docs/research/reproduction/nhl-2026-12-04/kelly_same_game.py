"""Historical joint frequencies for fixed matchups. No live outcomes or sizing."""
from collections import Counter
from fractions import Fraction
from math import sqrt
from pathlib import Path
import sys

from kelly_contract_check import ROLES, TERMS, verified, table, write_once

PAIRS = (("ML","PL"), ("ML","OU"), ("PL","OU"))
CELLS = ("11","10","01","00")


def frequency(sample, pair):
    """Sample contains one (game, week, A indicator, B indicator) per physical game."""
    assert pair in PAIRS
    assert len(sample) == len({r[0] for r in sample})
    assert all(r[1] and r[2] in (0,1) and r[3] in (0,1) for r in sample)
    counts = Counter(f"{int(x)}{int(y)}" for _,_,x,y in sample)
    n = len(sample)
    structural = "01" if pair == ("ML","PL") else ""
    if structural:
        assert counts[structural] == 0, "Home -1.5 cover without a home win"
    empty = [c for c in CELLS if c != structural and n and not counts[c]]
    a,b = counts["11"]+counts["10"], counts["11"]+counts["01"]
    det = counts["11"]*counts["00"] - counts["10"]*counts["01"]
    assert det == n*counts["11"]-a*b
    scale = a*(n-a)*b*(n-b)
    rate = lambda num,den: float(Fraction(num,den)) if den else None
    return dict(n=n, weeks=len({r[1] for r in sample}), **{"n"+k:counts[k] for k in CELLS},
                structural_zero=structural, sample_zeros="|".join(empty),
                a_rate=rate(a,n), b_rate=rate(b,n), joint_rate=rate(counts["11"],n),
                independent_joint=rate(a*b,n*n), gap_pp=rate(100*det,n*n),
                direction=("positive" if det>0 else "negative" if det<0 else "zero") if n else "undefined",
                impossible_under_independence_pp=rate(100*(n-a)*b,n*n) if structural else None,
                phi=det/sqrt(scale) if scale else None,
                status="EMPTY" if not n else "CONSTANT_MARGIN" if not scale else "DEFINED")


def compare(games, season, pair):
    left,right = pair
    assert season in ROLES and pair in PAIRS
    group = [(r,s) for r,s in games if r["season"] == season]
    assert all(r["role"] == ROLES[season][0] for r,_ in group)
    assert len(group) == len({r["game_id"] for r,_ in group})
    sample = [(r["game_id"],r["week"],s[left],s[right]) for r,s in group if left in s and right in s]
    key = dict(season=season,role=ROLES[season][0],a=left,b=right,
               a_line=TERMS[left][2],b_line=TERMS[right][2])
    base = frequency(sample,pair)
    cuts = []
    for week in sorted({r[1] for r in sample}):
        keep = [r for r in sample if r[1] != week]
        stats = frequency(keep,pair)
        cuts.append(dict(**key, omitted=week, removed=len(sample)-len(keep), **stats))
    assert sum(c["removed"] for c in cuts)==len(sample)
    gaps = [c["gap_pp"] for c in cuts if c["gap_pp"] is not None]
    signs = Counter(c["direction"] for c in cuts)
    summary = dict(**key,season_games=len(group),a_only=sum(left in s and right not in s for _,s in group),
                   b_only=sum(right in s and left not in s for _,s in group),
                   neither=sum(right not in s and left not in s for _,s in group),**base,
                   min_gap_pp=min(gaps,default=None),max_gap_pp=max(gaps,default=None),
                   **{"omit_"+k:signs[k] for k in ("positive","zero","negative","undefined")},
                   omit_phi_undefined=sum(c["phi"] is None for c in cuts))
    assert sum(summary[k] for k in ("n","a_only","b_only","neither"))==len(group)
    return summary,cuts


def reports(games):
    assert all(r["season"] in ROLES for r,_ in games)
    summary,omissions = [],[]
    for season in ROLES:
        for pair in PAIRS:
            row,cuts = compare(games,season,pair)
            summary.append(row)
            omissions.extend(cuts)
    return {"kelly_same_game":table(summary),"kelly_same_game_weeks":table(omissions)}


if __name__ == "__main__":
    # The verified loader checks all pinned hashes and original scores.
    # Passing the package path additionally repeats the raw archive and fit replay.
    args = [x for x in sys.argv[1:] if x != "--save"]
    assert 1 <= len(args) <= 2
    for name,body in reports(verified(*map(Path,args))).items():
        print(name,len(body.splitlines())-1)
        if name=="kelly_same_game":
            print(body)
        if "--save" in sys.argv:
            write_once(name,body)
