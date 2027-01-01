# Grand Salami winners against a prior-season home-win rate

**December 31, 2026 Central · Historical research · NHL-GS-MARGIN-2Y-v1**

On 507 decisive dates, the grouped model reduced Brier error by 7.02% relative to a fixed home-win rate calculated from the two preceding seasons. It also had lower log loss in every season. The pooled model had a smaller advantage overall and fell behind the fixed rate in 2023–24. Retain the grouped forecast for research. Simultaneous pregame input availability remains unverified.

## Results

The outcome is whether home teams scored more aggregate goals, conditional on a decisive date. Each date has equal weight. Bias is average prediction minus observed frequency in percentage points. Lower Brier and log loss are better.

| Evaluation | Prior decisive home wins | Prior rate | Observed | Bias, fixed | Bias, grouped | Bias, pooled |
|---|---:|---:|---:|---:|---:|---:|
| 2022–23 | 176 / 297 | 59.26% | 91 / 164 | +3.77 | +6.84 | +4.96 |
| 2023–24 | 193 / 344 | 56.10% | 100 / 174 | −1.37 | +0.85 | +1.05 |
| 2024–25 | 191 / 338 | 56.51% | 108 / 169 | −7.40 | −4.79 | −5.59 |
| All | | | 299 / 507 | −1.71 | +0.91 | +0.10 |

| Season | Fixed Brier | Grouped Brier | Pooled Brier | Fixed log loss | Grouped log loss | Pooled log loss |
|---|---:|---:|---:|---:|---:|---:|
| 2022–23 | 0.248411 | 0.228902 | 0.246995 | 0.690032 | 0.648413 | 0.687144 |
| 2023–24 | 0.244605 | 0.226164 | 0.245018 | 0.682321 | 0.642839 | 0.683276 |
| 2024–25 | 0.236135 | 0.222907 | 0.232907 | 0.665283 | 0.638873 | 0.658635 |
| All | 0.243013 | 0.225964 | 0.241621 | 0.679136 | 0.643320 | 0.676314 |

The pooled model tracked the overall home-win rate most closely. The grouped model made smaller errors across individual dates even when its seasonal mean was farther off, as in 2022–23. Its advantage was smallest in the previously inspected final season. The evidence does not support a common bias correction.

## Stability

Removed each of 28 Monday-based weeks once per evaluation season. Retained the same training rate and model forecasts. Values below are the ranges of model score minus fixed benchmark. Negative values favor the model.

| Season | Grouped Brier difference | Grouped log loss difference | Pooled Brier difference | Pooled log loss difference |
|---|---|---|---|---|
| 2022–23 | −0.02265 to −0.01741 | −0.04843 to −0.03677 | −0.00237 to −0.00078 | −0.00488 to −0.00154 |
| 2023–24 | −0.02140 to −0.01661 | −0.04583 to −0.03547 | −0.00094 to +0.00138 | −0.00184 to +0.00294 |
| 2024–25 | −0.01530 to −0.01082 | −0.03132 to −0.02144 | −0.00413 to −0.00222 | −0.00849 to −0.00457 |

Grouping beat the benchmark on both scores in 84 of 84 omissions. Pooling did so on each metric in only 5 of 28 omissions in 2023–24. Weekly samples and training windows overlap. The ranges measure sensitivity and carry no confidence level. No significance tests, parameter search or candidate selection.

## Chronology and exclusions

Followed the [previously specified comparison](2026-12-31-nhl-gs-winner-calibration.md#next-comparison), SHA-256 6255b13efb5640805c6ed0fff4dae1886403277b60d6f7fb96b5aa67381d8c87. Retained the stored edition of both model forecasts. The fixed benchmark takes one vote per complete, decisive training date. Exclude a whole date when any constituent game lacks an eligible moneyline. Ties do not enter the conditional denominator. The underlying game models retain their original eligible-game training windows.

| Evaluation role | Earlier regular seasons | Training cutoff | Prior ties / incomplete dates | Evaluation ties / incomplete dates |
|---|---|---|---:|---:|
| 2022–23 development | 2020–21 and 2021–22 | May 1, 2022 | 16 / 2 | 13 / 1 |
| 2023–24 development | 2021–22 and 2022–23 | Apr 14, 2023 | 22 / 1 | 7 / 2 |
| 2024–25 inspected holdout | 2022–23 and 2023–24 | Apr 18, 2024 | 20 / 3 | 9 / 0 |

Five dates lacked complete moneylines across the full history. January 13 and March 4, 2021 affected the first benchmark. December 17, 2022, January 18 and March 29, 2024 excluded 25 evaluation games. The last three dates also affect subsequent benchmarks. The [exclusion file](../reproduction/nhl-2026-12-04/gs_prior_rate_skipped.csv) records 96 omissions over 50 distinct dates, including ties and repeated roles. All 536 complete evaluation dates reconcile to 507 decisive dates and 29 ties.

The benchmark function receives only the two earlier seasons, checks development status and rejects dates beyond the cutoff. A separate raw-game aggregation verified every date classification, the numerators and denominators and all 87 benchmark score rows to 1e−12. Each grouped and pooled score matched the [previous calibration](2026-12-31-nhl-gs-winner-calibration.md) to the same tolerance.

## Evidence and limitations

Reopened [Cleanup NHL Dataset Modeling](https://chatgpt.com/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94), [Continue NHL Model Progress](https://chatgpt.com/c/6ac676b4-1c2c-83e9-a231-0e371361862f) and [archived NHL Model](https://chatgpt.com/c/6ada20ea-b618-83ea-8368-8467abee1f54). The first is the closest located title to NHL Data Clean. Followed the [source guide](2026-12-29-nhl-original-training-sources.md) and [historical replay](../reproduction/nhl-2026-12-04/gs_earlier.py). Verified the direct V3 package, V13 master, workbook and closing sources with the same six Seattle derivations, Toronto flag and seven grouping boundaries. The shortened first season remains included. Historical SportsbookReview selections include opening fallbacks. Some constituent games start later. Availability of all inputs at the first start remains unresolved.

The benchmark itself uses only past outcomes, with eligibility inherited from historical records. The comparison is a historical reconstruction on previously examined seasons. Original V14 authority, aggregate Bovada pricing and settlement, prospective calibration and cash profitability remain unverified. No promotion, sizing or application change.

SHA-256 values use LF for repository text. See the [run report](2026-12-29-nhl-prospective-watch.md#december-31-prior-season-winner-benchmark) for commands.

- NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12
- [Calculation](../reproduction/nhl-2026-12-04/gs_prior_rate.py) 9bcbcd8e72c7d26495e9e8368dc9edcdb03897a52e5b3167730eb3ecf65a3adf
- [Fixtures](../reproduction/nhl-2026-12-04/test_gs_prior_rate.py) cc7171bf926b49885e73064799710153492aefb772bd6203e66f6055eedbee86
- [Three seasons](../reproduction/nhl-2026-12-04/gs_prior_rate.csv) 6a622dca49b2f2f2c41b66e5b02acb2a2abaf32e422fcfc489a4b1ad4ea627f6
- [Weekly omissions](../reproduction/nhl-2026-12-04/gs_prior_rate_weeks.csv) 7e25d9f628a789c3a8762c6a6b17f0d7235cead6fbdddf3ef38764b03a26dedd
- [All date roles](../reproduction/nhl-2026-12-04/gs_prior_rate_dates.csv) 81eb57411e9989c789572a05facd8dd2bc27979235b587f1c13c831e2df1f8c8
- Exclusion file d43d3f4e2cd52b48202f450f96941076b20785217faed2364ce66c1026013c34

## Next timing audit

Keep the same three seasons, stored edition, 507 decisive dates and all three forecasts. Classify each date by one game, multiple games sharing one scheduled start, or staggered scheduled starts. Count dates and later-starting games and decompose the grouped Brier improvement over the fixed benchmark by class and season. Verify the weighted contributions add to each season’s gap. Repeat the existing weekly omissions without refitting. Treat scheduling as an exposure indicator only. Do not infer actual quote availability from scheduled start times.
