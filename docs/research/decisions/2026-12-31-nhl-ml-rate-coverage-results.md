# How well did Anchor forecast home wins against a prior-season baseline?

December 31, 2026 · 4:15 a.m. Central · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80)

**Anchor improved on the prior-season home win rate in both full seasons. Its average error changed direction on games with archived Bovada moneylines.** In 2024–25 Anchor underestimated home wins by 3.30 percentage points across 1,398 games and overestimated them by 4.94 points across the 90 verified games. Both signs held after omitting any single week. A correction based only on the archived games would move the full-season average in the wrong direction.

| Season | Full-season Brier improvement | Full-season log loss improvement | Average error across all games | Average error on verified games |
|---|---:|---:|---:|---:|
| 2023–24 | 0.01214 | 0.02468 | −1.25 points | +0.58 points |
| 2024–25 | 0.00813 | 0.01684 | −3.30 points | +4.94 points |

These are game-weighted differences. The baseline predicts the same home win probability for every game in a season. In 2024–25 that constant was closer to the overall observed rate than Anchor, yet Anchor achieved lower squared error and log loss. A better average alone does not guarantee better forecasts for individual games. This comparison supplies no new evidence of an advantage over Bovada.

## Why coverage matters

- **Outside the archive.** In 2024–25 the 1,288 games on dates without a verified moneyline had an average error of −3.94 points. Across all 110 games on dates with any verified quote the average error was +4.19 points. Including the 20 games without quotes on those dates preserved the sign.
- **Week sensitivity.** On the later full season, game-weighted bias ranged from −3.64 to −2.80 points after omitting each Monday week. Across verified games it ranged from +3.33 to +7.87 points. In 2023–24 the smaller verified bias was sensitive to individual weeks, ranging from −2.96 to +4.71 points.
- **Date weighting.** Giving each date equal weight increased the later verified overestimate to 7.07 points. Omitting the week beginning December 23, 2024 left 75 verified games on 14 dates. Under date weighting Anchor then trailed the baseline by 0.00309 Brier and 0.00523 log loss. This was the only reversal of either score among the 600 omission rows, including unchanged samples.

## Methods and complete results

Followed the [locked calibration comparison](2026-12-31-nhl-ml-rank-coverage-results.md#next-calibration-comparison), SHA-256 470427af763b223d829ca1cb6cf80939f665b702aae3cc44c6a7b92a4c8755bf. Recounted prior-season home wins from the physical game master including playoffs. For 2023–24, 728 wins in 1,400 games through June 13, 2023 gave 52%. For 2024–25, 752 in 1,400 through June 24, 2024 gave 53.71428571% at the archived precision. The first replay stopped on an exact comparison to the unrounded fraction. Confirmed that all 1,398 later stored probabilities equal 0.5371428571. The verifier now requires exact equality after rounding the fraction to ten decimal places. A regression test rejects a one-unit change in the last place. Scored the saved values unchanged.

Every game contributes, including games on dates with only one outcome. Game weighting gives each game equal weight. Date weighting averages within date, then across dates. Bias equals predicted minus observed in percentage points. Brier is mean squared probability error. Log loss uses natural logs. Lower values favor the forecast. The last two columns count whole-week omissions with lower Anchor error among omissions changing that sample.

| Season | Sample | Weight | Games | Dates | Observed % | Anchor % | Anchor bias | Rate bias | Anchor Brier | Rate Brier | Anchor log | Rate log | Brier wins | Log wins |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2023-24 | Full | game | 1400 | 232 | 53.71 | 52.47 | -1.25 | -1.71 | 0.23678 | 0.24891 | 0.66630 | 0.69097 | 38/38 | 38/38 |
| 2023-24 | Full | date | 1400 | 232 | 53.55 | 52.29 | -1.26 | -1.55 | 0.23984 | 0.24898 | 0.67236 | 0.69110 | 38/38 | 38/38 |
| 2023-24 | Covered dates | game | 92 | 14 | 51.09 | 52.19 | 1.11 | 0.91 | 0.23630 | 0.24997 | 0.66534 | 0.69308 | 10/10 | 10/10 |
| 2023-24 | Covered dates | date | 92 | 14 | 46.74 | 51.16 | 4.42 | 5.26 | 0.23897 | 0.25170 | 0.67087 | 0.69655 | 10/10 | 10/10 |
| 2023-24 | Other dates | game | 1308 | 218 | 53.90 | 52.49 | -1.41 | -1.90 | 0.23681 | 0.24884 | 0.66637 | 0.69083 | 38/38 | 38/38 |
| 2023-24 | Other dates | date | 1308 | 218 | 53.99 | 52.37 | -1.62 | -1.99 | 0.23990 | 0.24880 | 0.67246 | 0.69075 | 38/38 | 38/38 |
| 2023-24 | Verified | game | 73 | 14 | 52.05 | 52.63 | 0.58 | -0.05 | 0.23410 | 0.24958 | 0.66079 | 0.69230 | 10/10 | 10/10 |
| 2023-24 | Verified | date | 73 | 14 | 43.91 | 50.20 | 6.29 | 8.09 | 0.22731 | 0.25284 | 0.64672 | 0.69882 | 10/10 | 10/10 |
| 2024-25 | Full | game | 1398 | 224 | 56.51 | 53.21 | -3.30 | -2.80 | 0.23841 | 0.24654 | 0.66938 | 0.68623 | 37/37 | 37/37 |
| 2024-25 | Full | date | 1398 | 224 | 56.69 | 53.03 | -3.66 | -2.97 | 0.23912 | 0.24641 | 0.67048 | 0.68596 | 37/37 | 37/37 |
| 2024-25 | Covered dates | game | 110 | 16 | 50.91 | 55.10 | 4.19 | 2.81 | 0.23489 | 0.25070 | 0.66045 | 0.69456 | 9/9 | 9/9 |
| 2024-25 | Covered dates | date | 110 | 16 | 50.22 | 54.94 | 4.72 | 3.49 | 0.24496 | 0.25121 | 0.68100 | 0.69558 | 9/9 | 9/9 |
| 2024-25 | Other dates | game | 1288 | 208 | 56.99 | 53.05 | -3.94 | -3.27 | 0.23872 | 0.24619 | 0.67014 | 0.68551 | 37/37 | 37/37 |
| 2024-25 | Other dates | date | 1288 | 208 | 57.19 | 52.88 | -4.31 | -3.47 | 0.23867 | 0.24604 | 0.66968 | 0.68522 | 37/37 | 37/37 |
| 2024-25 | Verified | game | 90 | 16 | 48.89 | 53.83 | 4.94 | 4.83 | 0.23628 | 0.25220 | 0.66386 | 0.69757 | 9/9 | 9/9 |
| 2024-25 | Verified | date | 90 | 16 | 46.49 | 53.55 | 7.07 | 7.23 | 0.25054 | 0.25399 | 0.69297 | 0.70114 | 8/9 | 8/9 |

The same week is removed across all four samples and both weighting rules. The verified games are a subset of the games on covered dates. The omission ranges measure sensitivity without a confidence level. Both seasons have been inspected. Nine or ten verified weeks per season limit generalization. No hypothesis tests, selection across comparisons, new segments, fitting, sizing, cash inference or promotion.

## Historical evidence

Reopened [Cleanup NHL Dataset Modeling](https://chatgpt.com/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94), [Continue NHL Model Progress](https://chatgpt.com/c/6ac676b4-1c2c-83e9-a231-0e371361862f) and [archived NHL Model](https://chatgpt.com/c/6ada20ea-b618-83ea-8368-8467abee1f54). Used the [original training audit](2026-12-29-nhl-original-training-sources.md) and recovered NHL-ML-DIRECT-V3-2026-10-07 game master for physical identities, historical results and cohort roles. Kept six-book repairs, wagers, V14 aggregate claims and later model rebuilds separate.

Used only original Anchor_probability home win forecasts. The first cohort spans October 10, 2023 through June 24, 2024, with fits and calibration through the season ending 2023. The second spans October 4, 2024 through June 17, 2025 with training through the season ending 2024. The first is development in the physical master and forward validation in the forecast archive. The second is the inspected holdout_2025 and original final test. Regular season and postseason included. Verified all 2,798 game IDs, dates, weeks, results and original probabilities. Replaying five archived annual fits for verification reproduced 18 original comparisons within 5.10e−11. No new fit, recalibration or prospective outcome.

The [contract verification](../reproduction/nhl-2026-12-04/kelly_contract_check.py) recovered 326 pregame Bovada contracts, including 73 and 90 home moneylines. Original model issuance is unverified. No prices were substituted. Reconciled game-weighted means, signed errors and losses against full-season and verified summaries. A separate calculation applied inverse date counts directly to original game rows. It verified 16 summaries, 600 weekly omissions and 942 overlapping daily rows to within 1e−12. [Run commands and receipts](2026-12-29-nhl-prospective-watch.md#december-31-moneyline-calibration).

Repository SHA-256 values use LF.

- [Original forecast rows](../reproduction/nhl-2026-12-04/structural_anchor_games.csv) 62cb4891bef695b15355da6ba5cd6d1eb697d682a79d5e5b1a041ae5f066e237
- [Season forecasts](../reproduction/nhl-2026-12-04/anchor_season_games.csv) d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d
- [Archived contracts](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419
- [Full-season reference](../reproduction/nhl-2026-12-04/structural_anchor_summary.csv) 7ee95b18a2303eccc596481baf441301e6b72f6c558c0af51af08e258df1d5e4
- [Verified reference](../reproduction/nhl-2026-12-04/anchor_market_summary.csv) 0171c6d02940e52b9850235f5dbe2137d0a0e2851df7237b4985feb16f270f78
- [Coverage counts](../reproduction/nhl-2026-12-04/ml_rank_coverage.csv) 44cfbc4df55293c4ef9ebb04a321700212c330df87cc41c291102904e4b473d3
- [Calculation](../reproduction/nhl-2026-12-04/ml_rate_coverage.py) 7bca4edae922f6197543fcefd6b6a5e83eac73cb1ff37a835b757a5ee53342c8
- [Summary](../reproduction/nhl-2026-12-04/ml_rate_coverage.csv) a68dbc236455ed4e48122f881218585cbf726c3de487f477969c92984133af3b
- [Weekly omissions](../reproduction/nhl-2026-12-04/ml_rate_coverage_weeks.csv) 5681299268ddce27de4474bcfb17a6eba3bfae831e4dc6e660e5b22125abf3a7
- [Daily means](../reproduction/nhl-2026-12-04/ml_rate_coverage_days.csv) 544a2bf3da0d1f7dbbe09181633bd2293283e9077191b26dbdbb563238f8c546

## Next slate size check

Use the same two historical seasons and four samples. Define slate size by all physical games on the official date. Report exact size counts, with no optimized bins. Decompose each sample's change from date to game weighting for signed Anchor error and both loss gaps into covariance with the number of sampled games divided by its mean. Separate the full slate count from the missing count on verified dates. Reconcile to these scores and repeat with synchronous Monday-week omissions. No imputed prices, adjustment, hypothesis testing, selection or promotion.
