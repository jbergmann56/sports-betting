# Forecast spread and home wins in 22 previously graded NHL games

**MomentumNHL’s advantage over Day-0 came about equally from narrower forecasts and a stronger relationship with outcomes. Only the narrower spread persisted across every date omission.** Removing December 21 reversed the contribution from covariance. The three dates provide too little evidence to change Day-0, shrink its probabilities or promote a challenger.

## Matched comparison

Replayed the [prior analysis and fixed comparison](2027-01-01-nhl-historical-brier.md#next-comparison), SHA-256 e48c27b75e6c56667bd93db53718550b264a4768597698e2615fd53faf215ab0. Each game contributes one home-win event. For each forecast, Brier error on one date is the sum of four quantities.

1. Squared difference between the average forecast and the observed home-win rate.
2. Variance of the forecast probabilities, measuring their spread around that date’s average.
3. Variance of the home-win indicator, identical for all four forecasts.
4. Minus twice the covariance of the forecast and the home-win indicator. Higher covariance means the model tended to give higher home probabilities to teams that won at home.

Each variance and covariance uses the number of games as denominator. All calculations center within each date before averaging. A tighter range helps the score only if other terms are held fixed. Changing the forecasts could change several terms together.

| Model | Forecast variance | Outcome variance | Covariance | Brier |
|---|---:|---:|---:|---:|
| Day-0 ML V1 | 0.012188 | 0.240783 | 0.003376 | 0.248454 |
| Week 8 Structural | 0.016060 | 0.240783 | 0.000373 | 0.258662 |
| PuckCast | 0.010365 | 0.240783 | 0.003575 | 0.246131 |
| MomentumNHL | 0.006671 | 0.240783 | 0.006112 | 0.237680 |

All following differences subtract Day-0 on identical games. Negative values lower the stated model’s Brier score relative to Day-0. The outcome variance cancels. Differences may not add exactly after rounding.

| Weight | Model | Daily mean term | Forecast variance term | −2 × covariance term | Total Brier difference |
|---|---|---:|---:|---:|---:|
| Game | Week 8 | +0.000331 | +0.003872 | +0.006005 | +0.010208 |
| Game | PuckCast | −0.000101 | −0.001823 | −0.000398 | −0.002323 |
| Game | MomentumNHL | +0.000217 | −0.005518 | −0.005474 | −0.010774 |
| Date | Week 8 | +0.000135 | +0.004387 | +0.008216 | +0.012738 |
| Date | PuckCast | −0.000123 | −0.001853 | −0.000887 | −0.002863 |
| Date | MomentumNHL | +0.000142 | −0.005867 | −0.008039 | −0.013764 |

## What changes when a date is removed?

Week 8 used a wider range than Day-0 on every date. Both publishers used narrower ranges on every date. The relationship with outcomes varied. On December 21 all four covariances were negative, with Day-0 at −0.041684 and MomentumNHL at −0.028680. MomentumNHL’s smaller negative covariance on that date accounts for much of its overall advantage. Without December 21, its covariance term changed from −0.005474 to +0.000566 under game weighting. Its Brier difference remained favorable at −0.003641.

| Model | Forecast variance term range | Covariance term range | Brier difference range |
|---|---:|---:|---:|
| Week 8 | +0.002695 to +0.005058 | +0.000895 to +0.011603 | +0.004376 to +0.016496 |
| PuckCast | −0.002002 to −0.001713 | −0.003182 to +0.001269 | −0.005636 to −0.000220 |
| MomentumNHL | −0.006983 to −0.004636 | −0.012828 to +0.000566 | −0.020084 to −0.003641 |

Each range uses equal game weights and omits one complete date at a time. The three omissions share games and offer sensitivity ranges only.

**Excluding December 19 for uncertain completion timing** left 13 games across December 20–21. Every model had negative covariance with home wins when weighting games equally. The publishers’ covariance contributions below reflect less negative values than Day-0’s. The two dates do not establish positive predictive association.

| Model | Forecast variance term | Covariance term | Brier difference per game | Brier difference per date |
|---|---:|---:|---:|---:|
| Week 8 | +0.004133 | +0.006657 | +0.011063 | +0.014621 |
| PuckCast | −0.002002 | −0.003182 | −0.005636 | −0.005527 |
| MomentumNHL | −0.005093 | −0.005451 | −0.010077 | −0.014755 |

## Provenance and limits

Consulted [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Replayed the [pinned historical records](2027-01-01-nhl-historical-brier.md#sources-editions-and-exclusions) from Git and the publisher receipt archive. Used NHL-ML-DAY0-V1-2026-10-25, Week 8 Structural recorded as Legacy SegmentChampion (research), game-day PuckCast and first displayed MomentumNHL nhl-poisson-v2.2. PuckCast’s archived methodology describes v2.0 en95+trend. Exact publisher builds and training cutoffs remain unverified. No later rebuild or V3 historical price was substituted.

December 19 contributed nine games. The recorded native start preceded play, but its completion time and exact training cutoff remain unverified. December 20 contributed eight games with history through December 19. Ottawa at Chicago lacked paired native evidence. December 21 contributed five with history through December 20. Verified publisher receipts and the two later native timestamps before starts. Capture horizons differed. This previously inspected cohort is separate from the sealed native holdout and has no matched bookmaker benchmark. All three dates fall within one week. No independent interval, hypothesis testing, multiple-testing selection, fitting, EV, cash result or sizing change.

## Verification

Reproduced the prior Brier and log losses, then verified all three previous tables byte for byte after LF normalization. A second calculation used exact fractions and summed products of pairwise differences in probabilities and outcomes, divided by the squared daily game count. It reproduced all 528 values and contrasts in 44 rows within 1e−12. [Run report and commands](2026-12-29-nhl-prospective-watch.md#january-1-historical-forecast-covariance). Repository SHA-256 uses LF.

- [Calculation](../reproduction/nhl-2026-12-04/historical_covariance.py) b58aef2fc4840361cdec3ea0ec789d0d8c5191ba68a3b497bb0fa56edd1aa4a7
- [Tests](../reproduction/nhl-2026-12-04/test_historical_covariance.py) 9f64892b5dedeec3e53151c535f2b4a78e0a83ba0e48f1a78963ddf83f261587
- [Weighted results](../reproduction/nhl-2026-12-04/historical_covariance.csv) c5bf1edd304c276ce5d2ecbab8a9ea61e8f3f66523ce17a4f9f19ec973c76586
- [Daily results](../reproduction/nhl-2026-12-04/historical_covariance_days.csv) afa681c5e62ba65baadda81a92e7e7a942ed103e4fda8ee694470cc94302485b
- [Date omissions](../reproduction/nhl-2026-12-04/historical_covariance_cuts.csv) 1ff6251976e88623e659935ca32ca8ad0e80aacc928cf109b99ab5a5b1f8625e

## Next comparison

Use both historical Day-0 training windows and the no-vig historical benchmark on the [2023–24 validation](2026-12-29-nhl-common-ml-results.md) and [previously inspected 2024–25 test](2026-12-29-nhl-ml-replication-results.md). Require exact reconciliation of the 1,310 and 1,312 regular-season moneyline samples and published Brier scores. Report daily mean, forecast variance and covariance contributions by season, weighted by games. Recalculate after omitting each analysis week. Keep closing and fallback provenance, original training cutoffs and role labels. No refitting, selection or prospective outcomes.
