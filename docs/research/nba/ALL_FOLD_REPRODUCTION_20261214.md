# All-fold V27.1 research reproduction — December 14, 2026

Objective/hypothesis: all recovered season-refitted research predictions reproduce archived values by unique Game_Key. GitHub RECOVERY_COMPLETE_20261214.md read before execution. This extends first-fold evidence to all six folds; not frozen R3/R4 comparison.

Private sources and SHA256: NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485; NBA_MODEL_AUTHORITY_V2_V27_CONFIG.json df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771; nba_v27_1_independent_wf.py bc69831825dd78840c734c18afded00fef96ade1c93604913f1cae9ad802d653; NBA_V27_1_INDEPENDENT_WALK_FORWARD_PREDICTIONS.csv b80eef7441958f3bd00c1438dd5503fccf0377483e020458f16df93073d3ece6. Recovery hashes measured in preceding run; source and master authority verified again; archived prediction hash remeasured this run.

Method: OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python. Execute original source feature section from def fl(v) to before feature-ledger write with private paths/config/csv reader injected; execute unchanged seasonal fitting section through before prediction write. No market/segment code or output writes. Six folds, three fits each; median imputer and scaler fitted in each pipeline, LogisticRegression(C=10,max_iter=500,random_state=42), Ridge alpha 10 margin/1000 total. Current measured environment from preflight Python 3.12.16/numpy 2.3.5/scipy 1.17.0/sklearn 1.8.0; original environment provenance unknown. Prior seasons only, seven-day pre-test cutoff, 2024/2025 excluded from all training. All 8909 master games used for feature construction; 7597 prediction games, no evaluation exclusions.

|Fold|Train N|Train last|Test first|Test last|Test N|Max absolute difference, all three columns|Mismatches >1e-9|
|---|---:|---|---|---|---:|---:|---:|
|2019/2020|1312|2019-06-13|2019-10-22|2020-10-11|1143|0|0|
|2020/2021|2455|2020-10-11|2020-12-22|2021-07-20|1171|0|0|
|2021/2022|3626|2021-07-20|2021-10-19|2022-06-16|1323|0|0|
|2022/2023|4949|2022-06-16|2022-10-18|2023-06-12|1320|0|0|
|2023/2024|6269|2023-06-12|2023-10-24|2024-06-17|1319|0|0|
|2024/2025 holdout|7588|2024-06-17|2024-10-22|2025-06-22|1321|0|0|

7597/7597 unique keys matched, identical key sets asserted, 22791 scalar comparisons across moneyline probability/margin/total, all exact. Zero captured warnings, Python exit 0. No repository-wide suite. Baseline is private archived research predictions, not observed outcome performance. Prior first fold rerun; five other folds newly reproduced. Feature capture availability/quote timestamps still unverified. No new predictive error/calibration/EV/return/Kelly/prospective/actual cash metrics. A declared holdout is not independent of historical research selection merely because reproduced.

Decision: recovered research replay numerically reproducible in this environment. Does not certify NBA_R3_20261029/NBA_R4_V27_20261030 frozen OOS or promote V27.1. Next bounded task: outcome-only calibration/error diagnostics on development vs declared holdout with explicit empirical baseline, no assumed odds/ROI, retaining retrospective identity and selection caveats. Frozen paired OOS remains blocked by missing paired post-selection predictions, verified membership/training/feature cutoffs and contemporaneous quote provenance.

Full Plan B: MOD-01 in progress / paired frozen OOS blocked; FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11, SIZE-01–09 pending. R3/R4/V3, Plan A, roles/tiers/sizing unchanged; private inputs outside Git. Reporting standard already persisted. Draft PR #60, no merge/promotion.
