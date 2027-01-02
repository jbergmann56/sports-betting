# How well do archived moneyline dates represent a full NHL season?

December 31, 2026 · 3:45 a.m. Central · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80)

**Treat the historical market comparison as specific to the games with archived odds.** The verified moneylines cover 163 of 2,798 games on 30 of 456 dates. When each eligible date counts equally, the original Anchor ranked home winners above home losers about seven percentage points less often in the archive than across each full season. The difference persisted after adding all 39 other games on those dates. A single week could reverse it in either season.

| Season | Full season | All games on dates with archived ML | Verified games only | Other dates |
|---|---:|---:|---:|---:|
| 2023–24 | 60.43% | 54.56% | 52.95% | 60.81% |
| 2024–25 | 60.82% | 53.57% | 53.55% | 61.46% |

These percentages measure average daily ordering accuracy. Each eligible date has at least one home win and one home loss. When each pair counts equally, larger slates have more influence. Under that measure the verified sample trailed its full season by 7.07 points in 2023–24 but led by 1.40 points in 2024–25. Neither weighting rule establishes how Bovada would have performed on games without archived prices.

## Coverage and sensitivity

Pairing a home winner with every home loser on the same official date gives one point for placing the winner higher and half a point for equal probabilities. The frozen estimates had no ties in eligible pairs. Verified games are a subset of games on covered dates. Other dates plus covered dates reproduce all full-season counts. Omitting a game can remove every eligible pair on a date, so the verified subset has its own denominators.

| Season | Games considered | N | Used | Excluded | Dates used | Dates excluded | Pairs | Pair % | Date % | Weeks used | Pair % range | Date % range |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2023-24 | Full season | 1400 | 1283 | 117 | 167 | 65 | 2875 | 62.89 | 60.43 | 32 | 62.29 to 63.43 | 59.51 to 61.33 |
| 2023-24 | All on covered dates | 92 | 85 | 7 | 10 | 4 | 188 | 59.04 | 54.56 | 9 | 56.15 to 62.66 | 49.51 to 60.62 |
| 2023-24 | Other dates | 1308 | 1198 | 110 | 157 | 61 | 2687 | 63.16 | 60.81 | 32 | 62.52 to 63.68 | 59.84 to 61.78 |
| 2023-24 | Verified games | 73 | 63 | 10 | 7 | 7 | 129 | 55.81 | 52.95 | 6 | 52.81 to 60.87 | 45.11 to 61.78 |
| 2024-25 | Full season | 1398 | 1325 | 73 | 174 | 50 | 2783 | 60.40 | 60.82 | 31 | 59.73 to 61.55 | 59.88 to 61.76 |
| 2024-25 | All on covered dates | 110 | 108 | 2 | 14 | 2 | 256 | 61.72 | 53.57 | 7 | 59.81 to 62.83 | 49.16 to 62.50 |
| 2024-25 | Other dates | 1288 | 1217 | 71 | 160 | 48 | 2527 | 60.27 | 61.46 | 31 | 59.52 to 61.53 | 60.46 to 62.57 |
| 2024-25 | Verified games | 90 | 87 | 3 | 13 | 3 | 178 | 61.80 | 53.55 | 7 | 57.89 to 64.52 | 47.38 to 63.28 |

Omitted each Monday week from all four samples together. The table shows ranges for removals affecting a sample's eligible pairs. [All 300 rows](../reproduction/nhl-2026-12-04/ml_rank_coverage_weeks.csv) include unchanged samples. No removal left an entire sample without a score. Repeated games within dates and overlaps across samples mean the comparisons are dependent.

- The date-weighted difference between verified games and the full season ranged from −15.23 to +1.22 percentage points in 2023–24 and −13.38 to +1.98 points in 2024–25. Only omitting the weeks beginning February 12, 2024 and May 5, 2025 respectively reversed the sign. The same weeks reversed the difference for all games on covered dates.
- Only six and seven weeks contributed verified pairs. These ranges measure sensitivity and provide no confidence level. Coverage differences alone cannot establish systematic selection bias. Both seasons have already been inspected. No inference across multiple hypotheses, segment selection, tier change, sizing or promotion.

## Sources and verification

Followed the [locked coverage comparison](2026-12-31-nhl-ml-date-ranking-results.md#next-coverage-comparison), SHA-256 19018d52a1b7e331a801e5e58e7bd1881677f56e54007c09307a85cb1ce2f706. Reopened [Cleanup NHL Dataset Modeling](https://chatgpt.com/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94), [Continue NHL Model Progress](https://chatgpt.com/c/6ac676b4-1c2c-83e9-a231-0e371361862f) and [archived NHL Model](https://chatgpt.com/c/6ada20ea-b618-83ea-8368-8467abee1f54). Used the [original training audit](2026-12-29-nhl-original-training-sources.md) and recovered NHL-ML-DIRECT-V3-2026-10-07 game master for physical identities, historical results and cohort roles. Kept six-book repairs, wagers, V14 aggregate claims and later model rebuilds separate.

Used only original Anchor_probability home win forecasts. The first cohort spans October 10, 2023 through June 24, 2024, with fits and calibration through the season ending 2023. The second spans October 4, 2024 through June 17, 2025 with training through the season ending 2024. The first is development in the physical master and forward validation in the forecast archive. The second is the inspected holdout_2025 and original final test. Regular season and postseason included. Verified all 2,798 game IDs, dates, weeks, results and original probabilities. Replaying five archived annual fits for verification reproduced 18 original comparisons within 5.10e−11. No new fit, recalibration or prospective outcome.

The [contract verification](../reproduction/nhl-2026-12-04/kelly_contract_check.py) recovered 326 pregame Bovada contracts, including 73 and 90 home moneylines. Original model issuance is unverified. No prices were substituted. Verified rows reconcile exactly with the [prior ranking study](2026-12-31-nhl-ml-date-ranking-results.md). A second calculation using the original forecast archive and exact rank sums with average ranks for ties reproduced eight summaries, 300 week omissions and 942 daily records. Daily records overlap by design. [Commands and watch evidence](2026-12-29-nhl-prospective-watch.md#december-31-moneyline-coverage).

Repository SHA-256 values use LF.

- [Original forecast rows](../reproduction/nhl-2026-12-04/structural_anchor_games.csv) 62cb4891bef695b15355da6ba5cd6d1eb697d682a79d5e5b1a041ae5f066e237
- [Season forecasts](../reproduction/nhl-2026-12-04/anchor_season_games.csv) d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d
- [Archived contracts](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419
- [Verified ranking reference](../reproduction/nhl-2026-12-04/ml_date_ranking.csv) 845f7f5f8f38ed323eec2af36c5f715c2f8d80146990ea3ac6d58b4029061f6e
- [Calculation](../reproduction/nhl-2026-12-04/ml_rank_coverage.py) 15ed95927ec733f03e1e6d28cad86e7da05859a8995353d13bc34d0ffc175679
- [Summary](../reproduction/nhl-2026-12-04/ml_rank_coverage.csv) 44cfbc4df55293c4ef9ebb04a321700212c330df87cc41c291102904e4b473d3
- [Weekly omissions](../reproduction/nhl-2026-12-04/ml_rank_coverage_weeks.csv) f8e10badfc9e1257ba66f7dba6a5b62748b4de9a77bd5d5a9cacef00b416bc9c
- [Daily counts](../reproduction/nhl-2026-12-04/ml_rank_coverage_days.csv) bafe58570188eef761fee2fdcefc4beeb6a3c1eb05118628107c139b10059c81

## Next calibration comparison

Use the same four samples and seasons and all games including dates with a single outcome. Compare original Anchor home win probability with the frozen prior-season home win rate in the original archive. Verify the rate independently from the prior season before use. Report mean prediction, observed rate, signed bias, Brier and natural log loss under game and date weighting. Reconcile original game-weighted full and verified scores to saved summaries. Omit each Monday week synchronously. No new market estimates, fitting, optimization, hypothesis tests, segment changes or promotion.
