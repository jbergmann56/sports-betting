# NBA Plan B • December 29, 2026 • 00:00 Central

Night 20261228, identified by its December 28 10 PM opening. Continue the [same plan](PLAN.md) across midnight. N28-04 / MOD-07. [Protocol](NESTED_PROTOCOL_0000.md), [package result](V3_PACKAGE_0000.json), [read-only inventory script](../../../../scripts/research/nba_v3_package_inventory.py) at c4700117b9b68fb4a0e8468af19b52da1acaf177, [draft PR60](https://github.com/jbergmann56/sports-betting/pull/60).

## Scheduled iteration and hypothesis

Test whether the original November 22 V3 authority package contains the missing nested-fold forecasts or fitting/build records, beyond the previously reproduced full-fit and reserved-validation ledger. The inspected package does not resolve this gap. It contains six expected files and no additional nested ledger or fitting source. Do not infer those records are absent from the entire project.

The executor recovered for this iteration. The earlier offline limitation is superseded for this successful package check. No prior failed command is relabeled successful. No promotion, refit, operational scoring, registry, tier, sizing, role or schedule change.

## Exact evidence and method

Original saved Gambling file NBA_MODEL_AUTHORITY_V3_FULL_MARKET_PACKAGE.zip, recorded November 22, 2026 18:14:01 UTC, 370,500 bytes. Measured SHA256 before opening members:
0ebb3e6d635111d54e412254d4a180766beffe64f89d874c51cac64eb22bd81f.

Read the archive in memory without extraction. Verify exactly six expected paths, no traversal or absolute paths, CRC integrity, frozen code/config SHA256 and the calibration ledger's Git object identity. Parse only source definitions, fitting-call metadata, CSV schema/counts and workbook tab inventories. No accounts, target game scores or policy changes. No code inside the archive executed.

|Member|Bytes|Role|
|---|---:|---|
|NBA_MODEL_AUTHORITY_V3_FULL_MARKET.xlsx|78,358|Authority and validation workbook, seven tabs|
|NBA_MODEL_AUTHORITY_V3_FULL_MARKET_CONFIG.json|9,394|Frozen parameters and aggregate metrics|
|NBA_MODEL_AUTHORITY_V3_FULL_MARKET_MANIFEST.txt|2,618|Original scope and authority|
|nba_v3_full_market_scoring.py|7,236|Thirteen scoring/helper functions|
|NBA_V3_FULL_MARKET_CALIBRATION_LEDGER.csv|1,517,685|8,439 unique game/market records, twelve fields|
|NBA_V3_NOV22_2026_FULL_MARKET_BETSHEET_1136CT.xlsx|13,391|Scoring demonstration workbook, three tabs|

Code SHA256 matches 5816e61209845c11229833eefba5491a2c5336164eb1b21b8f7832507bf517ff; config matches 02d89a32ae590558549e876af0d2366fd0eea7fdb8c01386217fa62568356887. Calibration ledger SHA256 is f9947c7e7932cc654a3ff9c82257117382f180a27fc24c605edcb0376148f0d3, matching inspected Git blob 5e87931e1c9f07c9399c30dbb153fc3cdd235489. The package supplies the same scoring source/config and ledger, not a different nested prediction set.

CSV columns include Game_Key, Date, Season, Market, Market_Line, Structural_Forecast, Edge, Broad_Conditional_P, Push_P, Outcome, Holdout and Calibration_Method. No fold, train or nested prediction columns. Source imports math/json and pathlib, defines thirteen helper/scoring functions, and contains no fit/fit_transform/partial_fit call. The config carries only n/Brier/log-loss nested summaries. Workbook tabs are the seven already inspected original authority tabs and the scoring demo's All Scored/Positive EV/Model & Audit. No nested-fold workbook tab.

Python 3.12.16 standard library. Two altered archive controls rejected appended bytes and a changed first byte. Full inventory and rerun passed before publication. This validates package contents and identity, not reported nested prediction accuracy.

## Manual work reconciled since 11 PM

These were completed in separate manual records and are counted once:
* [Admission manifest](../manual-20261228/ADMISSION_REVIEW.md): 47 synthetic check groups, selection locks, no prospective-window records in 57 verified LIVE manifests of the pinned December 28 snapshot. No target outcomes read.
* [Frozen V3 formulas](../manual-20261228/V3_MECHANISM_REVIEW.md): 177 deterministic checks explain broad ML as the no-vig market anchor. At −110, continuous broad spread needs about 6.200 directed edge points and broad total 9.253 for positive EV. Original B/B+ tier rates are separate.
* [Historical V3 ledger](../manual-20261228/V3_LEDGER_REVIEW.md): 8,439 unique market observations across 2,854 games; twelve declared errors reproduced within 4e-15, twelve CSV/scoring controls. Original manifest and all seven workbook tabs corroborate Watch/shadow status.

## Quantitative baseline and interpretation

These metric values are earlier manual results, not newly calculated target evaluations this slot.

|Layer|Development decisive N|Development Brier|Reserved decisive N|Reserved Brier|Reserved pushes|
|---|---:|---:|---:|---:|---:|
|Spread broad|2,454|0.249808|352|0.248904|4|
|Total-under broad|2,405|0.249513|352|0.249964|4|
|No-vig market ML|2,433|0.214569|347|0.207778|0|

All ledger observations run October 22, 2019–December 14, 2024; reserved priced records run October 22–December 14, 2024. They are a subset of the 1,321-game 2024/25 score-history holdout. Pushes were excluded for conditional binary scoring and counted separately. No edge/tier exclusions in ledger reconciliation. The 50% Brier baseline is 0.25. Broad total validation improvement is only 0.00003609, and spread improvement 0.00109643. No new significance interval or independent performance claim.

The config's inherited nested summaries are spread n=1,523, Brier 0.250884 and log loss 0.694928; totals n=1,502, Brier 0.249752 and log loss 0.692525. They remain unreproduced. Reusing full-development fitted probabilities would not reproduce an out-of-fold test. Exact missing inputs are original per-game nested forecasts with fold/train/test IDs or an original fitting/build record sufficient to reconstruct that procedure under a separately recorded protocol. No missing portions were invented and no model was refitted.

R4 remains the frozen NBA_PREVIOUS_PRODUCTION_R4_20261030 baseline, R3 NBA_AUTHORITATIVE_R3_20261029 challenger, V3 NBA_V3_FULL_MARKET_20261122 broad shadow layer. Source completeness for the later 93 December pairs remains established separately. Existing 154 graded retrospective captures, four December 28 outcomes missing in the pinned snapshot, 2,632 historical pairs and zero currently certified untouched pairs remain unchanged. No new error estimates for those cohorts, paper returns, actual cash P&L, ROI, Kelly or sizing evidence.

## Plan and exact next task

N28-01 discovery complete. N28-02 original fit/selection-history reconstruction open, dated release content established. N28-03 controls complete. N28-04 source coverage, admission implementation, V3 formula/ledger reconciliation and this package inventory complete as bounded substeps; actual prospective and nested validation pending. N28-05 closes at December 29 6 AM Central using night 20261228.

Next run should inventory original full-market build/nested-validation source candidates associated with the November 22 authority context, using exact file names, package metadata and workbook source references already identified. This six-file package and summary workbook do not need another complete read. If a new candidate is found, pin its bytes and inspect its schema/fit definitions before any metric comparison. If no candidate is available, record bounded search coverage and the precise missing evidence, and advance a safe independent research step. Also inspect the latest connected NBA backup for prospective admission candidates without target outcomes. No user file-location action required while connected discovery can proceed.

Formal status stays 0 complete, 1 in progress, 7 partial, 31 pending. MOD-01 in progress; MOD-02–05, MOD-07–08 and FEAT-01 partial; MOD-06, MOD-09, EXT-01–10, FEAT-02–11 and SIZE-01–09 pending. Preserve all 39 tracker entries and both Page summaries. Standing detailed reporting remains persisted in docs/engineering-policy.md.


Execution-recovery verification. After the executor returned, the exact latest GitHub admission assembler and tests executed successfully: 47 check groups and six permutation orders passed. The interrupted final-source repeat from the earlier manual run is now completed as a new recovery check, not relabeled retrospectively. Repeated read-only inventory of the same pinned December 28 snapshot verified 57 LIVE manifests and zero target-window records, no outcomes read. This is test recovery and metadata parity, not new model validation.
