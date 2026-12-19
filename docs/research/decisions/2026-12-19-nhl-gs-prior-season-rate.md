# Does last season’s scoring rate improve Grand Salami totals?

December 19, 10:47 UTC. Open PR #80 base 04971a73ce6c2daa55603aaac1a7582067ce9ecd. Following the earlier-window puck-line benchmark, this run tests season carryover in aggregate totals. Research candidate GS-PRIOR-SEASON-RATE-v0.1 multiplies each current constituent-line sum by the prior season’s total goals divided by its total constituent-line sums. Use that adjusted Poisson mean to forecast Under/push/Over at the original threshold. Fit one coefficient before each evaluation season and keep it fixed throughout. The comparison is the archived market-sum Poisson proxy at scale one.

| Season ending | Prior slates / training cutoff | Scale | Test dates | Baseline Brier | Adjusted Brier | Adjusted minus baseline (95% interval) |
|---|---|---:|---:|---:|---:|---|
| 2023 | 189 / May 1, 2022 | 1.062512 | 178 | .547279 | .565493 | +.018214 [−.013244, +.050302] |
| 2024 | 178 / April 14, 2023 | 1.011579 | 183 | .547406 | .545085 | −.002320 [−.010448, +.005658] |
| 2025 | 183 / April 18, 2024 | 1.003871 | 178 | .544568 | .545413 | +.000845 [−.001862, +.003657] |
| Combined | Rolling prior season | | 539 | .546427 | .551933 | +.005506 [−.005275, +.016424] |

The adjustment increased pooled three-outcome Brier loss. Its largest adjustment, a 6.25% increase for season-end 2023, also produced the largest deterioration. The intervals allow either ordering. One paired score per slate date, with constituent games counted within their slate. The bootstrap resamples whole occupied ISO weeks within season (84 blocks, 10,000 draws, seed 20261218), conditional on fitted rates. The first available season supplies training only. All seasons were previously examined, constituent-line provenance varies across seasons, and some lines are inferred. No untouched holdout, direct-quote valuation, multiplicity-adjusted inference or authorization. Keep the candidate research-only. A future comparison should separate season carryover from changes in constituent-line provenance before testing on independent data.

## Reproduction

Pass the archived walk-forward CSV to the following snippet from the repository root. It pins the original ledger SHA-256, verifies unique slate dates and training chronology, and reproduces all 539 archived baseline scores within 1e-9. The 30 scoped research tests passed with `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q`. Previously recorded wider-suite exceptions remain open.

```python
import math, sys
from datetime import date
from pathlib import Path
from statistics import mean
from scipy.stats import poisson
sys.path.insert(0, "docs/research/reproduction/nhl-2026-12-04")
from gs_provenance_performance import read, paired_interval
rows = read(Path(sys.argv[1]), "c0fa3861841fc17ef721c69195840d29a1caf11b569ee6919f3a1c7cb9f71091")
slates = [r for r in rows if r["model"]=="Market-sum Poisson proxy"]
assert len(slates)==len({r["date"] for r in slates})==728
all_scores = []
for year in (2023,2024,2025):
    train = [r for r in slates if int(r["season"])==year-1]
    test = [r for r in slates if int(r["season"])==year]
    assert max(r["date"] for r in train)<min(r["date"] for r in test)
    rate = sum(int(r["actual"]) for r in train)/sum(float(r["line"]) for r in train)
    group = []
    for r in test:
        line, goals = float(r["line"]), int(r["actual"])
        def loss(scale):
            mu = line*scale
            probs = (poisson.cdf(math.ceil(line)-1,mu),poisson.pmf(line,mu),poisson.sf(math.floor(line),mu))
            assert abs(sum(probs)-1)<1e-10
            return sum((p-y)**2 for p,y in zip(probs,(goals<line,goals==line,goals>line)))
        base = loss(1)
        assert abs(base-float(r["brier"]))<1e-9
        alt = loss(rate)
        group.append(dict(season=year,week=date.fromisoformat(r["date"]).isocalendar()[:2],base=base,alt=alt,delta=alt-base))
    all_scores.extend(group)
    print(year,len(train),max(r["date"] for r in train),rate,len(test),
          *(mean(r[k] for r in group) for k in ("base","alt","delta")),paired_interval(group))
print(len(all_scores),len({r["week"] for r in all_scores}),*(mean(r[k] for r in all_scores) for k in ("base","alt","delta")),paired_interval(all_scores))
```
