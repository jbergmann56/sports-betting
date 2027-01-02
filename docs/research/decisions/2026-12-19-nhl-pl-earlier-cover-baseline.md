# Do early home cover rates transfer to later December puck lines?

December 19, 09:49 UTC. PR #80 base ac08e828c156e97f300610ebcb81ceb2fa265eff. Following the Grand Salami direct-line audit, this run adds an earlier-window empirical comparator to the existing paired December PL study. Use the fixed December 3–5 window to estimate home cover probability separately at each signed line. Add one cover and one loss in each group (Laplace smoothing). Apply those probabilities unchanged on December 15–16. One home contract per physical game.

| Home handicap | Early covers/games | Smoothed P(cover) | Later covers/games |
|---|---:|---:|---:|
| −1.5 | 10/18 | .5500 | 3/11 |
| +1.5 | 3/10 | .3333 | 3/4 |

| Later date | Games | Early-rate Brier | Week 8 Brier | Day-0 Brier |
|---|---:|---:|---:|---:|
| December 15 | 11 | .647626 | .294489 | .295220 |
| December 16 | 4 | .455000 | .556405 | .573218 |
| Combined | 15 | .596259 | .364334 | .369353 |

The two-outcome summed Brier for a neutral 50% forecast is .500000. Combined natural-log loss was .792192 for the earlier-rate benchmark, .552163 for Week 8 Structural and .557743 for Day-0, versus .693147 for neutral. Both archived models beat both benchmarks on the 15 games combined. Omitting one test date reverses the comparison: Week 8 minus earlier-rate Brier ranges from −.353137 to +.101405. One evaluation week cannot support a week-clustered interval. These chronological test outcomes had been examined previously, so they provide no untouched confirmation. This diagnostic uses no price or tier selection, multiplicity test or release optimization.

The early sample actually estimated a lower home cover probability at +1.5 than at −1.5. The two groups contain different games, and the small group rates changed substantially in the later week. Retain PL authority and challenger status. Next test the handicap-specific comparator on additional independent calendar weeks using rates fixed before each evaluation period.

## Reproduction

From the repository root pass the private Gambling outputs directory as the first argument. The [paired verifier](../reproduction/nhl-2026-12-04/week8_december_paired_ml.py) checks five manifests and 15 forecast files. Week 8 native Legacy SegmentChampion package SHA-256 88002c603be3a74feb3b0f3e3d5b1fa891a0a45b7c369ee72a8ddb347c19f3e0. Baseline release NHL-PL-DAY0-V1-2026-10-25. Finals through December 17 use ledger SHA-256 e8b78ac5d1c762f8ed2b0319031d69c322ae7e152f59ca3bb369acd06307e1eb. Exact pregame completion remains unverified. The snippet reproduces both splits and all test scores. The 30 scoped tests passed with `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q`. Previously documented wider-suite exceptions remain open.

```python
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from statistics import mean
import math, runpy, sys
driver = Path("docs/research/reproduction/nhl-2026-12-04/week8_december_paired_ml.py")
sys.path.insert(0, str(driver.parent))
with redirect_stdout(StringIO()):
    audit = runpy.run_path(str(driver))
folders = ["NHL-Dec03-04/final03","NHL-Dec03-04/final04",
           "NHL-Dec05/Snapshot-20261205-1009/final05",
           "NHL_BETSHEET_2026-12-15_to_16/scored-15","NHL_BETSHEET_2026-12-15_to_16/scored-16"]
lines = {}
for folder in folders:
    for r in audit["rows"](audit["root"]/folder/"native/run/scored/week8_all.csv"):
        if r["model"]=="Legacy SegmentChampion (research)" and r["family"]=="PL" and r["selection"]==r["matchup"].split(" @ ")[1]:
            assert r["event_id"] not in lines
            lines[r["event_id"]] = float(r["handicap"])
games = [r for r in audit["contract_scores"] if r[2]=="PL"]
assert set(lines.values())=={-1.5,1.5} and len(lines)==len(games)==43
early = [r for r in games if r[0]<"2026-12-10"]
later = [r for r in games if r[0]>"2026-12-10"]
results = []
for line in sorted(set(lines.values())):
    train = [r for r in early if lines[r[1]]==line]
    test = [r for r in later if lines[r[1]]==line]
    p = (1+sum(r[3]==0 for r in train))/(2+len(train))
    print(line,len(train),sum(r[3]==0 for r in train),p,len(test),sum(r[3]==0 for r in test))
    for r in test:
        y = r[3]==0
        results.append((r[0],2*(p-y)**2,-math.log(p if y else 1-p),r[4],r[5],r[6],r[7]))
for days in (sorted(set(r[0] for r in results)), *([d] for d in sorted(set(r[0] for r in results)))):
    group = [r for r in results if r[0] in days]
    print(days,len(group),*[round(mean(r[i] for r in group),6) for i in range(1,7)])
```
