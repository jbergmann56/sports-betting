# Season 2021 source-week chronology

The prior checkpoint identified 269 games in January 2021 whose stored rating regime would switch under the season-2022 calendar convention. This audit tests that convention against dated 2021 source codes and locates the boundary between observed and inferred week 1.

## Population and provenance

Read main scope rules at 56f331b and the draft PR 78 evidence at 70be509. Rechecked saved file libfile_9f19703d4d988191ab1d661129f15713, package SHA-256 77d7637777806501e8bf47b62003e7d48864d85bf0a4cd63ee5e23287f2ac46a and both external input hashes against tests/golden/fixtures/NCAABB_V4_20261101/MANIFEST.json. Used NCAABB/basketball_audit/v4/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv, SHA-256 9d2e77c0ebf2815c3a2b073f1959e1d5372b043e47c36c0b5793d111100bf179. Included every season-2021 D1-versus-D1 row, 3,947 unique game IDs from November 25, 2020 to April 5, 2021. Fields read were season, D1 flag, game ID, date, source codes and model week fields. No scores, prices or account records entered the comparison.

There are 1,322 single source codes, two ambiguous multi-code games and 2,623 games lacking a source code. Separate code 0 (one game) and codes 90–93 (257 games) from the ordinary-week comparison. Every singleton from 1 through 5 was eligible, irrespective of the calendar prediction. There were no singleton 6, 7 or 8 codes.

| Source code | Singleton games | Dates in 2021 | Stored games with that week |
|---|---:|---|---:|
| 1 | 226 | Jan 30–Feb 6 | 2,556 |
| 2 | 222 | Feb 7–13 | 274 |
| 3 | 144 | Feb 14–20 | 247 |
| 4 | 237 | Feb 21–27 | 313 |
| 5 | 235 | Feb 28–Mar 7 | 272 |

## Comparison

Applied the previously examined uniform calendar with week 2 on the Sunday after Thanksgiving (November 29, 2020). Calculate week as 2 plus the floor of elapsed days divided by seven. It matched zero of 1,064 singleton ordinary codes, putting every game in the current-rating regime (week 8 or later) when its observed code was early. This is an observed historical cross-season discrepancy, separate from the 269 January candidate-week-8 games with no reference codes. The first observed week 1 was January 30. Of 2,556 games stored as week 1, 2,186 predate that first observation. Their assignment lacks direct source-week corroboration.

Separately inferred the implied week-2 Sunday by rounding each observed date back to Sunday and subtracting seven days per week above 2. All 603 singleton week-2/3/4 games imply February 7, 2021. Applying that origin to week 5 gives 213/235 exact matches. All 22 exceptions occurred Sunday March 7: the calendar gives 6 while the source retained 5. Both codes remain early for V4 routing. This diagnostic uses historical labels already inspected, with no prospective performance claim. Sparse observations, the 22 exceptions and the 90-series codes limit extrapolation. The 2021 source sequence provides evidence against a uniform Thanksgiving-based rule; the cause of the source calendar is unknown.

## Decision and next task

A6 gains a season-specific dated reference for weeks 2–4 and an explicit week-5 exception. A9's January 2022 source-coded switch and A7's 365-team November 1 reproduction remain separate. No season-2027 source week, current SRS or slope is certified here. No V4 or V5 forecasts were scored. Original feature publication and quote timestamps were outside this date-level comparison. Predictive error, calibration, out-of-sample and prospective performance, cash return and sizing are unavailable.

Next advance A8 on the pinned historical master: identify the saved slope reference dates and documented definition, then reconstruct both rating endpoints from result dates strictly before each cutoff. Compare eligible team-side slopes and missingness at a fixed tolerance on the already named 2025 boundary cohort. Verify original observation timestamps separately before generalizing to November 2026.

Validation: 38 targeted NCAABB tests passed and two pinned-environment cases skipped. Frozen-history integrity passed with zero foreign-key errors. The standing detailed-report contract is present in the research job instructions.
