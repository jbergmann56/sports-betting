# Where the historical Over 6.5 forecast errors arose

December 30, 2026 · Started 4:42:06 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at b998eee873e9cca5c905fbb13d50c312993a89a9, main a49a4a255f3df1a775e8b55cc466081980d8decd. [Progress and overnight summaries](nhl-plan-a-current-progress.md).

**In 2024–25 all four count forecasts had lower error than the market for differences between games on a given date. All four had higher error on the daily average.** The first effect narrowly outweighed the second in the full 27-game sample. Leaving out one covered week at a time reversed the overall result in two to four of seven checks per method. The within-date result survived all seven omissions. This is a lead for further research. An advantage over the market remains unproven.

## What was compared

Followed the [prior protocol](2026-12-30-nhl-count-market-dates-protocol.md) 7a8de6dfde96063bd68b537db64a0f7b8709197408709105bfbbd5fecd4b7365. Reopened [Gambling cleanup, model progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Reproduced five chronological fits and all 18 original summaries within 5.1e−11 from package cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96. Rebuilt the [326 matched contracts](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419, [2,798 count forecasts](../reproduction/nhl-2026-12-04/count_ranking_games.csv) aa8b79e9ea7564255456546312d33bae0bc1fb72d149a8c543e7135661f01baf and all three [coverage reports](2026-12-30-nhl-count-market-results.md) against their pinned hashes.

Used all 68 verified two-sided Bovada 6.5 contracts, 2.43% of the games. The other 2,730 games lack a comparable verified 6.5 contract here. Excluded ML, PL and all other totals. Rechecked raw archive evidence, game IDs, ordered clubs, league dates, outcomes including overtime and shootouts, timestamps and both market sides. Capture strictly preceded the feature cutoff and scheduled start. The UTC capture date differed from league date in 20 games. Grouped by league date. Divide implied Over probability by the sum of both implied probabilities to remove the margin. Historical model issuance remains unverified.

| Season | Original role | Fit through | Games / Overs | Dates / weeks | Singleton dates | Dates with both outcomes |
|---|---|---|---:|---:|---:|---:|
| 2023–24 | development | 2022–23 | 41 / 17 | 13 / 8 | 5 | 5 |
| 2024–25 | holdout_2025 | 2023–24 | 27 / 12 | 13 / 7 | 6 | 4 |

The previously inspected holdout is historical validation. The four research variants are NHL-COUNT-STRUCT-EXP-v1 and NHL-COUNT-STRUCT-ONE-v1, and the respective NHL-COUNT-TIE-EXP-v1 and NHL-COUNT-TIE-ONE-v1 with the frozen regulation-tie adjustment. EXP expands from 2021–22 and ONE uses the preceding season only. Form uses earlier dates. No refit on test games. Keep these separate from the final V15 Count V6 fit, which includes the originally labeled 2025 holdout, and from issued Day-0 forecasts.

## Brier error by component

For each game subtract the binary Over outcome from the forecast probability. Square each date’s mean error and weight by game count for the daily component. Average the squared deviations of game errors from their own date mean for the within-date component. These sum to the original Brier score within 1e−12 across methods. A singleton contributes zero within-date error by construction. Daily mean error includes outcome noise and is an imperfect measure of calibration.

Market Brier was 0.251374 in 2023–24 and 0.249330 in 2024–25. Differences below subtract the market, so negative values favor the model. All calculations use saved precision before rounding. Each omission removes an entire covered week.

| Season | Method | Brier | Daily gap | Within-date gap | Total gap | Total gap range omitting a week | Reversals |
|---|---|---:|---:|---:|---:|---:|---:|
| 2023–24 | STRUCT EXP | .241588 | −.005898 | −.003888 | −.009786 | −.022421 to −.003724 | 0/8 |
| 2023–24 | STRUCT ONE | .241409 | −.006228 | −.003736 | −.009965 | −.021842 to −.004735 | 0/8 |
| 2023–24 | TIE EXP | .243560 | −.003918 | −.003895 | −.007814 | −.016611 to −.003680 | 0/8 |
| 2023–24 | TIE ONE | .243564 | −.004067 | −.003742 | −.007809 | −.015827 to −.004547 | 0/8 |
| 2024–25 | STRUCT EXP | .247413 | +.002912 | −.004830 | −.001918 | −.009797 to +.004498 | 4/7 |
| 2024–25 | STRUCT ONE | .248468 | +.004245 | −.005108 | −.000862 | −.010232 to +.005947 | 4/7 |
| 2024–25 | TIE EXP | .247545 | +.003055 | −.004840 | −.001785 | −.006347 to +.002063 | 2/7 |
| 2024–25 | TIE ONE | .248315 | +.004106 | −.005121 | −.001016 | −.007064 to +.003094 | 4/7 |

In 2023–24 both components stayed lower in all eight omissions for every method. In 2024–25 only removing the week of January 13, 2025 reversed the daily component for all four. The within-date gaps across all 28 later-season omissions ranged from −0.006178 to −0.002887. Dropping the week of October 7 or November 11, 2024 reversed the total gap for every method. Exact component ranges are linked below. All season and weekly denominators were defined.

## Ranking games on the same date

Count each pair with one Over and one Under once. Give half credit for a tie. The same game may appear repeatedly. Each cell shows correct / wrong / tied and the resulting fraction.

| Method | 2023–24 · 34 pairs | 2024–25 · 9 pairs |
|---|---:|---:|
| Market | 11 / 21 / 2 · 35.3% | 2 / 7 / 0 · 22.2% |
| STRUCT EXP | 20 / 14 / 0 · 58.8% | 5 / 4 / 0 · 55.6% |
| STRUCT ONE | 19 / 15 / 0 · 55.9% | 7 / 2 / 0 · 77.8% |
| TIE EXP | 20 / 14 / 0 · 58.8% | 5 / 4 / 0 · 55.6% |
| TIE ONE | 19 / 15 / 0 · 55.9% | 7 / 2 / 0 · 77.8% |

Only four later-season dates contributed those nine pairs. Shared games, date clustering, narrow coverage and previous inspection limit generalization. Weekly ranges measure sensitivity. No confidence intervals, new hypothesis tests, multiple-testing selection, model choice or promotion. Next [separate forecast dispersion from alignment with outcomes](2026-12-30-nhl-count-market-variance-protocol.md).

## Reproduction

[Implementation](../reproduction/nhl-2026-12-04/count_market_dates.py) and [tests](../reproduction/nhl-2026-12-04/test_count_market_dates.py). SQLite 74b160ab38ba97b1ab8c9246f1f122c13a01e053437c0b8fd0069d6c0602eefb. Verified the 2,080-object registry snapshot. [Watch receipts, checks and next start](2026-12-29-nhl-prospective-watch.md). All 21 prospective pairs remain sealed. Missing original dispatch and issuance keep v0.1 and dependent discovery blocked. No changes to Day-0, the daily app, statistical authority, cash P&L or sizing.

| Output | Rows | SHA-256 |
|---|---:|---|
| [Date components and ordering](../reproduction/nhl-2026-12-04/count_market_dates_days.csv) | 130 | 88cb135975d9cd46328459e0a4618c4dd8c7d4ebdac5cf0ce7b84a25c916c878 |
| [Full seasons and omitted weeks](../reproduction/nhl-2026-12-04/count_market_dates_scores.csv) | 85 | 5aac713bdea56f3b25c04259acf14f4df717f1f566aa074d5e34fdcc7b0afb85 |
| [Ranges and reversals](../reproduction/nhl-2026-12-04/count_market_dates_ranges.csv) | 24 | 3e16f47e2654234290cb4e1018e335570c61f768eb498441f6480e9a00581fd3 |

These commands passed from docs/research/reproduction/nhl-2026-12-04 with private sources. Eight focused tests preceded saving new tables. Independently checked the 239 output rows using the archived fair prices, population variance of errors and separate Over–Under enumeration.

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
python count_market_dates.py
python -m unittest test_count_market_dates -q
python count_market_dates.py --save
```

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py" -q` passed 990 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 4:47 a.m. Central.
