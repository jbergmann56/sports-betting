# Grand Salami push calibration on integer constituent-line sums

December 19, 07:50 UTC. Open PR #80 at 7b896524ea2570b96645a9ef9a6ce447d9a60d2c. The preceding run scored the complete ordered totals distribution. This run isolates probability mass at the integer threshold, using the unchanged four archived methods. A push occurred on 36 of 376 eligible regular-season dates (9.57%).

| Archived method | Mean P(push) | Binary Brier | Difference from Poisson | Descriptive 95% paired interval |
|---|---:|---:|---:|---|
| Market-sum Poisson proxy | .071714 | .086570 | reference | |
| Integer split | .071771 | .087082 | +.000513 | [−.001146, +.002342] |
| Parity matched | .074564 | .087516 | +.000946 | [−.001162, +.003200] |
| V14 residual reference | .035195 | .090323 | +.003754 | [+.000765, +.007232] |

| Season ending | Dates | Pushes | Mean V14 P(push) | V14 minus Poisson Brier |
|---|---:|---:|---:|---:|
| 2022 | 78 | 7 | .024002 | +.005955 |
| 2023 | 91 | 10 | .031848 | +.006272 |
| 2024 | 96 | 10 | .039856 | +.003239 |
| 2025 | 111 | 9 | .041774 | +.000587 |

V14 assigned the least push probability overall and had higher push Brier loss than Poisson in every season. The difference narrowed in later seasons. All four pooled forecasts assigned less push probability on average than the observed frequency.

Use one paired observation per physical slate date, retaining the archived earlier-season training cutoffs. Exclude the 352 noninteger dates where a push is impossible. The intervals resample whole occupied ISO weeks within season (110 blocks, 10,000 draws, seed 20261218) with equal weight per date. The seasons and outcomes were previously examined. Intervals are marginal and exploratory across the three comparisons. Constituent thresholds include inferred lines and cannot establish calibration at posted Grand Salami totals. Retain existing authority. The next informative check is at directly quoted integer aggregate lines with timestamped pregame distributions.

## Reproduction

From the repository root, pass the replayed walk-forward CSV as the first argument. The snippet verifies its SHA-256 and all 728 four-model panels. The [ordered-score report](2026-12-19-nhl-gs-ordered-totals.md) records the preceding comparison. The 30 scoped research tests passed with `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q`. Previously recorded wider-suite exceptions remain open.

```python
from collections import defaultdict
from datetime import date
from pathlib import Path
from statistics import mean
import sys
sys.path.insert(0, "docs/research/reproduction/nhl-2026-12-04")
from gs_provenance_performance import MODELS, paired_interval, read
rows = read(Path(sys.argv[1]), "c0fa3861841fc17ef721c69195840d29a1caf11b569ee6919f3a1c7cb9f71091")
panels = defaultdict(dict)
for r in rows:
    assert r["model"] not in panels[r["date"]]
    panels[r["date"]][r["model"]] = r
assert len(panels) == 728
groups = defaultdict(list)
for day, panel in sorted(panels.items()):
    assert set(panel) == set(MODELS)
    base = panel[MODELS[0]]
    assert all(all(r[k] == base[k] for k in ("line","actual","season","games")) for r in panel.values())
    line = float(base["line"])
    if not line.is_integer():
        continue
    push = int(base["actual"]) == line
    for model in MODELS:
        p = float(panel[model]["p_push"])
        assert 0 <= p <= 1
        loss = (p-push)**2
        item = dict(season=base["season"],week=date.fromisoformat(day).isocalendar()[:2],
                    push=push,p=p,loss=loss,delta=loss-(float(base["p_push"])-push)**2)
        for key in ("all",base["season"]):
            groups[key,model].append(item)
for (key,model),g in sorted(groups.items()):
    print(key,model,len(g),sum(r["push"] for r in g),len({r["week"] for r in g}),
          *(round(mean(r[k] for r in g),6) for k in ("p","loss","delta")),
          *paired_interval(g).round(6))
```
