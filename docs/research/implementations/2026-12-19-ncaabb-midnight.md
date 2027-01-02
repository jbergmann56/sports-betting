# A7/A12 | December 19, 2026, 00:00 Chicago | Night of December 18

[Plan](2026-12-18-ncaabb-night-plan.md) unchanged. Main d9e9e5f, draft PR 78 at 509fff8. R1–R3 complete. [Previous checkpoint](2026-12-18-ncaabb-r3.md). Tested whether later archives meet the [independent chronology gate](../decisions/2026-12-14-ncaabb-independent-chronology-gate.md) and whether their pregame rating fields contain current-season updates. No outcomes joined.

## Scope

Call audit(folder) from scripts/research/ncaabb/december_chronology.py at repository root with a Path containing the [14 pinned saved exports](2026-12-19-ncaabb-midnight-pins.json). Selected December 3 inputs, December 5 replay, December 8 recovery and reconciliation bundles, eight December 8–15 JSON boards, December 15 and 18 candidate workbooks. This targeted sample does not exhaust all saved archives. Prior baseline tests/golden/fixtures/NCAABB_V4_20261101/expected/prior_2026_ratings.csv SHA-256 e1e3cc4dbef8a08b30154e0d68069df1a3ea9966854ecd9808e00889acb16efa, previously rebuilt 365 × 8. Rechecked source ZIP SHA-256 77d7637777806501e8bf47b62003e7d48864d85bf0a4cd63ee5e23287f2ac46a. The all-sport reporting rule already appears in docs/engineering-policy.md.

## Ratings

Use December 3 and 5 reference CSVs and eight JSON board arrays, including December 8 only once. Require V4/V5 contract IDs on JSON boards. Normalize numeric team IDs across text and numeric exports. Five repeated December 12 pairs in the December 11–12 and December 12 files have distinct board IDs but matching teams, UTC tips and pregame components within 1e-9. Keep one per date and ordered pair for feature coverage only. Do not select quotes from duplicates.

[396 board records, 391 distinct matchup keys](2026-12-19-ncaabb-midnight-boards.csv) on ten dates December 3–15. All report October 31 as-of and April 7 maximum rating result dates. Stored weeks 5–7, 126/220/45 games. Original source WEEK unconfirmed. Of 782 team slots, 781 mapped, one December 13 home ID and its ratings missing. SRS, offensive SRS and defensive allowance each match prior and pregame exactly within the exports. Against the fixture all 2,343 available values match at 1e-9, maximum absolute error 4.98535e-11. No populated slope among 782 slots. Consistent with early-season prior carry-forward. No test of week 8 current ratings, model ranking or score parity follows.

## Chronology

All 391 capture states unverified. 348 have scheduled UTC tips. December 15 candidate and JSON agree on 35/35 UTC strings by ID, which does not authenticate quote timing. December 18 candidate has 30 matchup rows and explicitly unverified quote timing. Excluded from rating counts because it does not provide the same feature board.

[Prediction run checks](2026-12-19-ncaabb-midnight-timing.csv). Match game ID and market 1:1, compare V4 selected probability against its V5 copy within 1e-9. V4_PRODUCTION_CANDIDATE and NCAABB_V5_PROSPECTIVE_FREEZE_2026. Use December 8 count reconciliation for unique totals. Rating recovery covers the same 42 game IDs and is a separate replay check.

| December batch | Games | Market rows | Primary shadow populated | Pre-tip score | At/after tip | Tip missing | Quote timestamp |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3 | 24 | 72 | 70 | 72 | 0 | 0 | 0 |
| 5 replay | 102 | 306 | 300 | 0 | 303 | 3 | 0 |
| 8 reconciled | 42 | 126 | 114 | 0 | 0 | 126 | 0 |
| Unique | 168 | 504 | 484 | 72 | 303 | 129 | 0 |

December 3 scores 13:19:25 UTC lack data cutoff. December 5 replay scored December 7 03:59:43 UTC. December 8 reconciliation scored December 9 00:47:23 UTC. For the latter two runs all 432 cutoff fields equal scoring time. The frozen V5 source assigns scored_at to both fields (legacy_models/ncaabb_v5/score_ncaabb_v5_shadow.py). They cannot independently verify feature build time. No qualifying events. Availability of a model row does not establish pre-tip provenance. No new error, calibration, return, prospective or cash estimates. Do not extend ML94 or change authorization.

## Verification and continuation

Both aggregate CSVs reproduced byte-for-byte. NCAABB discovery 38 passed, two external skips. Six research guard tests passed. Frozen audit integrity OK, zero foreign-key errors. Local research script SHA-256 3d2446465f84938b696cdc60b3b907e7a546bf125f747ada2bd4e778cc5aff6e. Boards 3ee00da01f4ab14ca294c776da2ea9017bcf2e20b4d19be0f0dbc8cee7ddbd3a. Timing 024f84cb76980fc9178410a45e750c80d45ffc268b2541d590e5d3b0632533e2.

A7/A12 December inventory complete for these files. Continue with November 11–30 saved original inputs, source-week and capture archives before grading, excluding previously inspected schedule-only evidence. Seek immutable as-of results, 28-day rating history, actual build times, native quote response or digest and pre-tip release predictions. If still blocked, test raw versus calibrated historical Total HGB rank discrimination within season and regime, separately from probability compression. No model or authorization changes.
