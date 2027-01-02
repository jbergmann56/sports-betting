# NBA Plan B checkpoint — December 28, 2026, 5 AM Central

Night 20261227. Opening PLAN.md unchanged across midnight. Resume verified a9ddb1c8d10371e84bc0fdfc658e4ece0bcb3dae with both workflows passed. [Draft PR60](https://github.com/jbergmann56/sports-betting/pull/60). Eight checkpoints present; 6 AM close pending.

## N27-04 objective, baseline and scope

Hypothesis: original CONFIG fold_metrics keys or workbook FOLD_METRICS first-row headers expose explicit fold chronology/execution/split evidence. Baseline: original source identity/date/season/key integrity verified, declared 6,276 chronological OOS subset and final-fit execution unresolved. [FOLD_SCHEMA_PROTOCOL_0500.md](FOLD_SCHEMA_PROTOCOL_0500.md), 77456a21fc3b684efd772fee5a7ed0bcdb2d9acd, preceded inspection.

Exact original NBA_MODEL_AUTHORITY_V2_V27_CONFIG.json, 20,581 bytes, SHA256 df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771. Original NBA_MODEL_AUTHORITY_V2_V27.xlsx, 66,411 bytes, SHA256 3a19e8ac08734764237cecde64738dc190b72325686c47b9dee4045da0ec0588. Sources retained privately, unchanged.

CONFIG only fold_metrics key paths, types and list length, no scalar values interpreted. Workbook metadata relationships verify exact FOLD_METRICS member xl/worksheets/sheet9.xml. Only first-row A1:AZ1 header strings and cell-coordinate metadata inspected, no later-row values, shared strings, formulas, outcomes or performance values. Config traversal bounded depth10 / 1,000 key paths; header text max64KiB / 52 columns. No other CONFIG sections, policies, tiers, sizing or accounts accessed.

## New schema findings

| Metadata item | Result |
|---|---|
| CONFIG fold_metrics container | List |
| Fold records | 5 |
| Key paths | 40 |
| Distinct keys | 8 |
| Candidate metadata value fields | season, n |
| Explicit chronology/execution fields among inspected keys | 0 |
| Fold scalar / performance values read | 0 / 0 |
| Workbook later-row values read | 0 |

Each record schema has season, n, ml_brier, ml_logloss, spread_mae, spread_rmse, total_mae and total_rmse. Performance fields were identified by name only, with no metrics inspected or reproduced. The five records are metadata entries, not five verified executed folds.

Workbook row1 contains only A1 title CHRONOLOGICAL OOS FOLD METRICS. The remaining first-row header area is empty; no train/test cutoff, run ID, code version or split-membership header appears in that scope. Sheet XML fingerprint 4c5b5aaa313975fc34e90911f24cf52434602c50f723099f9a39998296220603. It has 2,200 serialized cell elements; this is layout, not an observation count.

Recorded workbook layout blocker: row1 is title-only. Scope was not widened. No universal source-absence claim; other rows, free text or artifacts may contain relevant fields.

## Decision and exact final bounded task

N27-04 schema inventory complete for scope. Two candidate metadata fields permit a new narrow inspection without touching performance values. Original fit/selection/split execution and untouched-OOS gates remain unresolved.

Before the 6 AM close, preregister reading only season and n scalar values from the five pinned original CONFIG fold_metrics records. Validate bounded season labels, positive integer counts, unique season identities and no additional records. Compare those declarations against the already verified SEASON_FLAGS_0300.json source-season counts and date ranges, SHA256 10fa06651b54d70d28413e4ee6a7d71c0363f8238a0f73a823324c868fd2014c. Verify exact season-set/count agreement and sum against declared 6,276 only after reading these eligible fields. Do not infer executed fold membership or fitting from count agreement. Workbook scope remains stopped; do not read later rows or metric values. Then reconcile all night checkpoints under N27-05.

This is new source-declaration evidence, not a repeat of raw dataset counts. No immediate user input required.

## Prior verified source integrity and remaining limits

Original dataset NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv, SHA256 f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485, is byte-identical to the original R4 packaged historical master. Its 8,909 source identities are unique under Game_Key, Physical_Game_ID, Date/Away/Home and Season/Date/Away/Home. All keys nonempty with zero whitespace/conflict/duplicate groups and zero development/holdout intersections.

Source metadata marks 7,588 records training-eligible, dates 2018-10-16–2024-06-17, and 1,321 holdout records, all season 2024/2025, dates 2024-10-22–2025-06-22. Counts match authority declarations, no date-range overlap. Date/_date identical on all 8,909. These verify source-internal identities and partition metadata, not official provider authentication or actual fitted/selection rows.

Frozen R3 NBA_AUTHORITATIVE_R3_20261029 and R4 NBA_PREVIOUS_PRODUCTION_R4_20261030 share original authority NBA_MODEL_AUTHORITY_V2_V27 and coefficients above. Core pins R3 d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e, R4 774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864. V3 preserved. Effective/catalog dates are not fit-execution receipts.

## Earlier model evidence — unchanged

Processed references cover October 16, 2018–November 5, 2026, 10,347 games per lane, distinct from original 8,909 source identities. All nine November 6 board matchups included without outcome selection, teams at 7–9 prior games. Quote captures November 6 21:57:05.950647–22:04:41.160960 UTC precede R4/R3 freezes 22:11:50.257752/22:11:53.081143 UTC. USER_BOVADA_UNTIMESTAMPED provenance leaves original feature/quote availability uncertified. Official finals retrieved December 27 support later retrospective comparison only.

| Earlier Nov 6 retrospective n=9 | R3 | R4 baseline |
|---|---:|---:|
| Margin MAE | 11.880177156 | 13.195627491 |
| Margin RMSE | 16.837697697 | 17.916613865 |
| Brier | 0.111675976 | 0.144720890 |
| Log loss | 0.398529641 | 0.473441168 |
| Total MAE | 12.803358189 | 12.803358189 |

All four R3 loss rankings survived nine single-game deletions; overlapping retrospective diagnostics are not confidence intervals or prospective validation. Cumulative 65 outcome-evaluated retrospective games in separate 9/17/28/11 cohorts, 390 reproduced forecasts, 3,640 independent feature checks, zero certified untouched OOS. No pooled performance. This iteration adds zero evaluated games, fits or certified OOS. New calibration/error metrics, prospective validation, returns, portfolio/Kelly and actual cash P&L unavailable.

## Tests, artifacts and full plan status

Function scripts/research/nba_original_fold_schema.py SHA256 7180cdfa713bd42a0580ba605e0cbe4aaddf02153daef2a4d4dfefdbce8e91ea. Aggregate FOLD_SCHEMA_0500.json SHA256 e4b8320628ba64e3f237becf8adee4f5277393390e1d094c168a796acc00f8d8. Call validate(original_config_path, original_workbook_path), serialize sorted keys indent2 JSON plus newline. Deterministic repeat and unchanged-source pins pass. Synthetic fixtures verify nested field recognition, scalar-value exclusion, performance-name separation from execution fields and depth bound. No archived macro or formulas executed. Public readbacks, research-only path diff verified; CI checked after publication.

N27-01 workbook inventory complete. N27-02 bounded authority declarations complete for scope, fit gate unresolved. N27-03 bounded source integrity complete for scope. N27-04 fold schema inventory complete, selected season/count declaration reconciliation next. N27-05 6 AM December 28 close pending. Night plan unchanged; prior 1 AM normalized-name gate failure preserved, exact-date alias resolved at 2 AM. No missing opening/hourly checkpoint identified.

Formal MOD-01 in progress, FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Zero of 39 complete, one in progress, one partial, 37 pending. Global blockers original inputs/provider receipts, final-fit/selection/split execution records, historical feature/quote clocks, real zero-day/20/25-game transitions, 33 bridge exact-key gaps and original receipts for 47 bridge inputs.

Public writes only docs/research and scripts/research; raw/private/account bytes outside public Git. Frozen R3/R4/V3, Plan A scoring, registry roles, tiers and sizing preserved. No merge, promotion or refit. Detailed reporting requirements remain persisted in docs/engineering-policy.md.
