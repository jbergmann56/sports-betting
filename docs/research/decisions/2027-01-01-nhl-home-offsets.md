# Home moneyline calibration in the four original Day-0 groups

**Both Day-0 fits underestimated moderate home underdogs in both seasons.** The expanded fit undershot observed home wins by 3.77 percentage points in 2023–24 and 4.50 points in 2024–25. It also underestimated heavy home favorites, but raising the market probability for those teams improved accuracy. The results support investigating the existing adjustments. Neither history beat the market overall.

## What the archived models expected

Followed the [previous plan](2027-01-01-nhl-joint-direction.md#next-comparison), SHA-256 4b2918534eca41701f744c90255d9cfaa0284cf31ead2c27cae2b3fbb865b23c. The observed rate is the fraction of home wins. The market is the average home probability after removing the bookmaker margin. The residual is observed minus market. The short and expanded columns are the original adjustments added to the market by each Day-0 fit. Residuals and adjustments are in percentage points. Values are rounded independently.

| Season | Home group | Games | Observed | Market | Residual | Short | Expanded | Residual after omitting one week |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 2023–24 | Large underdog | 53 | 26.42% | 28.56% | −2.14 | +1.78 | +2.88 | −4.99 to +0.12 |
| 2023–24 | Moderate underdog | 391 | 41.43% | 41.64% | −0.21 | −3.27 | −3.98 | −0.88 to +0.51 |
| 2023–24 | Moderate favorite | 614 | 56.51% | 55.88% | +0.63 | −1.11 | +0.81 | −0.35 to +1.60 |
| 2023–24 | Heavy favorite | 252 | 73.41% | 69.90% | +3.52 | +0.43 | +1.49 | +2.14 to +4.25 |
| 2024–25 | Large underdog | 39 | 41.03% | 29.43% | +11.59 | +1.13 | +2.24 | +4.78 to +16.23 |
| 2024–25 | Moderate underdog | 402 | 43.03% | 41.62% | +1.41 | −2.02 | −3.09 | +0.56 to +2.24 |
| 2024–25 | Moderate favorite | 603 | 58.71% | 56.24% | +2.47 | −0.34 | +0.77 | +1.73 to +3.31 |
| 2024–25 | Heavy favorite | 268 | 72.76% | 69.21% | +3.55 | +1.44 | +1.92 | +2.87 to +4.45 |

- **Moderate underdogs.** The market was close in 2023–24 and too low in 2024–25. Both fits reduced its estimate each season. Each fit had higher Brier error than the market in all 28 week omissions per season.
- **Heavy favorites.** Both fits raised the home probability but fell short of the observed rate. Both improved on the market in every week omission across both seasons.
- **Moderate favorites.** The shorter fit lowered home probability and lost accuracy. The expanded fit raised it and improved Brier error in 22 of 28 omissions in the first season and 28 of 28 in the second.
- **Large underdogs.** The direction changed between seasons. Only 53 and 39 games contributed. The 2024–25 result should not be extrapolated from 39 games.

## Removing games with opening prices

Excluded the same [18 games](../reproduction/nhl-2026-12-04/opening_effect_sources.csv) from both forecasts and the market. No replacement prices or new fits. The final column counts omissions with a lower Brier score than the market for the short and expanded fit respectively.

| Season | Home group | Games | Residual, points | Week omission range, points | Short / expanded ahead out of 28 |
|---|---|---:|---:|---:|---:|
| 2023–24 | Large underdog | 52 | −3.53 | −6.49 to −1.33 | 0 / 0 |
| 2023–24 | Moderate underdog | 391 | −0.21 | −0.88 to +0.51 | 0 / 0 |
| 2023–24 | Moderate favorite | 613 | +0.56 | −0.43 to +1.52 | 0 / 20 |
| 2023–24 | Heavy favorite | 252 | +3.52 | +2.14 to +4.25 | 28 / 28 |
| 2024–25 | Large underdog | 39 | +11.59 | +4.78 to +16.23 | 28 / 28 |
| 2024–25 | Moderate underdog | 398 | +1.13 | +0.25 to +1.94 | 0 / 0 |
| 2024–25 | Moderate favorite | 595 | +2.35 | +1.60 to +3.20 | 0 / 28 |
| 2024–25 | Heavy favorite | 264 | +3.45 | +2.76 to +4.37 | 28 / 28 |

## Why combining the two upward adjustments obscured the result

The expanded fit's 2023–24 contribution to the season Brier gap was +83.42 millionths for large underdogs and −159.01 for heavy favorites, combining to −75.59. In 2024–25 those contributions were −139.69 and −202.77, combining to −342.46. Negative favors the model. Summing the two groups obscured a reversal in the smaller one. The full and retained results and all week omissions reproduce the [prior direction totals](2027-01-01-nhl-joint-direction.md) within 1e−12.

Omissions exclude an entire Monday-based calendar week from all groups simultaneously. A week with no games in a particular group leaves its estimate unchanged. The overlapping samples describe sensitivity to time clustering. They do not provide confidence intervals or independent replications. All four original groups are reported. No significance testing, selection, tuning, tier changes or use of sealed outcomes.

## Sources and checks

Reopened [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Replayed the [October Day-0 training windows](2026-12-29-nhl-day0-training-window-results.md), the NHL-ML-DIRECT-V3-2026-10-07 master and historical market selection. The shorter training history begins in 2022–23 and the expanded history in 2020–21. Both use data through 2022–23 for the [2023–24 development validation](2026-12-29-nhl-common-ml-results.md) and through 2023–24 for the [previously inspected 2024–25 test](2026-12-29-nhl-ml-replication-results.md). No later fit, new holdout outcome or model selection entered.

The 2023–24 sample contains 1,310 games over 182 dates after excluding 88 playoff games and two missing moneylines, 2023020691 and 2023021164. The second season contains 1,312 games over 178 dates after excluding 86 playoff games. Normalized both historical prices from the selected SportsbookReview book. The six books are DraftKings, FanDuel, BetMGM, Caesars, bet365 and BetRivers Colorado. Price availability at a specific Bovada cutoff and original model issuance remain unverified. No cash, sizing, significance or multiple-testing claim.

Used the original short prediction labels and [fitted adjustments](../reproduction/nhl-2026-12-04/day0_window_groups.csv) with the matching home ML records. Verified each stored forecast against its offset within 1e−7. Reconciled counts and both contributions for 348 nonempty prior rows. Independently replayed the training ledger, matched V3 opening flags, and used a difference of squares to verify Brier gaps. All 5,104 numerical comparisons across 464 rows agreed within 1e−12. [Run evidence](2026-12-29-nhl-prospective-watch.md#january-1-home-moneyline-calibration-by-training-group).

- [Calculation](../reproduction/nhl-2026-12-04/home_offsets.py) bfcaa05470eb8fd8c2bdee39bb681f2c644364468ec00f5e587604b67c1f1824
- [Tests](../reproduction/nhl-2026-12-04/test_home_offsets.py) 2587e3a804a59629ccad175d98a36798283e06a61af9847f9fd37a5cb0f87e85
- [Season results](../reproduction/nhl-2026-12-04/home_offsets.csv) 04ec11abab4226a5fa206cab23cf9609059489f6f0636e8a6430042c9b79bcf3
- [Week omissions](../reproduction/nhl-2026-12-04/home_offsets_weeks.csv) e139518112ae8ef680aab1bf898020fc1cfae84550fa4e85beeb826f6cebae3f

## Next comparison

The [earlier audit](2026-12-29-nhl-day0-training-window-results.md) found noncomplementary ML probabilities. Match the actual archived away-side forecasts and away market probabilities to the same physical games. Within each existing home group, compare both sides’ signed calibration errors, paired Brier gaps and probability sum errors. Show all home-to-away group mappings, repeat without opening games and omit whole weeks. Keep each side separate. No repair, substitution, new fitting or prospective outcomes.
