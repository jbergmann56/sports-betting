# NCAABB prior SRS fixture boundary — 2026-12-14

**Classification:** descriptive source inventory and research handoff; no model or wager change.

## Objective and hypothesis

Check whether a repository-pinned SRS source can advance A7 after the scorer-side contract was specified. Hypothesis: the November 1 golden fixture contains a reproducible prior-season SRS reference. It does, but it is not an independent current-season, 28-day slope, or November 8–10 pregame feature certification.

## Exact evidence and coverage

At current `main` `56f331ba9cfe32a5d6b62df8930c87606850c64f`, `tests/golden/fixtures/NCAABB_V4_20261101/MANIFEST.json` identifies frozen release `NCAABB_V4_PROD_THROUGH2025`, 13 November 1, 2026 games, 35 market rows, and `expected/prior_2026_ratings.csv` with 365 team rows. The CSV SHA-256 is `e1e3cc4dbef8a08b30154e0d68069df1a3ea9966854ecd9808e00889acb16efa`; the manifest specifies 61,041 bytes and a row/column comparison tolerance of 1e-9. Its columns are team ID/name, rating season, SRS, OSRS, defensive allowance, league baseline and method. Its method label states an original ridge graph with prior weight 5, reconstructed 2025 end-of-year prior.

The fixture wrapper `inputs/prepare_and_score.py` forms prior ratings from 2024–2026 historical games and checks one 2025 final-day pregame comparison with `max(errors)<1e-7`. The manifest identifies two **uncommitted** source files: cleaned 2021–2025 NCAABB master CSV SHA-256 `9d2e77c0ebf2815c3a2b073f1959e1d5372b043e47c36c0b5793d111100bf179` and SportsDataverse 2026 schedule CSV SHA-256 `4d3a8671fe8cfd2c4d4c2faaff4d70460afc4b55880e89d3d9bb8a4797639ac6`. The external source package is `GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip`, SHA-256 `77d7637777806501e8bf47b62003e7d48864d85bf0a4cd63ee5e23287f2ac46a`, also not committed. This run inspected the committed fixture and manifest; it did not execute the external-source rebuild or inspect private source contents.

## Interpretation and gate

The 365 rows are team prior references for a November 1 **golden replay**, not 365 independent game outcomes. A source search found no other NCAABB SRS/feature-named file beyond this fixture and the A7/A8 research contract. It does not establish the original November 8–10 feature-build cutoffs, source `WEEK`, current-season SRS values, 28-day slopes, native quote timestamps, or an untouched validation cohort. For the named November 10 physical population, original-week comparison remains 0/56, independent current-SRS comparison 0/56, and slope comparison 0/56. No new Brier, log loss, calibration, ROI, Kelly, prospective or actual cash metric is available.

Next safe task: obtain the two pinned external source files or source package through an authorized evidence channel, verify their SHA-256, and independently reproduce the 365 prior rows under the pinned environment. Keep that parity result separate from A7 current-season certification. Then locate dated November 8–10 snapshots and compare event-level SRS and chronology without overwriting historical evidence. V4 Champion and V5 Challenger roles and all authorizations remain frozen.
