# Aggregate home-away spread calibration at fixed half-goal thresholds

December 20, 05:10 UTC. Open PR #80 base 906b27242fde91d392e8b8a37bb4d38ff9dfe079. December 19 remained at eight finals with SJ–VAN live; the December 20 PuckCast page remained preliminary. This run tests the archived aggregate home-margin SRS challenger on spread outcomes, extending the [three-way winner study](2026-12-03-nhl-gs-aggregate-homeaway-srs.md).

Use identical previously specified earlier-season fits for the pooled home-margin intercept and the structural SRS model (ridge denominator +200). For every slate, score home aggregate margin exceeding −1.5 and +1.5; average the two binary Brier losses within the date, then weight dates equally. The same teams and games contribute to both thresholds. These are fixed diagnostic spreads; quotation, price, and book settlement eligibility were not verified.

| Season ending | Slates | Pooled baseline | Structural SRS | SRS minus baseline, descriptive 95% interval |
|---|---:|---:|---:|---|
| 2022 | 189 | .233154 | .226679 | −.006475 [−.015592, +.002705] |
| 2023 | 178 | .236089 | .223960 | −.012129 [−.021247, −.002216] |
| 2024 | 183 | .235938 | .223518 | −.012420 [−.023562, −.001537] |
| 2025 | 178 | .228379 | .220964 | −.007415 [−.020013, +.004682] |
| Combined | 728 | .233404 | .223822 | −.009582 [−.014955, −.004448] |

The structural model had lower mean loss in each season. Resample entire occupied ISO weeks within season (113 blocks, 10,000 draws, seed 20261218), keeping paired predictions, both thresholds and each slate intact. Intervals condition on historical fitted parameters. The four seasons were previously examined, and threshold choice was exploratory; there is no multiplicity adjustment or untouched confirmation. The 850-date historical source join is verified, while prediction-time feature availability and independence assumptions remain open. Retain challenger status. Next compare at the exact signed lines on direct archived aggregate spread boards with verified membership and settlement.

## Reproduction

Pass the directory containing both original V13/V14 CSV inputs. The snippet pins both SHA-256 values and uses the original model fit and slate reconciliation. All 30 scoped research tests passed with `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q`. Previously recorded wider-suite exceptions remain open.

```python
import hashlib, math, sys
from pathlib import Path
from datetime import date
from statistics import mean
sys.path[:0]=["docs/research/reproduction/nhl-gs-2026-12-03","docs/research/reproduction/nhl-2026-12-04"]
import aggregate_home_away as model
from gs_provenance_performance import paired_interval
root=Path(sys.argv[1])
a=root/"NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv"
b=root/"NHL_GRAND_SALAMI_DAILY_HISTORY_V1.csv"
for path,digest in [(a,"ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12"),(b,"bbb0a6944bae7c4993079d842c3d28732ff9e9e5ccec6ccfc68c1d67f99eae4e")]:
    assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
games,slates=model.load(a,b)
out=[]
for year in model.YEARS:
    train=[r for r in games if r["year"]<year]
    fits=[model.fit(train,flag) for flag in (False,True)]
    for (season,day),slate in sorted(slates.items()):
        if season!=year: continue
        margin=sum(r["margin"] for r in slate)
        losses=[]
        for intercept,slope,var in fits:
            mu=sum(intercept+slope*r["srs"] for r in slate)
            sd=math.sqrt(var*len(slate))
            losses.append(mean((1-model.normal_cdf(t,mu,sd)-(margin>t))**2 for t in (-1.5,1.5)))
        out.append(dict(season=year,week=date.fromisoformat(day).isocalendar()[:2],base=losses[0],srs=losses[1],delta=losses[1]-losses[0]))
for year in (*model.YEARS,"all"):
    g=[r for r in out if year=="all" or r["season"]==year]
    print(year,len(g),*[round(mean(r[k] for r in g),6) for k in ("base","srs","delta")],paired_interval(g))
```
