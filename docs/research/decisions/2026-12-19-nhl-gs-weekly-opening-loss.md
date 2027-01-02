# When did the weekly scoring-rate adjustment lose accuracy?

December 19, 13:53 UTC. Open PR #80 base 7eac79f4d784caa365c146db773bc3d5a3d0b92d. The preceding run scored GS-CURRENT-SEASON-WEEKLY-RATE-v0.1 against the unscaled market-sum Poisson proxy. This follow-up attributes their paired Brier difference to the first four occupied ISO weeks and the remaining 24 weeks of each season. The four-week split was selected for this retrospective diagnostic. All 539 original paired forecasts retain the original weekly cutoff and score.

| Phase | Dates / weeks | Baseline Brier | Weekly-rate Brier | Excess loss and descriptive 95% interval |
|---|---|---:|---:|---|
| Opening four weeks | 70 / 12 | .527058 | .601039 | +.073981 [−.006034, +.194557] |
| Remaining weeks | 469 / 72 | .549318 | .552890 | +.003573 [−.000161, +.008377] |

Opening dates were 13.0% of observations and accounted for 75.6% of summed excess Brier loss. The season-specific opening differences were +.060205 (2022–23), −.000299 (2023–24) and +.178293 (2024–25). Later differences were −.001202, +.002107 and +.009844, respectively. The aggregate pattern was concentrated in 2024–25. It does not establish a benefit from switching on the adjustment after four weeks.

The model uses completed earlier weeks in the same season, starting at scale one. Each date enters once and both forecasts are scored at the same constituent-line sum. Resample paired occupied weeks within season and phase, weighting dates equally (10,000 draws, seed 20261218). Intervals condition on the realized weekly forecasts. Four opening blocks per season give limited precision. No multiplicity adjustment or untouched validation; inferred constituent lines remain in scope. Keep the candidate research-only. Any delayed-start or shrinkage variant requires separate predeclaration and independent evaluation.

## Reproduction

Use the [previous run’s code and pinned ledger](2026-12-19-nhl-gs-current-season-weekly-rate.md) (CSV SHA-256 c0fa3861841fc17ef721c69195840d29a1caf11b569ee6919f3a1c7cb9f71091) and append the snippet below. All 539 baseline scores again reproduced within 1e-9 and 30 scoped tests passed with `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q`. Previously documented wider-suite exceptions remain open.

```python
# Append to the preceding weekly-rate reproduction, using its scores unchanged.
from collections import defaultdict
week_order = {}
for year in (2023, 2024, 2025):
    weeks = sorted({r["week"] for r in scores if r["season"] == year})
    for position, week in enumerate(weeks, 1):
        week_order[year, week] = position
parts = defaultdict(list)
for r in scores:
    phase = "opening" if week_order[r["season"],r["week"]] <= 4 else "later"
    for label in (str(r["season"]), "pooled"):
        parts[label,phase].append(r)
for key,g in sorted(parts.items()):
    print(key,len(g),len({r["week"] for r in g}),
          *(round(mean(r[k] for r in g),6) for k in ("base","alt","delta")),
          paired_interval(g))
print("Opening share", sum(r["delta"] for r in parts["pooled","opening"])/sum(r["delta"] for r in scores))
```
