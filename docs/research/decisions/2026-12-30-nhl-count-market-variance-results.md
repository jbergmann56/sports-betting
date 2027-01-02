# Why the count models had lower within-date error

December 30, 2026 · Started 5:12:07 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at da6ffac0e6077a252176a5d327174a7c1ada9639. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Plan and overnight summaries](nhl-plan-a-current-progress.md).

**Differences in how forecasts aligned with outcomes explain 92.1–93.1% of the within-date Brier improvement in 2023–24 and 98.7–98.8% in 2024–25.** The remaining improvement came from less variation in forecast probabilities. These percentages describe the reduction in one error component. They do not measure prediction accuracy.

The most important limitation is the market comparison. On the captured games, the market tended to assign lower Over probabilities to games that ultimately went Over than to games that went Under on the same date. That negative covariance accounted for 78.2–89.3% of the alignment difference. Only nine dates had both outcomes. Neither a persistent market weakness nor an independent model advantage is established. The [earlier daily analysis](2026-12-30-nhl-count-market-dates-results.md) still shows worse daily error for every model in 2024–25 and reversals of overall performance when omitting individual weeks.

## Evidence and chronology

Followed [the registered comparison](2026-12-30-nhl-count-market-variance-protocol.md) 15a80853644bb657a1115ea1ccff0939b8e453bef49593a7780ce97c16253a4c. Reopened [Gambling cleanup, model progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Reproduced five chronological fits and 18 historical summaries within 5.1e−11 from cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96. Reverified [326 paired historical contracts](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419 and [2,798 predictions](../reproduction/nhl-2026-12-04/count_ranking_games.csv) aa8b79e9ea7564255456546312d33bae0bc1fb72d149a8c543e7135661f01baf. Reproduced all three [parent reports](2026-12-30-nhl-count-market-dates-results.md) against the published SHA-256 values.

The 41 development games in 2023–24 use training through 2022–23. The 27 previously examined holdout_2025 games use training through 2023–24. NHL-COUNT-STRUCT-EXP-v1 expands from 2021–22, NHL-COUNT-STRUCT-ONE-v1 uses just the prior season and NHL-COUNT-TIE-EXP-v1 and NHL-COUNT-TIE-ONE-v1 apply the frozen regulation-tie adjustment. Form uses only earlier dates. These research reconstructions remain separate from issued Day-0 forecasts and the final V15 Count V6 fit, which included the earlier holdout. Historical forecast issuance remains unverified.

Used the same 68 verified Bovada 6.5 markets, 2.43% of games. The other 2,730 lack a matching verified contract here. Preserved both archived sides, original identifiers and source captures strictly before cutoff. Divided implied Over probability by the sum for both sides. Outcomes include overtime and shootouts. Grouped by league date, which differed from UTC capture date for 20 games. No later prices or prospective outcomes.

## Separating the two effects

Center each probability and outcome on the corresponding date mean. The mean squared difference equals outcome variance plus forecast variance minus twice their covariance. Use population denominators and weight by game count. Subtract the market result from each model result. Outcome variance cancels. The dispersion column is the difference in forecast variance. Alignment is minus twice the difference in covariance. Negative differences favor the model. Each row reconciles before rounding to within 1e−12.

**All score entries below are multiplied by 1,000.** Market within-date Brier was 147.9842 and 105.9169 respectively, with outcome variance of 144.4832 and 101.8519. Market covariance was −1.5520 and −1.9789. Alignment share divides the alignment difference by the sum of the two differences.

| Season | Method | Model covariance | Dispersion gap | Alignment gap | Within-date gap | Alignment share |
|---|---|---:|---:|---:|---:|---:|
| 2023–24 | STRUCT EXP | +0.2382 | −0.3076 | −3.5804 | −3.8880 | 92.09% |
| 2023–24 | STRUCT ONE | +0.1859 | −0.2606 | −3.4757 | −3.7363 | 93.02% |
| 2023–24 | TIE EXP | +0.2429 | −0.3054 | −3.5898 | −3.8952 | 92.16% |
| 2023–24 | TIE ONE | +0.1900 | −0.2576 | −3.4840 | −3.7416 | 93.12% |
| 2024–25 | STRUCT EXP | +0.4056 | −0.0610 | −4.7690 | −4.8300 | 98.74% |
| 2024–25 | STRUCT ONE | +0.5434 | −0.0630 | −5.0445 | −5.1075 | 98.77% |
| 2024–25 | TIE EXP | +0.4114 | −0.0598 | −4.7806 | −4.8404 | 98.77% |
| 2024–25 | TIE ONE | +0.5510 | −0.0617 | −5.0597 | −5.1214 | 98.79% |

### Which dates contributed?

| Season | Outcomes on date | Dates | Games / weight | Singleton dates | Weighted within-date gap across models × 1,000 |
|---|---|---:|---:|---:|---:|
| 2023–24 | Both | 5 | 27 / 65.85% | 0 | −3.7932 to −3.6397 |
| 2023–24 | One only | 8 | 14 / 34.15% | 5 | −0.1024 to −0.0962 |
| 2024–25 | Both | 4 | 13 / 48.15% | 0 | −5.1222 to −4.8206 |
| 2024–25 | One only | 9 | 14 / 51.85% | 6 | −0.0094 to +0.0008 |

Single-outcome dates contribute zero alignment. Singletons contribute zero to both components. The full results include those dates at their game weights.

### Sensitivity

Ranges cover all four methods, separately removing each covered week or each date with both outcomes. Each omission removes all associated games. Units are 1,000 times the Brier difference. No full-sample component changed sign under these omissions. No denominator was missing.

| Season | Removed | Checks | Dispersion | Alignment | Combined |
|---|---|---:|---:|---:|---:|
| 2023–24 | Week | 32 | −0.361 to −0.202 | −5.415 to −2.424 | −5.702 to −2.694 |
| 2023–24 | Mixed date | 20 | −0.361 to −0.196 | −4.702 to −2.274 | −5.032 to −2.530 |
| 2024–25 | Week | 28 | −0.081 to −0.037 | −6.105 to −2.811 | −6.178 to −2.887 |
| 2024–25 | Mixed date | 16 | −0.071 to −0.034 | −5.851 to −2.444 | −5.920 to −2.505 |

The models’ own covariance in 2023–24 turned negative for all four when removing December 7, 2023 or January 18, 2024 individually, or either corresponding week. In 2024–25 it stayed positive under each omission. Market covariance stayed negative throughout. Within the 2024–25 single-outcome subgroup, each method’s small dispersion difference reversed once in seven weekly omissions. Complete subgroup ranges are below.

The 96 checks reuse games and methods. These are sensitivity analyses without independent repetitions, new significance tests, model selection or confidence claims. Next [check whether alignment persists on games outside the captured sample](2026-12-30-nhl-count-market-coverage-protocol.md).

## Reproduction and decision

[Implementation](../reproduction/nhl-2026-12-04/count_market_variance.py) and [tests](../reproduction/nhl-2026-12-04/test_count_market_variance.py). SQLite 74b160ab38ba97b1ab8c9246f1f122c13a01e053437c0b8fd0069d6c0602eefb. Reproduced the pinned 2,080-object registry audit. [Schedule and receipt checks](2026-12-29-nhl-prospective-watch.md). All 21 prospective pairs remain sealed. Original historical dispatch and issuance remain unresolved. Keep v0.1 and dependent discovery blocked. No change to Day-0, the daily application, releases, sizing or original authorizations. No cash P&L evaluation.

| Output in original probability units | Rows | SHA-256 |
|---|---:|---|
| [Date terms](../reproduction/nhl-2026-12-04/count_market_variance_days.csv) | 130 | 64e328613d18d73947ca6cd6e46f40e76fa3856c00a6ac50243aae530b1d61d8 |
| [Full, subgroup and omission results](../reproduction/nhl-2026-12-04/count_market_variance_scores.csv) | 390 | 77a8194eac6697030e0bb13668e2b448bd2d08bb5a1a22c3c11a4b676528b60a |
| [Ranges and reversals](../reproduction/nhl-2026-12-04/count_market_variance_ranges.csv) | 144 | c29a735b23f7e63cdbf744ce2e5084b933388cb12f30a7bb7d63ead08ede5372 |

From docs/research/reproduction/nhl-2026-12-04 with private archives, the following passed. Eight focused tests preceded new results. Checked all 664 output rows independently by using pairwise differences within each date to recover the variance and covariance terms and recalculating ranges and reversals.

```powershell
python registry_dec29_2230.py C:/Github/Sports-Betting/data/gambling.sqlite
python price_origin.py
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python anchor_market.py "$HOME/Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip" "$HOME/Documents/ChatGPT/Gambling/outputs"
python anchor_ranking.py --save
python count_distribution.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python count_tie.py
python count_ranking.py --save
python count_frequency.py --save
python count_phase.py --save
python dec30_export.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python count_market.py --save
python count_market_dates.py --save
python -m unittest test_count_market_variance -q
python count_market_variance.py --save
```

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py" -q` passed 998 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 5:16 a.m. Central.
