# Grand Salami scoring rates by constituent-line source

December 19, 11:47 UTC. PR #80 base 9a03fc145332c43a2a21ec1127a765e1b2158ade. The previous run found the largest deterioration for GS-PRIOR-SEASON-RATE-v0.1 when applying the season-end 2022 multiplier to season-end 2023. This audit asks whether that shift persists within slates whose constituent lines the archive labels observed. A ratio of 1.0 means aggregate goals equaled aggregate constituent-line sums over the stated sample.

| Season ending | All slates (count / ratio) | All observed | All inferred | Mixed |
|---|---|---|---|---|
| 2022 | 189 / 1.062512 | 189 / 1.062512 | 0 | 0 |
| 2023 | 178 / 1.011579 | 39 / 1.000587 | 135 / 1.012062 | 4 / 1.076605 |
| 2024 | 183 / 1.003871 | 1 / .981366 | 182 / 1.004096 | 0 |
| 2025 | 178 / .998811 | 8 / 1.073359 | 165 / .993433 | 5 / 1.076923 |

The pooled ratio fell 5.09 percentage points between the first two seasons. Restricting both seasons to observed-line dates gives a larger drop of 6.19 points (descriptive 95% interval −10.98 to −1.28 points for later minus earlier). The switch to inferred lines alone cannot explain the drop: including mixed and inferred dates actually raised the season-end 2023 ratio by 1.10 points relative to its observed-only subset. Calendar coverage, teams and slate composition can still differ within the same source label. Only seven occupied weeks supply that later observed subset, versus 29 earlier weeks.

One row per physical slate date. Reconcile all 728 dates and constituent counts before classifying whole slates. Compute ratios of summed goals to summed lines, weighted by the denominator. Resample intact occupied ISO weeks independently within each of the two seasons, 10,000 draws, seed 20261219, recomputing each ratio. The other seasons are descriptive coverage checks. The prior season ends May 1, 2022 and the later season ends April 14, 2023. This retrospective diagnostic introduces no new predictions or untouched holdout. Intervals are exploratory without multiplicity adjustment. Preserve the research-only candidate and registered authorities. A source-specific estimate for recent observed lines would require broader observed-date coverage. Next seek independent direct-line forecasts for evaluation.

## Reproduction

From the repository root, pass the archived Poisson walk-forward ledger and source-replayed training_lineage.csv in that order. The snippet verifies both SHA-256 values. Source classifications describe the historical archive and confer no quote eligibility. All 30 scoped tests passed with `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q`. Previously recorded wider-suite exceptions remain open.

```python
from pathlib import Path
from datetime import date
from collections import defaultdict
import sys, numpy as np
sys.path.insert(0, "docs/research/reproduction/nhl-2026-12-04")
from gs_provenance_performance import read
forecasts = read(Path(sys.argv[1]),"c0fa3861841fc17ef721c69195840d29a1caf11b569ee6919f3a1c7cb9f71091")
history = read(Path(sys.argv[2]),"e32ba0a8d2c3bb1bafb1d97cbe988b625069880906a18aa16e7609a7397187fe")
sources = {r["date"]:r for r in history}
assert len(sources)==len(history)
groups = defaultdict(list)
days = set()
for r in forecasts:
    if r["model"] != "Market-sum Poisson proxy":
        continue
    d = r["date"]
    assert d not in days
    days.add(d)
    s = sources[d]
    n = int(r["games"])
    assert int(s["games"])==n==sum(int(s[k]) for k in ("workbook","other_observed","inferred"))
    src = "observed" if int(s["inferred"])==0 else "inferred" if int(s["inferred"])==n else "mixed"
    for key in ("all",src):
        groups[int(r["season"]),key].append((date.fromisoformat(d).isocalendar()[:2],int(r["actual"]),float(r["line"])))
assert len(days)==728
def rate(g):
    return sum(r[1] for r in g)/sum(r[2] for r in g)
for key,g in sorted(groups.items()):
    print(key,len(g),round(rate(g),6))
# Compare within-observed changes across the two seasons with substantial coverage.
rng = np.random.default_rng(20261219)
def draws(g):
    blocks = defaultdict(lambda:np.zeros(2))
    for week,goals,line in g:
        blocks[week] += [goals,line]
    a = np.stack([blocks[k] for k in sorted(blocks)])
    totals = a[rng.integers(len(a),size=(10000,len(a)))].sum(axis=1)
    print("weeks",len(a))
    return totals[:,0]/totals[:,1]
a = draws(groups[2022,"observed"])
b = draws(groups[2023,"observed"])
print("2023 minus 2022 observed",np.quantile(b-a,[.025,.975]))
```
