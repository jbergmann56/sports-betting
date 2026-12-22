# November 14 Grand Salami margin replay from original V13 training data

December 22 at 06:06 UTC, PR base 07c5327337fd6db48ddf3ce7ac60b7be87d88463. Compare the [November 14 pregame message](2026-12-22-nhl-nov14-pregame-displays.md), ID df7235d8-0b40-4d43-ac0e-297d49f59585, with the [documented margin method](../../sports/nhl-grand-salami-recovery.md). The forecast preceded the first scheduled start. Train from the byte-verified original V13 CSV. Take November 14 individual-game moneylines from the recovered November 17 benchmark ZIP. Prices serve only as archived numerical inputs. The archived slate-level forecast contained no verified bookmaker spread or ML prices.

Using 2,621 eligible regular-season games and the five documented bins, shrink each empirical histogram of clipped away-minus-home goal margins toward the global histogram. Convolve the 14 selected game distributions, reverse sign to report home margin, then sum the integer mass on each side of each threshold. No parameters were fitted to the published November 14 output. The [unrounded replay](../results/2026-12-22-nhl-nov14-margin-replay.json) reproduced every displayed percentage to 0.01 percentage point and mean home margin 3.226113 to the displayed +3.23 goals.

| Forecast | Home win | Away win | Tie | Home -1.5 | Home -2.5 | Home -3.5 | Away +2.5 | Away +3.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Replayed and published (%) | 61.12 | 34.96 | 3.92 | 57.09 | 52.98 | 48.84 | 47.02 | 51.16 |

This supplies a dated numerical spread regression fixture at published precision. The published forecast itself was labeled a reconstruction. It does not establish byte-for-byte original scorer identity, a quoted spread contract, executable EV, or independent multi-date calibration. Complementary sides share the same distribution. This is one slate; no inference, holdout or multiplicity claim applies. Next seek a priced original spread contract tied to the release. The separate segment v0.1 replay remains gated on original dated rules.

Reproduce from repository root with the two private downloads using the following script. All 34 scoped research tests and six Grand Salami tests passed with unittest discovery in scripts/research (test_nhl*.py) and tests (*salami*.py).
```python
import csv, io, zipfile, hashlib, json
from bisect import bisect_right
from collections import Counter
from pathlib import Path
import numpy as np
downloads=Path.home()/"Downloads"
train=downloads/"NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv"
assert hashlib.sha256(train.read_bytes()).hexdigest()=="ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12"
def bucket(p):return bisect_right([.35,.45,.55,.65],p)
counts=np.zeros((5,25))
with train.open(encoding="utf-8-sig",newline="") as f:
    for row in csv.DictReader(f):
        if row["season_end"] not in ("2023","2024") or row["game_type"]!="R" or float(row["ml_eligible"] or 0)!=1: continue
        k=bucket(float(row["market_away_no_vig"]))
        margin=int(float(row["away_goals"])-float(row["home_goals"]))
        counts[k,min(12,max(-12,margin))+12]+=1
assert counts.sum(axis=1).tolist()==[489,754,684,494,200]
pmfs=(counts+100*counts.sum(axis=0)/counts.sum())/(counts.sum(axis=1)[:,None]+100)
def imp(n):return 100/(100+n) if n>0 else -n/(100-n)
with zipfile.ZipFile(downloads/"NHL_FOUR_MODEL_BENCHMARK_PACKAGE_2026-11-17.zip") as z:
    n,=[n for n in z.namelist() if n.endswith("nhl_v15_nov14/fixtures.csv")]
    payload=z.read(n)
fixtures=list(csv.DictReader(io.StringIO(payload.decode("utf-8-sig"))))
assert len(fixtures)==len({(r["away"],r["home"]) for r in fixtures})==14
dist=np.array([1.])
bins=[]
for r in fixtures:
    a,h=[imp(int(r[k])) for k in ("away_ml","home_ml")]
    k=bucket(a/(a+h));bins.append(k);dist=np.convolve(dist,pmfs[k])
home=168-np.arange(len(dist))
assert abs(dist.sum()-1)<1e-12
vals={"home":dist[home>0].sum(),"away":dist[home<0].sum(),"tie":dist[home==0].sum(),"home_minus1.5":dist[home>1.5].sum(),"home_minus2.5":dist[home>2.5].sum(),"home_minus3.5":dist[home>3.5].sum(),"away_plus2.5":dist[home<2.5].sum(),"away_plus3.5":dist[home<3.5].sum()}
display=[61.12,34.96,3.92,57.09,52.98,48.84,47.02,51.16]
print([(k,round(100*v,2),ref) for (k,v),ref in zip(vals.items(),display)],float(home@dist))
out=dict(fixture_member_sha256=hashlib.sha256(payload).hexdigest(),training_bin_counts=counts.sum(axis=1).tolist(),fixture_bin_counts=dict(Counter(bins)),mean_home_margin=float(home@dist),display_mean=3.23,comparison={k:dict(replay=float(v),published_pct=ref,matches=round(100*v,2)==ref) for (k,v),ref in zip(vals.items(),display)})
```
