# A8 season-end replay and missing reference dates

December 16, 2026. Reviewed main 56f331b and draft PR 78 at 2e84b76. The prior opening-window checkpoint specified this comparison. The archive supports the last D1 game date on or before t minus 28 days. This distinction changes 323 unmasked historical V4 slope gaps.

## Reproduction inputs

Library libfile_9f19703d4d988191ab1d661129f15713, GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip (77d7637777806501e8bf47b62003e7d48864d85bf0a4cd63ee5e23287f2ac46a). Checked package and both CSVs against tests/golden/fixtures/NCAABB_V4_20261101/MANIFEST.json. Source NCAABB/basketball_audit/v4/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv and prior extension NCAABB/nov01_v4_inputs/mbb_schedule_2026.csv.

Re-executed the rating portion of prepare_and_score.py in memory on Python 3.12.16. The 5,752 distinct final games with both conference identifiers from November 3, 2025 through April 6, 2026 reproduced expected/prior_2026_ratings.csv (e1e3cc4dbef8a08b30154e0d68069df1a3ea9966854ecd9808e00889acb16efa). All 365 rows and eight ordered columns were byte-identical. Six numeric columns had maximum error zero at 1e-9 and both strings matched. This reconfirms the November 1 prior only.

## Held comparison and coverage

Call scripts/research/ncaabb/late_slope.py compare(package, manifest) with Paths. Script SHA-256 9064837bf58717523e01ea376bd30ef289ab5dc91e6da69f0a176acccf8f77d8. Both sides of every D1 versus D1 game from day 43 through season end, counting opening day as day 1. No market or outcome selection. Replayed opening_slope.verify_windows separately. The 681 previously examined January games overlap this late sample.

| Inclusive dates | Games | Games with no D1 play at t−28 | Last-date slope matches |
|---|---:|---:|---:|
| 2021-01-06 to 2021-04-05 | 2665 | 29 | 5330 |
| 2021-12-21 to 2022-04-04 | 3698 | 39 | 7396 |
| 2022-12-19 to 2023-04-03 | 3863 | 163 | 7726 |
| 2023-12-18 to 2024-04-08 | 3993 | 47 | 7986 |
| 2024-12-16 to 2025-04-07 | 4033 | 74 | 8066 |

Solve the margin graph with prior weight five using games strictly before each endpoint. Use stored team priors for absent teams. Subtract the lagged rating from current. Compare the exact calendar endpoint against the latest league-wide D1 play date at or before that endpoint, excluding games on that play date too. The stored reference agreed with the latter on all 18,252 games. All current ratings and 36,504 last-date slopes matched at 1e-9, maximum error 1.07e-14 rounded for each.

| Actual lag | Games | Exact calendar slope matches | Last-date matches | V4 unmasked gaps changed by exact calendar |
|---|---:|---:|---:|---:|
| 28 | 17900 | 35800 | 35800 | 0 / 12532 |
| 29 | 307 | 1 | 614 | 278 / 278 |
| 30 | 45 | 0 | 90 | 45 / 45 |

Nine target dates distinguish the rules. Maximum calendar error 2.857453 SRS points. Frozen NCAABB_V4_PROD_THROUGH2025 feature_table in projection mode uses stored model_early_season to mask away minus home. All 29 affected January 21, 2021 games were masked. Maximum exposed gap change 1.363536 on January 21, 2023. This measures feature sensitivity only. No quotes, predictions or wager data entered the comparison.

Across both windows all 26,627 D1 games are covered, with 40,822 populated slope cells and 12,432 blanks. The same archive supplies inputs and targets. Nine clustered dates and inferred week flags limit generalization. No independent 2026–27 timing, predictive calibration, out-of-sample accuracy, returns or cash evidence. Historical A8 arithmetic passes on this master. Next audit the November 8–10 current-season input chain for final-score availability before feature build and quote capture, including missing timestamps and schedule coverage. Keep live A7/A8 open.

Validation included both replay checks, 38 passing NCAABB tests, two external-environment skips and frozen audit integrity OK with zero foreign-key errors. No changes to release authority.
