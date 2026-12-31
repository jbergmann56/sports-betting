# Does the home margin error extend beyond the paired Bovada games?

December 30, 2026 · 11:15 p.m. Central · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) · Historical validation

**Yes.** Outside the 95 games with both archived markets, the original anchor underestimated one-goal home wins by 3.96 percentage points in 2023–24 and 3.71 in 2024–25. That direction held across all 75 whole-week omissions in the two remaining samples. In 2024–25 the 6.72-point shortfall in the paired games overstated the full-season gap of 3.83 points.

The prior-season recalibration brought the average one-goal gap within 0.2 points in both full seasons. It also underestimated larger home wins by 3.12 and 2.18 points. Improved calibration in one category cannot establish overall accuracy. Keep the current champion and authorization unchanged.

## Design and evidence

Followed the [comparison specified before this run](2026-12-30-nhl-kelly-margin-results.md#next-coverage-check). Reopened [Cleanup NHL Dataset Modeling](https://chatgpt.com/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94), [Continue NHL Model Progress](https://chatgpt.com/c/6ac676b4-1c2c-83e9-a231-0e371361862f) and [archived NHL Model](https://chatgpt.com/c/6ada20ea-b618-83ea-8368-8467abee1f54). Used the [original training source audit](2026-12-29-nhl-original-training-sources.md) and the recovered NHL-ML-DIRECT-V3-2026-10-07 physical game master. Rechecked all 8,394 outcome labels against final goals and kept the original roles. Six-book moneyline repairs, wagers, aggregate V14, subsequent data rebuilds and the sealed prospective holdout are separate.

| Original role | Dates including playoffs | Fit through season ending | Games | Paired / remaining | Weeks | Home losses / wins by one / larger wins |
|---|---|---:|---:|---:|---:|---:|
| 2023–24 development | Oct 10, 2023 – Jun 24, 2024 | 2023 | 1,400 | 41 / 1,359 | 38 | 648 / 288 / 464 |
| 2024–25 holdout_2025 | Oct 4, 2024 – Jun 17, 2025 | 2024 | 1,398 | 54 / 1,344 | 37 | 608 / 290 / 500 |

The [historical anchor and two research recalibrations](2026-12-29-nhl-anchor-season-protocol.md) were reproduced with 2022–23 used for initialization. Anchor_probability uses the preceding season as its training cutoff. NHL-ANCHOR-PRIOR-v1 estimates a market-specific intercept from that season. NHL-ANCHOR-UPDATE-v1 weights the preceding season as 100 games and adds current games at least seven calendar days old. The original annual replay matched 18 checks within 5.10e−11. No new fit or selection.

The paired group requires the same event and pregame Bovada response with both home moneyline and home −1.5 quotes before both cutoffs. [Checks on the 326 archived contracts](2026-12-30-nhl-kelly-margin-results.md) included both prices and margin normalization. Remaining games lack that exact pair in this archive. Some have individual markets. No imputed odds. Original forecast issuance remains unverified. No live, bet-level or cash comparison.

## Results by sample

Generate a single distribution per game using 1 minus home win probability for a loss, home win minus home cover for a one-goal win, and home cover for a larger win. All 8,394 model-game pairs were valid. Zero missing, inverted or invalid probabilities. The two subsets partition the full sample. Each row reports actual and expected one-goal home win rates in percent. Gaps for each margin are expected minus observed in percentage points. The range removes each represented Monday-based week in turn, holding the forecasts fixed.

| Season | Sample | Model | Games | Actual % | Expected % | Loss gap | One gap | 2+ gap | One gap after excluding a week |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 2023-24 | all | anchor | 1400 | 20.57 | 16.67 | +1.25 | -3.90 | +2.66 | -4.429 to -3.615 |
| 2023-24 | all | prior | 1400 | 20.57 | 20.40 | +3.29 | -0.17 | -3.12 | -0.708 to +0.114 |
| 2023-24 | all | update | 1400 | 20.57 | 21.39 | +0.73 | +0.82 | -1.54 | +0.286 to +1.081 |
| 2023-24 | paired | anchor | 41 | 19.51 | 17.56 | +9.67 | -1.95 | -7.72 | -5.285 to +2.881 |
| 2023-24 | paired | prior | 41 | 19.51 | 21.81 | +11.72 | +2.30 | -14.02 | -1.092 to +7.177 |
| 2023-24 | paired | update | 41 | 19.51 | 23.42 | +9.23 | +3.91 | -13.13 | +0.489 to +8.755 |
| 2023-24 | remaining | anchor | 1359 | 20.60 | 16.64 | +0.99 | -3.96 | +2.97 | -4.507 to -3.667 |
| 2023-24 | remaining | prior | 1359 | 20.60 | 20.36 | +3.04 | -0.25 | -2.79 | -0.802 to +0.045 |
| 2023-24 | remaining | update | 1359 | 20.60 | 21.33 | +0.47 | +0.72 | -1.19 | +0.172 to +0.992 |
| 2024-25 | all | anchor | 1398 | 20.74 | 16.92 | +3.30 | -3.83 | +0.52 | -4.157 to -3.458 |
| 2024-25 | all | prior | 1398 | 20.74 | 20.88 | +2.04 | +0.14 | -2.18 | -0.195 to +0.508 |
| 2024-25 | all | update | 1398 | 20.74 | 20.34 | +2.30 | -0.40 | -1.90 | -0.729 to -0.002 |
| 2024-25 | paired | anchor | 54 | 24.07 | 17.35 | -2.35 | -6.72 | +9.07 | -10.918 to -2.108 |
| 2024-25 | paired | prior | 54 | 24.07 | 21.52 | -3.59 | -2.56 | +6.15 | -6.749 to +2.066 |
| 2024-25 | paired | update | 54 | 24.07 | 21.12 | -3.15 | -2.95 | +6.11 | -7.116 to +1.782 |
| 2024-25 | remaining | anchor | 1344 | 20.61 | 16.90 | +3.53 | -3.71 | +0.18 | -4.050 to -3.322 |
| 2024-25 | remaining | prior | 1344 | 20.61 | 20.86 | +2.27 | +0.25 | -2.51 | -0.096 to +0.635 |
| 2024-25 | remaining | update | 1344 | 20.61 | 20.31 | +2.52 | -0.30 | -2.22 | -0.637 to +0.121 |

Full samples and remaining games cover 38 and 37 weeks respectively. Paired samples cover eight weeks each. [Weekly results for every margin](../reproduction/nhl-2026-12-04/margin_coverage_weeks.csv) include all 498 deletions. All six paired model summaries and their 48 weekly rows matched the previous calculation. A separate pivot by game, season and week matched all 18 summaries and 498 exclusions within 1e−12 percentage points for the gaps.

The later cohort was inspected earlier. The week ranges measure sensitivity to the observed schedule. They do not provide confidence intervals. No hypothesis tests or multiplicity-based selection were performed. Differences in aggregate frequencies do not establish better game-level forecasts. No tiers, sizing, return estimates, deployment or changes to the daily app.

## Reproduction

[Run commands and watch evidence](2026-12-29-nhl-prospective-watch.md#december-30-margin-coverage). SHA-256 values below use LF for repository text. The [contract verifier](../reproduction/nhl-2026-12-04/kelly_contract_check.py) also pins the original segment package and master ZIP.

- V3 master CSV 17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8
- [Season forecasts](../reproduction/nhl-2026-12-04/anchor_season_games.csv) d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d
- [Archived contracts](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419
- [Coverage calculation](../reproduction/nhl-2026-12-04/margin_coverage.py) 9942b99a0579b2b92665b5deff787410e61313d02f5b00f891d5c21542b53f28
- [Summary](../reproduction/nhl-2026-12-04/margin_coverage.csv) 926fee7cabcb811d4fd79cafac8f442b91e8940c3d2052dad48fa6da4119bd83
- [Weekly omissions](../reproduction/nhl-2026-12-04/margin_coverage_weeks.csv) a5ee066b1f393a6aac2e72baa1e83d76b90435e9f773876aeb4e05fe3e1b8df5

## Next joint scoring comparison

Before calculating, freeze the two full seasons and the three historical probability vectors above. Score each game once by summed three-category Brier score and natural-log loss of the observed category. Reject invalid vectors, report any zero probability on an observed class and do not clip. For each season report paired differences for prior minus anchor, update minus anchor and update minus prior. Use game-weighted means and week-clustered standard errors with a finite-cluster correction, two-sided t reference with weeks minus one degrees of freedom, whole-week omissions and Holm correction over all 12 contrasts. Treat these as exploratory diagnostics given previous inspection. No fitting, promotion or sizing.
