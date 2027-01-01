# Grand Salami accuracy by scheduled start time

**December 31, 2026 Central · Historical check of NHL-GS-MARGIN-2Y-v1**

Staggered dates accounted for **97.19% of the reduction in Brier error** against the fixed prior-season rate. They also made up **94.48% of all decisive dates**. Their large share explains much of their contribution. The schedule alone cannot tell us when any price became available.

Of 3,740 games on 507 decisive dates, 2,553 were scheduled after another game on the same slate. Only nine multi-game dates shared a single start. That small comparison group cannot establish the accuracy attainable with a complete set of prices before the first start.

## Breakdown

The outcome is a home aggregate win, conditional on a decisive result. The benchmark is the share of home wins on complete, decisive dates in the two preceding seasons. The pooled forecast uses the same game margin distribution for every game. The grouped forecast uses five away-win probability groups. Lower Brier error is better.

| Schedule | Dates | Games | Later games | Fixed | Grouped | Pooled | Contribution to total gain |
|---|---:|---:|---:|---:|---:|---:|---:|
| One game | 19 | 19 | 0 | 0.234965 | 0.230400 | 0.242275 | +0.000171 |
| Multiple games, one start | 9 | 22 | 0 | 0.307340 | 0.289978 | 0.296491 | +0.000308 |
| Staggered starts | 479 | 3,699 | 2,553 | 0.242123 | 0.224585 | 0.240564 | +0.016569 |
| All | 507 | 3,740 | 2,553 | 0.243013 | 0.225964 | 0.241621 | +0.017049 |

For each class, sum the fixed forecast’s squared errors minus the grouped forecast’s squared errors and divide by the total number of dates in the comparison. Contributions add to the overall gain before rounding. The gain **per date within the class** was 0.017538 on staggered dates and 0.017362 on simultaneous multi-game dates. The small number of simultaneous dates prevents a reliable comparison.

## Seasonal contributions

| Season | Single / simultaneous / staggered dates | Later games | Single | Simultaneous | Staggered | Total gain | Staggered contribution after omitting one week |
|---|---|---:|---:|---:|---:|---:|---|
| 2022–23 | 4 / 3 / 157 | 811 | +0.001259 | +0.001764 | +0.016487 | +0.019509 | +0.014269 to +0.019511 |
| 2023–24 | 6 / 4 / 164 | 872 | −0.001038 | −0.001456 | +0.020935 | +0.018440 | +0.019188 to +0.023275 |
| 2024–25 | 9 / 2 / 158 | 870 | +0.000361 | +0.000712 | +0.012155 | +0.013228 | +0.009704 to +0.014181 |

The staggered contribution stayed positive after each of 84 Monday-week omissions. In 2023–24 it exceeded the total because the other two classes lost ground. The weekly samples overlap, and the seasons share training games. The ranges measure sensitivity without an assigned confidence level. No model selection, parameter search or significance testing was performed.

## Method and limits

The [locked timing audit](2026-12-31-nhl-gs-prior-rate.md#next-timing-audit) has SHA-256 e3270fa6b1268fbd1dbb8cdbf10419af82315fc3f75764e455b581efa4c389cd. Retained the stored forecasts, fixed prior rates and all prior omissions. Each league date gets one vote, including when games cross UTC midnight. The first start is the earliest scheduled instant on that date. All games at that instant are counted as first. A later game is any game scheduled strictly afterward.

Reopened Gambling’s [Cleanup NHL Dataset Modeling](https://chatgpt.com/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94) and [Continue NHL Model Progress](https://chatgpt.com/c/6ac676b4-1c2c-83e9-a231-0e371361862f) plus the [archived NHL Model](https://chatgpt.com/c/6ada20ea-b618-83ea-8368-8467abee1f54). Followed the [source guide](2026-12-29-nhl-original-training-sources.md). Cleanup is the closest located title to NHL Data Clean. Kept the historical reconstruction separate from original V14 authority claims.

The [source replay](../reproduction/nhl-2026-12-04/gs_v13_margin.py) matched 3,936 regular-season games against 96 club schedule files, the October V13 master and direct V3 reconstruction. The NHL schedule sets the start, including the SportsbookReview disagreement on game 2022020949. Excluded three incomplete dates with 25 games and 29 complete tied dates. No postseason or current holdout outcomes entered. The [historical windows](2026-12-31-nhl-gs-prior-rate.md#chronology-and-exclusions) end May 1, 2022, April 14, 2023 and April 18, 2024 respectively. The first two seasons were development cohorts, the last a previously inspected holdout. No refitting.

Each of the three seasonal comparisons and all 84 weekly comparisons reproduced all three Brier scores and the grouped improvement to within 1e−12. A separate check sorted raw V13 scheduled times, matched every class and later-game count, and used the difference of squares identity to verify all nine seasonal and 252 weekly contributions. [Run report](2026-12-29-nhl-prospective-watch.md#december-31-staggered-starts-audit).

SportsbookReview closing observations and opening fallbacks do not establish a first-start snapshot. This historical study cannot measure look-ahead directly or establish aggregate Bovada returns. No change to authority, sizing or the daily app.

## Reproduction files

SHA-256 values use LF for repository text. The calculation pins the [507 forecasts](../reproduction/nhl-2026-12-04/gs_winner_calibration_days.csv), [season rates](../reproduction/nhl-2026-12-04/gs_prior_rate.csv) and [weekly references](../reproduction/nhl-2026-12-04/gs_prior_rate_weeks.csv).

- [Calculation](../reproduction/nhl-2026-12-04/gs_schedule_gain.py) f1f48af0308410780dcb66bbe25e9033118a0f50301d1b2d090a0ccb8b98b8f9
- [Fixtures](../reproduction/nhl-2026-12-04/test_gs_schedule_gain.py) d241be39f69e9c3a6e1eaa00bb4d71de63b79ecbed451b1337a68f0ea6aa2c56
- [Season comparisons](../reproduction/nhl-2026-12-04/gs_schedule_gain.csv) f0a231a24f28cab9b926f3e0154dda56111ebf40c125cbad966f527a7379bb3b
- [Daily ledger](../reproduction/nhl-2026-12-04/gs_schedule_gain_days.csv) 1244ca1809a82b8e9aae8aa2af9cbac1d97c0c33b68ced208aaa33ba580261f6
- [Weekly contributions](../reproduction/nhl-2026-12-04/gs_schedule_gain_weeks.csv) 20d40bdd678af7dd421aed241b86c0b21f43057dee92c6bd11ead7d7de803365

## Next sensitivity check

On the same 507 dates, retain grouping only for games sharing the earliest scheduled start. Use the frozen pooled margin distribution for every later game. Call this research-only sensitivity calculation NHL-GS-FIRST-START-2Y-v1. Keep both earlier training seasons, stored inputs, tie conditioning, reference forecasts and all 84 weekly omissions fixed. Verify exact agreement with grouping on all 28 dates without later games. Report changes in Brier and log loss by season against fully grouped, pooled and fixed forecasts. Use no new prices, thresholds or tuning. This quantifies sensitivity to later-game inputs. Even first-game prices lack verified simultaneous receipts.
