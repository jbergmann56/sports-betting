# How much of the moneyline error came from games on the same date?

December 31, 2026 · 2:45 a.m. Central · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80)

**The same-date comparison reversed across seasons.** For teams getting +1.5 at home, the original Anchor tracked differences in home wins across games played on the same date better than Bovada in 2024–25. It trailed in 2023–24. Differences between date averages favored Anchor both seasons. The reversal also appears for Prior and Update. Retain existing probability authority.

| Home +1.5 moneylines | Games | Dates with multiple games | Same-date contribution | Between-date contribution | Squared mean error gap | Total Brier gap |
|---|---:|---:|---:|---:|---:|---:|
| Anchor 2023–24 | 32 | 6 | +0.01419 | −0.00940 | +0.00474 | +0.00953 |
| Anchor 2024–25 | 36 | 10 | −0.00835 | −0.00383 | +0.00237 | −0.00981 |

Negative gaps favor the forecast over normalized Bovada. The +1.5 line only identifies the sample. All scores measure home wins. In 2024–25, about 69% of the reduction in centered error came from within-date differences. Their covariance contribution of −0.01051 exceeded the +0.00216 cost of greater forecast variance. In 2023–24 the covariance contribution was +0.01030 and the variance cost was +0.00388. This measures how forecast differences align with outcomes and how large they are. It leaves open how often the forecasts ranked two teams in the right order.

## Dependence and interpretation

Omitted one linked calendar group at a time, preserving weeks connected by game date, response or capture day. Among removals changing the +1.5 sample, the Anchor same-date contribution ranged from +0.00732 to +0.01863 in 2023–24 and −0.01179 to −0.00241 in 2024–25. The between-date contribution stayed negative in all eight earlier and seven later checks. These ranges measure sensitivity. They provide no confidence level.

Across all 90 later games the same-date comparison also favored all three forecasts. Differences across dates favored the market. Across 73 earlier games these signs reversed. Home −1.5 results favored Bovada within dates in both seasons for all three models. The samples overlap, contain few dates and reflect available captures. The [price distributions barely overlap](2026-12-31-nhl-ml-line-orientation-results.md). Both seasons have already been examined. This is descriptive historical research with no tests of significance, selection across comparisons, tier change, promotion, sizing or cash result.

## Calculation and complete results

Followed the [locked date comparison](2026-12-31-nhl-ml-brier-parts-results.md#next-date-comparison), SHA-256 3d291c8ce3f088210827f08322b78ea709f5a49a0c5e60d2d428f0cba6709142. For each source, subtract official date averages from the forecasts and home win indicators to calculate within-date variance and covariance. Use each date's average less the sample average, repeated once per game, for the between-date terms. Singleton dates contribute zero within-date and retain their game weight. Compute the variance of forecast errors independently at both levels. Recalculate every mean after each omission.

W denotes within dates and B denotes between dates. V is forecast variance minus market variance. C is −2 times the forecast minus market difference in covariance with home wins. V + C gives each contribution. W + B gives the centered gap. Singles counts one-game dates and Multi counts games on larger dates. Last two columns count negative contributions among effective group removals. Rounding affects sums.

| Season | Home line | Model | Games | Dates | Singles | Multi | W V | W C | W | B V | B C | B | Centered | W lower | B lower |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2023-24 | all | anchor | 73 | 14 | 4 | 69 | +0.00142 | +0.01043 | +0.01186 | -0.00015 | -0.00276 | -0.00291 | +0.00894 | 0/10 | 10/10 |
| 2023-24 | -1.5 | anchor | 41 | 10 | 2 | 39 | +0.00289 | +0.00215 | +0.00504 | +0.00065 | -0.00058 | +0.00007 | +0.00511 | 0/8 | 6/8 |
| 2023-24 | +1.5 | anchor | 32 | 11 | 5 | 27 | +0.00388 | +0.01030 | +0.01419 | +0.00104 | -0.01044 | -0.00940 | +0.00479 | 0/8 | 8/8 |
| 2023-24 | all | prior | 73 | 14 | 4 | 69 | +0.00148 | +0.01040 | +0.01188 | -0.00015 | -0.00269 | -0.00284 | +0.00904 | 0/10 | 10/10 |
| 2023-24 | -1.5 | prior | 41 | 10 | 2 | 39 | +0.00312 | +0.00229 | +0.00541 | +0.00069 | -0.00068 | +0.00001 | +0.00543 | 0/8 | 6/8 |
| 2023-24 | +1.5 | prior | 32 | 11 | 5 | 27 | +0.00367 | +0.01028 | +0.01395 | +0.00101 | -0.01029 | -0.00929 | +0.00467 | 0/8 | 8/8 |
| 2023-24 | all | update | 73 | 14 | 4 | 69 | +0.00145 | +0.01045 | +0.01189 | -0.00046 | -0.00184 | -0.00230 | +0.00959 | 0/10 | 9/10 |
| 2023-24 | -1.5 | update | 41 | 10 | 2 | 39 | +0.00285 | +0.00214 | +0.00500 | +0.00035 | +0.00055 | +0.00090 | +0.00589 | 0/8 | 3/8 |
| 2023-24 | +1.5 | update | 32 | 11 | 5 | 27 | +0.00396 | +0.01034 | +0.01430 | +0.00092 | -0.01028 | -0.00936 | +0.00495 | 0/8 | 8/8 |
| 2024-25 | all | anchor | 90 | 16 | 3 | 87 | +0.00064 | -0.00414 | -0.00350 | -0.00062 | +0.00256 | +0.00194 | -0.00156 | 8/8 | 0/8 |
| 2024-25 | -1.5 | anchor | 54 | 14 | 3 | 51 | +0.00171 | +0.00109 | +0.00280 | +0.00010 | +0.00138 | +0.00149 | +0.00429 | 1/8 | 1/8 |
| 2024-25 | +1.5 | anchor | 36 | 12 | 2 | 34 | +0.00216 | -0.01051 | -0.00835 | +0.00137 | -0.00520 | -0.00383 | -0.01218 | 7/7 | 7/7 |
| 2024-25 | all | prior | 90 | 16 | 3 | 87 | +0.00055 | -0.00403 | -0.00348 | -0.00063 | +0.00258 | +0.00195 | -0.00153 | 8/8 | 0/8 |
| 2024-25 | -1.5 | prior | 54 | 14 | 3 | 51 | +0.00157 | +0.00129 | +0.00286 | +0.00008 | +0.00139 | +0.00147 | +0.00433 | 1/8 | 1/8 |
| 2024-25 | +1.5 | prior | 36 | 12 | 2 | 34 | +0.00220 | -0.01057 | -0.00837 | +0.00138 | -0.00524 | -0.00386 | -0.01223 | 7/7 | 7/7 |
| 2024-25 | all | update | 90 | 16 | 3 | 87 | +0.00057 | -0.00398 | -0.00341 | -0.00052 | +0.00297 | +0.00245 | -0.00096 | 8/8 | 0/8 |
| 2024-25 | -1.5 | update | 54 | 14 | 3 | 51 | +0.00163 | +0.00134 | +0.00297 | +0.00013 | +0.00279 | +0.00293 | +0.00589 | 1/8 | 0/8 |
| 2024-25 | +1.5 | update | 36 | 12 | 2 | 34 | +0.00217 | -0.01047 | -0.00831 | +0.00175 | -0.00666 | -0.00491 | -0.01321 | 7/7 | 7/7 |

## Evidence and chronology

Reopened [Cleanup NHL Dataset Modeling](https://chatgpt.com/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94), [Continue NHL Model Progress](https://chatgpt.com/c/6ac676b4-1c2c-83e9-a231-0e371361862f) and [archived NHL Model](https://chatgpt.com/c/6ada20ea-b618-83ea-8368-8467abee1f54). Used the [original training audit](2026-12-29-nhl-original-training-sources.md) and recovered NHL-ML-DIRECT-V3-2026-10-07 game master for physical identities, historical results and cohort roles. Kept six-book repairs, wagers, V14 aggregate claims and later model rebuilds separate.

The 2023–24 development cohort spans November 28, 2023 to June 15, 2024. The inspected holdout_2025 spans October 4, 2024 to June 4, 2025. Original Anchor_probability used base fits and calibration through the seasons ending 2023 and 2024 respectively. [NHL-ANCHOR-PRIOR-v1 and NHL-ANCHOR-UPDATE-v1](2026-12-29-nhl-anchor-season-protocol.md) were historical intercept recalibrations. Prior used the preceding full season. Update weighted that season as 100 games and added current outcomes at least seven days old. Replayed five annual fits and 18 original checks within 5.10e−11. Only the archived verification replay reran fits. No new forecast or prospective outcome entered this analysis.

Of 174 games with 326 verified contracts, the same 163 had eligible moneylines. Confirmed 95 home −1.5 and 68 home +1.5 events. Normalized both original Bovada prices from one pregame response by their implied probability sum. Capture preceded both cutoffs. Original model issuance remains unverified. No price substitutions. Matched original season means and Brier scores, every prior sample count and all weighted identities. A separate calculation from decimal odds and signed lines used pair differences within each date. It divided summed pair products by date size and then by the total game count. That check and subtraction from population covariance verified all 18 summaries and 162 removal rows within 1e−12.

[Commands and watch evidence](2026-12-29-nhl-prospective-watch.md#december-31-moneyline-date-components). [Original verifier](../reproduction/nhl-2026-12-04/kelly_contract_check.py) pins the master CSV and original model package. Repository SHA-256 values use LF.

- [Season forecasts](../reproduction/nhl-2026-12-04/anchor_season_games.csv) d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d
- [Archived contract rows](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419
- [Original scores](../reproduction/nhl-2026-12-04/anchor_market_summary.csv) 0171c6d02940e52b9850235f5dbe2137d0a0e2851df7237b4985feb16f270f78
- [Prior calculation](../reproduction/nhl-2026-12-04/ml_brier_parts.py) 26fb4a540cbd49a07f5d4f42eafccdcb8583a04e98a58c529b2b2c982a12a01a
- [Prior summary](../reproduction/nhl-2026-12-04/ml_brier_parts.csv) 8fa232299b2ffe041b50b1de50a96f47f49970486be937c070c58a8a2e38c7d2
- [Prior calendar omissions](../reproduction/nhl-2026-12-04/ml_brier_parts_blocks.csv) ad9bb3654203b932d70a650d77cea20557641709741d7a78335644f474c4fa70
- [Date calculation](../reproduction/nhl-2026-12-04/ml_brier_dates.py) 5ccd6fda9fce03c68e2adabb5efece605ce458911c059726131a5d0b2be04d7d
- [Date summary](../reproduction/nhl-2026-12-04/ml_brier_dates.csv) 3e3fe48f4254a7202e3b228d73529c776efe396862b520f09d652092e86109cc
- [Date omissions](../reproduction/nhl-2026-12-04/ml_brier_dates_blocks.csv) 63ec98452b4a18e27f115eaee4a9cf983627dcaae3d56fc53676e3a2086f7dcd

## Next ranking check

Use the same 163 moneylines, two seasons, full and signed samples, estimates and linked omissions. Pair every home win with each home loss on the same official date within the sample. Score one if the winning home team had the higher probability, half for ties and zero otherwise. Compare with proportional no-vig Bovada by weighting each eligible pair equally and then each eligible date equally. Report contributing games, pairs, dates and excluded dates without both outcomes. Flag empty comparisons explicitly. Treat repeated games as dependent. No optimization, selection, new segments, hypothesis tests or promotion.
