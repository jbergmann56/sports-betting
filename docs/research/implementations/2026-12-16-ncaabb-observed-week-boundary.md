# Source week coverage and the historical V4 input switch

December 16, 2026. The preceding 2025 replay reproduced the current ratings on 681 games assigned inferred weeks 7 and 8. This checkpoint asks whether any historical transition has recorded source week codes, and whether the calendar convention and stored V4 input agree there.

## Source and method

Inspected draft PR 78 at 99764ce and main at 56f331b. Rechecked saved package identity libfile_9f19703d4d988191ab1d661129f15713 and matched the package and both external CSVs to the November 1 fixture MANIFEST.json. The source is NCAABB/basketball_audit/v4/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv, SHA-256 9d2e77c0ebf2815c3a2b073f1959e1d5372b043e47c36c0b5793d111100bf179. Package SHA-256 77d7637777806501e8bf47b62003e7d48864d85bf0a4cd63ee5e23287f2ac46a.

Included all 26,627 distinct D1-versus-D1 game IDs (29,008 source rows, 2,381 excluded), November 25, 2020 through April 7, 2025. No outcome, market or account field was required. Treated a single numeric source_week_codes value as an observed label retained in the master. Multiple codes are ambiguous. Blank values supply no reference. First compared single codes with stored model_week. Separately calculated candidate weeks from game_date and season alone, anchoring week 2 to the Sunday after the fourth Thursday in November. Compared source code and candidate bidirectionally at the boundary: checked every candidate week-7/8 game and every singleton source 7/8 game, including possible games outside that date window. For singleton 7/8 rows compared stored model inputs against both prior and current pregame values for both teams' SRS, OSRS and defensive allowance. Absolute tolerance 1e-9. This examines frozen V4 fixture-family inputs retrospectively. No forecasts, result timestamps or quote cutoffs enter the test.

| Season | D1 games | Any source code, all weeks | Calendar candidate weeks 7/8 | Single source 7/8 in window | Exact date-rule matches |
|---|---:|---:|---:|---:|---:|
| 2021 | 3,947 | 1,324 | 532 | 0 | unavailable |
| 2022 | 5,475 | 5,138 | 573 | 566 | 566 |
| 2023 | 5,715 | 0 | 704 | 0 | unavailable |
| 2024 | 5,726 | 0 | 634 | 0 | unavailable |
| 2025 | 5,764 | 61 | 681 | 0 | unavailable |

Of 26,627 games, 6,511 have singleton codes and all agree with stored model_week. Twelve carry multiple codes and 20,104 lack codes. Stored week can derive from the recorded code, so this agreement measures consistency. Two multi-code rows outside the candidate window include a 7 or 8 alongside conflicting regimes and are excluded from singleton comparisons.

All 566 singleton source 7/8 games occurred within the correct candidate week in season 2022. January 2–8 contains 256 source 7s among 260 games. January 9–15 contains 310 source 8s among 313 games. Week 7 used the prior in 1,536/1,536 cells; week 8 used current in 1,860/1,860 cells. Maximum absolute routed-input difference was zero in each group. The alternative input differed by more than 1e-9 in every cell. These comparisons use stored current ratings and priors; the separate 2025 checkpoint reconstructed ratings from earlier games.

Coverage is 566/3,124 candidate-window games across five seasons. Season 2022 supplied the pattern for this calendar convention, so the date-rule comparison is in-sample. All 532 season-2021 calendar-window games instead have stored model_week 1, with no original source code there to adjudicate. A uniform calendar extrapolation would change the stored regime for the 269 candidate-week-8 games in that season. No calendar or release change is proposed.

## Decision and validation

A6 has source-coded boundary evidence for January 2022; cross-season assignment and the original November 2026 labels remain open. A9 gains a historical source-coded regime switch. A7 current-season reconstruction for 2026–27 and A8 lagged slopes still lack independent source chronology. Next inspect the 2021 source week/date sequence to determine what anchors its stored calendar and which dates the observed codes constrain. Keep ambiguous rows explicit and preserve the predeclared boundary rule. No predictive calibration, out-of-sample or prospective performance, EV, ROI, Kelly or cash metrics arise from this audit.

The targeted NCAABB suite ran 40 tests (38 passed, two pinned-environment cases skipped). Frozen-history integrity passed with zero foreign-key errors.
