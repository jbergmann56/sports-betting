# What the home puck line selected in the historical moneyline comparison

December 31, 2026 · 1:45 a.m. Central · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80)

**All 68 games outside the home −1.5 comparison had an archived home +1.5 line.** The apparent coverage gap comes from the fixed contract definition. All 163 moneyline events had a two-sided puck line in the same Bovada response. Of the 95 home −1.5 teams, 94 were moneyline favorites. None of the 68 home +1.5 teams was a favorite.

The [earlier moneyline comparison](2026-12-31-nhl-ml-pair-coverage-results.md) found that the 36 remaining games accounted for the 2024–25 advantage. Those games included 34 home underdogs and two evenly priced teams. The corresponding 32 games the season before included 31 underdogs and one even matchup, yet all three models trailed the market there. These observations do not establish a persistent advantage or isolate the effect of the puck line from the strength of the teams.

## Home moneyline status at the selected capture

| Season | Home puck line | Games | Favorite | Even | Underdog | Linked groups |
|---|---|---:|---:|---:|---:|---:|
| 2023–24 | −1.5 | 41 | 41 | 0 | 0 | 8 |
| 2023–24 | +1.5 | 32 | 0 | 1 | 31 | 8 |
| 2024–25 | −1.5 | 54 | 53 | 0 | 1 | 8 |
| 2024–25 | +1.5 | 36 | 0 | 2 | 34 | 7 |

No other lines, failed timing or eligibility checks beyond the specified line mismatch, or missing puck-line records among the 163 events. The +1.5 observations remain excluded from the home −1.5 model evaluation. No alternate price was used.

The exception was Washington at Ottawa, January 16, 2025, game 2024020708. At 22:56:28 UTC, event 14582745 had Ottawa −108 and Washington −112 on moneyline market 373296853. Ottawa's normalized probability was 49.567%. Puck-line market 373296857 had Ottawa −1.5 at +235 and Washington +1.5 at −285. Checked both competitors, outcomes and price IDs against the compressed original response, SHA-256 ce2df5dd7d1d99c81d3bfab9da92f7329448a801a32621b48e44146f6101aa04. Preserved the actual signs and prices.

## How much could be compared at similar prices?

Divide the home implied probability by the sum of both implied probabilities. A home favorite exceeds 50%, an underdog is below 50%, and even means exactly equal probabilities after normalization. Compared exact fractions before rounding. The shared interval is the intersection of each group's observed minimum-to-maximum range. An exact match requires the same normalized value in both groups within the season.

| Season | Home −1.5 range | Home +1.5 range | Shared range | Games inside, −1.5 / +1.5 | Shared exact values |
|---|---:|---:|---:|---:|---:|
| 2023–24 | 50.433–77.312% | 28.737–50.000% | None | 0 / 0 | 0 |
| 2024–25 | 49.567–78.584% | 31.586–50.000% | 49.567–50.000% | 1 / 2 | 0 |

Only Ottawa and two evenly priced home teams, Vegas on October 9 and Edmonton on April 14, fall within the later shared interval. Matching on exact normalized moneyline prices yields no cross-group pairs in either season. The groups have too little overlap for a like-for-like comparison. This is a descriptive audit. No outcome-based filtering, model fitting, significance tests, causal claims, segment discovery, profit estimates or promotion.

## Evidence and reproduction

Followed the [fixed audit](2026-12-31-nhl-ml-pair-coverage-results.md#next-coverage-audit), SHA-256 7c1a3879c344b46adce801fc16e792d4ff0b691de73c9e93d21cb42d69141dff. Reopened [Cleanup NHL Dataset Modeling](https://chatgpt.com/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94), [Continue NHL Model Progress](https://chatgpt.com/c/6ac676b4-1c2c-83e9-a231-0e371361862f) and [archived NHL Model](https://chatgpt.com/c/6ada20ea-b618-83ea-8368-8467abee1f54). Applied the [original source audit](2026-12-29-nhl-original-training-sources.md). Retained V3 physical-game roles and kept six-book ML repairs, wagers, subsequent recalibrations and V14 aggregate evidence separate.

The original 2023–24 development sample spans November 28, 2023 to June 15, 2024. The inspected holdout_2025 spans October 4, 2024 to June 4, 2025. Both include playoffs. The anchor fit and calibration ended in 2023 and 2024 respectively. [Prior and Update](2026-12-29-nhl-anchor-season-protocol.md) use the preceding season alone or scaled to 100 games with current outcomes at least seven days old. Five annual fits and 18 original checks reproduced within 5.10e−11. No new score or change to these releases. Original model issuance remains unverified. The native prospective holdout stays sealed.

From 792 archived market records kept the 654 selected records for the eligibility join, excluding 96 additional and 42 previous editions. The frozen 326 contracts cover 174 games, 11 without a qualifying ML. Used the 163 ML game IDs and matched by event, ordered teams, date, start, capture, response, bookmaker start and provenance. Capture precedes both cutoffs. Only the selected main-game quote counts. The full replay and a separate direct check against 27 original bookmaker responses verified 652 sides including both price and outcome IDs, odds and handicaps. The separate check recomputed favorites and support from implied probabilities and matched the exact-fraction calculation. Group counts are descriptive. Groups can contribute to both rows in one season.

[Commands and watch receipts](2026-12-29-nhl-prospective-watch.md#december-31-puck-line-orientation). SHA-256 uses LF for repository text.

- [Season estimates](../reproduction/nhl-2026-12-04/anchor_season_games.csv) d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d
- [Contracts](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419
- [Selected and alternate editions](../reproduction/nhl-2026-12-04/edition_market_pairs.csv) c01d044e0fd7a91fc0f2ea065faea65f1b85bf35bd840b3ddb80929848b227fb
- [Audit](../reproduction/nhl-2026-12-04/ml_line_orientation.py) e8d167a4b901420ec08e74de11891820699972bc5774ef28cbb0a8f98e25fa1b
- [Status counts](../reproduction/nhl-2026-12-04/ml_line_orientation.csv) 4e4361df5da4943057314409ff4db143b7701cbf0dce4405970c7f1468c12f8a
- [Price overlap](../reproduction/nhl-2026-12-04/ml_price_overlap.csv) d0bd442880d24b86ead2f185c3766f10dcd9befe6dfb2f9caa704eb720ccfaef

## Next calibration check

Keep all 163 ML games and both signed groups fixed. For each season and existing group, compare average home win forecasts with observed rates for Anchor, Prior, Update and the normalized market. Decompose the model minus market Brier gap into the squared mean error difference and the centered error variance difference. Show the prediction variance and forecast-outcome covariance contributions separately. Verify the identities in the full sample and after each linked calendar group removal. Report all results without pooling seasons or interpreting the groups as new segments. No fitting, price substitution or promotion.
