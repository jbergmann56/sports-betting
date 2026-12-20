# Same-game moneyline and puck-line forecast improvements

December 20, 19:41 UTC. Open PR #80 base fa302c9. On which games did Week 8 improve both forecasts compared with Day-0? Pair the archived away ML and away PL predictions at identical contracts for each physical game. Use binary Brier error; all spreads are half-goal and none can push. Each game contributes one difference per market. Exploratory retrospective comparison, with all dates previously examined and no fitted weights or holdout. The data come from commit 66d9f2d. See the [ordered totals study](2026-12-20-nhl-ordered-totals-score.md) for the three file hashes, chronology and overlap with the 80-game aggregate study. Only the 30 games with individual forecasts in those pinned Git fixtures enter. The archived releases are NHL-ML-DAY0-V1-2026-10-25, NHL-PL-DAY0-V1-2026-10-25 and Legacy SegmentChampion (research). Independent issue times and book observation times remain uncertified.

## Reproduce from repository root

```python
from collections import defaultdict
from itertools import product
from statistics import mean, quantiles
from scripts.research.nhl_totals_ordinal_replay import read

prior = read("2026-12-19-nhl-plan-a-market-calibration")
extension = read("2026-12-19-nhl-plan-a-expansion")
last = read("2026-12-20-nhl-plan-a-80")
games = defaultdict(dict)
contracts = {}
def add(date, game, market, model, line, p, push, won):
    key = (date, game)
    assert contracts.setdefault((key, market), (line, won)) == (line, won)
    assert (market, model) not in games[key] and push == 0 and 0 <= p <= 1
    games[key][market, model] = (p - won)**2
for r in prior["observations"] + extension["added_observations"]:
    market = r["market"]
    if market in ("ML", "PL"):
        margin = r["away_goals"] - r["home_goals"] + (r["line"] or 0)
        assert margin != 0
        add(r["date"], r["game"], market, r["model"], r["line"], r["p_win"], r["p_push"], margin > 0)
for name, r in last["appended"].items():
    market, model = name.split(" ", 1)
    if market in ("ML", "PL"):
        assert r["outcome"] in (0, 2)
        add("2026-12-19", "SJS @ VAN", market, model, r["line"], r["p"][0], r["p"][1], r["outcome"] == 0)
blocks = defaultdict(list)
assert len(games) == 30
for (date, game), scores in games.items():
    assert len(scores) == 4
    diff = [scores[m, "Week 8 Structural"] - scores[m, "Day-0 Champion"] for m in ("ML", "PL")]
    assert all(x != 0 for x in diff)
    blocks[date].append((*diff, int(max(diff) < 0)))
for d, rows in sorted(blocks.items()):
    print(d, len(rows), [sum((a < 0, b < 0) == k for a,b,_ in rows) for k in ((True,True),(True,False),(False,True),(False,False))])
for i in range(3):
    estimates = [mean(r[i] for d in sample for r in blocks[d]) for sample in product(blocks, repeat=4)]
    limits = quantiles(estimates, n=40, method="inclusive")
    print(mean(r[i] for rows in blocks.values() for r in rows), limits[0], limits[-1])
```

## Results

| Slate date | Both improved | ML only | PL only | Neither |
|---|---:|---:|---:|---:|
| Dec 11 | 1 | 0 | 2 | 1 |
| Dec 12 | 4 | 5 | 1 | 3 |
| Dec 13 | 0 | 2 | 0 | 2 |
| Dec 19 | 3 | 1 | 3 | 2 |
| Total | 8 | 8 | 6 | 8 |

Week 8 improved both markets on 26.7% of games (descriptive 95% calendar-date bootstrap range 12.5%–32.3%). It improved ML on 16/30 and PL on 14/30, with no ties. The mean paired Week 8 minus Day-0 Brier changes were −.00068 for ML (−.00776 to +.00858) and −.00281 for PL (−.01183 to +.00826). Percentiles use all 256 ordered four-date resamples, with each physical game's two forecasts kept together. The 14 split decisions caution against treating an aggregate improvement as a uniform same-game benefit. Four dates give limited uncertainty information. No multiplicity adjustment or inferential selection. No cash or sizing inference. Existing authorization stands.

Verification: executed the report's Python block and ran python -m unittest discover -s scripts/research -p "test_nhl*.py" -q (30 passed). Next extend this descriptive comparison when independently timestamped paired ML/PL forecasts and final outcomes arrive.
