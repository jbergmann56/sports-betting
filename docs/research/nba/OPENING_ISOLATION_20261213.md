# NBA Plan B — five opening-date isolation checks

December 13, 2026 CT. Continuation of HASH_REJECTION_20261213.md on draft PR #60.

Objective/hypothesis: changing one opening-date outcome must not change any features on or before that date; later features should respond. Read-only synthetic V27.1 research feature validation, not frozen R3/R4 OOS certification.

Sources: private NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv SHA256 f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485; NBA_MODEL_AUTHORITY_V2_V27_CONFIG.json df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771; nba_v27_1_independent_wf.py bc69831825dd78840c734c18afded00fef96ade1c93604913f1cae9ad802d653. All hashes verified by check_features. Population 8909 games, 2018-10-16–2025-06-22, 28 configured features, no exclusions.

Reproduction: take scripts/research/nba_feature_checks.py, replace only the target tuple (2024-10-22, 2024-06-17) with (2019-10-22, 2020-12-22, 2021-10-19, 2022-10-18, 2023-10-24) in memory and invoke check_features with the three original private paths. Each experiment independently adds 50 to the first dated row's home score and compares exact feature equality against the unchanged full baseline. No source/input bytes overwritten, no fitting or prediction run.

| Target date | On/prior changed rows | Later changed rows |
|---|---:|---:|
|2019-10-22|0|1308|
|2020-12-22|0|1358|
|2021-10-19|0|1490|
|2022-10-18|0|1486|
|2023-10-24|0|1496|

All 5 isolation and positive sensitivity checks passed; missing first-row home score rejected again. Python exit 0. No repository suite run. New evidence extends earlier two dates to five additional opening dates, but this is targeted synthetic testing, not exhaustive proof of chronology or independent predictive validation. Same-date ordering and timestamp availability still need source provenance.

Recovered V27.1 season-refitted research logic is distinct from NBA_R3_20261029 and NBA_R4_V27_20261030. No release, V3, Plan A, tier, role, sizing or account data changed. Feature capture availability and quote cutoffs remain unverified; calibration, predictive errors, EV, returns, Kelly, prospective and actual cash P&L unavailable in this iteration. No model comparison can be inferred from feature-test passes.

Full Plan B: MOD-01 in progress / paired frozen OOS blocked; FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11, SIZE-01–09 pending. Blocker: paired frozen R3/R4 post-selection prediction cohort with verified membership, training/feature cutoffs and contemporaneous quote provenance not present in inspected evidence. Next safe bounded task: assess isolated recovered research prediction reproduction and environment pins, preserving research-only identity. Exact frozen comparison requires that missing paired input bundle. Reporting standard already recorded in authoritative engineering-policy; research path restrictions preserved. No promotion or merge.
