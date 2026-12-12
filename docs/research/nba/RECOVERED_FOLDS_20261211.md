# Recovered fold evidence — December 11, 2026

Objective: test whether cataloged V27.1 predictions supply missing fold membership. Two original CSVs recovered privately via catalog backing IDs; no raw rows committed.

Sources: NBA_V27_1_INDEPENDENT_WALK_FORWARD_PREDICTIONS.csv SHA256 b80eef7441958f3bd00c1438dd5503fccf0377483e020458f16df93073d3ece6 (3419880 bytes); NBA_V27_1_FOLD_POPULATION_AUDIT.csv SHA256 2362ea0f5d692c44cc9c9971acf501c4dac2590d9ad5c5c741f736ed6fd3938a (1486339 bytes). Original backing IDs and Library IDs in source-catalog.json. No accounts used.

Method: Python csv.DictReader; include every prediction row, no outcome/market filter. Unique Game_Key count 7597, all 7597 match audit game_key. Audit rows 8909. Compare ISO train_last < Date per row: zero violations. This verifies declared dates only, not training execution or feature leakage. No frozen scorer rerun. These V27.1 historical predictions are not paired frozen R3/R4 outputs.

|Fold|N|Test start|Test end|Declared train_last|Recomputed Brier|Margin MAE|
|---|---:|---|---|---|---:|---:|
|2019/2020|1143|2019-10-22|2020-10-11|2019-06-13|0.223209131|10.297943952|
|2020/2021|1171|2020-12-22|2021-07-20|2020-10-11|0.228726386|11.324726121|
|2021/2022|1323|2021-10-19|2022-06-16|2021-07-20|0.221265147|11.194644775|
|2022/2023|1320|2022-10-18|2023-06-12|2022-06-16|0.226492418|10.207435384|
|2023/2024|1319|2023-10-24|2024-06-17|2023-06-12|0.210841077|11.066671545|
|2024/2025|1321|2024-10-22|2025-06-22|2024-06-17|0.210191645|11.057197093|

Brier = mean((model_home_ml_p-home_win)^2); margin MAE=mean(abs(model_home_margin-home_margin_actual)). Descriptive recomputation of recovered walk-forward-labelled predictions; no intervals or independent OOS certification. Values differ from archived coefficient fold metrics, so do not substitute these cohorts/results silently. Audit population 7588 DEVELOPMENT_CHRONOLOGY_FOLD_UNKNOWN +1321 HOLDOUT_2024_25. All 8909 audit fold_id and original_oos_selection fields UNAVAILABLE_IN_MASTER. Thus recovered predictions supply their own declared folds but do not restore original OOS selection provenance.

New evidence resolves candidate-byte availability and confirms membership overlap. Remaining blocker: fit/selection code and source identity for V27.1, original fold selection and per-game feature availability; paired frozen R3/R4 forecasts remain absent. Quote timing not verified; calibration slopes, EV, returns, Kelly, prospective and actual cash metrics not calculated. Frozen R3/R4/V3 and Plan A unchanged, no promotion.

Next: recover V27.1 historical prediction parity artifact and fitting manifest, compare source hashes and prediction identity before interpreting differences. Full Plan B unchanged: MOD-01 in progress; FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11, SIZE-01–09 pending. Validation: two CSVs parsed and hashed, unique IDs/overlap counted, all rows checked for declared date chronology; six fold metrics recomputed. No suite tests claimed. Reporting contract already persisted in engineering-policy.md.
