# 2 AM checkpoint for night of December 18, 2026

Slot December19 02:00Central, plan unchanged. Baseline048f3d4a0a64f18de4cf4b8657cd5e45cd49cc40. N18-01 follow-up queried espn_result_captures for NBA requested_date Nov6–11 in restored private Dec14 backup SHA25615c4ef5a8140896148eeddf22aa146b50d8799dbe834639fed63e806e2c7568d. Zero raw capture records. Prior14/47bridge matches remain,33unresolved. No provider-body verification inferred.

Advanced independent N18-04 descriptive forecast diagnostic permitted by plan. Hypothesis: frozen R3/R4 forecasts meaningfully differ on identical retained December inputs. Method order NBA md_model_runs by timezone-aware input_cutoff_utc then run_id, intersect Date/Away/Home in SHA-verified forecasts.csv and forecasts_r3.csv, choose earliest recorded paired capture without prices/outcomes. Validate identical structural values across market rows per game, require28games. 59paired game-capture observations reduce28games Dec8,10,11,12,13 with31repetitions removed. Whitelist only two forecast files. No outcomes or account data read.

| R3 minus R4 | Mean signed difference | Mean absolute difference | Minimum | Maximum | Games different |
| --- | ---: | ---: | ---: | ---: | ---: |
| Home margin,points |-0.247968|0.334839|-0.787754|0.420457|28/28|
| Total,points |0|0|0|0|0/28|
| Structural home win probability,percentage points |-0.671340|0.866848|-2.276630|0.909497|28/28|

Home-margin outright winner direction disagreements0/28. R3 shifts mean home margin downward roughly0.248points. Total forecasts are exactly equal in parsed saved float values, not just rounded. This limits any totals comparison using these saved structural forecasts to equality. Structural ML probabilities are separate from V3 Broad mappings. No threshold or wager selection changed. Equality/difference measures do not establish predictive accuracy, calibration or betting value. No sampling uncertainty interval computed for this finite descriptive cohort.

Model identities NBA_R3_20261029,NBA_R4_V27_20261030 preserved, V3 NBA_V3_FULL_MARKET_20261122 unchanged. Quote cuts retain prior earliest-recorded selection. Saved histories end before slate per earlier checks, base bridge and exact training/selection cutoff provenance remain unresolved. These candidate forecasts are retained retrospective descriptive evidence with OOS status pending. Zero newly certified OOS games. MAE/RMSE/Brier/logloss/calibration/EV/simulated return/Kelly/prospective performance/actual cash unavailable/not computed.

Validation: stdlib read-only diagnostic completed with source hash assertions,per-game structural consistency and28game assertion. Source retained scripts/research/nba_paired_forecast_diagnostic.py, callable diagnostic(private_database_path), no CLI/network/fitting/writes. Reproduction requires private backup. No operational suite. Previous216/216quote-contract verification not rerun. No raw rows published.

Night N18-01 partial,N18-02 partial,N18-03 pending,N18-04 descriptive subtask completed/performance evaluation pending,N18-05 pending. Next priority resolve coefficient fit/selection dates and bridge source coverage, then explicit admission manifest or limited descriptive outcome evaluation with unresolved provenance labeled. User action not currently required. Full Plan B MOD-01 in progress,FEAT-01 partial,EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09 pending. Reporting contract already persisted. PR60draft,no promotion or Plan A/scoring/role/tier/sizing change.
