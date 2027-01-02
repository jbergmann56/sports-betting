# Opening prices and Day-0 daily home-win forecasts

**The small 2024–25 advantage for expanded Day-0 depends on how dates are weighted.** Removing 16 games with opening prices changed the daily errors enough to favor Day-0 by 0.000007 when dates counted equally. Omitting December 30, 2024 reversed that result. With game-count weighting, the market beat both Day-0 histories in both seasons and every affected-date omission. Keep current authority unchanged.

## What changed

Followed the [prior comparison plan](2027-01-01-nhl-slate-error.md#next-comparison), SHA-256 61944b03ac2b595458d583e9c09bc88c6b8f6b37a69d391e9bd3bec15c81b5d9. The archive used opening prices when the selected historical pregame price was unavailable. Removed those games from both Day-0 and the market. No price or forecast was replaced. All 360 dates retained at least one game.

For each date, measure squared error in the predicted share of home wins, then subtract the normalized market’s squared error. First recompute that difference on the retained games with the original date weights. Then update the weights to the retained game counts. Equal date weights have no second change. The sequence matters because the composition of a date and its weight can both change. These figures measure sensitivity to the exclusions. They cannot identify how a different quote on the same game would have performed.

**Numbers below are millionths of squared error.** Negative gaps favor Day-0. The last column gives the range of final gaps after omitting one entire affected date at a time, including all other games that day. Columns are independently rounded.

| Season | Day-0 | Weight | Original gap | Change from daily errors | Change from weights | Final gap | Omission range |
|---|---|---|---:|---:|---:|---:|---:|
| 2023–24 | Short | Date | 407.69 | −9.62 | 0 | 398.07 | 402.35 to 404.72 |
| 2023–24 | Expanded | Date | 80.16 | +9.40 | 0 | 89.56 | 87.76 to 88.04 |
| 2023–24 | Short | Games | 435.83 | −9.01 | +1.56 | 428.37 | 432.71 to 433.11 |
| 2023–24 | Expanded | Games | 52.23 | +9.72 | −0.50 | 61.45 | 59.54 to 60.29 |
| 2024–25 | Short | Date | 276.37 | −39.29 | 0 | 237.08 | 201.46 to 266.95 |
| 2024–25 | Expanded | Date | 38.92 | −46.08 | 0 | −7.16 | −50.31 to 54.76 |
| 2024–25 | Short | Games | 271.38 | −18.81 | +7.09 | 259.67 | 215.75 to 281.36 |
| 2024–25 | Expanded | Games | 218.89 | −15.24 | +17.45 | 221.10 | 169.29 to 242.44 |

For expanded Day-0 in 2024–25, removing the November 21 date gave the most favorable equal-date gap. Removing December 30 gave the least favorable. Eight of 13 omissions favored expanded Day-0. The 13 samples overlap, so this is a sensitivity check without a significance claim. No threshold, model, tier or exclusion policy was selected. The earlier [weekly analysis](2027-01-01-nhl-slate-error.md) addresses broader time clustering.

**Correction to the previous summary.** The 2023–24 expanded game-weighted gap after exclusions is +0.00006145, which rounds to +0.000061 at six decimal places. The earlier text reported +0.000062. The archived calculation is unchanged.

## Sources and verification

Reopened [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Replayed the [October Day-0 training windows](2026-12-29-nhl-day0-training-window-results.md), the NHL-ML-DIRECT-V3-2026-10-07 master and historical market selection. The shorter training history begins in 2022–23 and the expanded history in 2020–21. Both use data through 2022–23 for the [2023–24 development validation](2026-12-29-nhl-common-ml-results.md) and through 2023–24 for the [previously inspected 2024–25 test](2026-12-29-nhl-ml-replication-results.md). No later fit, new holdout outcome or model selection entered.

The 2023–24 sample contains 1,310 games over 182 dates after excluding 88 playoff games and two missing moneylines, 2023020691 and 2023021164. The second season contains 1,312 games over 178 dates after excluding 86 playoff games. Normalized both historical prices from the selected SportsbookReview book. The six books are DraftKings, FanDuel, BetMGM, Caesars, bet365 and BetRivers Colorado. Price availability at a specific Bovada cutoff and original model issuance remain unverified. No cash, sizing, significance or multiple-testing claim.

The two 2023–24 exclusions occurred on two April dates, leaving 1,308 games. The 16 exclusions in 2024–25 spanned 13 dates, including three on April 12 and two on April 16, leaving 1,296 games. Verified dates, observation identifiers, selected books and page digests using NHL_ML_WALK_FORWARD_PREDICTIONS_2022_2025.csv, SHA-256 6989cfc1220a52af9f463739013ff02633313ede1fc9c67a0400cf8465c70015. The [previous study](2027-01-01-nhl-slate-error.md) pins the two input tables. Independently rebuilt the game cohorts with window_variance.inputs, computed daily averages directly and repeated each date by its original or remaining count. All 408 comparisons matched within 1e−12. [Run record](2026-12-29-nhl-prospective-watch.md#january-1-opening-price-sensitivity).

- [Calculation](../reproduction/nhl-2026-12-04/opening_effect.py) 68bb4ead953efdc168586c196eab7e6f5e5de70745c8b9a6f7aecbdd4c1d241a
- [Tests](../reproduction/nhl-2026-12-04/test_opening_effect.py) e63bc4ea949b579be88d719f3d5df7b4e3d1457edf41f591b8d38880b8adb014
- [Season results and date omissions](../reproduction/nhl-2026-12-04/opening_effect.csv) 124a5cc88b0c8c2f144bf9076b92e4aa7865bae88e1e571106d26e2f4013849e
- [Daily comparisons](../reproduction/nhl-2026-12-04/opening_effect_dates.csv) 7d18946954a516df68b93f9bede708ae8cac9af792c474a916f1cafe75e38f92
- [Game sources](../reproduction/nhl-2026-12-04/opening_effect_sources.csv) bc5cdf2235ebf5456d3426b6b0142d3e5de572cd44e508a8e4386b235329f581

## Next comparison

Compare the two Day-0 histories with normalized market probabilities on the same individual home moneylines. For each season, report the change in paired Brier error after excluding opening prices, separating the excluded games from retained games on those dates and all unaffected dates. Check the effect of leaving each affected Monday-based week out. Preserve all cohort roles and keep native outcomes sealed.
