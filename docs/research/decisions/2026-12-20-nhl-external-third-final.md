# December 19 paired publisher forecasts through the Edmonton final

December 20, 00:00 UTC scheduled run. Open PR #80 base 0f926aeda720eb589da54ca25c9befc6c1f4bae8. Edmonton beat Utah 3-2 (game 2026020569), adding one official final since the previous run. MomentumNHL assigned Edmonton .5860 and projected 6.26 total goals. PuckCast assigned .5571 and projected 6.30. Their respective game Brier losses were .171396 and .196160, and log losses were .534435 and .585011.

| Forecast | Games | Mean Brier | Mean log loss | Total-goal MAE | Mean signed goal error |
|---|---:|---:|---:|---:|---:|
| MomentumNHL | 3 | .145827 | .480524 | .986667 | +.746667 |
| PuckCast | 3 | .149148 | .486591 | 1.266667 | +.333333 |
| Neutral ML | 3 | .250000 | .693147 | | |

All three completed games were home wins. Both publishers favored all three winners. MomentumNHL moved ahead on both pooled moneyline scores. Six games remain pending (five PRE, one FUT). Each physical game contributes one paired observation from the frozen pregame snapshots. One calendar date provides no week-level interval. No fitting, multiplicity inference or authority change. Exact publisher binary versions remain unverified. Next grade remaining official finals and report matched totals on the eight eligible games.

## Reproduction

The [grader](2026-12-19-nhl-external-grading-check.md) pinned at 9aedb28 reads forecast blobs from 12d5c86. Pass private Gambling outputs snapshot NHL_MOMENTUM_20261219_1552/score_dec20_0000_check.json. The [official score response](https://api-web.nhle.com/v1/score/2026-12-19) at 00:00:57 UTC has SHA-256 7e6ae43d7e955e18365b63d95584f01ea2b035e7bc1d2b35796086aef06e4ff3. The two earlier games reproduced exactly. Average scores equally across games; signed error is predicted minus actual. GitHub pre-start receipts are recorded in the [first grade](2026-12-19-nhl-external-first-final.md). All 30 scoped tests passed with `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q`. Previously recorded wider-suite exceptions remain open.
