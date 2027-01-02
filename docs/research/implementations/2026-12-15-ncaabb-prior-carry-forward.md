# NCAABB prior-rating chronology and November 8–10 carry-forward

On December 15 we tested two hypotheses for the frozen November 1 V4 prior. First, the archived source calculation reproduces the 365-team fixture within an absolute tolerance of 1e-9. Second, the same prior appears in three subsequent early-season boards. Both checks passed. This supplies a reference for testing the first observed transition to distinct current-season ratings.

## Historical source and replay

Library ID `libfile_9f19703d4d988191ab1d661129f15713` identifies `GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip` (SHA-256 `77d7637777806501e8bf47b62003e7d48864d85bf0a4cd63ee5e23287f2ac46a`). The package and both input CSVs matched `tests/golden/fixtures/NCAABB_V4_20261101/MANIFEST.json`. In temporary storage we executed the original `NCAABB/nov01_v4_inputs/prepare_and_score.py` through its first CSV write, restoring the quote file timestamp to 2026-11-01 20:34:07.379540 UTC. This isolated rating calculation requires neither prices nor outcomes from the target boards. It uses the 2021–25 master, 2024/25 D1 data for the reconstructed prior and baseline, the archived ridge solver with prior weight 5, and the 2026 schedule.

Of 6,318 schedule rows, 18 failed final status, 548 additional finals lacked one or both conference IDs and zero remaining IDs were duplicates. All 5,752 included rows had complete scores and a completed flag. Season types 2 and 3 contributed 5,647 and 105 games. The schedule's UTC event times ran from 2025-11-03 13:00 to 2026-04-07 00:50. This establishes event-date coverage. The file supplies no timestamp for final-score publication or ingestion.

All 365 ordered unique team IDs, eight ordered columns and missing-value masks matched. Team ID, rating season, SRS, OSRS, defensive allowance and per-team baseline each had maximum numeric difference zero. Team and method each had zero text mismatches. The output and expected CSV had identical SHA-256 `e1e3cc4dbef8a08b30154e0d68069df1a3ea9966854ecd9808e00889acb16efa`. The 2025 self-check maximum error was 3.55e-15. This repeat used Python 3.12.16, pandas 2.2.3, NumPy 2.3.5 and SciPy 1.17.0. The historical full-wrapper run is recorded in [the preceding receipt](2026-12-14-ncaabb-prior-rating-reproduction.md). This run exercised only its rating stage.

## Later archived input comparison

`scripts/research/ncaabb/prior_carry_forward.py` pins the golden CSV, the rolling archive (SHA-256 `a6ab7b0a36a0bedf6c55a769396034208b1fc98fe83edf4e6ced00b81effa9e1`) and the deserialized read-only SQLite member (`55e8774b2c286df6d9f80c12b6afd81b2960ae8d37a63366df666a4868773577`). We used every NCAABB board event in the named capture, including unpriced events, joined team sides by numeric ID and compared SRS, OSRS and defensive allowance. No quote or result was required for membership. The fixture release is NCAABB_V4_PROD_THROUGH2025. The cohort archive identifies V4 as NCAABB_V4_THROUGH2025 and V5 as NCAABB_V5_PROSPECTIVE_SHADOW.

| Capture | Events | Team sides | Prior cells within 1e-9 | Maximum absolute difference | Pregame cells equal to saved prior |
|---|---:|---:|---:|---:|---:|
| NCAABB_20261108_133817Z_UPDATE | 16 | 32 | 96/96 | 7.11e-15 | 96/96 |
| NCAABB_20261109_203707Z_UPDATE | 34 | 68 | 204/204 | 7.11e-15 | 204/204 |
| NCAABB_20261110_132610Z_UPDATE | 56 | 112 | 336/336 | 3.55e-15 | 336/336 |

All 106 events record October 31 as the rating as-of date and April 7 as the maximum result date. Their week fields are explicitly inferred (16 week 1, 90 week 2). Across 212 team appearances the 28-day slope has zero observed values. All 636 fields labelled pregame equal their corresponding saved priors exactly. These records support prior carry-forward. They supply zero independently reconstructed current-season comparisons. The quote chain and original feature-build time remain unverified.

A7 prior reproduction is complete for this fixture. A6–A9 still require dated D1 result availability, an independent original WEEK source, actual current and lagged rating snapshots, and a boundary cohort with frozen predictions. Next, identify a dated board with distinct current ratings and its timestamped result history, ideally covering both sides of week 8. Freeze identities and cutoffs before comparison. This retrospective input diagnostic yields no predictive calibration, prospective error, return, actual cash or sizing evidence.

## Plan A checkpoint

| Work | Status and remaining evidence |
|---|---|
| A1–A2 historical inputs | Partial. November 10 boards recovered. November 15 original pregame snapshot outstanding. |
| A3–A5 replay and parity | Named November 10 captures only. Per capture 168 selected V4 keys and 326 V5 rows matched in the prior replay. |
| A6–A9 feature chronology | Original week pending, November 1 prior reproduced, current-season SRS and 28-day slopes pending. Boundary routing has regression evidence only. |
| A10 segment returns | Descriptive coverage only. Reconciled segment returns unavailable. |
| A11–A12 calibration and challengers | Earlier 94-game retrospective comparison only. V4/V5/no-vig market Brier 0.114996/0.115504/0.116283. Date sensitivity changes the sign of the V5–V4 comparison. Independent validation pending. |
| A13–A15 | V5.1 research ongoing. Kelly methodology pending and V5 Adjusted Kelly unavailable. Matched pre-tip T-Rank baseline outstanding. |
| A16–A17 | Promotion requires separate authorization. Publication partial on draft research PR 78. |

The canonical all-sport report standard is already in the engineering policy. The scheduled research instructions now link it explicitly. The targeted NCAABB suite ran 40 tests (38 passed, 2 external-environment skips). The frozen history audit passed integrity with zero foreign-key errors.
