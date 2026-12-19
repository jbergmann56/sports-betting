# NBA eligibility reconciliation — December 12, 2026

Objective/hypothesis: determine whether recovered fold audit preserves V27 master population and eligibility. Baseline: exact verified original master, not inferred market eligibility. PR #60 inspected at d6607d5386c027dbb3f2ce677024493f2e4bbe62 before append.

Inputs (private): NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv SHA256 f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485; NBA_V27_1_FOLD_POPULATION_AUDIT.csv SHA256 2362ea0f5d692c44cc9c9971acf501c4dac2590d9ad5c5c741f736ed6fd3938a. Full population 8909 rows each, 8909 unique keys each, 2018-10-16–2025-06-22 master coverage. Include every row; no market/outcome exclusion.

Method: csv.DictReader; exact game_key→Game_Key join; lowercase Boolean text only, no default imputation. Compare audit lowercase field names to matching master title-case fields. Season compared exactly.

|Check|Compared|Mismatches|
|---|---:|---:|
|Key coverage|8909|0 missing|
|season / Season|8909|0|
|holdout_scoring_eligible / Holdout_Scoring_Eligible|8909|0|
|market_model_eligible / Market_Model_Eligible|8909|0|
|spread_model_eligible / Spread_Model_Eligible|8909|0|
|moneyline_model_eligible / Moneyline_Model_Eligible|8909|0|
|total_model_eligible / Total_Model_Eligible|8909|0|
|training_eligible / Training_Eligible|8909|0|

Six eligibility fields ×8909=53454 matching comparisons. Result supports consistent export of these fields, not independent correctness of source eligibility. No predictive uncertainty interval is applicable to this complete-file equality check. Prior audit still marks original_oos_selection and fold_id unavailable for every row; equality does not restore those missing fields.

No frozen NBA_R3_20261029 / NBA_R4_V27_20261030 forecasts evaluated. Recovered V27.1 predictions remain distinct; fitting identity, selection cutoff, per-game feature availability and pregame quote timing remain uncertified. No new OOS/prospective calibration/errors, EV, returns, Kelly or actual cash P&L. R3/R4/V3 and Plan A unchanged.

Validation: locally recomputed both hashes, parsed both files, checked unique keys, complete join, season and six flags. No scorer/suite run. No private rows/account data committed. Next: recover original V27.1 fitting/parity-generation script or fitting manifest to map previous/rebuild columns to actual release/source identity. If absent, continue independent research rather than treating V27.1 as paired frozen R3/R4 OOS. Full Plan B unchanged: MOD-01 in progress; FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11, SIZE-01–09 pending. Reporting setting already persisted in engineering policy.
