# NBA Plan B checkpoint — December 27, 2026, 11 PM Central

Night 20261227. Original [PLAN.md](PLAN.md) unchanged, preserve across midnight. Resume 85ad5ba78bec053a66e4e583462576dbf075aa2e with both opening CI workflows passed. [Draft PR60](https://github.com/jbergmann56/sports-betting/pull/60).

## N27-02 objective and scope recorded before values

Hypothesis: original workbook AUTHORITATIVE_STATUS or VALIDATION contains explicit training/final-fit/selection/split records linked to the frozen artifacts. Baseline: exact workbook identity and two candidate sheet names, no verified fit chronology.

Source NBA_MODEL_AUTHORITY_V2_V27.xlsx, 66,411 bytes, SHA256 3a19e8ac08734764237cecde64738dc190b72325686c47b9dee4045da0ec0588, retained privately. Only worksheet XML sheet1 and sheet3 inspected. First dimension-assuming probe stopped with AttributeError before value decoding because dimension elements are absent. Corrected coordinate inspection established 200-row, A:K bounds and zero formula elements. These are serialized layout limits, not game counts.

[RECEIPT_PROTOCOL_2300.md](RECEIPT_PROTOCOL_2300.md), 78499ec281a371b4aa6e4a2f74d35377f8d7a76a, preceded cell-value access. Stage A scanned A1:A40 labels per sheet and first-row headers A1:K1. [RECEIPT_VALUE_SCOPE_2300.md](RECEIPT_VALUE_SCOPE_2300.md), 362b700670d12e0c26be717fe6ec7e1f649afa66, then fixed seven allowed AUTHORITATIVE_STATUS cells B5:B11 before their values were read. No VALIDATION B-column values read. Other sheets, operational values, wagers, accounts, sizing, outcomes and performance aggregates excluded. Only native str/inlineStr/n values supported; formulas and shared-string indices refused.

## New results and comparison with original CONFIG

| Declared field, authority B5:B11 | Workbook value | Original CONFIG agreement |
|---|---|---|
| Model version | NBA_MODEL_AUTHORITY_V2_V27 | Exact |
| Effective date | 2026-10-07 | Exact |
| Data authority | NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv | Exact |
| Data SHA256 | f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485 | Exact |
| Development physical games | 7,588 | Exact |
| Chronological OOS development games | 6,276 | Exact |
| 2024/25 validation games | 1,321 | Exact |

All seven values agree with the original CONFIG authority fields. Effective date and cohort counts remain declarations. No final-fit execution, immutable selection receipt or row-level split membership is established.

| Bounded inspection | AUTHORITATIVE_STATUS | VALIDATION |
|---|---:|---:|
| Label scan | A1:A40 | A1:A40 |
| Nonempty labels | 17 | 15 |
| Explicit provenance categories found | 0/14 | 0/14 |
| Allowlisted authority value cells read | 7 | 0 |
| Performance-value cells read | 0 | 0 |
| Serialized cell elements | 2,200 | 2,200 |
| Formula elements | 0 | 0 |

The fourteen normalized exact-label categories are training_cutoff, training_end, trained_through, fit_started_utc, fit_completed_utc, fit_timestamp, fit_record, final_fit, selection_record, selection_timestamp, selected_utc, training_game_ids, holdout_game_ids and split_membership. VALIDATION labels describe aggregate sample/error/calibration metrics. Their values were not read or used as fitting evidence.

Negative findings apply only to these bounded labels and fields. Different naming, free text, rows beyond 40 or other source artifacts may contain relevant records. The 2,200 cell elements per sheet include serialized layout and do not imply nonempty observations. No new validation sample count or data date range can be established from this step.

## Decision, missing evidence and next action

N27-02 bounded inspection complete for scope. Workbook and CONFIG authority declarations are consistent, but original final-fit/selection/split evidence remains missing; certified untouched-OOS gate still blocked. No model selection, promotion, refit or Plan A change follows.

Next N27-03: preregister retrieval of exact NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv identified in the private catalog. Hash original bytes only and compare to f55989ec… before any CSV row access. If exact, define separate bounded header/date/season/key inspection and compare declared populations under explicit season rules on a later step. Do not assume the original source matches because its filename does. No immediate user input required.

## Earlier identities, chronology and metrics — unchanged

Frozen R3 NBA_AUTHORITATIVE_R3_20261029 and R4 NBA_PREVIOUS_PRODUCTION_R4_20261030 share authority NBA_MODEL_AUTHORITY_V2_V27 and original CONFIG coefficient hash df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771. Scorer core R3 d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e, R4 774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864. V3 preserved.

Prior processed histories cover October 16, 2018–November 5, 2026, 10,347 games per lane. All nine November 6 board-matched games included without outcome selection, 7–9 prior games per team. Recorded quote captures November 6 21:57:05.950647–22:04:41.160960 UTC precede R4/R3 freezes 22:11:50.257752/22:11:53.081143 UTC. USER_BOVADA_UNTIMESTAMPED fields leave original feature/quote availability uncertified. Official final evidence retrieved December 27 supports later retrospective evaluation only.

| Prior November 6 retrospective n=9 | R3 | R4 baseline |
|---|---:|---:|
| Margin MAE | 11.880177156 | 13.195627491 |
| Margin RMSE | 16.837697697 | 17.916613865 |
| Brier | 0.111675976 | 0.144720890 |
| Log loss | 0.398529641 | 0.473441168 |
| Total MAE | 12.803358189 | 12.803358189 |

All four R3 rankings survived nine single-game deletions. No confidence interval or prospective interpretation from overlapping deletions. Cumulative totals remain 65 retrospective games in separate 9/17/28/11 cohorts, 390 reproduced forecasts, 3,640 independently checked features and zero certified untouched OOS. New evaluation games/fits/certified OOS this run all zero. No pooled performance or new error/calibration estimate. Prospective validation, returns, portfolio/Kelly and actual cash P&L unavailable.

## Tests, artifacts and full status

Function scripts/research/nba_workbook_receipt_fields.py SHA256 99d258bd272cb2c76cbddd07f167444b4ca229fcfad32bf64561ca5366fb90a2. Aggregate RECEIPTS_2300.json SHA256 44850b97cc4b44b09aa2223205c043eed2e8f36fc379f1f61579a5e1b7147cfd. Call validate(original_workbook_path), sorted-key indent2 JSON plus newline. Determinism, source immutability, two field-recognition fixtures, two unsupported-cell/formula rejection fixtures and effective-date-not-fit fixture passed. Seven-field original CONFIG comparison passed. Public readbacks and research-only diff verified; CI checked after publication. Initial missing-dimension probe failure corrected without modifying source.

Night plan N27-01 metadata inventory complete; N27-02 bounded authority/validation inspection complete for scope, original chronology gate blocked; N27-03 dataset identity next; N27-04 evidence-supported remaining gate pending; N27-05 December 28 6 AM close pending. Opening and 11 PM checkpoints present. No plan change or repeated closed analysis.

Formal MOD-01 in progress, FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Zero of 39 complete, one in progress, one partial, 37 pending. Global blockers original input/provider receipts, final-fit/selection/split records, historical feature/quote clocks, real zero-day/20/25-game transitions, 33 bridge exact-key gaps and receipts for 47 bridge inputs.

Frozen R3/R4/V3, Plan A operational scoring, roles, tiers and sizing preserved. Public writes only docs/research and scripts/research. No merge or promotion. Raw/private/account bytes outside public Git. Standing detailed reporting instructions remain persisted in docs/engineering-policy.md.
