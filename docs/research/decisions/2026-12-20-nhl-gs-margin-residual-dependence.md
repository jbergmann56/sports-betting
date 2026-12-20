# Within-slate residual dependence in aggregate goal margins

Scheduled December 20, 14:26 UTC. Open PR #80 base 64d26be6592f391f32de14cdf5749562050cd68b. Following the eight-board completion audit, test the variance assumption in the existing aggregate Structural SRS model and pooled home-margin benchmark on the original previously evaluated season-forward history. For each game subtract the earlier-season model mean from the observed home-minus-away goal margin. The model predicts slate variance as game count times fitted residual variance. Normalize squared slate error and summed squared game errors by that same denominator; their difference is the contribution of cross-game residual products. Average dates equally. A value of one for normalized squared slate error is the benchmark for correctly centered means and variance.

| Season ending | Slates | SRS normalized squared slate error | SRS individual-game contribution | Cross-game contribution (95% interval) |
|---|---:|---:|---:|---|
| 2022 | 189 | 1.11946 | 1.03993 | +.07953 [−.07331, +.24057] |
| 2023 | 178 | .89311 | .98755 | −.09444 [−.24917, +.08001] |
| 2024 | 183 | 1.05649 | 1.05708 | −.00059 [−.25348, +.28168] |
| 2025 | 178 | .86826 | .97689 | −.10863 [−.26875, +.05738] |
| All | 728 | .98687 | 1.01602 | −.02915 [−.12120, +.06798] |

The pooled-intercept benchmark gave .98435 total, 1.00499 individual and −.02064 cross-game [−.10996, +.07260]. Both models’ full-sample ratios were near one. The wide intervals and seasonal swings leave scope for positive or negative residual association. Cross-products also reflect systematic mean errors. This analysis cannot certify independence, tail probabilities or joint portfolio sizing.

Train only on preceding seasons for each test season; both forecasts use identical games, dates and cutoffs. Resample whole occupied ISO weeks within season, preserving complete game clusters (113 blocks, 10,000 draws, seed 20261218). Intervals are descriptive and conditional on fitted models. Four previously examined seasons, no new holdout or multiplicity adjustment. Preserve existing authorities. Next verify margin dispersion prospectively before adjusting variance or using dependence in any sizing method.

## Reproduction

Pass the private source CSV directory. Reuse the earlier-season fit and slate checks from the [aggregate home/away study](2026-12-03-nhl-gs-aggregate-homeaway-srs.md). The code pins both source hashes and prints both models by season. All 30 scoped research tests passed with `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q`. Previously recorded wider-suite exceptions remain open.

```python
import hashlib,sys
from pathlib import Path
from datetime import date
from statistics import mean
sys.path[:0]=["docs/research/reproduction/nhl-gs-2026-12-03","docs/research/reproduction/nhl-2026-12-04"]
import aggregate_home_away as model
from gs_provenance_performance import paired_interval
root=Path(sys.argv[1])
files=[root/"NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv",root/"NHL_GRAND_SALAMI_DAILY_HISTORY_V1.csv"]
assert [hashlib.sha256(p.read_bytes()).hexdigest() for p in files]==["ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12","bbb0a6944bae7c4993079d842c3d28732ff9e9e5ccec6ccfc68c1d67f99eae4e"]
games,slates=model.load(*files)
for structural in (False,True):
    records=[]
    for year in model.YEARS:
        a,b,var=model.fit([r for r in games if r["year"]<year],structural)
        for (season,day),slate in sorted(slates.items()):
            if year!=season: continue
            errors=[r["margin"]-(a+b*r["srs"]) for r in slate]
            denom=var*len(errors)
            diagonal=sum(x*x for x in errors)/denom
            total=sum(errors)**2/denom
            records.append(dict(season=year,week=date.fromisoformat(day).isocalendar()[:2],diagonal=diagonal,total=total,delta=total-diagonal))
    for label in (*model.YEARS,"all"):
        g=[r for r in records if label=="all" or r["season"]==label]
        print(structural,label,len(g),*[round(mean(r[k] for r in g),5) for k in ("total","diagonal","delta")],paired_interval(g).round(5))
```
