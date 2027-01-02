# How much did the home and away probability sums affect accuracy?

**In 2023–24, expanded Day-0’s probability sum errors more than accounted for its small Brier deficit. In 2024–25, they accounted for 41% of the deficit.** Both archived histories trailed the market in both seasons. Even after separating the sum error, the expanded fit’s remaining advantage in the first season reversed in the second. This comparison provides no evidence for promotion or a particular adjustment to production probabilities.

## Accounting for the two sides

Followed the [previous plan](2027-01-01-nhl-paired-sides.md#next-comparison), SHA-256 a339d7ad294cdbd4c7849d8a5f27af47059cf7cb3d93b2777487c3b5605e435a. For one physical game, let h and a be the archived home and away probabilities minus their respective win indicators. The average of the two squared errors equals (h + a)² / 4 plus (h − a)² / 4. Compute those terms for each game before averaging, so positive and negative discrepancies cannot cancel.

The first term measures the error from the two probabilities failing to add to one. The normalized market sums to one within 1e−12. Subtract the market’s score from the second term to measure the remaining gap. A negative gap favors Day-0. This identity leaves both archived forecasts untouched and estimates no new probabilities.

## Results

The last three columns use millionths of a Brier point, rounded separately. They show the sum term, remaining gap and total gap in that order. Each game has one vote. The smaller sample in each season removes [the games with opening prices](../reproduction/nhl-2026-12-04/opening_effect_sources.csv) from both sides of both forecasts and the market.

| Season | History | Games | Paired Brier | Market | Sum term | Remaining gap | Total gap |
|---|---|---:|---:|---:|---:|---:|---:|
| 2023–24 | Short | 1,310 | 0.23252932 | 0.23228925 | 43.86 | +196.20 | +240.07 |
| 2023–24 | Expanded | 1,310 | 0.23232827 | 0.23228925 | 86.68 | −47.66 | +39.02 |
| 2023–24 | Short | 1,308 | 0.23236023 | 0.23211687 | 43.90 | +199.47 | +243.37 |
| 2023–24 | Expanded | 1,308 | 0.23218122 | 0.23211687 | 86.74 | −22.39 | +64.35 |
| 2024–25 | Short | 1,312 | 0.23352924 | 0.23330600 | 29.02 | +194.21 | +223.24 |
| 2024–25 | Expanded | 1,312 | 0.23344342 | 0.23330600 | 55.83 | +81.58 | +137.42 |
| 2024–25 | Short | 1,296 | 0.23331986 | 0.23314182 | 28.82 | +149.22 | +178.04 |
| 2024–25 | Expanded | 1,296 | 0.23321973 | 0.23314182 | 55.07 | +22.84 | +77.91 |

For expanded Day-0, excluding opening prices changed the 2024–25 sum term only slightly, from 55.83 to 55.07 millionths. The remaining gap fell from 81.58 to 22.84. The percentage of the total deficit attributable to the sum term therefore rose from 41% to 71%. This is sensitive to the denominator and does not establish that a change to the model would produce a particular gain.

## Sensitivity to calendar weeks

Each comparison omits one entire Monday-based week at a time from both sides and the market. The shorter fit trailed the market on both the total and remaining gap in every omission across all four samples. For the expanded fit, the ranges below use the same millionths scale. Counts are out of 28 omissions.

| Season | Games before omission | Remaining gap range | Remaining gap below zero | Total gap below zero |
|---|---:|---:|---:|---:|
| 2023–24 | 1,310 | −238.74 to +144.66 | 20 | 10 |
| 2023–24 | 1,308 | −212.63 to +171.37 | 17 | 9 |
| 2024–25 | 1,312 | −172.85 to +231.40 | 3 | 3 |
| 2024–25 | 1,296 | −237.21 to +172.04 | 11 | 4 |

These overlapping samples measure sensitivity to time clustering. They are not independent trials or confidence intervals. Both seasons have been examined repeatedly. No hypothesis testing, threshold search, retuning, segment selection or holdout enrollment was performed in this analysis.

## Sources and verification

Reopened [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Replayed the [October Day-0 training windows](2026-12-29-nhl-day0-training-window-results.md), the NHL-ML-DIRECT-V3-2026-10-07 master and historical market selection. The shorter training history begins in 2022–23 and the expanded history in 2020–21. Both use data through 2022–23 for the [2023–24 development validation](2026-12-29-nhl-common-ml-results.md) and through 2023–24 for the [previously inspected 2024–25 test](2026-12-29-nhl-ml-replication-results.md). No later fit, new holdout outcome or model selection entered.

The 2023–24 sample contains 1,310 games over 182 dates after excluding 88 playoff games and two missing moneylines, 2023020691 and 2023021164. The second season contains 1,312 games over 178 dates after excluding 86 playoff games. Normalized both historical prices from the selected SportsbookReview book. The six books are DraftKings, FanDuel, BetMGM, Caesars, bet365 and BetRivers Colorado. Price availability at a specific Bovada cutoff and original model issuance remain unverified. No cash, sizing, significance or multiple-testing claim.

Reconciled all 232 paired gaps with the [archived side-by-side results](2027-01-01-nhl-paired-sides.md). Independently read both pinned prediction files from the nested November archive, calculated the sum term from the probabilities, recovered the second term from the mean score and product of the signed errors, and used the home market loss as the benchmark. All 1,392 numerical checks matched within 1e−12. [Commands and evidence](2026-12-29-nhl-prospective-watch.md#january-1-probability-sum-error-and-paired-brier-scores).

- [Calculation](../reproduction/nhl-2026-12-04/paired_loss.py) ea012f9ce299f235b4290bbf82e480db24bd3d6abdf88b6ff95a062c0e239308
- [Tests](../reproduction/nhl-2026-12-04/test_paired_loss.py) e6fc0b7af42b86e913093fedfd9f944b73cd6a7f47a8e5fa74a6809355be134c
- [Season estimates](../reproduction/nhl-2026-12-04/paired_loss.csv) 1c1584893a6f903070886de385aa6716b276e368842acccbb14980ff257e7695
- [Week omissions](../reproduction/nhl-2026-12-04/paired_loss_weeks.csv) 1aed5dabb574336b8d3a785209231abd5b1e1be52e2c85e8d59ec27968eb7a2c

## Next comparison

Audit the side definitions on the [22 already graded December 19–21 games](2026-12-26-nhl-three-date-external-ml.md). Trace the original Day-0, Week 8, PuckCast and MomentumNHL forecasts by game, source and time. Distinguish explicitly recorded opposite sides from arithmetic complements. Test whether using the same directly recorded side changes the previously reported comparison wherever the files permit. Identify missing records and preserve the original exclusions, forecast editions, date omissions and sealed native outcomes.
