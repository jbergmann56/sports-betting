# NBA Plan B checkpoint — December 28, 2026, 3 AM Central

Night 20261227. Opening PLAN.md unchanged across midnight. Resume d72f9f84b5885d9b7c27e264fde736af0b5b3359, both prior workflows passed. [Draft PR60](https://github.com/jbergmann56/sports-betting/pull/60). Six checkpoints present.

## N27-03 objective, hypothesis and eligibility

Test whether raw Season and eligibility flags agree with the authority-declared 7,588 development / 1,321 2024/25 validation partition. Baseline: 8,909 date-verified records covering 2018-10-16–2025-06-22; season and flags previously uninspected. [SEASON_PROTOCOL_0300.md](SEASON_PROTOCOL_0300.md), d57626fc418a0970d6fe108b99e9e59d58747248, preceded value access.

Exact original NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv, SHA256 f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485, 5,794,202 bytes. Header SHA256 7c8dd930f10c3c91c273afb58ef18fcf010c9d1e744d4d16b72dba86623550cb. Only semantic values Season, Date, Holdout_2024_25, Training_Eligible and Holdout_Flag. Fixed exact positions 1,2,40,57,58 confirmed before access. All source records included, no outcome/feature/eligibility selection.

CSV framing traverses other fields but their values are discarded without analysis or publication. No scores, prices, features, accounts, wagers or outcomes interpreted. Limits 20,000 records, 1 MiB logical record, 61-column width, 25 season categories, 8 categories per flag and 256 combined season/flag groups. Raw flag strings preserved, no boolean truthiness coercion, season boundary assumption or missing-data repair.

## New observed season and flag evidence

| Raw Season | Records | Earliest Date | Latest Date |
|---|---:|---|---|
| 2018/2019 | 1,312 | 2018-10-16 | 2019-06-13 |
| 2019/2020 | 1,143 | 2019-10-22 | 2020-10-11 |
| 2020/2021 | 1,171 | 2020-12-22 | 2021-07-20 |
| 2021/2022 | 1,323 | 2021-10-19 | 2022-06-16 |
| 2022/2023 | 1,320 | 2022-10-18 | 2023-06-12 |
| 2023/2024 | 1,319 | 2023-10-24 | 2024-06-17 |
| 2024/2025 | 1,321 | 2024-10-22 | 2025-06-22 |
| Total | 8,909 | 2018-10-16 | 2025-06-22 |

Observed season labels are YYYY/YYYY. Date ranges demonstrate why calendar/October splitting must not be assumed: the 2019/2020 season extends into October 2020 and 2020/2021 starts December 2020.

| Raw Training_Eligible | Raw Holdout_2024_25 | Raw Holdout_Flag | Records | Date range |
|---|---|---|---:|---|
| True | False | False | 7,588 | 2018-10-16–2024-06-17 |
| False | True | True | 1,321 | 2024-10-22–2025-06-22 |

Only these two flag combinations occur. No blanks, unexpected categories, flag contradictions or row exclusions. All 1,321 raw holdout-marked records belong to Season 2024/2025. All other seasons are training-eligible marked, 7,588 records. Raw holdout flags agree throughout, and observed training eligibility is complementary throughout.

Counts match authority declarations with development delta 0 and 2024/25 validation delta 0. Training-eligible maximum date precedes holdout minimum date; no date-range overlap. These are source metadata consistency results. Unique physical-game identities and execution membership are not yet established.

## Decision and limits

This verifies the original source's flagged development/holdout partition against the declared sizes and observed season/date boundaries. It does not prove that fitting used only these rows, that holdout outcomes were not used during selection, that coefficients were frozen before holdout, or that a 6,276-record chronological OOS fold was executed. The 6,276 declaration remains unverified. Do not label source holdout flags as certified untouched OOS.

Actual fitting, selection, split execution and original feature/quote availability remain blocked. No new model comparison, fit, promotion or operational change follows. Raw source unchanged.

Next N27-03/N27-04 task: preregister exact-key integrity using Season, Date, Away, Home, Game_Key and Physical_Game_ID plus already inspected holdout/training flags only. Verify nonempty exact keys, duplicate-ID/composite-key counts and whether any identity spans development/holdout partitions. Publish only aggregate counts/digests, no row examples or model outcomes. Preserve exact strings and report normalization assumptions before changing any identity representation. This is new eligible evidence; no repeat of closed season/date audit. No immediate user input required.

## Earlier model identities and metrics — unchanged

Frozen R3 NBA_AUTHORITATIVE_R3_20261029 and R4 NBA_PREVIOUS_PRODUCTION_R4_20261030 share NBA_MODEL_AUTHORITY_V2_V27 and original CONFIG/coefficients SHA256 df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771. Core R3 d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e, R4 774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864. V3 preserved. Dataset dates are coverage, not feature cutoffs or fitting receipts.

Earlier processed references cover October 16, 2018–November 5, 2026, 10,347 games per lane, distinct from the original 8,909-record source audited here. All nine November 6 board-matched games included without outcome selection, 7–9 prior games per team. Recorded quotes November 6 21:57:05.950647–22:04:41.160960 UTC precede R4/R3 freezes 22:11:50.257752/22:11:53.081143 UTC. Source USER_BOVADA_UNTIMESTAMPED leaves original feature/quote availability uncertified. Official finals retrieved December 27 support retrospective evaluation only.

| Earlier Nov 6 retrospective n=9 | R3 | R4 baseline |
|---|---:|---:|
| Margin MAE | 11.880177156 | 13.195627491 |
| Margin RMSE | 16.837697697 | 17.916613865 |
| Brier | 0.111675976 | 0.144720890 |
| Log loss | 0.398529641 | 0.473441168 |
| Total MAE | 12.803358189 | 12.803358189 |

All four R3 rankings survived nine single-game deletions; overlapping retrospective diagnostics do not provide confidence intervals or prospective validation. No pooled performance across separate 9/17/28/11 cohorts. Cumulative evidence remains 65 outcome-evaluated retrospective games, 390 reproduced forecasts, 3,640 independent feature checks, zero certified untouched OOS. New evaluation games/fits/certified OOS all zero. Calibration/error changes, prospective validation, returns, portfolio/Kelly and actual cash P&L unavailable.

## Tests, artifacts and full status

Function scripts/research/nba_original_season_flags.py SHA256 6432b218520db1919c47203ea3bfcbf20a602cdefd29e099b4d422e94ff57f83. Aggregate SEASON_FLAGS_0300.json SHA256 10fa06651b54d70d28413e4ee6a7d71c0363f8238a0f73a823324c868fd2014c. Call validate(original_dataset_path), serialize sorted keys indent2 JSON plus newline. Deterministic repeat, source immutability, synthetic mismatched/blank flag preservation, synthetic grouping date extrema, two invalid-category fixtures and two category-bound fixtures pass. Synthetic tests validate aggregation integrity, not model performance. Public readbacks and research-only diff verified; CI checked after publication.

N27-01 workbook metadata complete; N27-02 authority/receipt declarations complete for scope, execution chronology unresolved; N27-03 source identity/date/season/flag audit complete for scope, key integrity next; N27-04 evidence-permitted remaining gate pending; N27-05 December 28 6 AM close pending. Night plan unchanged, completed audits not repeated.

Formal MOD-01 in progress, FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Zero of 39 complete, one in progress, one partial, 37 pending. Global blockers original input/provider receipts, final-fit/selection/split execution records, historical feature/quote clocks, real zero-day/20/25-game transitions, 33 bridge exact-key gaps and original receipts for 47 bridge inputs.

Raw/private/account bytes outside public Git. Public writes only docs/research and scripts/research. Frozen R3/R4/V3, Plan A scoring, roles, tiers and sizing preserved; no merge, promotion or refit. Standing detailed reporting requirements remain persisted in docs/engineering-policy.md.
