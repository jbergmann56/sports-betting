# Where did the December 19–21 moneyline score differences come from?

**MomentumNHL and PuckCast had lower average Brier scores than Day-0 on these 22 previously graded games. Week 8 had higher error.** Most of each difference came from how much forecast errors varied among games on the same date. The squared errors in the daily home-win rates were close and their comparisons with Day-0 changed direction when one date was removed. Three consecutive dates and unequal forecast timing cannot justify changing Day-0’s status.

## Reproduction before extension

Followed the [previous plan](2027-01-01-nhl-publisher-ranks.md#next-comparison), SHA-256 f0beb3e69c4e75e81bb9c2b3a86346074ca77d39d1760302c716b7f3431b24c7. First reproduced all eight Brier and natural log loss values in the [original comparison](2026-12-26-nhl-three-date-external-ml.md), SHA-256 508a402de541d4bc57eef0a324b33e72d678583ab36b0a844970f149740be461, to six decimals. Home wins are the binary event. Each physical game counts once per model. We complemented both probability and result for away selections and required zero push probability.

For each model and date, subtract the home-win indicator from its forecast. Brier score equals the squared mean error for the day plus the population variance of game errors that day. The first component measures the gap between the predicted and observed fraction of home wins. The second measures how much the errors differ across matchups. Neither component alone establishes calibration. We calculated both components separately by date and then averaged them with either game counts or equal date weights.

| Forecast | Brier per game | Log loss | Squared daily mean | Within-date variance | Brier minus Day-0 | Brier with equal dates |
|---|---:|---:|---:|---:|---:|---:|
| Day-0 ML V1 | 0.248454 | 0.689289 | 0.002234 | 0.246220 | 0 | 0.260552 |
| Week 8 Structural | 0.258662 | 0.713030 | 0.002565 | 0.256096 | +0.010208 | 0.273290 |
| PuckCast | 0.246131 | 0.684670 | 0.002133 | 0.243998 | −0.002323 | 0.257689 |
| MomentumNHL | 0.237680 | 0.667550 | 0.002451 | 0.235229 | −0.010774 | 0.246788 |

The observed home-win counts were 5/9, 5/8 and 2/5. MomentumNHL’s within-date variance was 0.010991 lower than Day-0’s, offset by 0.000217 more squared error in daily rates. PuckCast’s within-date variance was 0.002222 lower and its daily component 0.000101 lower. Week 8’s within-date variance was 0.009876 higher and its daily component 0.000331 higher. Figures are rounded independently.

## Sensitivity to timing and sample

Each comparison subtracts Day-0 on the same games. Negative numbers favor the listed forecast. The four right columns show ranges after dropping each whole date in turn.

| Forecast | Brier, per game | Daily component, per game | Within dates, per game | Brier, equal dates |
|---|---:|---:|---:|---:|
| Week 8 | +0.004376 to +0.016496 | −0.000165 to +0.000785 | +0.003590 to +0.016661 | +0.004088 to +0.019505 |
| PuckCast | −0.005636 to −0.000220 | −0.000452 to +0.000224 | −0.005184 to −0.000444 | −0.005527 to −0.001294 |
| MomentumNHL | −0.020084 to −0.003641 | −0.000273 to +0.000467 | −0.019811 to −0.004070 | −0.023405 to −0.003132 |

The direction held for the combined two-date samples. Individual slates varied. For example, MomentumNHL trailed Day-0 by 0.005517 on December 20 and led by 0.035028 on December 21. All three dates fall within one week. These omissions show sensitivity without a confidence level. No fresh validation cohort, multiple-testing selection, significance claim, threshold search or model fit. No native holdout outcomes were accessed. The comparison has no paired bookmaker prices, profit or sizing interpretation.

## Sources, editions and exclusions

Reviewed [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). The historical V3 master and later rebuilds do not supply the forecasts in this study. Native labels are NHL-ML-DAY0-V1-2026-10-25 and Week 8 Structural, recorded as Legacy SegmentChampion (research). Replayed the [publisher evidence](2027-01-01-nhl-publisher-by-date.md#verification) including first displayed MomentumNHL nhl-poisson-v2.2 and game-day PuckCast. Only December 19–21 enter scoring. Both publishers’ captures preceded each start. PuckCast’s archived description names v2.0 en95+trend. Per-game publisher binaries and exact training cutoffs remain unverified.

- [December 19](2026-12-21-nhl-two-date-native-external-ml.md) contributed nine. The native run started at 15:47:44 UTC before the first 17:00 UTC start. Its completion time and precise training cutoff remain uncertified. The original eight-game record and San Jose at Vancouver supplement were joined by verified game identity.
- [December 20](2026-12-21-nhl-dec20-native-external-ml.md) contributed eight. Ottawa at Chicago, 2026020577, lacked the native pair and remains excluded. The native source reports 575 finals through December 19 and preservation at 13:55:25 UTC before the first included start at 18:00 UTC.
- [December 21](2026-12-22-nhl-full-slate-paired-loss.md) contributed five. The historical input cutoff excluded December 21. Checked the 16:04:29 UTC native timestamp against starts and the five games against the archived final scoreboard in Gambling/outputs/NHL_FINAL_20261222T054241Z/score.json, SHA-256 c29c2563b7f4b2cdb5a54b85a9230a69d5c7210fa18149e968d5f3728b04cc3b.

The initial local lookup failed for the December 19 expansion. Three result files were absent from the current checkout. Retrieved the original expansion and supplement at [66d9f2d](https://github.com/jbergmann56/sports-betting/commit/66d9f2d40e5091ab741f5073bf648354b32c074e) and December 20 records at [d559a59](https://github.com/jbergmann56/sports-betting/commit/d559a59a12e55652b5cc4fc986d52f79aea3f170). Replay requires those Git objects and the private receipt archive. The calculation pins the source digests, including the December 19 input and both final ledgers.

## Verification

A second calculation using exact fractions summed squared differences of each pair of game errors on a date and divided by the square of the count. Subtracting this variance from mean squared error recovered the daily component. All 264 quantities and comparisons across 44 rows agreed within 1e−12. [Run report and commands](2026-12-29-nhl-prospective-watch.md#january-1-historical-brier-components). SHA-256 uses LF for repository text.

- [Calculation and input hashes](../reproduction/nhl-2026-12-04/historical_brier.py) d73ffadcf697c3acc7b9ae2c68d18ed9566c2bc59b87201e18d3744a8baa9d99
- [Tests](../reproduction/nhl-2026-12-04/test_historical_brier.py) 0b905b140c3a344d9d797dfca9fb7a970642e1733da4c39d9fdd2293776d7b3f
- [Weighted scores](../reproduction/nhl-2026-12-04/historical_brier.csv) b18d2aaa2cf890d55bc73899f2eb7acd2e97d7fb7fd346c6c01d395b78ad276d
- [Daily components](../reproduction/nhl-2026-12-04/historical_brier_days.csv) c739805bf91fe6c1e0c26ed7575b38d3cf0d5e323afdca196fdde24d2bb588dd
- [Omissions](../reproduction/nhl-2026-12-04/historical_brier_cuts.csv) 35699a4f2e32dfa665702d8e4130569c43facbf5d9a2fb57920bd10b57d95d52

## Next comparison

Keep the 22 previously graded moneylines and all four forecasts fixed. Separate the variance of errors on each date into population variance of forecasts, population variance of the home-win indicator and minus twice their covariance. Reconcile the differences from Day-0 with the two forecast-dependent terms. Use equal game and date weights, omit one date at a time and explicitly report the subset excluding December 19 because completion timing remains uncertified. No new games, native holdout outcomes, fitting or selection.
