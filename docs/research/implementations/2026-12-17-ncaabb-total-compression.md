# A11–12 V4 totals compression and moneyline orientation correction

December 17, 2026. Main 56f331b and draft PR 78 at 6c563c8. This supersedes the original ML94 ranking for interpretation. The original evidence remains intact.

## Reproduction

Use scripts/research/ncaabb/total_compression.py (SHA-256 f84add7081791c6d4b06edde1c6b679f2978bc175a8cd08b03b8e7b64b9fbb09) with legacy_models/ncaabb_v4 on PYTHONPATH. Iterate diagnose(root) and moneyline_sensitivity(root). Inputs are data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip, GAMBLING_ROLLING_SCORING_HISTORY.sqlite and exports/official_game_results.csv pinned by paired_ml_projection.py. Check scorer and model pins in tests/golden/fixtures/NCAABB_V4_20261101/MANIFEST.json. NCAABB_V4_PRODUCTION_CANDIDATE.joblib SHA-256 0f5f198fdc448755fd4dd0be48e32434097d14635aa9b868f093d1c402e4fd90, scikit-learn 1.8.0. No fitting.

Rechecked libfile_9f19703d4d988191ab1d661129f15713 and both source CSVs. The original prior calculation reproduced all 365 rows and eight columns byte-identically from 5,752 games, zero maximum numeric error and zero string mismatches. This does not certify 2026–27 current SRS.

## Where variation disappears

Fixed November 7 060842Z_TOTALS_FWD_SEED plus exploratory November 8 133817Z, 9 203707Z and 10 132610Z UPDATE captures, UTC 2026. All early-season D1 rows passing the frozen Total market mask had one V4_scored_markets.csv primary prediction. Normalize Under by complement. On November 9–10 another 90 V4-labelled rows from V5_opportunities.csv were opposite-side complements within 1e-9, excluded from denominators. No independent V5 totals forecast. Recorded pre-tip clocks are documented in the preceding count and coverage reports. Native quote and build provenance remain open.

| November | Games | Raw Over range | Calibrated Over range | Raw below half |
|---|---:|---|---|---:|
|7|34|0.489503–0.516506|0.508517–0.508548|3|
|8|16|0.466481–0.512228|0.508489–0.508543|1|
|9|34|0.496770–0.511563|0.508525–0.508543|6|
|10|56|0.466481–0.511563|0.508489–0.508543|6|

Only slope_gap missing (early mask). Each board had 12 varying columns after median imputation and indicator expansion from 17 to 19 columns. November 7 had 20 distinct totals and 34 offense sums. Raw population SD 0.004763411 fell to 0.000005620. The fitted logit intercept 0.0341189871 and slope 0.00117987366 reproduce calibration within 1e-12. All 140 routes selected HistGradientBoosting and matched saved probabilities within 1.12e-16. The calibrator explains the compression. Whether extreme shrinkage was justified by historical evidence remains unknown.

## Retrospective grading

November 7 lacks finals in this export. Match the remaining 106 by unique ESPN ID, date and team pair, requiring observation after tip. One reversed team order per day leaves sums unaffected. Exclude three pushes November 9. Over counts were 12/16, 12/31 and 24/56. Across 103 decisions, Brier / natural log loss for raw 0.250124 / 0.693396, final 0.250653 / 0.694452, constant half 0.250000 / 0.693147. No independent validation, cash or sizing inference.

## Correction to earlier moneyline interpretation

The preserved 2026-12-14-ncaabb-ml94-projection.csv (115384da3d54c99988ab1ba53c2308e8b999e2fc92c5edb7767afa4ee67fd5ed) uses result-away wins for board-away forecasts. ESPN 401920887 and 401909564 have reversed team order. November 8 reversal 401918053 was outside ML94. Align outcomes by board team IDs, changing 17 wins to 15. Hold the archived probabilities fixed.

| Brier | Original 94 | Team-aligned 94 | Exclude both 92 |
|---|---:|---:|---:|
|V4|0.114996|0.118968|0.113273|
|V5|0.115504|0.117313|0.112558|
|No-vig|0.116283|0.118146|0.113579|

The V4 edge reverses. Treat earlier outcome-dependent bins, log losses and date sensitivities as superseded pending recomputation. Three inspected dates cannot establish superiority. Next independently check selection and quote orientation for the two games and regenerate paired diagnostics as a separate corrected projection. Then trace the historical HGB calibration fit sample and slope stability. No promotion or authorization change.

Targeted tests 38 passed, two external environment skips. Frozen audit integrity OK with zero foreign-key errors.
