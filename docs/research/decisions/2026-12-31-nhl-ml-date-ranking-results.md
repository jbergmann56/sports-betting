# How often did the models rank same-day home winners above home losers?

December 31, 2026 · 3:15 a.m. Central · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80)

**Bovada ranked the teams more accurately across the full moneyline sample in both seasons.** In 2023–24 the original model ranked 72 of 129 comparisons correctly. Bovada earned 87 points including half credit on four ties. In 2024–25 the scores were 110 and 114 out of 178. Giving each eligible date equal weight kept the market ahead both seasons.

[The previous analysis](2026-12-31-nhl-ml-brier-dates-results.md) found lower same-date squared error for the model in 2024–25. A model can miss the order of two teams by a small margin while making fewer large probability errors. This comparison measures order only. The two recalibrations shift the original log odds by a common amount on each date, so all three forecasts give identical rankings. Verified identical daily, summary and omission scores. They count as one ranking result.

## How much the choice of dates matters

- **Home +1.5 in 2024–25.** The model led 17 to 12½ over 28 comparisons. The advantage fell from 16.07 percentage points per pair to 7.41 points per date. Only 32 of 36 games across nine dates contributed. December 12 and 14 supplied ten comparisons and three of the 4½ points of advantage.
- Removing the calendar group beginning December 9, 2024 left 18 comparisons on seven dates. The model still led by 8.33 points per pair but trailed by 1.19 points per date. Across all seven effective removals the pair advantage ranged from 8.33 to 21.15 points. The date advantage ranged from −1.19 to +14.58.
- **Home +1.5 in 2023–24.** Only four dates contributed. The model trailed by 15.52 points per pair and 15.14 per date. It trailed under both weighting rules in every effective removal.
- **Home −1.5.** Bovada led in both seasons by either measure. Across all later moneylines the pair gap ranged from −4.28 to +0.34 points after removing one group at a time.

## Coverage and ranking scores

| Season | Home line | Games | Used | Dates used | Dates excluded | Pairs | Model per pair % | Bovada per pair % | Model per date % | Bovada per date % | Pair leads | Date leads |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2023-24 | all | 73 | 63 | 7 | 7 | 129 | 55.81 | 67.44 | 52.95 | 77.72 | 0/6 | 0/6 |
| 2023-24 | -1.5 | 41 | 25 | 5 | 5 | 28 | 42.86 | 51.79 | 34.00 | 59.56 | 1/5 | 0/5 |
| 2023-24 | +1.5 | 32 | 23 | 4 | 7 | 29 | 37.93 | 53.45 | 34.86 | 50.00 | 0/4 | 0/4 |
| 2024-25 | all | 90 | 87 | 13 | 3 | 178 | 61.80 | 64.04 | 53.55 | 55.61 | 1/7 | 1/7 |
| 2024-25 | -1.5 | 54 | 44 | 9 | 5 | 72 | 56.94 | 67.36 | 57.04 | 71.59 | 0/6 | 0/6 |
| 2024-25 | +1.5 | 36 | 32 | 9 | 3 | 28 | 60.71 | 44.64 | 45.37 | 37.96 | 7/7 | 6/7 |

Applied the [locked protocol](2026-12-31-nhl-ml-brier-dates-results.md#next-ranking-check), SHA-256 0ee0047df9727556e423bbd4439ed754d27a5d659d19745cdab9a632f4f2fba6. Each pair compares two different games on the same official date. Award one point for a higher home win probability on the actual home winner and half for a tie. Higher is better. Average over pairs, then separately average daily proportions over eligible dates. Dates with only one outcome have no score. The full sample includes comparisons across the two line groups as well as within them. Lines identify samples only.

The last two columns count model leads after omitting one linked calendar group, among removals that change the pair count. Weeks linked by date, response or capture day stay together. All 162 removals are retained, including unchanged ones. No entire comparison was empty. Reuse of games and dates makes these pairs dependent. Sensitivity ranges do not have confidence levels. No hypotheses tested or selected across the overlapping samples. Both historical seasons have already been inspected. No new segment, promotion, sizing or cash inference.

## Evidence and chronology

Reopened [Cleanup NHL Dataset Modeling](https://chatgpt.com/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94), [Continue NHL Model Progress](https://chatgpt.com/c/6ac676b4-1c2c-83e9-a231-0e371361862f) and [archived NHL Model](https://chatgpt.com/c/6ada20ea-b618-83ea-8368-8467abee1f54). Used the [original training audit](2026-12-29-nhl-original-training-sources.md) and recovered NHL-ML-DIRECT-V3-2026-10-07 game master for physical identities, historical results and cohort roles. Kept six-book repairs, wagers, V14 aggregate claims and later model rebuilds separate.

The 2023–24 development cohort spans November 28, 2023 to June 15, 2024. The inspected holdout_2025 spans October 4, 2024 to June 4, 2025. Original Anchor_probability used base fits and calibration through the seasons ending 2023 and 2024 respectively. [NHL-ANCHOR-PRIOR-v1 and NHL-ANCHOR-UPDATE-v1](2026-12-29-nhl-anchor-season-protocol.md) were historical intercept recalibrations. Prior used the preceding full season. Update weighted that season as 100 games and added current outcomes at least seven days old. Replayed five annual fits and 18 original checks within 5.10e−11. Only the archived verification replay reran fits. No new forecast or prospective outcome entered this analysis.

Of 174 games with 326 verified contracts, the same 163 had eligible moneylines. Confirmed 95 home −1.5 and 68 home +1.5 events. Normalized both original Bovada prices from one pregame response by their implied probability sum. Capture preceded both cutoffs. Original model issuance remains unverified. No price substitutions. Reproduced prior season-level scores and daily denominators. Independently calculated the rank sum of home winners with average ranks for ties, subtracting the minimum possible rank sum. Used exact fractions from original American odds and signed lines from matching response and event IDs. Verified all 18 summaries, 162 group omissions and 231 date records, with score differences below 1e−12.

[Commands and watch evidence](2026-12-29-nhl-prospective-watch.md#december-31-moneyline-ranking). [Original verifier](../reproduction/nhl-2026-12-04/kelly_contract_check.py) pins the master CSV and original model package. Repository SHA-256 values use LF.

- [Season forecasts](../reproduction/nhl-2026-12-04/anchor_season_games.csv) d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d
- [Archived contract rows](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419
- [Original scores](../reproduction/nhl-2026-12-04/anchor_market_summary.csv) 0171c6d02940e52b9850235f5dbe2137d0a0e2851df7237b4985feb16f270f78
- [Prior calculation](../reproduction/nhl-2026-12-04/ml_brier_parts.py) 26fb4a540cbd49a07f5d4f42eafccdcb8583a04e98a58c529b2b2c982a12a01a
- [Prior summary](../reproduction/nhl-2026-12-04/ml_brier_parts.csv) 8fa232299b2ffe041b50b1de50a96f47f49970486be937c070c58a8a2e38c7d2
- [Prior calendar omissions](../reproduction/nhl-2026-12-04/ml_brier_parts_blocks.csv) ad9bb3654203b932d70a650d77cea20557641709741d7a78335644f474c4fa70
- [Date calculation](../reproduction/nhl-2026-12-04/ml_brier_dates.py) 5ccd6fda9fce03c68e2adabb5efece605ce458911c059726131a5d0b2be04d7d
- [Date summary](../reproduction/nhl-2026-12-04/ml_brier_dates.csv) 3e3fe48f4254a7202e3b228d73529c776efe396862b520f09d652092e86109cc
- [Date omissions](../reproduction/nhl-2026-12-04/ml_brier_dates_blocks.csv) 63ec98452b4a18e27f115eaee4a9cf983627dcaae3d56fc53676e3a2086f7dcd
- [Ranking calculation](../reproduction/nhl-2026-12-04/ml_date_ranking.py) 1d0f0ff27400f0e174dc565315e00ada60d8724c5a930e504924c9612479419b
- [Ranking summary](../reproduction/nhl-2026-12-04/ml_date_ranking.csv) 845f7f5f8f38ed323eec2af36c5f715c2f8d80146990ea3ac6d58b4029061f6e
- [Ranking omissions](../reproduction/nhl-2026-12-04/ml_date_ranking_blocks.csv) 7d99c74dff01ce5d47d7ae8afc14aaf0c61f9e9c9c7b44e1bb7c3091629debc2
- [Daily counts and exclusions](../reproduction/nhl-2026-12-04/ml_date_ranking_days.csv) 8f2fa81a9deea1dfcf44886651213584a9c96fae5abb6e53700cc8c7bd8b9151

## Next coverage comparison

Measure whether the archived moneyline dates represent the full historical schedule. Use only the frozen Anchor home win estimates on the 1,400 and 1,398 season games. Apply the identical pair and date scoring separately for each season to all games, all games on dates with any verified moneyline, all games on other dates and the original verified games. Reconcile the last group to this table. Report contributing and excluded dates and games. Keep whole official weeks together for leave-one-week sensitivity. No invented prices, comparisons against missing market data, refitting, new segments, hypothesis tests or promotion.
