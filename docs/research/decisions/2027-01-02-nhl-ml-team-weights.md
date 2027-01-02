# How do equal team weights affect the December moneyline comparison?

**PuckCast and Day-0 are nearly tied with equal team weights.** PuckCast's Brier advantage of 0.002323 becomes a deficit of just 0.000008. MomentumNHL retains a 0.005693 advantage, about 47% smaller. Week 8 still trails Day-0. All 22 games remain in the sample.

| Comparator minus Day-0 | Equal games | Equal teams | Change |
|---|---:|---:|---:|
| Week 8 Structural, Brier | +.010208 | +.010745 | +.000537 |
| Week 8 Structural, log loss | +.023741 | +.024651 | +.000910 |
| PuckCast, Brier | −.002323 | +.000008 | +.002331 |
| PuckCast, log loss | −.004619 | +.000676 | +.005295 |
| MomentumNHL, Brier | −.010774 | −.005693 | +.005081 |
| MomentumNHL, log loss | −.021739 | −.011008 | +.010730 |

## Method and limits

Followed the [planned comparison](2027-01-02-nhl-ml-disjoint.md#next-comparison) at PR #80 base 34e260147f5c10065f5f2254811a5420c89a69a2, January 2, 2027, 09:00–09:02 Central. For each game subtract Day-0's squared error and natural log loss from each alternative's losses for the same recorded away win. Negative favors the comparator. Average each team's paired gaps across all of its appearances, then average the 29 team means. This gives a game weight of (1 / away appearances + 1 / home appearances) / 29. Verified both calculations agree within 1e-14. Twelve games receive 1/29, six receive 1.5/29 and four receive 2/29. Under the original comparison all receive 1/22.

The change isolates the influence of weighting without deleting games. Team averages share fixtures. Three consecutive dates cannot support reliable cluster uncertainty estimates. No significance tests, selection across comparisons, new fitting, promotion, independent validation, market-relative evaluation or inference about cash returns. No bookmaker quotes enter this calculation. Keep the original model authority, tiers and sizing unchanged.

## Evidence

Replayed [88 retained records](../reproduction/nhl-2026-12-04/side_audit.csv) and their archived sources, SHA-256 b29bb3b96c3c2db9ce8be14560a05a86f9984f776d26d37d9f935c0407bad236 for the panel. Nine, eight and five previously graded games on December 19, 20 and 21, 2026. Ottawa at Chicago 2026020577 remains excluded for missing native forecasts. No use of sealed results.

- [Day-0 ML V1 and Week 8 Structural](2027-01-01-nhl-side-audit.md#evidence-and-gaps) retain NHL-ML-DAY0-V1-2026-10-25 and Legacy SegmentChampion research labels. December 19 run start 15:47:44 UTC, completion unverified. December 20 and 21 captures at 13:55:25 and 16:04:29 UTC with 575 and 584 prior finals. Native source JSON remains missing. Exact training cutoffs are unknown.
- PuckCast GAME_DAY and MomentumNHL nhl-poisson-v2.2 pregame display retain individual receipt times and page hashes. No later revisions or inferred probabilities.
- Reopened [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Checked the direct V3 edition against the cited ZIP and CSV SHA-256 values. Grouping the 6,551 unique game IDs by validation_role and ml_eligible confirmed 5,147 eligible and six ineligible development games plus 1,398 eligible holdout_2025 games. The handoff separates physical games from model observations and wagers. The archived V14 discussion concerns Grand Salami. The original training master, its previously examined validation cohort, later rebuilds and this December comparison remain separate. No training cutoff inferred from the master or chat.

## Reproduction

From docs/research/reproduction/nhl-2026-12-04 with the private Gambling outputs. Four focused tests passed, including team swaps, duplicate appearances, bad inputs, edition drift and reconstruction. [Run checks and source receipts](2026-12-29-nhl-prospective-watch.md#january-2-equal-team-weights) include 1,380 passing tests.

~~~powershell
python -m unittest -q test_ml_team_weights
python -c "import ml_team_weights as mw; from pathlib import Path; mw.reproduce(Path.home()/'Documents/ChatGPT/Gambling/outputs')"
~~~

| Artifact | SHA-256 with LF line endings |
|---|---|
| [Method](../reproduction/nhl-2026-12-04/ml_team_weights.py) | 626156a5c6208e5d1eaca5d2f6efa342a7e5a23a01f8fd8d2660770133ad2679 |
| [Checks](../reproduction/nhl-2026-12-04/test_ml_team_weights.py) | 9292b6b90ee4be494bafb3af4114a61c5f64fe8f11640c5413b2b76feae3950e |
| [174 team means](../reproduction/nhl-2026-12-04/ml_team_weights.csv) | c073ef994c5806f58e7f50c4baa4c3d21967c974c4a956a17a4eea41b1a8704c |
| [Six comparisons](../reproduction/nhl-2026-12-04/ml_team_weights_summary.csv) | 0e7087b312b5706099d6433a993b6a9a851c61169fd61800e8217f92a62e1671 |

## Next comparison

Omit December 19, whose native completion time is unknown. On the remaining 13 games compare equal game weights, equal team weights recalculated within those dates, and the original team weights restricted to those games and renormalized. Separate the effect of changing coverage from that of recalculating team appearances. Keep all six paired contrasts.
