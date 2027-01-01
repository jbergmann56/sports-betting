# Comparing the two archived sides of Day-0 moneylines

**The expanded model’s away forecasts beat the historical market in 2023–24 and trailed it in 2024–25.** Its home forecasts trailed the market in both seasons. Home and away probabilities failed to sum to one within 0.000001 on every game for both histories. Using one side to infer the other would have hidden the reversal. Keep the model and authorizations unchanged.

## Season results

Followed the [previous comparison plan](2027-01-01-nhl-home-offsets.md#next-comparison), SHA-256 9740846128aabf202fc8a98a8a9f2d6ddc054de5ca34eb357cc02b159e4c8001. Matched both probabilities, market benchmarks, outcomes and original group labels by physical game, year, team order, date and market side. Verified the two market probabilities sum to one within 1e−12. Neither archived model probability was replaced or normalized. Each game supplies one observation per side. The sides share one result and cannot count as independent games.

The home and away columns give mean model squared error minus mean market squared error in millionths of Brier score. Negative favors the model. The final columns measure the absolute difference between the sum of the two model probabilities and 100%, in percentage points. The smaller sample in each season removes the [same 18 opening-price games across seasons](../reproduction/nhl-2026-12-04/opening_effect_sources.csv).

| Season | History | Games | Home gap | Away gap | Mean absolute sum error | Maximum |
|---|---|---:|---:|---:|---:|---:|
| 2023–24 | Short | 1310 | +390.0 | +90.2 | 1.06 | 3.84 |
| 2023–24 | Expanded | 1310 | +329.9 | −251.9 | 1.18 | 4.91 |
| 2023–24 | Short | 1308 | +401.7 | +85.1 | 1.06 | 3.84 |
| 2023–24 | Expanded | 1308 | +366.1 | −237.4 | 1.18 | 4.91 |
| 2024–25 | Short | 1312 | +140.2 | +306.3 | 0.63 | 3.14 |
| 2024–25 | Expanded | 1312 | +70.6 | +204.3 | 0.89 | 4.35 |
| 2024–25 | Short | 1296 | +106.5 | +249.6 | 0.62 | 3.14 |
| 2024–25 | Expanded | 1296 | +31.6 | +124.3 | 0.88 | 4.35 |

Omitting each Monday-based week from both sides left expanded Day-0 ahead of the away market in 28 of 28 checks in 2023–24 and one of 28 in 2024–25. After opening-price exclusions those counts were 28 and two. The shorter history was ahead in seven and zero checks in both samples. These overlapping samples measure sensitivity to time clustering. They do not provide independent replication or confidence levels.

## Expanded history by home group

Signed errors are forecast minus observed win rate in percentage points. The sum column is home plus away probability minus 100%, averaged across games. The two signed errors add to this value before rounding. The Brier columns use the same units as above.

| Season | Home group | Games | Home error | Away error | Sum error | Home gap | Away gap |
|---|---|---:|---:|---:|---:|---:|---:|
| 2023–24 | Large underdog | 53 | +5.02 | −3.07 | +1.95 | +2061.9 | +486.1 |
| 2023–24 | Moderate underdog | 391 | −3.77 | +2.20 | −1.57 | +1416.0 | −206.4 |
| 2023–24 | Moderate favorite | 614 | +0.18 | +0.85 | +1.03 | −36.5 | −3.8 |
| 2023–24 | Heavy favorite | 252 | −2.02 | +1.84 | −0.18 | −826.6 | −1082.1 |
| 2024–25 | Large underdog | 39 | −9.35 | +10.33 | +0.99 | −4699.4 | −2758.6 |
| 2024–25 | Moderate underdog | 402 | −4.50 | +3.53 | −0.97 | +1826.4 | +861.3 |
| 2024–25 | Moderate favorite | 603 | −1.70 | +2.37 | +0.67 | −319.0 | +377.6 |
| 2024–25 | Heavy favorite | 268 | −1.63 | +1.66 | +0.03 | −992.6 | −740.1 |

For moderate home underdogs, home forecasts lost accuracy in both seasons. Away Brier error improved in 2023–24 despite overpredicting away wins on average. The improvement disappeared the following season. For heavy home favorites, both sides improved in both seasons. The expanded fit’s away Brier gap was negative in every week omission for heavy home favorites, including after removing opening prices. All four groups and both fits are in the linked files.

## All observed group combinations

Counts are 2023–24 / 2024–25. Values are signed probability sum errors in percentage points. The two archived team labels were assigned separately. Both sides were labeled moderate favorite on 283 games, so the labels cannot be treated as opposites.

| Home | Away | Games | 2023–24 short | 2023–24 expanded | 2024–25 short | 2024–25 expanded |
|---|---|---:|---:|---:|---:|---:|
| Large underdog | Heavy favorite | 53 / 39 | +1.21 | +1.95 | +0.01 | +0.99 |
| Moderate underdog | Moderate favorite | 325 / 346 | −0.70 | −0.89 | +0.04 | −0.42 |
| Moderate underdog | Heavy favorite | 66 / 56 | −3.84 | −4.91 | −3.14 | −4.35 |
| Moderate favorite | Moderate underdog | 461 / 473 | +0.51 | +0.08 | +0.06 | −0.09 |
| Moderate favorite | Moderate favorite | 153 / 130 | +1.45 | +3.90 | +1.72 | +3.43 |
| Heavy favorite | Large underdog | 151 / 145 | −1.21 | −0.81 | −1.07 | −0.84 |
| Heavy favorite | Moderate underdog | 101 / 123 | +2.06 | +0.76 | +1.84 | +1.06 |

The largest shortfall occurred in the 66 moderate home underdog and heavy away favorite games in 2023–24. The expanded estimates summed to about 95.09%. The 153 games with two moderate favorite labels averaged 103.90%. Opposite signs can cancel in season averages. Neither discrepancy is an estimate of bookmaker margin or a betting opportunity.

## Sources and checks

Reopened [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Replayed the [October Day-0 training windows](2026-12-29-nhl-day0-training-window-results.md), the NHL-ML-DIRECT-V3-2026-10-07 master and historical market selection. The shorter training history begins in 2022–23 and the expanded history in 2020–21. Both use data through 2022–23 for the [2023–24 development validation](2026-12-29-nhl-common-ml-results.md) and through 2023–24 for the [previously inspected 2024–25 test](2026-12-29-nhl-ml-replication-results.md). No later fit, new holdout outcome or model selection entered.

The 2023–24 sample contains 1,310 games over 182 dates after excluding 88 playoff games and two missing moneylines, 2023020691 and 2023021164. The second season contains 1,312 games over 178 dates after excluding 86 playoff games. Normalized both historical prices from the selected SportsbookReview book. The six books are DraftKings, FanDuel, BetMGM, Caesars, bet365 and BetRivers Colorado. Price availability at a specific Bovada cutoff and original model issuance remain unverified. No cash, sizing, significance or multiple-testing claim.

Matched the archived short and expanded CHRONOLOGICAL_DAY0_PREDICTIONS.csv files, SHA-256 e5e7c5bed95011d11b4b08cfbbf4a64a6ba53d89db8acaaa7d685cce5d87a8d8 and 3b4500585e5eed85e6468efe72d37d681d323577fd373f5221d8c374f8ec4741. Reconciled all 464 previous home rows and the seven observed mappings in each sample. Independently read the original CSVs from the nested archive and recalculated the errors with vector operations and the difference of squares. All 25,056 numerical checks across 2,784 rows agreed within 1e−12. No hypothesis testing, selected tiers or new fitting. [Run log](2026-12-29-nhl-prospective-watch.md#january-1-paired-home-and-away-moneyline-errors).

- [Calculation](../reproduction/nhl-2026-12-04/paired_sides.py) b0b6b023627148658a0f7d1d894e123684142839c706d101a5fef09480840033
- [Tests](../reproduction/nhl-2026-12-04/test_paired_sides.py) 7c00daf0d58de2c396ba3e3c61a663bf7977049a04034afcc3f3055dcbaa1a49
- [Season and home group results](../reproduction/nhl-2026-12-04/paired_sides.csv) 41fed327fdafc12c0abbba66f5da8d98da2d923e03e9119a7aa9fedb285037ae
- [Week omissions](../reproduction/nhl-2026-12-04/paired_sides_weeks.csv) bec4c1d49a2e91af9afe3c839664d408b696e9a2157db25b6d8deed188f94e7a
- [All observed pairings and omissions](../reproduction/nhl-2026-12-04/paired_sides_groups.csv) 13f907533a0c3f0189ca85896faa09b0da082198467a579ce78df92d1845d20d

## Next comparison

Decompose the average of home and away squared errors per game into one quarter of the squared sum of signed errors and one quarter of their squared difference. Reconcile the first component to squared probability sum error. Compare the remaining component with the market for both seasons and histories, with and without opening prices and omitting each calendar week. This is an accounting identity only. Leave both forecasts and sealed outcomes untouched.
