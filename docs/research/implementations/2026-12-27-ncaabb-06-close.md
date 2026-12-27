# NCAABB Plan A | December 26 research night | December 27, 2026, 06:00 Chicago

[Opening plan](2026-12-26-ncaabb-night-plan.md) priority 4, closing extension M4f [specified at 05:00](2026-12-27-ncaabb-05.md). Matched all 43 overnight files through 05:00 plus scope and all-sports reporting policy to [draft PR 78](https://github.com/jbergmann56/sports-betting/pull/78) at fc234ff93558f6b7b31f05e3c54317c95bfe06fa. Both GitHub checks passed for each of the eight earlier analysis commits. Main b08f6ca9811f500228a399fe3df498320abe4e81 unchanged since opening.

## M4f | Does the current-phase decline survive standardizing both dispersions?

Yes. V4 spread forecasts varied more and tracked away covers less closely in 2023 than 2022 within comparable weeks and opposing price groups. All predeclared criteria passed. Both 2023 intervals include zero. No evidence here supports reversing forecasts, changing the week 8 switch or deploying a calibration adjustment.

[Estimates and intervals](2026-12-27-ncaabb-06-effects.csv) · [Week deletions](2026-12-27-ncaabb-06-omissions.csv) · [Centered sums](2026-12-27-ncaabb-06-weekly.csv) · [Analysis](../../../scripts/research/ncaabb/spread_current_correlation.py)

| Within-group correlation | 2022 [95%] | 2023 [95%] | Change [95%] | Deletion range |
|---|---:|---:|---:|---:|
| Observed | +.04951 [+.02646, +.07544] | −.00818 [−.03576, +.02168] | −.05769 [−.09523, −.02051] | −.06702 to −.04881 |
| Fixed | +.04947 [+.02545, +.07966] | −.01279 [−.04823, +.02119] | −.06226 [−.10920, −.02081] | −.07565 to −.05141 |

| Within-group quantity | 2022 | 2023 | Change [95%] |
|---|---:|---:|---:|
| Observed forecast SD, percentage points | 2.676 | 4.206 | +1.530 [+1.264, +1.687] |
| Fixed forecast SD, percentage points | 2.683 | 4.167 | +1.484 [+1.205, +1.646] |
| Observed outcome SD | .49712 | .49673 | −.00039 [−.00237, +.00217] |
| Fixed outcome SD | .49750 | .49294 | −.00456 [−.00866, −.00108] |
| Observed covariance | +.000659 | −.000171 | −.000829 [−.001474, −.000135] |
| Fixed covariance | +.000660 | −.000263 | −.000923 [−.001727, −.000154] |

Within-group forecast SD rose 57.2% observed and 55.3% fixed. Minus twice covariance reproduces M4e's within-group increase of .001659 and .001846 Brier points respectively. Midpoint shrinkage to (V4 + .5)/2 preserves correlation since both forecast SD and covariance halve. Constant 50% has undefined correlation. Earlier observed current-phase Brier (lower is better) moved from .249093 to .252610 for V4, .249355 to .250824 at the midpoint and stayed .250000 at 50%.

## Sample and method

[Source pins](2026-12-20-ncaabb-00.md). NCAABB_V4_COMPLETE_PACKAGE.zip, libfile_a9f877c956448191bfbfdf9cfe17724b, SHA-256 e02a0a4a128fd6879e549fff292f7f115da28194ae7c3ba0312a429d23a6924c. Sources training_cache/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv, training_cache/SPREAD_CORE_OUT_OF_FOLD.csv, NCAABB_V4_WALK_FORWARD_PREDICTIONS.csv and NCAABB_V4_WALK_FORWARD_SCORING.csv. NCAABB_V4_PROD_THROUGH2025 Segment_Rule walk-forward predictions fitted before each evaluated season with earlier court and Beta(25,25) segment history. Prior ratings below stored week 8, current pregame SRS thereafter including 90–93. Current-phase snapshot season matches game season and latest rating result date precedes game day. Opposing quotes matched by book and snapshot across 11 books, 21–79,500 seconds before scheduled tip, median 300. Original receipt, feature-build and result-availability times unverified.

[Coverage](2026-12-27-ncaabb-03-coverage.csv). Of 29,008 games, 24,714 passed the D1 safe-week pregame spread screen. Removed 2,017 initial, 1,104 partial history, 396 pushes and 10,964 unpaired 2024–25 decisions. Of 10,233 paired games, exclude 548 opening-week games including 226 missing latest result dates, then 3,884 prior-phase games. No imputation. The 5,801 current-phase games are a subset of earlier analyses. Never sum these sample sizes.

| Dates | Games | Dates played | Away covers | Equal / unequal prices | Observed / inferred week codes |
|---|---:|---:|---:|---:|---:|
| Jan 9–Apr 4, 2022 | 2,829 | 83 | 1,472 | 1,832 / 997 | 2,615 / 214 |
| Jan 8–Apr 3, 2023 | 2,972 | 81 | 1,454 | 2,758 / 214 | 0 / 2,972 |

Center away-cover probabilities and binary outcomes within each Monday–Sunday week and equal/unequal opposing American price category. Pool centered moments before dividing covariance by both pooled SDs. Of 84 cells, 28 fall in prior-only weeks, three are otherwise empty, four singletons contribute zero centered sums and 49 have multiple games. Observed weights count each game equally. Fixed shares use 8,000/10,233 equal and 2,233/10,233 unequal. Draw 21 weeks with replacement per season 10,000 times, seed 27052025, paired across measures and mixes and independent by season. Percentile limits use direct 2023 minus 2022 differences. Both mixes had positive pooled variances, full bootstrap support, negative upper 95% change limits and 42 negative deletions. Only 28 deletions remove current games. The 14 prior-only deletions leave the point estimates unchanged.

These are retrospective analyses of previously inspected walk-forward forecasts. Only two paired seasons, multiple comparisons, team recurrence, serial dependence, inferred week codes and 214 unequal-price games in 2023 limit inference. Calendar and price controls do not resolve all changes in teams, opponents and book coverage. No causal attribution, independent new holdout, prospective validation, V5 comparison, cash P&L, ROI or Kelly evidence.

## Verification

From root use python -B with OPENBLAS_NUM_THREADS=1 and PYTHONPATH=legacy_models/ncaabb_v4. Call scripts.research.ncaabb.spread_current_correlation.analyze() and serialize effects, omissions, weekly with to_csv(index=False). M4d files reproduced byte for byte from verified archived games, M4e files reproduced from M4d, and two M4f passes matched exactly. Reconciled minus twice covariance to M4e within 1e-12 for all points, draws and deletions. Direct game-level centering and weighting independently matched all draws, levels, limits and omissions within 1e-12. Synthetic perfect, zero and reversed cases passed. Rejected zero variances, invalid correlations and missing price support. Local NCAABB tests 38 passed, two skipped for GOLDEN_EXTERNAL_DIR and pinned environment. Six path tests passed. Integrity audit OK with zero foreign-key errors.

SHA-256

- Script c82fe4746056977d3fd42e75139719c57bf9e1655987ec685a4ebb6e4f61146d
- Effects bb71e23609a67f4f9f3f108ce89e3063b8391270e805cf2cc75aa777d73a859e
- Omissions 36818930ef834f7d828ba24c1cc196be1006ec4898abfc797dd60056787505a6
- Weekly 3effdd70ad51f39c5fabfb765a75be249b5cfac13565d3493335874d28920b58

## Overnight summary

All nine December 26 slots have research checkpoints. No missing or unresolved failed runs identified. At opening a synthetic reversal check needed the two omission blocks swapped and was corrected and rerun. The M4a and M4c hypotheses missed their thresholds. These are completed tests. Count each result once.

1. A7/A12 partial, A9-S3 blocked. Confirmed GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip via libfile_9f19703d4d988191ab1d661129f15713 and checked archive and three member hashes and prior bytes against the fixture. The [December 14 offline replay](2026-12-14-ncaabb-prior-rating-reproduction.md) already matched 365 teams × 8 columns at 1e-9 with zero maximum error. No new relevant saved title or main change at close. Still need original week assignments and eligibility, timed results, 28-day histories, independently timestamped builds and linked forecasts and pre-tip quotes for current SRS. Need matched pre-tip event and side spreads for 763 decisions December 22, 2025–January 10, 2026.
2. [22:00 M3y](2026-12-26-ncaabb-22.md) complete. Removing 226 uncertain dates reduced the observed Brier increase from .002638 to .002410 and fixed from .002730 to .002425. Both increases held, but the fixed within-group contribution spanned zero.
3. [23:00 M3z](2026-12-26-ncaabb-23.md) complete. Both opening days accounted for all exclusions. All 85 occupied groups retained support. Restoring weights on 10,007 games gave increases .002270 observed and .002279 fixed. Both within-group attribution intervals spanned zero.
4. [Midnight M4](2026-12-27-ncaabb-00.md) complete. All-phase correlation fell .03926 observed and .03919 fixed. [01:00 M4a](2026-12-27-ncaabb-01.md) restored changes −.03636 and −.03618 spanned zero. [02:00 M4b](2026-12-27-ncaabb-02.md) excluded both opening weeks, leaving 9,685 games. Changes −.04343 and −.04337 and Brier increases .002610 and .002627 met criteria. [03:00 M4c](2026-12-27-ncaabb-03.md) found observed current versus prior Brier increases .003517 versus .001167. The difference +.002350 [−.000663, +.005232] was inconclusive, and two draws had no early 2023 games. [04:00 M4d](2026-12-27-ncaabb-04.md) found 90.8% observed and 82.2% fixed of current-phase deterioration remained after removing squared bias. [05:00 M4e](2026-12-27-ncaabb-05.md) attributed 89.8% and 85.6% of covariance deterioration to within-group changes. 06:00 M4f confirmed the current-phase association decline with both dispersions standardized. The extensions were recorded in preceding checkpoints. No evidence supports changing frozen V4, V5 shadow or authorization.

Next check original A7/A12 and A9-S3 evidence first. If unchanged, prioritize a separate price-independent retrospective check of the current-phase finding across 2022–25. Verify archived pregame spreads, V4 probabilities, nonpush outcomes, rating chronology and week provenance before inclusion. Bridge the 2022–23 price-group analysis to calendar-week-only centering on the same 5,801 games before applying that common definition to eligible later years. Report coverage and gaps, test later years separately against 2022 using within-week correlations and Brier versus 50%. No price imputation, market parity, fresh holdout claim or refit.
