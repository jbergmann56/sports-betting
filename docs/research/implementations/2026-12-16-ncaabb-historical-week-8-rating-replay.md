# Historical current-rating replay across inferred weeks 7 and 8

December 16, 2026. The hypothesis was that the archived ridge calculation could recover genuinely updated ratings and the historical model-input transition in the 2025 master. The previous checkpoint reproduced the November 1, 2026 prior for all 365 teams and found prior carry-forward in 106 later board events.

## November archive coverage

Scanned all 19 NCAABB capture batches in the November 6–11 rolling archive, including repeated captures and unpriced events. In 669 event appearances (1,338 team-side appearances), 828 had both current-labelled and prior SRS; zero of those differed by more than 1e-9. The remaining 510 lacked a comparable pair. An earliest changed rating cannot be identified in this archive. These counts describe capture coverage, not independent games. Archive SHA-256 `a6ab7b0a36a0bedf6c55a769396034208b1fc98fe83edf4e6ced00b81effa9e1`, read-only SQLite member `55e8774b2c286df6d9f80c12b6afd81b2960ae8d37a63366df666a4868773577`.

## Historical replay method

Verified the external package and both source CSV digests against the November 1 V4 fixture manifest. The saved package ID is `libfile_9f19703d4d988191ab1d661129f15713`, SHA-256 `77d7637777806501e8bf47b62003e7d48864d85bf0a4cd63ee5e23287f2ac46a`. Source table `NCAABB/basketball_audit/v4/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv`, SHA-256 `9d2e77c0ebf2815c3a2b073f1959e1d5372b043e47c36c0b5793d111100bf179`. Used only identity, week, date, score and rating columns. No market, account, or settlement input.

From the 5,764 season-2025 D1-versus-D1 rows, selected every unique game with stored model_week 7 or 8, regardless of pricing or outcomes. For each target date, applied the original solve_season function in the package's prepare_and_score.py to games strictly earlier by game_date. Derived team priors only from those earlier rows, checking within-team consistency. The preceding season's 5,726 D1 games supplied the 72.62722668529514 per-team baseline. The ridge weight was 5. Compared both teams' SRS, offensive SRS and defensive allowance to saved pregame values, then separately compared saved model inputs to the historical prior in week 7 or the recomputed current rating in week 8. Absolute tolerance 1e-9. Verified each target's as-of date and maximum included result date against the source table. Quotes and predictor execution were outside this input-only test.

| Stored week and dates (2025) | Unique games | Earlier games per daily solve | Current rating cells within tolerance | Largest absolute rating error | Routed inputs within tolerance | Current cells different from prior |
|---|---:|---:|---:|---:|---:|---:|
| 7, Jan 5–11 | 336 | 2,399–2,592 | 2,016/2,016 | 7.11e-15 | 2,016/2,016 | 2,016 |
| 8, Jan 12–18 | 345 | 2,735–2,933 | 2,070/2,070 | 7.11e-15 | 2,070/2,070 | 2,070 |

The maximum routed-input error was zero in week 7 and 7.11e-15 in week 8. Prior and current differed in every cell, so this comparison distinguishes the two input choices. All 681 labels are inferred and zero rows have original source week codes. Source snapshot and comparison columns come from the same reconstructed master. Game-date exclusion ensures that target-day games were excluded; final-score availability at the original feature-build time is unverified.

## Interpretation and next test

A7 historical reconstruction and A9 stored routing now have a positive boundary example. A6 original calendar assignment, A8 slopes, 2026–27 current ratings, quote timing, V4/V5 scoring parity beyond named cohorts, calibration, independent holdout, prospective returns and actual cash performance remain outside this evidence. Fixture release NCAABB_V4_PROD_THROUGH2025; archived comparison roles NCAABB_V4_THROUGH2025 and NCAABB_V5_PROSPECTIVE_SHADOW. No forecast was fit or scored. The November 1 replay receipt and the 94-game paired retrospective diagnostic remain separate.

Next test: stratify the pinned historical master by source_week_codes and model_week_source, identify directly observed codes on both sides of the boundary, and measure event-level agreement and missingness. Keep the season-2027 source-recovery gate open until dated results, original week, build time and the later pregame board can be linked. The NCAABB tests ran 40 cases, 38 passed and two pinned-environment cases skipped. Frozen history integrity passed with zero foreign-key errors.
