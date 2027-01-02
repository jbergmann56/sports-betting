# Do the December moneyline comparisons survive removing repeated teams?

**Day-0 outscored Week 8 in all 96 largest groups with no team appearing twice. Both publishers' leads depended on the games retained.** Across the full 22 games, MomentumNHL and PuckCast each had lower Brier error and log loss than Day-0. On 13-game groups, Day-0 beat MomentumNHL 38 times on either measure. Day-0 beat PuckCast 64 times on Brier and 68 on log loss.

## Results

Each gap is mean comparator loss minus mean Day-0 loss, paired by game on the recorded away win. Negative favors the comparator. Reversals require a strict sign change from the full panel. There were no ties.

| Comparator | Loss | All 22 | Minimum over groups | Maximum | Reversals / 96 |
|---|---|---:|---:|---:|---:|
| Week 8 | Brier | +.010208 | +.001852 | +.022691 | 0 |
| Week 8 | Log | +.023741 | +.005365 | +.051506 | 0 |
| PuckCast | Brier | −.002323 | −.009718 | +.008666 | 64 |
| PuckCast | Log | −.004619 | −.020007 | +.019385 | 68 |
| MomentumNHL | Brier | −.010774 | −.022747 | +.019677 | 38 |
| MomentumNHL | Log | −.021739 | −.046754 | +.041658 | 38 |

The earlier [one-game and one-team omissions](2027-01-01-nhl-ml-omissions.md) reproduced this morning. The new check removes all repeat appearances simultaneously. Using only team labels and game IDs, enumerate every maximum matching. Keep different fixtures of the same matchup distinct. There are 29 teams, no feasible set of 14 games and exactly 96 sets of 13. Each spans all three dates. A separate exhaustive count over all combinations of 14 and 13 IDs confirmed the identical set list. Then average paired squared error and negative natural log score differences in each group.

**Selection matters.** Every group contains Montreal at Minnesota, the Rangers at the Islanders, Seattle at Colorado and Carolina at Vegas. Only 24 contain St. Louis at Florida. This changes game weights as well as exposure to teams. The 96 groups overlap heavily, so counts do not estimate probabilities of winning on a new date. The ranges show sensitivity, with too few date clusters for a reliable uncertainty interval. No significance testing, multiple-testing selection, fitting or independent validation. No market-relative or P&L inference from unpriced forecasts. No tier, authority, sizing or application change.

## Evidence and scope

January 2, 2027, 08:54–08:56 Central, PR #80 at d4d3333b156d63e1f5a4e73e184b0ce32146c3a2. Replayed the [side audit](2027-01-01-nhl-side-audit.md#evidence-and-gaps) against retained native vectors and archived publisher pages. The [88 records](../reproduction/nhl-2026-12-04/side_audit.csv) have SHA-256 b29bb3b96c3c2db9ce8be14560a05a86f9984f776d26d37d9f935c0407bad236. Preserve nine, eight and five previously graded games on December 19–21, 2026. Ottawa at Chicago 2026020577 lacks native coverage and stays excluded. No current holdout results were opened.

- NHL-ML-DAY0-V1-2026-10-25 and Week 8 Structural (Legacy SegmentChampion research). December 19 run start 15:47:44 UTC, completion unknown. December 20 and 21 captures at 13:55:25 and 16:04:29 UTC with 575 and 584 prior finals. Original native JSON still missing.
- PuckCast GAME_DAY and MomentumNHL nhl-poisson-v2.2 pregame display. Preserve individual receipts and lead times. Exact model training cutoffs remain unknown. Bookmaker N/A, forecasts only.
- Used the [Gambling source review](2026-12-29-nhl-original-training-sources.md). This host could not reopen Cleanup NHL Dataset Modeling, Continue NHL Model Progress or the archived NHL Model chat. No new claim about the training master, its original validation split or later rebuilds.

## Reproduction

From docs/research/reproduction/nhl-2026-12-04 with the private Gambling outputs directory. Four focused tests passed, including small-graph enumeration, rematches, invalid schedules, panel drift and paired loss reconstruction. All 1,376 [scoped checks and replay details](2026-12-29-nhl-prospective-watch.md#january-2-morning-forecast-failure-and-team-sensitivity) passed.

~~~powershell
python side_audit.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python -m unittest -q test_ml_disjoint
python -c "import ml_disjoint as md; from pathlib import Path; md.reproduce(Path.home()/'Documents/ChatGPT/Gambling/outputs')"
~~~

| Artifact | SHA-256, LF |
|---|---|
| [Method](../reproduction/nhl-2026-12-04/ml_disjoint.py) | 9793fdf143e3afaaadcb6b25caba4dd6282e233ff507b54b6a977769cd0d915a |
| [Tests](../reproduction/nhl-2026-12-04/test_ml_disjoint.py) | f1e580090e95ca3fc99c5465ac573887c799d48ac899f293e84299cd36377dd0 |
| [576 paired comparisons](../reproduction/nhl-2026-12-04/ml_disjoint.csv) | 52c2468d9f1f22b0612be269b8e2a59c811839fb55ec6624ba07e1bd27187dec |
| [Six summaries](../reproduction/nhl-2026-12-04/ml_disjoint_summary.csv) | b381da977ae0948aa92d16ff16b227e73ef566aced1fd03a8ce95a319622ee31 |
| [Game inclusion](../reproduction/nhl-2026-12-04/ml_disjoint_exposure.csv) | 3b18a7f1bf38ead6ed91a97ed74fd867fe6dba8eb750abe4fe4f31b759337f4c |

## Next comparison

Keep all 22 games. Average each team's paired gaps across its appearances, then give the 29 teams equal weight. Contrast with the equal-game estimate to isolate weighting from game removal. Keep both metrics and all three comparators. Treat this as sensitivity only.
