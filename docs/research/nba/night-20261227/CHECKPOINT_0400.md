# NBA Plan B checkpoint — December 28, 2026, 4 AM Central

Night 20261227. Opening PLAN.md unchanged across midnight. Resume verified b4c7a9b35a2fdf2cd798e802e44e5a4a89a71cb1 with both workflows passed. [Draft PR60](https://github.com/jbergmann56/sports-betting/pull/60). Seven checkpoints present this night.

## N27-03 objective, hypothesis and predeclared method

Hypothesis: all 8,909 original records have nonempty unique exact identities and zero cross-partition identity intersection. Baseline: verified source bytes, dates and raw source flags (7,588 training-eligible / 1,321 holdout), key uniqueness uninspected. [KEY_PROTOCOL_0400.md](KEY_PROTOCOL_0400.md), 778e40fd10990991dcf6943bc228b7c705cc0911, preceded key-value inspection.

Source NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv, 5,794,202 bytes, SHA256 f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485. Header SHA256 7c8dd930f10c3c91c273afb58ef18fcf010c9d1e744d4d16b72dba86623550cb. Exact schema positions verified for Season, Date, Away, Home, Game_Key, Physical_Game_ID and Holdout_2024_25/Training_Eligible/Holdout_Flag. No other field values interpreted. CSV framing traverses other fields, whose values are discarded from analysis and output.

All fixed source records included without outcome, feature or quality filtering; no exclusions, canonicalization, alias mapping, casefolding, trimming or side reordering. Bounds 20,000 records, 1 MiB logical record, 61 columns, 512 characters per component and no control characters. Preserve raw strings. Count empty/outer-whitespace components without repairing them. Publish aggregate counts only, no row keys/IDs or raw examples.

## New quantitative key evidence

| Exact identity representation | Nonempty unique keys | Duplicate groups / excess | Development unique | Holdout unique | Cross-partition intersection |
|---|---:|---:|---:|---:|---:|
| Game_Key | 8,909 | 0 / 0 | 7,588 | 1,321 | 0 |
| Physical_Game_ID | 8,909 | 0 / 0 | 7,588 | 1,321 | 0 |
| Date/Away/Home | 8,909 | 0 / 0 | 7,588 | 1,321 | 0 |
| Season/Date/Away/Home | 8,909 | 0 / 0 | 7,588 | 1,321 | 0 |

Missing components 0, outer-whitespace components 0, rejected/excluded records 0. All original records accounted for. Game_Key to Physical_Game_ID, inverse mapping, Game_Key to Date/Away/Home, and inverse mapping each contain 8,909 unique pairs and zero conflicting source keys.

This verifies 8,909 distinct source-internal game identities, rather than merely 8,909 serialized records, under these exact key definitions. It does not independently authenticate provider identities or prove that every source record is a genuine official event.

## Prior verified source partition and limits

Date and _date agree on all 8,909 records, coverage October 16, 2018–June 22, 2025. Source season labels span 2018/2019 through 2024/2025. All 7,588 training-eligible marked records have raw holdout flags False/False and date coverage 2018-10-16–2024-06-17. All 1,321 holdout-marked records are Season 2024/2025, raw flags True/True and Training_Eligible False, date coverage 2024-10-22–2025-06-22. No date-range overlap. Counts match original authority's declared development/validation populations with zero differences.

Combining the source-flag and exact-key checks supports source-internal uniqueness and separation of those declared partitions. It does not prove actual fitted rows, no holdout reuse during selection, coefficient freezing before holdout, or execution of the declared 6,276 chronological OOS subset. No untouched-OOS certification or promotion is supported. Dates are dataset coverage, not original feature availability or fitting receipts.

N27-03 bounded source identity/date/season/key integrity sequence now complete for scope. Actual training/selection/split execution gates remain unresolved and are not marked complete.

## Exact next task — N27-04

Preregister metadata-only inventory of original fold evidence: key names within original CONFIG fold_metrics and first-row header labels for original workbook FOLD_METRICS. Pin exact original source hashes before inspection. Seek explicit fold identity, train/test date boundaries, execution/version/split references; do not read Brier/log-loss/error/calibration values or outcomes. Record exact eligible metadata fields/ranges before any later values. Do not infer fold membership from arithmetic such as development count minus one season. If no eligible cutoff/receipt fields exist, document the bounded absence and preserve the missing-execution blocker.

This is independent eligible evidence for the next chronological-OOS gate and does not repeat closed key or season counts. No immediate user input required.

## Frozen model and earlier comparison evidence — unchanged

R3 NBA_AUTHORITATIVE_R3_20261029 and R4 NBA_PREVIOUS_PRODUCTION_R4_20261030 share original NBA_MODEL_AUTHORITY_V2_V27 coefficients SHA256 df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771. Scorer core pins R3 d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e, R4 774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864. V3 preserved. Effective date October 7, 2026 and source-declared partitions are not immutable final-fit/selection receipts.

Earlier processed references cover October 16, 2018–November 5, 2026, 10,347 games per lane, distinct from original 8,909 source identities. All nine fixed November 6 board matchups included without outcome selection, 7–9 prior games per team. Recorded quote captures November 6 21:57:05.950647–22:04:41.160960 UTC precede R4/R3 freezes 22:11:50.257752/22:11:53.081143 UTC. USER_BOVADA_UNTIMESTAMPED provenance leaves original feature/quote availability uncertified. Official finals retrieved December 27 support later retrospective comparison only.

| Earlier November 6 retrospective n=9 | R3 | R4 baseline |
|---|---:|---:|
| Margin MAE | 11.880177156 | 13.195627491 |
| Margin RMSE | 16.837697697 | 17.916613865 |
| Brier | 0.111675976 | 0.144720890 |
| Log loss | 0.398529641 | 0.473441168 |
| Total MAE | 12.803358189 | 12.803358189 |

All four R3 loss rankings survived nine single-game deletions. These overlapping retrospective diagnostics are not confidence intervals or prospective validation. No pooled performance across separate 9/17/28/11 cohorts. Cumulative evidence remains 65 outcome-evaluated retrospective games, 390 reproduced forecasts, 3,640 independently checked feature values and zero certified untouched OOS. The 8,909 key checks are not new model evaluations. New games evaluated/fits/certified OOS all zero. New error/calibration metrics, returns, prospective validation, portfolio/Kelly and actual cash P&L unavailable.

## Tests, artifacts and full plan status

Function scripts/research/nba_original_key_integrity.py SHA256 e77ee0abaf7136411170292ffd2e86e82dba1945ba8f3e4109724a94409be748. Aggregate KEYS_0400.json SHA256 a273873e0abeaf917f2093bd5893cec07f46216f8dc2791a00632d5791510928. Call validate(original_dataset_path), serialize sorted keys indent2 JSON plus newline. Five fixtures verify duplicate detection, cross-partition intersection, mapping conflict, missing identities and raw-whitespace distinction. Deterministic repeat and unchanged source pass. Fixtures test metadata integrity, not model validity. Public readbacks and research-only path review verified; CI checked after publication.

N27-01 workbook inventory complete. N27-02 bounded authority inspection complete for scope, execution gate unresolved. N27-03 bounded original source integrity complete for scope. N27-04 fold-evidence metadata inventory next. N27-05 December 28 6 AM close pending. Opening/night plan unchanged, no missing slot identified. Prior 1 AM normalized-name gate failure remains documented, exact-name date ambiguity resolved at 2 AM.

Formal MOD-01 in progress, FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Zero of 39 complete, one in progress, one partial, 37 pending. Global blockers original input/provider receipts, final-fit/selection/split execution records, historical feature/quote clocks, real zero-day/20/25-game transition validation, 33 bridge exact-key gaps and original receipts for 47 bridge inputs.

Raw/private/account bytes outside public Git. Public writes only docs/research and scripts/research. Frozen R3/R4/V3, Plan A scoring, registry roles, tiers and sizing preserved. No merge, refit or promotion. Standing detailed reporting persists in docs/engineering-policy.md.
