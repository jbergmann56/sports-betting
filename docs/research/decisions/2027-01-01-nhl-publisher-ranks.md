# How much did PuckCast and MomentumNHL differ in their ordering of games?

**Different rankings explained 44.84% of the squared difference that remained after removing each publisher’s average home probability for the day.** Differences in the shape and spread of the probabilities accounted for the other 55.16%. This comparison measures agreement. It cannot determine which publisher predicted winners more accurately.

## What was compared

Followed the [prior plan](2027-01-01-nhl-publisher-by-date.md#next-comparison), SHA-256 b2fad163b400d0c2955ecad80e60fea04bae53e47738da20b3ac2703285cd872. The [last analysis](2027-01-01-nhl-publisher-by-date.md) found that 93.55% of the total squared difference remained after removing daily averages. That remainder is the denominator here.

1. For each date, subtract each publisher’s mean home-win probability from its own forecasts, in percentage points. Average the squared differences for the same physical games.
2. For comparison, order both sets of centered forecasts from lowest to highest and compare corresponding ranks. This gives the smallest squared difference achievable by changing the pairing alone. Even in that case, the two publishers can assign very different probabilities at the same rank.
3. Subtract the minimum from the original mean square to measure the contribution of different ordering. Combine the quantities by game or date before computing the share. The rank comparison is a diagnostic only. The physical matches and frozen forecasts stay intact.

| December | Games | Same games | Matched ranks | Difference due to order | Ordering share | Pure ordering share |
|---|---:|---:|---:|---:|---:|---:|
| 19 | 9 | 13.645 | 8.252 | 5.393 | 39.52% | 40.02% |
| 20 | 9 | 12.585 | 8.129 | 4.456 | 35.41% | 34.59% |
| 21 | 5 | 20.815 | 16.840 | 3.975 | 19.10% | 18.59% |
| 28 | 7 | 19.726 | 5.609 | 14.117 | 71.56% | 15.90% |
| 29 | 11 | 30.303 | 16.070 | 14.233 | 46.97% | 46.98% |

The three mean-square columns use squared percentage points. The main comparison uses MomentumNHL’s first display. The last column uses its separate pure probability for sensitivity. PuckCast’s game-day probability is fixed throughout.

## Does the conclusion depend on a single slate?

| MomentumNHL | Equal weight per | Same games | Matched ranks | Ordering share | Range omitting one date |
|---|---|---:|---:|---:|---:|
| Display | Game | 19.794 | 10.919 | 44.84% | 39.36–48.63% |
| Display | Date | 19.415 | 10.980 | 43.44% | 36.27–50.09% |
| Pure | Game | 17.316 | 10.744 | 37.95% | 30.05–41.26% |
| Pure | Date | 16.527 | 10.787 | 34.73% | 27.70–40.13% |

December 28 was the only date with populated MomentumNHL market fields. Its ordering component fell from 14.117 to 0.890 squared points using the pure field. Across the other 34 games, ordering shares were nearly identical at 39.36% for the display and 39.24% for the pure field. The seven December 28 games account for most of the difference between versions. Timing, rounding and input differences prevent a causal attribution to the market.

December 21 had the smallest ordering share for displayed probabilities. Omitting that date put the equal-date estimate just above half. With five dates, the ranges describe sensitivity without an independent uncertainty estimate. The versions and weighting schemes reuse games. No hypothesis testing, fitting, selection, outcomes, cash performance, sizing or change in authority.

## Evidence and checks

Consulted [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). The V3 historical training master and subsequent rebuilds do not enter this archived publisher comparison. Replayed [MomentumNHL nhl-poisson-v2.2](2026-12-29-nhl-momentum-editions.md) and [PuckCast game-day editions](2026-12-29-nhl-puckcast-editions.md) from their original receipts and official schedules. PuckCast’s archived method describes v2.0 en95+trend. Exact training cutoffs and per-game binaries are unverified. The sample contains five previously examined December 2026 dates. No bookmaker price substitutions or independent holdout claims.

Matched 41 physical game IDs, teams and UTC starts. The shortest lead was 66.32 minutes for MomentumNHL and 96.01 for PuckCast. Excluded five later MomentumNHL revisions and 11 preliminary PuckCast forecasts from this comparison. Original enrollments are unchanged.

Reproduced all five [source tables and hashes](2027-01-01-nhl-publisher-by-date.md#verification) and all three prior calculation tables. An independent check minimized uncentered squared differences by searching possible one-to-one assignments with dynamic programming. Subtracting the squared difference in daily means then gave the centered minimum. Exact rational arithmetic reproduced all 136 quantities across 34 rows within 1e−20. [Run report and commands](2026-12-29-nhl-prospective-watch.md#january-1-external-home-probability-rankings). SHA-256 uses LF for repository text.

- [Calculation](../reproduction/nhl-2026-12-04/publisher_ranks.py) 9a6d0861e1c743db52ce66e4c012fbc6b47fb4ed7bf061c7a353d86a056e932b
- [Tests](../reproduction/nhl-2026-12-04/test_publisher_ranks.py) 9b643c23c228bd408a1a91cb6638fb181b6e60bd7cdf2c899fcf7524a0456750
- [Weighted estimates](../reproduction/nhl-2026-12-04/publisher_ranks.csv) 3396df7179013be6f015d9c19f73a5ce48319d36cd25a200a61b11df01aed4b6
- [Dates](../reproduction/nhl-2026-12-04/publisher_ranks_days.csv) b7891bef813eebb50af5cb60bf6579ef63b215624458a29b79ab98c97a2ca820
- [Date omissions](../reproduction/nhl-2026-12-04/publisher_ranks_cuts.csv) a4e2ec720a74f59f8af5a2f0e2a7207406275d184424f4223ce4c6ffda9048f9

## Next comparison

Use only the [22 previously graded December 19–21 moneylines](2026-12-26-nhl-three-date-external-ml.md) outside the sealed enrollment window. Reproduce the original four Brier scores before extending them. For Day-0 ML V1, Week 8 Structural, PuckCast and MomentumNHL, separate daily Brier loss into squared error of the daily mean home-win rate and the remaining variance of game errors. Compare each component with Day-0 by game and by date, omitting one date at a time. Keep Ottawa at Chicago excluded. No later results, model fitting, revised forecasts, selection or promotion.
