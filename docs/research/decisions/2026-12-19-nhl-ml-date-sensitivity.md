# Moneyline Brier loss by slate date

December 19, 03:42 UTC scheduled research run. Open PR #80 base a67de64e8f4edd0b9302901175fe993bf7a75ef2. The previous run established identical favorite choices. This run tests whether the pooled probability-score advantage depends on a single slate or on the number of games per date.

| December date | Games | Week 8 Brier | Day-0 Brier | Paired difference | Pooled difference excluding date |
|---|---:|---:|---:|---:|---:|
| 3 | 12 | .225109 | .238307 | −.013198 | −.000573 |
| 4 | 4 | .180098 | .182884 | −.002786 | −.004231 |
| 5 | 12 | .156305 | .167903 | −.011598 | −.001192 |
| 15 | 11 | .288541 | .281204 | +.007338 | −.008027 |
| 16 | 4 | .213337 | .200376 | +.012961 | −.005846 |

Week 8 scored better on all three early dates and Day-0 scored better on both later dates. Every single-date deletion preserved the pooled Week 8 lead. Equal weighting of dates reduced the mean Week 8 minus Day-0 difference from −.004096 to −.001457. Whole-week deletion reversed the ranking depending on which week was retained (−.011025 to +.008837). These are sensitivity ranges. Two calendar weeks provide insufficient independent blocks for a reliable confidence interval.

One home moneyline per physical game, 43 same-game pairs. Fixed previously examined December 3–5 and 15–16 windows, no fit, holdout or candidate selection. All five dates are shown with no significance tests or multiple-comparison inference. Exact forecast completion times are unverified. The analysis supports retaining the registered Day-0 probability authority and collecting prospective forecast pairs across additional weeks. Prices, EV, and wager results were outside this analysis. Historical segment replay is still gated by the original registry identity.

## Reproduction

The [paired driver](../reproduction/nhl-2026-12-04/week8_december_paired_ml.py) pins five delivery manifests and verifies 15 input files. The Week 8 Structural archive uses package SHA-256 88002c603be3a74feb3b0f3e3d5b1fa891a0a45b7c369ee72a8ddb347c19f3e0. Baseline NHL-ML-DAY0-V1-2026-10-25. NHL-sourced outcomes through December 17 use ledger SHA-256 e8b78ac5d1c762f8ed2b0319031d69c322ae7e152f59ca3bb369acd06307e1eb. Run from the repository root with the private Gambling outputs directory as the first Python argument.

```python
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from statistics import mean
import runpy, sys
driver = Path("docs/research/reproduction/nhl-2026-12-04/week8_december_paired_ml.py")
sys.path.insert(0, str(driver.parent))
with redirect_stdout(StringIO()):
    games = runpy.run_path(str(driver))["scores"]
daily = {}
for date, _, won, week8, day0 in games:
    daily.setdefault(date, []).append(((week8-won)**2, (day0-won)**2))
for date, pairs in sorted(daily.items()):
    remaining = [a-b for day, scores in daily.items() if day != date for a,b in scores]
    print(date, len(pairs), *(round(mean(col),6) for col in zip(*pairs)),
          round(mean(a-b for a,b in pairs),6), round(mean(remaining),6))
print("Equal date weight",round(mean(mean(a-b for a,b in pairs) for pairs in daily.values()),6))
```

The snippet reproduced the five date rows and equal-date estimate. Verification command `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q` passed 30 tests. Previously recorded wider-suite exceptions remain open.
