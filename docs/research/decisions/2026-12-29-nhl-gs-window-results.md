# Grand Salami margins with one or two prior seasons

December 29, 2026 · Started 10:18:49 a.m. Central · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting at d2cdbaf5cb736dee0a7026c39a0e1660b24fd1d6 · main a49a4a255f3df1a775e8b55cc466081980d8decd

**Keep V13 and Day-0 unchanged.** Two years had lower average error on all three scores in 2022–23 and 2023–24. One year had lower average error on all three in 2024–25. None of nine adjusted comparisons established a reliable difference. The earlier gains from grouping by market strength do not establish that a shorter history helps. The smallest adjusted p-value was .3382.

## What was held fixed

Followed the [committed design](2026-12-29-nhl-gs-window-protocol.md), SHA-256 2c763015bf5a0c0a46f1dbd260e94702434e634ba51d02ba74b70d537de09325. Revisited [Gambling cleanup and progress, and the archived NHL Model](2026-12-29-nhl-original-training-sources.md). Kept the original V3/V13 data editions and validation roles. Reproduced the [previous one-year ledger](2026-12-29-nhl-gs-earlier-results.md) first, SHA-256 2e692de7134966c0cccd49e4d428238ca3f80d41a07ebc290ce61594328e7a2f. The last two-year fit exactly matched reconstructed V13 arrays, all 178 date distributions' summary scores and all 712 stored spread probabilities at ledger precision. Verified every aggregate distribution independently with integer weights.

NHL-GS-MARGIN-1Y-v1 and NHL-GS-MARGIN-2Y-v1 use the same five market groups, 100 pooled observations of shrinkage, margin support and independent convolution. Only the previous-season window changes. All fits use preceding development seasons with equal game weights. Evaluate only complete dates. Early data mix workbook observations, unspecified closing prices and one direct selection. The shortened 2020–21 season enters only the first two-year fit. Later data rely on multi-book SportsbookReview selections including opening fallbacks. The six earlier Seattle normalizations enter applicable training sets. Preserve the earlier Toronto orientation flag and the seven boundary cases. Simultaneous pregame availability remains unverified.

| Evaluation | Training cutoff | One / two years, games | Dates | Games | Ties | Missing ML excludes |
|---|---|---:|---:|---:|---:|---|
| 2022–23 | May 1, 2022 | 1,312 / 2,178 | 177 | 1,299 | 13 | Dec 17, 2022 |
| 2023–24 | Apr 14, 2023 | 1,311 / 2,623 | 181 | 1,300 | 7 | Jan 18 and Mar 29, 2024 |
| 2024–25 | Apr 18, 2024 | 1,310 / 2,621 | 178 | 1,312 | 9 | None |

A total of 536 dates and 3,911 distinct regular games. Each season uses 28 Monday-based weeks with equal date weights. This is historical research on previously examined data, including the original 2024–25 holdout. No sealed prospective sample entered the comparison.

## Paired loss differences

Negative favors one year. Intervals are pointwise 95% paired week-cluster t intervals. Holm adjustment covers all nine tests. The spread score averages the four predeclared home handicaps. Only conditional home log loss excludes tied dates.

| Season | Metric | One year | Two years | Difference [95% interval] | Adjusted p |
|---|---|---:|---:|---|---:|
| 2022–23 | Margin ranked probability | 3.37710 | 3.37455 | .00255 [−.01660, .02170] | 1 |
| | Spread Brier | .18561 | .18540 | .00021 [−.00099, .00141] | 1 |
| | Home log loss | .64876 | .64841 | .00034 [−.00524, .00592] | 1 |
| 2023–24 | Margin ranked probability | 3.68102 | 3.65874 | .02227 [−.00258, .04713] | .6160 |
| | Spread Brier | .19609 | .19455 | .00154 [.00009, .00298] | .3382 |
| | Home log loss | .64519 | .64284 | .00235 [−.00257, .00728] | 1 |
| 2024–25 | Margin ranked probability | 3.54455 | 3.57037 | −.02582 [−.07391, .02226] | 1 |
| | Spread Brier | .18681 | .18738 | −.00057 [−.00390, .00277] | 1 |
| | Home log loss | .63621 | .63887 | −.00266 [−.01386, .00854] | 1 |

The 2023–24 spread score has an unadjusted p-value of .0376. It does not survive the family correction. Removing one week at a time can reverse all three 2022–23 averages and the 2024–25 spread comparison. No 2023–24 average reverses under that check.

Exact price fractions reverse six individual date/score comparisons (two 2022–23 spread, one 2023–24 margin and three 2023–24 spread). Omitting the disputed Toronto training game separately reverses four (three 2022–23 margin and one 2022–23 log loss). Neither diagnostic changes the direction of any season average. No further tests or tuning.

[Fit dates and counts](../reproduction/nhl-2026-12-04/gs_window_fits.csv) · [Date ledger](../reproduction/nhl-2026-12-04/gs_window_dates.csv) · [Tests and omitted-week ranges](../reproduction/nhl-2026-12-04/gs_window_tests.csv) · [Sensitivity checks](../reproduction/nhl-2026-12-04/gs_window_diagnostics.csv)

## Other checks and decision

The [V11 audit](2026-12-29-nhl-v11-selection.md) verified that the historical 35-game comparison used complete files. A search of 452 registered files, dated exports, Drive names and chat deliveries did not establish the missing v0.1 rules, precedence or a provenance-complete historical quote cohort. Leave unchanged replay and dependent discovery blocked. [December 29 pregame check](2026-12-29-nhl-prospective-watch.md) retained all 11 pairs. Outcomes remain sealed. No market edge, promotion, P&L, tier, sizing or daily application change. Next [check the four older Grand Salami boards](2026-12-29-nhl-v11-gs-contract-protocol.md).

## Reproduction and verification

From [the research folder](../reproduction/nhl-2026-12-04/), run `python october_named_sources.py`, `python gs_earlier.py`, `python gs_window.py` and `python v11_selection.py`. The first window run stopped when the verifier looked for the four-spread Brier score in the original V13 date ledger. The later spread and one-year ledgers supply that score and its four components. Corrected the reference, leaving estimates unchanged. Both new scripts then ran twice with identical hashes. Nine focused tests passed with `python -m unittest test_gs_window -q`.

| Output | SHA-256 |
|---|---|
| Window tests | d2aea6d877431abae289b8d03331ed5f10e1670e5d64fcb2d53ac639c34817c2 |
| Window dates | 18bcec5e7bdece3a1303b0fa33472e87761b214d9053273fc03d78cc12b7aff5 |
| Individual snapshot coverage | 2d41a501099a4a544b69265cef85fb250cfbf6e01e57768e227a6fd9030c47f9 |
| Verified historical pairs | 870bbff751cfc3d426d1ff7befe58fa6f8d9413b3cd0170b43225d01f3db946e |

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 479 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Four earlier-market tests passed with `python -m unittest discover -s tests -p "*pre2023*.py" -q`. Verification completed at 10:29 a.m. Central.
