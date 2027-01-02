"""Fixed historical coverage diagnostic. No outcome access outside the original two seasons."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum, log
import sys

import anchor_club as club
from anchor_season import NAMES
from count_forward import HERE, local, records, table
from november_linkage import write_once

PLAN = "8d8587bdc41b3f3562cdba8df4c63a015e69f52347f0ea73948deeb714ad5f89"
GAMES = "d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d"
SIZES = {"2024":1400,"2025":1398}
MARKETS = ("ML","PL","OU")
METRICS = ("predicted","observed","bias","brier","log_loss")


def partition(rows,matched):
    by_id = {r["game_id"]:r for r in rows}
    assert len(by_id)==len(rows) and len(matched)==len({r["game_id"] for r in matched})
    for r in matched:
        assert all(r[k]==v for k,v in by_id[r["game_id"]].items())
    ids = {r["game_id"] for r in matched}
    dates = {r["date"] for r in matched}
    buckets = dict(matched=[],same_date=[],other_dates=[])
    for r in rows:
        label = "matched" if r["game_id"] in ids else "same_date" if r["date"] in dates else "other_dates"
        buckets[label].append(r)
    return buckets


def metrics(rows,name):
    result = dict(games=len(rows),dates=len({r["date"] for r in rows}),weeks=len({r["week"] for r in rows}))
    if not rows:
        return dict(**result,**dict.fromkeys(METRICS))
    values = []
    for r in rows:
        p,y = float(r[name]),int(r["observed"])
        assert 0<p<1 and y in (0,1)
        values.append((p,y,p-y,(p-y)**2,-log(p if y else 1-p)))
    result.update({k:fsum(v)/len(rows) for k,v in zip(METRICS,zip(*values))})
    return result


def shared_dates(buckets,name):
    dated = defaultdict(lambda: [[],[]])
    for i,label in enumerate(("matched","same_date")):
        for r in buckets[label]:
            dated[r["date"]][i].append(r)
    result = []
    for date,(yes,no) in sorted(dated.items()):
        if not yes or not no:
            continue
        a,b = metrics(yes,name),metrics(no,name)
        result.append(dict(date=date,matched=len(yes),same_date=len(no),
                           **{k:a[k]-b[k] for k in METRICS}))
    return result


def spread(values):
    n = len(values)
    if not n:
        return None,None,None
    total = fsum(values)
    if n==1:
        return total,None,None
    return total/n,(total-max(values))/(n-1),(total-min(values))/(n-1)


def analyze(rows,matched):
    assert Counter((r["year"],r["market"]) for r in rows)=={
        (y,m):n for y,n in SIZES.items() for m in MARKETS}
    assert len(matched)==326 and len({r["game_id"] for r in matched})==174
    cohorts,contrasts,days = [],[],[]
    for y,n in SIZES.items():
        assert len({(r["game_id"],r["date"],r["week"]) for r in rows if r["year"]==y})==n
        for m in MARKETS:
            def subset(data):
                return [r for r in data if r["year"]==y and r["market"]==m]
            sample,eligible = subset(rows),subset(matched)
            assert len(eligible)==club.margin.am.reference.COUNTS[int(y)][m]
            buckets = partition(sample,eligible)
            for name,label in NAMES.items():
                base = dict(year=y,market=m,model=label)
                groups = dict(**buckets,complement=buckets["same_date"]+buckets["other_dates"],full=sample)
                stats = {k:metrics(v,name) for k,v in groups.items()}
                cohorts.extend(dict(**base,group=k,**v) for k,v in stats.items())
                paired = shared_dates(buckets,name)
                days.extend(dict(**base,**r) for r in paired)
                result = dict(**base,matched=len(eligible),complement=n-len(eligible),
                              shared_dates=len(paired),shared_matched=sum(r["matched"] for r in paired),
                              shared_others=sum(r["same_date"] for r in paired))
                for k in METRICS:
                    reconstructed = fsum(stats[g]["games"]*stats[g][k] for g in buckets if buckets[g])/n
                    assert abs(reconstructed-stats["full"][k])<1e-14
                    result["diff_"+k] = stats["matched"][k]-stats["complement"][k]
                    avg,lo,hi = spread([r[k] for r in paired])
                    result.update({"shared_"+k:avg,"omit_min_"+k:lo,"omit_max_"+k:hi})
                contrasts.append(result)
    assert len(contrasts)==18 and len(cohorts)==90
    return dict(cohorts=cohorts,comparisons=contrasts,dates=days)


def run():
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-29-nhl-anchor-coverage-protocol.md",PLAN)
    matches,_ = club.inputs()
    return analyze(records(local(HERE/"anchor_season_games.csv",GAMES)),matches)


if __name__=="__main__":
    for name,rows in run().items():
        body = table(rows)
        print(name,len(rows),sha256(body.encode()).hexdigest())
        if "--save" in sys.argv:
            write_once("anchor_coverage_"+name,body)
