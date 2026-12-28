# NBA Plan B — Overnight close, December 28, 2026, 6 AM Central

Night 20261227. Opening [PLAN.md](PLAN.md) at 32ee91cd233e8d3a30d49f92a565e2608aab7203 preceded analysis and stayed unchanged across midnight. Resume verified 5 AM checkpoint 15373980d3faf57c47b9957fc956e8f4279598d4. [Draft PR60](https://github.com/jbergmann56/sports-betting/pull/60) remains open for review.

## Final bounded analysis and blocked reconciliation

Hypothesis: five original CONFIG fold season/count declarations match verified source-season populations and sum to the declared 6,276 chronological OOS count. Baseline: fold schema known, scalar values unread, actual execution unverified. [FOLD_COUNTS_PROTOCOL_0600.md](FOLD_COUNTS_PROTOCOL_0600.md), bfef2ed9272f09053634ba0c57e14a25573bf551, preceded values.

Original CONFIG NBA_MODEL_AUTHORITY_V2_V27_CONFIG.json, 20,581 bytes, SHA256 df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771. Reference safe source aggregate SEASON_FLAGS_0300.json, SHA256 10fa06651b54d70d28413e4ee6a7d71c0363f8238a0f73a823324c868fd2014c. Only season/n from exactly five records interpreted; all performance values excluded.

The strict exact-label comparison stopped: CONFIG season values are integers, while source seasons are strings such as 2019/2020. The protocol required exact YYYY/YYYY labels and no coercion. This is an encoding mismatch, not proof of incorrect season counts.

| Raw CONFIG season | Raw n declaration |
|---|---:|
| 2019 | 1,143 |
| 2020 | 1,171 |
| 2021 | 1,323 |
| 2022 | 1,320 |
| 2023 | 1,319 |

Status blocked_season_encoding. No exact source-season comparison or verified 6,276 reconciliation reported; no labels repaired or silently mapped. Raw authorized fields retained in safe aggregate. Original fitting, selection, training cutoff and fold-membership execution receipts remain missing. No model metric, new evaluation or fit.

Next priority: preregister an explicit start-year mapping hypothesis y -> y/(y+1) for these five integer labels, verify against the pinned source-season metadata, report assumption, exact set/count differences and absence of holdout labels. This is a new declared representation test, not proof of executed folds. Do not infer leakage-free execution from matching counts. Workbook first-row title-only boundary remains stopped; no later rows authorized by this close. No immediate user input required while this safe step remains.

## Most important overnight result: original source integrity verified

Original NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv, 5,794,202 bytes, SHA256 f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485, independently matches authority declaration and is byte-identical to original R4 package previous historical master. This goes beyond the prior close's packaged-source-only identity link.

The 61-field header has no exact duplicate names but Date/_date collide under normalized naming. Exact-name comparison resolved this: all 8,909 raw/parsed date pairs agree, no missing/invalid/conflicting dates, source coverage October 16, 2018–June 22, 2025.

| Source-marked partition | Unique exact identities | Date range | Difference from declared count |
|---|---:|---|---:|
| Development/training-eligible | 7,588 | 2018-10-16–2024-06-17 | 0 |
| Holdout, all Season 2024/2025 | 1,321 | 2024-10-22–2025-06-22 | 0 |
| Total | 8,909 | 2018-10-16–2025-06-22 | 0 |

Raw Holdout_2024_25 and Holdout_Flag agree throughout; Training_Eligible is complementary. No blanks, unexpected categories, contradictory flag groups or exclusions. Date ranges do not overlap.

All 8,909 records have unique nonempty Game_Key, Physical_Game_ID, Date/Away/Home and Season/Date/Away/Home identities. Zero duplicate groups/excess, missing/outer-whitespace components, tested key-mapping conflicts or development/holdout identity intersections. These are source-internal identities, not independent provider authentication.

Observed season counts: 2018/2019 1,312; 2019/2020 1,143; 2020/2021 1,171; 2021/2022 1,323; 2022/2023 1,320; 2023/2024 1,319; 2024/2025 1,321. No calendar/October assumption: observed 2019/2020 ends October 11, 2020 and 2020/2021 begins December 22, 2020.

These verify source-declared partition consistency and exact-key separation. They do not establish actual fitted rows, no holdout reuse during selection, coefficient freezing before holdout or executed chronological OOS. Do not promote these metadata checks into model validation.

## Sources, methods, restrictions and chronology

Original workbook NBA_MODEL_AUTHORITY_V2_V27.xlsx, 66,411 bytes, SHA256 3a19e8ac08734764237cecde64738dc190b72325686c47b9dee4045da0ec0588. Opening metadata inventory found ten visible sheets, two candidate receipt sections, no explicit fit-named sheet. Selected AUTHORITATIVE_STATUS B5:B11 values agree with CONFIG on all seven fields. Bounded A1:A40 label views in AUTHORITATIVE_STATUS and VALIDATION found 0/14 explicit fit/selection/split categories. No validation performance values read.

CONFIG fold_metrics schema contains five records, eight distinct keys, season/n plus six performance names. No inspected explicit execution/cutoff fields. Workbook FOLD_METRICS row1 contains title only; later-row scope not widened. Negative findings are bounded to inspected views, not universal absence.

Every data analysis step had a recorded protocol. Original CSV analysis included all records without outcome/feature filtering. Semantically interpreted only preregistered date/season/key/flag columns; CSV framing necessarily traversed other fields but discarded their values. No score/market/wager/account/feature analysis. Exact source/header pins, bounded parsers, raw strings, no imputation or normalization repair. Synthetic fixtures counted only as software checks.

Frozen R3 NBA_AUTHORITATIVE_R3_20261029 and R4 NBA_PREVIOUS_PRODUCTION_R4_20261030 share NBA_MODEL_AUTHORITY_V2_V27 and CONFIG coefficient bytes above. Core R3 d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e, R4 774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864. V3 preserved. Original effective date October 7, 2026 and catalog dates are not fit-execution receipts.

Prior processed references cover October 16, 2018–November 5, 2026, 10,347 games per lane, distinct from the original 8,909 identities. Prior nine November 6 board matchups included without outcome selection, 7–9 prior games per team. Quote captures November 6 21:57:05.950647–22:04:41.160960 UTC precede R4/R3 freezes 22:11:50.257752/22:11:53.081143 UTC. USER_BOVADA_UNTIMESTAMPED leaves original feature/quote availability uncertified. Official finals retrieved December 27 support later retrospective outcomes only.

## Model evidence carried forward, no new performance

| Earlier Nov 6 retrospective n=9 | R3 | R4 baseline | R3 minus R4 |
|---|---:|---:|---:|
| Margin MAE | 11.880177156 | 13.195627491 | -1.315450335 |
| Margin RMSE | 16.837697697 | 17.916613865 | -1.078916168 |
| Brier | 0.111675976 | 0.144720890 | -0.033044914 |
| Log loss | 0.398529641 | 0.473441168 | -0.074911527 |
| Total MAE | 12.803358189 | 12.803358189 | 0 |

All four R3 rankings survived nine single-game deletions previously. Overlapping retrospective diagnostics are not confidence intervals or prospective evidence. No pooled performance across 9/17/28/11-game cohorts.

| Model evidence measure | Opening | Close | Night delta |
|---|---:|---:|---:|
| Outcome-evaluated retrospective games | 65 | 65 | 0 |
| Reproduced forecast values | 390 | 390 | 0 |
| Independently checked feature values | 3,640 | 3,640 | 0 |
| Certified untouched OOS | 0 | 0 | 0 |

The 8,909 source identities were verified through several integrity steps and count once as source metadata, not as new outcome evaluations. Five fold declarations likewise add no executed-fold or OOS samples. New error/calibration estimates, confidence intervals, prospective validation, returns, Kelly/portfolio and actual cash P&L unavailable. No promotion supported.

## Opening plan reconciliation and checkpoint verification

| Priority | Verified completion | Remaining |
|---|---|---|
| N27-01 | Original workbook metadata pinned, ten visible sheets inventoried | No universal receipt-absence claim |
| N27-02 | Seven authority values match CONFIG; bounded labels inspected | Original execution/selection/split evidence |
| N27-03 | Independent dataset identity, exact dates, season/flags, keys and partition separation verified | Provider authentication and actual fitted/selection membership |
| N27-04 | Fold schema and raw season/n declarations inspected | Explicit encoding mapping, actual cutoffs/fold execution |
| N27-05 | Final bounded analysis and this night reconciliation | Carry unresolved gates forward |

Checkpoints 22:00 85ad5ba78bec053a66e4e583462576dbf075aa2e; 23:00 fdcafd09f3184981908e8f8e521bcff4f70a3165; 00:00 c604710393d547af1e159dc4b8fb12ee69104cba; 01:00 e37d8efdbf7b8467e4348f670c44ee550368dcf4; 02:00 d72f9f84b5885d9b7c27e264fde736af0b5b3359; 03:00 b4c7a9b35a2fdf2cd798e802e44e5a4a89a71cb1; 04:00 a9ddb1c8d10371e84bc0fdfc658e4ece0bcb3dae; 05:00 15373980d3faf57c47b9957fc956e8f4279598d4; 06:00 this close.

All prior eight checkpoint heads rechecked: both workflows pass on attempt1. Closing head CI checked after publication. No missing opening/hourly run this night. Preserve local failures: 11 PM dimension-assuming probe stopped before decoding, fixed by coordinates; 1 AM normalized Date/_date gate failed and was resolved by exact-name/date comparison at 2 AM; closing exact fold season gate blocked by integer/string encoding and remains unresolved. No failed schema gate relabeled as passed.

## Artifacts, tests and full formal status

Closing script scripts/research/nba_original_fold_counts.py SHA256 d5bf57084799425735b91dcedc656f4375ffc5362b75b6d61ea93b4fed831ea2, commit 4af8e48d43f5c5b1a72c9147613a87b00d5a7c65. Aggregate FOLD_COUNTS_0600.json SHA256 c5b3cf9e50a4059dc7172330b71628841cd5882d3c3d5bbc63fd7eed9271fe03, commit e288614921535628e3bc51df8bc8e29eb2d03f7f. Call validate(original_config_path, pinned_source_aggregate_path), sorted keys indent2 JSON plus newline. Deterministic blocked result, source immutability, synthetic match/mismatch, missing/duplicate season, invalid count and performance-exclusion fixtures pass. These are software tests; real season gate stays blocked.

Night diff versus e31b7414e7f45a9f845124ef6428716fd526bdad is 37 commits/37 research files including this close; public readbacks and research-only paths verified. No runtime/frozen changes.

Formal Plan B unchanged: MOD-01 in progress, FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11, SIZE-01–09 pending. Zero of 39 complete, one in progress, one partial, 37 pending. Global blockers original inputs/provider receipts, final-fit/selection/split execution records, historical feature/quote clocks, real zero-day/20/25-game transitions, 33 bridge exact-key gaps and original receipts for 47 bridge inputs. Local new blocker: explicit integer-season mapping not yet verified.

No immediate user input required for the next mapping test. Original records/private IDs/account bytes remain outside public Git. Public changes docs/research and scripts/research only. Frozen R3/R4/V3, Plan A scoring, registry roles, tiers and sizing preserved. No merge, promotion or refit. Standing detailed reporting remains in docs/engineering-policy.md.
