# Individual home moneyline accuracy after excluding opening prices

**The market had lower Brier error than either Day-0 history in both seasons, with and without the 18 opening-price games.** In 2024–25 the expanded history came close. Its gap fell from +0.000071 to +0.000032. In 2023–24 removing the two opening-price games widened the gap. There is no case here for changing the training window, model authority or price rules.

## Paired comparison

Followed the [previous plan](2027-01-01-nhl-opening-effect.md#next-comparison), SHA-256 e67b4dba7ca44107a128913a45ec7e752d29228fc9cc26f67a0349e59569a8e2. For each game, score the home-win probability by its squared distance from the home-win indicator. Subtract the corresponding market error on that game and average across games. Negative gaps favor Day-0. Every game contributes once. The earlier [daily comparison](2027-01-01-nhl-opening-effect.md) allowed errors on the same date to cancel before squaring.

The market and both models use the same observations throughout. Excluding a game removes both prices and both forecasts. The change therefore describes the effect of the sample composition. It cannot tell us what another quote would have been worth.

| Season | Day-0 history | All games gap | Retained Day-0 | Retained market | Retained gap | Change in gap |
|---|---|---:|---:|---:|---:|---:|
| 2023–24 | Short | +0.000390 | 0.232519 | 0.232117 | +0.000402 | +0.000012 |
| 2023–24 | Expanded | +0.000330 | 0.232483 | 0.232117 | +0.000366 | +0.000036 |
| 2024–25 | Short | +0.000140 | 0.233248 | 0.233142 | +0.000106 | −0.000034 |
| 2024–25 | Expanded | +0.000071 | 0.233173 | 0.233142 | +0.000032 | −0.000039 |

### Which games contributed?

The three groups within each season are disjoint. The last two groups together form the retained sample. Gaps and changes are rounded independently.

| Season | Group | Games | Dates | Short gap | Expanded gap |
|---|---|---:|---:|---:|---:|
| 2023–24 | Opening prices | 2 | 2 | −0.007246 | −0.023337 |
| 2023–24 | Other games on those dates | 12 | 2 | −0.000224 | +0.002656 |
| 2023–24 | Unaffected dates | 1,296 | 180 | +0.000407 | +0.000345 |
| 2024–25 | Opening prices | 16 | 13 | +0.002869 | +0.003230 |
| 2024–25 | Other games on those dates | 99 | 13 | +0.000651 | +0.000240 |
| 2024–25 | Unaffected dates | 1,197 | 165 | +0.000061 | +0.000014 |

### Week sensitivity and limits

Both 2023–24 opening prices were in the week of April 15. Dropping that entire week leaves 1,284 games and zero opening observations. The short and expanded gaps remain +0.000355 and +0.000288. Empty groups are recorded as NO_GAMES with blank errors. There is no second affected week for comparison.

In 2024–25, excluding opening prices narrowed the gap for both histories in all nine affected-week omissions. After exclusion the short gap ranged from +0.000012 to +0.000176. The expanded gap ranged from −0.000155 to +0.000165 and favored Day-0 in four of nine omissions. The overlapping samples show sensitivity to calendar weeks. They do not give independent replication counts or a confidence interval. Both seasons have been examined repeatedly. No multiple-testing adjustment was used because no significance test, segment selection or promotion decision was attempted.

## Sources and reproducibility

Reopened [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Replayed the [October Day-0 training windows](2026-12-29-nhl-day0-training-window-results.md), the NHL-ML-DIRECT-V3-2026-10-07 master and historical market selection. The shorter training history begins in 2022–23 and the expanded history in 2020–21. Both use data through 2022–23 for the [2023–24 development validation](2026-12-29-nhl-common-ml-results.md) and through 2023–24 for the [previously inspected 2024–25 test](2026-12-29-nhl-ml-replication-results.md). No later fit, new holdout outcome or model selection entered.

The 2023–24 sample contains 1,310 games over 182 dates after excluding 88 playoff games and two missing moneylines, 2023020691 and 2023021164. The second season contains 1,312 games over 178 dates after excluding 86 playoff games. Normalized both historical prices from the selected SportsbookReview book. The six books are DraftKings, FanDuel, BetMGM, Caesars, bet365 and BetRivers Colorado. Price availability at a specific Bovada cutoff and original model issuance remain unverified. No cash, sizing, significance or multiple-testing claim.

Verified each excluded game, date and bookmaker against the [18 archived observations](../reproduction/nhl-2026-12-04/opening_effect_sources.csv). Reconciled all full-season Brier scores with [the earlier decomposition](../reproduction/nhl-2026-12-04/window_variance.csv). Independently checked group counts, weeks and dates from the training-window replay and V3 walk-forward file. Averaging (model − market) × (model + market − 2 × outcome) per game reproduced 140 nonempty gaps and changes within 1e−12. [Run record and commands](2026-12-29-nhl-prospective-watch.md#january-1-individual-moneyline-errors).

- [Calculation](../reproduction/nhl-2026-12-04/opening_brier.py) 984a7f9c73aed68cab1021a51988d66b1041389af96d0aae96239e97380f7d30
- [Tests](../reproduction/nhl-2026-12-04/test_opening_brier.py) ff1fd424eeb47b5c11731645825c5b97ec5be15a08cf686e21367cdbfc519d24
- [Season and group results](../reproduction/nhl-2026-12-04/opening_brier.csv) 2fb6b348553fee8cf159ed707bd1a8bd2a424fb2a74c95aff474a6cca08cec96
- [Week omissions](../reproduction/nhl-2026-12-04/opening_brier_weeks.csv) 3f660afd1733d4982433ea95b83e9774ae2d47614b997d52aa6e8da4820eaecf

## Next comparison

For the same historical moneylines, split the paired Brier gap into mean squared distance from the market and twice the mean product of the model adjustment and the market residual. Report both histories, both seasons, with and without opening games. Omit each Monday-based week, including unaffected weeks, and compare the directions across seasons. Keep models fixed and exclude native holdout outcomes.
