# How slate size changes the daily home-win comparison

**The expanded Day-0 history narrowly beat the historical market on multi-game dates when each date counted equally. The advantage disappeared when each date was weighted by game count.** Including all 360 dates, the market had lower daily squared error in both seasons under either weighting. The results do not support changing the model or excluding small slates from evaluation.

## What was measured

Followed the [previous plan](2027-01-01-nhl-window-variance.md#next-comparison), SHA-256 ab1290d3f6c042129b2c1fc62d270debf6cc8fe10934f360bc7d143c54696e03. For each eligible game, subtract the home-win indicator from the forecast. Square the average of those errors on each date. This measures how well the model predicted the fraction of games won by home teams. A date with errors in opposite directions can have small daily error even when individual predictions were poor.

For a date with n eligible games, the individual term is the sum of squared errors divided by n². The cross-game term is twice the sum of products of errors for all distinct unordered pairs on that date, divided by n². Their sum is the squared daily error. The second term is zero on a one-game date. These products describe aggregate error and do not identify a dependence parameter for staking.

Each entry below is Day-0 minus market, so negative values favor Day-0. The [exact size table](../reproduction/nhl-2026-12-04/slate_error_sizes.csv) covers each size from one to 16. For a fixed size, game and date weights give the same estimate.

| Season | History | All dates, equal | Multiple games, equal | All dates, by games | Multiple games, by games |
|---|---|---:|---:|---:|---:|
| 2023–24 | Short | +0.000408 | +0.000319 | +0.000436 | +0.000424 |
| 2023–24 | Expanded | +0.000080 | −0.000129 | +0.000052 | +0.000024 |
| 2024–25 | Short | +0.000276 | +0.000087 | +0.000271 | +0.000247 |
| 2024–25 | Expanded | +0.000039 | −0.000009 | +0.000219 | +0.000214 |

The six one-game dates in 2023–24 accounted for 3.30% of dates but only 0.46% of games. Their expanded Day-0 error exceeded the market by 0.006216. The nine in 2024–25 were 5.06% of dates and 0.69% of games, with an excess of 0.000945. Expanded Day-0 did better on two-game dates in both seasons, but the direction varied through larger sizes. Some sizes have very few dates. No size was selected for a new tier.

## What contributes to the gap?

Game-count weighting reproduces the [previous daily mean component](2027-01-01-nhl-window-variance.md). Figures are rounded independently. The last column is the range of total differences after dropping each of 28 Monday-based weeks per season.

| Season | History | Individual gap | Cross-game gap | Total gap | Weekly range |
|---|---|---:|---:|---:|---:|
| 2023–24 | Short | +0.000088 | +0.000348 | +0.000436 | +0.000303 to +0.000617 |
| 2023–24 | Expanded | +0.000087 | −0.000035 | +0.000052 | −0.000020 to +0.000167 |
| 2024–25 | Short | +0.000024 | +0.000247 | +0.000271 | +0.000173 to +0.000325 |
| 2024–25 | Expanded | −0.000005 | +0.000224 | +0.000219 | +0.000111 to +0.000285 |

The 2024–25 expanded result was driven by error products across games. On multi-game dates with equal date weights, the expanded advantage survived 25 of 28 week omissions in 2023–24 and 17 of 28 in 2024–25. Those omissions overlap. They measure sensitivity without a confidence level or an independent replication count.

## Opening-price sensitivity

Removed both 2023–24 opening fallbacks and all 16 in 2024–25. Regrouped the 1,308 and 1,296 remaining games by date and recomputed counts and weights. All dates remained, including the same 15 one-game dates. With equal date weights, expanded Day-0’s gap across all dates was +0.000090 and −0.000007 respectively. The small 2024–25 reversal depended on the weighting. Game-count weighting gave +0.000062 and +0.000221. All comparisons use the same games for both models and the market within each sample.

## Sources and verification

Reopened [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Replayed the [October Day-0 training windows](2026-12-29-nhl-day0-training-window-results.md), the NHL-ML-DIRECT-V3-2026-10-07 master and historical market selection. The shorter training history begins in 2022–23 and the expanded history in 2020–21. Both use data through 2022–23 for the [2023–24 development validation](2026-12-29-nhl-common-ml-results.md) and through 2023–24 for the [previously inspected 2024–25 test](2026-12-29-nhl-ml-replication-results.md). No later fit, new holdout outcome or model selection entered.

The 2023–24 sample contains 1,310 games over 182 dates after excluding 88 playoff games and two missing moneylines, 2023020691 and 2023021164. The second season contains 1,312 games over 178 dates after excluding 86 playoff games. Normalized both historical prices from the selected SportsbookReview book. The six books are DraftKings, FanDuel, BetMGM, Caesars, bet365 and BetRivers Colorado. Price availability at a specific Bovada cutoff and original model issuance remain unverified. No cash, sizing, significance or multiple-testing claim.

Reconciled all 1,080 original date and model rows and six full-season daily components. A separate calculation evaluated each daily mean directly, divided mean individual squared error by the game count, and used the difference to recover the cross-game term. Repeating dates by game count independently checked weighting. All 15,984 values and market differences matched within 1e−12. [Run report and commands](2026-12-29-nhl-prospective-watch.md#january-1-daily-errors-by-slate-size). Repository SHA-256 uses LF.

- [Calculation](../reproduction/nhl-2026-12-04/slate_error.py) 223a31a436be3e5070809b98e84cc519a82288cf3316d00014837d11dc3d09ac
- [Tests](../reproduction/nhl-2026-12-04/test_slate_error.py) 86cb0e9068419ccde6eefc9f160afd4be107d5d3d20eb8b5a50bba152c464baf
- [Season results](../reproduction/nhl-2026-12-04/slate_error.csv) ff5bc453639d6d7d8bc7a083871c2b2af6639c1b67e0af662ce7746130e7e115
- [Sizes](../reproduction/nhl-2026-12-04/slate_error_sizes.csv) 05e8e2547946de02f2c74d4800b3261ac4054c23ee0dd6c112a0a46a4cbb717d
- [Dates](../reproduction/nhl-2026-12-04/slate_error_days.csv) 0fbdb9dddb8bf652413d472963e0ad300a30d52c93aece650d10165b0d0ac9d8
- [Omissions](../reproduction/nhl-2026-12-04/slate_error_cuts.csv) a96eba5b8dfd2990fed39456447eb277779295a776252585d1dc54158d41e826

## Next comparison

Reconcile each change after removing opening fallbacks for both Day-0 histories versus the normalized market. Identify each affected date and its archived source. First hold the original date weights fixed while recalculating the affected daily errors. Then change the weights to the retained game counts. Report both contributions, equal-date and game-weighted results, and leave each affected date out in turn. No substitution of prices, scoring of native outcomes, fitting or selection.
