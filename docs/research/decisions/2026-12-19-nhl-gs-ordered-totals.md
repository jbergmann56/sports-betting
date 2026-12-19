# Grand Salami season-forward ordered totals scores

December 19, 06:45 UTC. Open research PR #80 at 608669e2cdb1d00678dffc32798de4b564039a1d. Following the single-game forecast timing check, this run evaluates whether integer split improves the ordered Under/push/Over distribution relative to the market-sum Poisson proxy. The prior three-category Brier counted each outcome separately. Normalized ranked probability score averages the two binary Brier scores for falling below the line and finishing at or below the line. On a half-line with zero push probability this reduces to a single binary Brier score.

| Season ending | Dates | ISO weeks | Poisson | Integer split | Split minus Poisson | Descriptive 95% paired interval |
|---|---:|---:|---:|---:|---:|---|
| 2022 | 189 | 29 | .252646 | .230404 | −.022242 | [−.034590, −.010060] |
| 2023 | 178 | 28 | .249003 | .253971 | +.004967 | [−.007460, +.017808] |
| 2024 | 183 | 28 | .248839 | .253839 | +.005000 | [−.010437, +.019837] |
| 2025 | 178 | 28 | .248499 | .261756 | +.013257 | [−.001056, +.028673] |
| All | 728 | 113 | .249784 | .249723 | −.000061 | [−.006965, +.006860] |

Lower scores are better. Integer split led in the first season. Poisson led in the next three, although each of those season intervals includes zero. The pooled difference is small relative to its uncertainty. All 189 first-season dates had archive-classified observed constituent lines. Source composition differs across seasons.

Use one paired observation per official slate date, aggregating its physical games once. Retain existing earlier-season training cutoffs and all four previously examined evaluation seasons. Resample occupied ISO weeks within season, keeping the two forecasts together, weighting dates equally, 10,000 draws, seed 20261218. These intervals condition on the fitted forecasts. This retrospective metric comparison has no multiplicity correction or untouched confirmation sample. The thresholds sum constituent lines, including inferred lines. They cannot establish calibration at quoted Grand Salami lines. Preserve aggregate model authority. The next validation requires pregame paired distributions at direct aggregate lines across more than one season.

## Reproduction

Run the snippet from the repository root with the archived season-forward forecast CSV as its first argument. It pins the full 2,912-row ledger by SHA-256 and evaluates the two selected methods on identical contracts. The source replay and other two methods are documented in the [research package](nhl-plan-a-research-package-v2.md). The 30 scoped research tests passed with `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q`. Previously documented wider-suite exceptions remain open.

```python
from collections import defaultdict
from datetime import date
from pathlib import Path
from statistics import mean
import sys
sys.path.insert(0, "docs/research/reproduction/nhl-2026-12-04")
from gs_provenance_performance import read, paired_interval
rows = read(Path(sys.argv[1]), "c0fa3861841fc17ef721c69195840d29a1caf11b569ee6919f3a1c7cb9f71091")
panels = defaultdict(dict)
for r in rows:
    if r["model"] in ("Market-sum Poisson proxy", "Integer split"):
        assert r["model"] not in panels[r["date"]]
        panels[r["date"]][r["model"]] = r
assert len(panels) == 728
groups = defaultdict(list)
for day, panel in sorted(panels.items()):
    base, alt = (panel[m] for m in ("Market-sum Poisson proxy", "Integer split"))
    assert all(base[k] == alt[k] for k in ("actual","line","season","games"))
    line, actual = float(base["line"]), int(base["actual"])
    scores = []
    for r in (base,alt):
        u,p,o = (float(r[k]) for k in ("p_under","p_push","p_over"))
        assert min(u,p,o) >= 0 and abs(u+p+o-1)<1e-8
        scores.append(((u-(actual<line))**2 + (u+p-(actual<=line))**2)/2)
    item = dict(season=base["season"],week=date.fromisoformat(day).isocalendar()[:2],
                base=scores[0],alt=scores[1],delta=scores[1]-scores[0])
    for key in ("all",base["season"]):
        groups[key].append(item)
for key, group in sorted(groups.items()):
    print(key,len(group),len({r["week"] for r in group}),
          *(round(mean(r[k] for r in group),6) for k in ("base","alt","delta")),
          *paired_interval(group).round(6))
```
