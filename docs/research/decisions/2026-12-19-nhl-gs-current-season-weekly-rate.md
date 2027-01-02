# Current-season scoring rates on Grand Salami totals

December 19, 12:53 UTC. Open PR #80 at 8b28c1c7396ea11f67d7081a04b6d30bde5f391f. The preceding run traced the change in prior-season rates across constituent-line sources. This run tests a current-season alternative on the same 539 dates used for the prior-season candidate.

Research candidate GS-CURRENT-SEASON-WEEKLY-RATE-v0.1 starts each season at scale one. Before each following ISO week, divide total goals on all earlier archived dates of that season by their total constituent-line sums. Multiply the current slate’s line sum by that scale to obtain the Poisson mean. Score Under/push/Over at the original threshold. The rate is frozen throughout each week. Each physical slate contributes one paired observation.

| Season ending | Slates / weeks | Baseline Brier | Current-season Brier | Paired difference and descriptive 95% interval |
|---|---|---:|---:|---|
| 2023 | 178 / 28 | .547279 | .553322 | +.006043 [−.004021, +.021157] |
| 2024 | 183 / 28 | .547406 | .549158 | +.001752 [−.002190, +.005646] |
| 2025 | 178 / 28 | .544568 | .575231 | +.030663 [−.000147, +.083560] |
| Combined | 539 / 84 | .546427 | .559143 | +.012717 [+.001005, +.031171] |

Lower three-category Brier is better. The current-season adjustment worsened the score in every season. The previous-season candidate scored .551933 on the same dates. Both adjustments trailed the unscaled market-sum Poisson benchmark. The largest weekly-rate deterioration occurred in the last evaluation season.

Intervals resample occupied ISO weeks within season, 10,000 draws with seed 20261218, pairing forecasts and weighting dates equally. They condition on the realized rate path and do not refit it on bootstrap samples. Sequential fits share history. Previously examined seasons, heterogeneous line sources, inferred constituent lines and repeated candidate comparisons limit inference. No multiplicity correction or untouched holdout. This exercise evaluates scoring at summed thresholds. The candidate remains research-only. Next evaluate prospective forecasts at directly quoted aggregate thresholds when available.

## Reproduction

Run from the repository root with the archived walk-forward CSV as the first argument. The code pins its SHA-256 and reproduces all 539 original baseline scores within 1e-9. For the prior candidate, see the [paired prior-season study](2026-12-19-nhl-gs-prior-season-rate.md). The 30 scoped tests passed with `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q`. Previously recorded wider-suite exceptions remain open.

```python
import math, sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from statistics import mean
from scipy.stats import poisson
sys.path.insert(0,"docs/research/reproduction/nhl-2026-12-04")
from gs_provenance_performance import read, paired_interval
rows = read(Path(sys.argv[1]),"c0fa3861841fc17ef721c69195840d29a1caf11b569ee6919f3a1c7cb9f71091")
slates = [r for r in rows if r["model"]=="Market-sum Poisson proxy"]
assert len(slates)==len({r["date"] for r in slates})==728
scores = []
for season in (2023,2024,2025):
    groups = defaultdict(list)
    for r in slates:
        if int(r["season"])==season:
            groups[date.fromisoformat(r["date"]).isocalendar()[:2]].append(r)
    past_goals = past_lines = 0
    for week,group in sorted(groups.items()):
        scale = past_goals/past_lines if past_lines else 1
        for r in group:
            line,goals = float(r["line"]),int(r["actual"])
            def loss(multiplier):
                mu = line*multiplier
                probs = [poisson.cdf(math.ceil(line)-1,mu),poisson.pmf(line,mu),poisson.sf(math.floor(line),mu)]
                return sum((p-y)**2 for p,y in zip(probs,(goals<line,goals==line,goals>line)))
            base,alt = loss(1),loss(scale)
            assert abs(base-float(r["brier"]))<1e-9
            scores.append(dict(season=season,week=week,base=base,alt=alt,delta=alt-base))
        past_goals += sum(int(r["actual"]) for r in group)
        past_lines += sum(float(r["line"]) for r in group)
for label in (2023,2024,2025,"all"):
    g = [r for r in scores if label=="all" or r["season"]==label]
    print(label,len(g),len({r["week"] for r in g}),*[round(mean(r[k] for r in g),6) for k in ("base","alt","delta")],paired_interval(g))
```
