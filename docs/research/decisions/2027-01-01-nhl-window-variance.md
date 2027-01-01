# Day-0 training history and the historical moneyline market

**Adding two older seasons reduced Day-0’s Brier score by 0.000060 in 2023–24 and 0.000070 in 2024–25.** The no-vig market had the lowest Brier score in each full season. The small advantage of expanded over shorter training reversed in some weekly checks. Keep the existing training policy and probability authority.

## What changed

Followed the [recorded plan](2027-01-01-nhl-historical-covariance.md#next-comparison), SHA-256 4d8ec718505e894cc514e08b3199b8f48e66c6ce7beab35d01affd3a5992c367. Reproduced both prior metrics tables exactly. Lower Brier scores mean a smaller average squared probability error for one home-win event per game.

| Season | Regular games | Dates | Market | Short history | Expanded history |
|---|---:|---:|---:|---:|---:|
| 2023–24 | 1,310 | 182 | 0.23228925 | 0.23267923 | 0.23261919 |
| 2024–25 | 1,312 | 178 | 0.23330600 | 0.23344617 | 0.23337656 |

For each date, separate average squared error into squared error in the average home-win rate, forecast variance, outcome variance and minus twice the covariance of forecast with outcome. Use population denominators, then weight dates by game count. Identical outcomes cancel in the comparison. Each term below subtracts the corresponding market term. Positive numbers raise error.

| Season | Day-0 history | Daily rate | Forecast variance | −2 × covariance | Brier difference |
|---|---|---:|---:|---:|---:|
| 2023–24 | Short | +0.00043583 | +0.00179867 | −0.00184452 | +0.00038999 |
| | Expanded | +0.00005223 | +0.00333639 | −0.00305868 | +0.00032995 |
| 2024–25 | Short | +0.00027138 | +0.00193952 | −0.00207074 | +0.00014017 |
| | Expanded | +0.00021889 | +0.00312638 | −0.00327471 | +0.00007056 |

The expanded forecasts varied more across matchups and had higher covariance with outcomes than the shorter forecasts. These effects largely canceled. In 2023–24, adding older seasons improved the daily rate term by 0.000384 but increased the remaining error by 0.000324. In 2024–25 both components improved slightly. This arithmetic does not establish that changing an individual probability would improve its accuracy.

## Weekly sensitivity

The first full run stopped because one NHL date spans two recorded analysis weeks. On October 12, 2024 Anaheim at San Jose (2024020037) belongs to week 1 and the other 12 games to week 2. Preserved each original label. When an omission removes part of a date, recompute the remaining daily means and variances. Added a test for this case. The primary calculation omits each populated archive week. The additional Monday-based calculation keeps entire dates together, consistent with the original training-window score comparison. There were no eligible games labeled week 20 in the 2024–25 sample.

| Season | Omission unit | Omissions | Short minus market range | Expanded minus market range | Expanded beat short |
|---|---|---:|---:|---:|---:|
| 2023–24 | Analysis week | 28 | +0.000221 to +0.000664 | +0.000093 to +0.000627 | 22/28 |
| 2024–25 | Analysis week | 27 | −0.000046 to +0.000272 | −0.000157 to +0.000247 | 25/27 |
| 2023–24 | Monday week | 28 | +0.000256 to +0.000586 | +0.000078 to +0.000577 | 22/28 |
| 2024–25 | Monday week | 28 | +0.000023 to +0.000255 | −0.000201 to +0.000270 | 25/28 |

The expanded history beat the market in seven of the 27 analysis-week omissions in 2024–25 and none of the 28 in 2023–24. These overlapping samples measure sensitivity. The 111 omissions provide no independent replication count or confidence interval. No hypothesis family, threshold search, model fitting, promotion or selection.

## Evidence and chronology

Reopened [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Replayed the [October Day-0 research windows](2026-12-29-nhl-day0-training-window-results.md), including 44 short and 66 expanded fits, with identical formulas and K=200. The short history starts in 2022–23 and the expanded history in 2020–21. Both train through 2022–23 for the 2023–24 development validation and through 2023–24 for the previously examined 2024–25 final test. No later fit or native holdout result entered. Older seasons differ in source mix as well as recency.

Rechecked the NHL-ML-DIRECT-V3-2026-10-07 master, market selection, feature dates, physical IDs, teams, outcomes, archived probabilities and bookmaker records. Proportionally normalize the implied probabilities from both selected SportsbookReview prices. The six selected books were DraftKings, FanDuel, BetMGM, Caesars, bet365 and BetRivers Colorado. Kept the recorded latest consistent pregame snapshots and flagged opening fallbacks. Historical timing does not establish a tradable Bovada quote, issued forecast, cash return or sizing input.

- [2023–24](2026-12-29-nhl-common-ml-results.md) excluded 88 playoffs and two unpriced regular games (2023020691 and 2023021164). Of 1,310 retained games, two used opening fallbacks.
- [2024–25](2026-12-29-nhl-ml-replication-results.md) excluded 86 playoffs. All 1,312 regular games were included, with 16 opening fallbacks.

A separate calculation summed squared and cross products of pairwise differences within each date, divided by the squared game count on that date, and checked direct errors from each original probability. It verified 8,790 values and contrasts within 1e−12 across the season, date and omission tables. [Commands, source checks and overnight audit](2026-12-29-nhl-prospective-watch.md#january-1-morning-handoff-and-training-windows). SHA-256 uses LF for repository text.

- [Development metrics](../reproduction/nhl-2026-12-04/common_ml_metrics.csv) b0f5fee14866eb9934a654d4665becb27c2fb00f2164ae22bf5943d29eb202da
- [Historical test metrics](../reproduction/nhl-2026-12-04/ml_replication_metrics.csv) cb840554eabcadc17fa303d63261a4c5c5126d7f043b5e82434867f075d35b27
- [Calculation](../reproduction/nhl-2026-12-04/window_variance.py) 2604027faf53fdebb4f2ef6c30d30b8c9a81a0e1fae46d337a09dc7560761554
- [Tests](../reproduction/nhl-2026-12-04/test_window_variance.py) 290604e8a90ed929d9da9850924c94d8cbeade282bece144cd571f3690d6ba00
- [Season results](../reproduction/nhl-2026-12-04/window_variance.csv) a0e20ed8c5604469de7bb0a59d3cce9d64d19a978597cadee61da175eff8c42c
- [Daily results](../reproduction/nhl-2026-12-04/window_variance_days.csv) 06f7b8dace5cac51506f62799e566eaa600404cad5366bb513eba589475edc3d
- [Weekly omissions](../reproduction/nhl-2026-12-04/window_variance_cuts.csv) 9a6defa29eda71033438e369366935a13b782ef77e12592b0554a5d29358d89a

## Next comparison

Test the contribution of slate size to daily mean squared error in both training windows versus the market. Use the same 360 dates, group by exact eligible game count, report game and date weighting by season and distinguish one-game dates. Separate the sum of individual squared errors divided by squared slate size from the remaining cross-game products. Reconcile the previous daily components, omit one Monday-based week at a time, and repeat without opening fallbacks, rebuilding dates and counts. No new native results, model changes or selection.
