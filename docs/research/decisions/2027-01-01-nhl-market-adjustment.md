# Did Day-0 move home-win probabilities in the right direction?

**Expanded Day-0 tracked errors in the historical market better than the shorter fit, but its adjustments were too large to improve either season's Brier score.** In 2024–25 the alignment with outcomes offset 83% of the squared distance from the market, versus 43% in 2023–24. Those percentages describe aggregate error terms. They do not estimate game-level hit rates or recommended weights.

## Measurement

Followed the [previous plan](2027-01-01-nhl-opening-brier.md#next-comparison), SHA-256 38504242e8e8fd02ae5950221b116efcf8896fa73d070002b0147bc3e9c1ba8a. For each home moneyline, let p be the model probability, q the normalized historical market probability and y the home-win indicator. Count each game once. Define the adjustment as p − q and the market residual as y − q.

- **Distance** is the mean of (p − q)². Larger adjustments cost more in squared error.
- **Alignment** is twice the mean of (p − q)(y − q). Positive values indicate that adjustments tended to track the market residual, weighted by both magnitudes.
- **Brier gap** equals distance minus alignment. A negative gap favors Day-0. Positive alignment alone is insufficient.

The root mean square adjustment is expressed in probability percentage points. Distance, alignment and gap are in millionths of Brier score and rounded separately. The last two columns count omissions with positive alignment and a lower Day-0 Brier score among 28 whole-week omissions per row.

| Season | History | Games | RMS adjustment | Distance | Alignment | Gap | Positive alignment | Day-0 ahead |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 2023–24 | Short | 1,310 | 1.98 | 393.33 | 3.34 | +389.99 | 18 | 0 |
| 2023–24 | Expanded | 1,310 | 2.41 | 580.28 | 250.33 | +329.95 | 27 | 0 |
| 2024–25 | Short | 1,312 | 1.33 | 176.09 | 35.92 | +140.17 | 19 | 0 |
| 2024–25 | Expanded | 1,312 | 2.02 | 409.06 | 338.50 | +70.56 | 28 | 8 |

## Excluding games with opening prices

Removed the same [18 games](../reproduction/nhl-2026-12-04/opening_effect_sources.csv) from both forecast histories and the market. No quote was substituted. Counts and units use the same conventions as above.

| Season | History | Games | RMS adjustment | Distance | Alignment | Gap | Positive alignment | Day-0 ahead |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 2023–24 | Short | 1,308 | 1.98 | 393.59 | −8.07 | +401.66 | 17 | 0 |
| 2023–24 | Expanded | 1,308 | 2.41 | 580.48 | 214.35 | +366.13 | 27 | 0 |
| 2024–25 | Short | 1,296 | 1.33 | 176.30 | 69.82 | +106.48 | 24 | 1 |
| 2024–25 | Expanded | 1,296 | 2.02 | 409.67 | 378.12 | +31.55 | 28 | 10 |

In 2024–25, expanded Day-0 had positive alignment after every week omission in both samples. Its gap ranged from −0.000201 to +0.000270 on the full sample and −0.000245 to +0.000232 after exclusions. In 2023–24 even the most favorable full-sample week omission left a gap of +0.000078. The same week boundaries apply to the market and both models. These overlapping samples measure sensitivity to clustering, without independent replications or confidence levels. No hypothesis tests, search for weights, tier selection or promotion. Keep the original authority and sizing rules.

## Sources and checks

Reopened [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Replayed the [October Day-0 training windows](2026-12-29-nhl-day0-training-window-results.md), the NHL-ML-DIRECT-V3-2026-10-07 master and historical market selection. The shorter training history begins in 2022–23 and the expanded history in 2020–21. Both use data through 2022–23 for the [2023–24 development validation](2026-12-29-nhl-common-ml-results.md) and through 2023–24 for the [previously inspected 2024–25 test](2026-12-29-nhl-ml-replication-results.md). No later fit, new holdout outcome or model selection entered.

The 2023–24 sample contains 1,310 games over 182 dates after excluding 88 playoff games and two missing moneylines, 2023020691 and 2023021164. The second season contains 1,312 games over 178 dates after excluding 86 playoff games. Normalized both historical prices from the selected SportsbookReview book. The six books are DraftKings, FanDuel, BetMGM, Caesars, bet365 and BetRivers Colorado. Price availability at a specific Bovada cutoff and original model issuance remain unverified. No cash, sizing, significance or multiple-testing claim.

Reconciled all 48 comparable full and retained results from the prior study. Independently rebuilt the training-window ledger and V3 game selection. Expanded dot products for both terms and a difference of squares for the gap checked all 928 values across 232 rows within 1e−12, including the root mean square adjustment. See the [run log](2026-12-29-nhl-prospective-watch.md#january-1-adjustments-to-market-forecasts) for the replay commands.

- [Calculation](../reproduction/nhl-2026-12-04/market_adjustment.py) 7f8ce8c440b946adb1b118e1dcba68d8d761a56bc547bcd18ddfe1f590c348ad
- [Tests](../reproduction/nhl-2026-12-04/test_market_adjustment.py) 661d550a688b303f45ebc925b2cbae08615f87cf4009e265d14f61ae9a8c71c8
- [Season estimates](../reproduction/nhl-2026-12-04/market_adjustment.csv) 89ec026a549aac63d599b490aaf5fe92eeb43122fe6d728e88b5841c6014b05d
- [Weekly omissions](../reproduction/nhl-2026-12-04/market_adjustment_weeks.csv) d16c57b1831a7d35cdbf336de1426c3009ce65a58d5cdd3e2925b7c9bef3ab85

## Next comparison

Partition the same historical home moneylines by the joint direction of short and expanded Day-0 relative to the market. Preserve exact ties. Compare paired Brier contributions for both above, both below and each disagreement direction. Reconcile the full sums in both seasons, repeat without opening games and omit whole Monday-based weeks. Report every group without selecting a segment or tuning a model.
