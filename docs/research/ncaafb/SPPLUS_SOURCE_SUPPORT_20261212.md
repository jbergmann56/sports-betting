# SP+ fixed61 source, units and timing support — 2026-12-12

## Objective and hypothesis

Test whether the original SP+ fixed61 fields support a correctly oriented, identical-game margin benchmark before calculating paired errors. Hypothesis: all fixed forecasts can be traced to the original published workbook, with explicit units, scope and timing. **Forecast value/identity support passes; independent chronology and same-time quote comparability do not.** This checkpoint is a descriptive source audit, not a new performance experiment.

Read VERIFICATION_LEDGER_EVALUATOR.md and the latest PLAN_B.md at branch head `3d44d106af10c18d5905f568d01e34ddeea04097`. The completed 61-final verification, ledger integration, calibration fits and season stability calculations were not repeated. GitHub reports PR #26 closed and draft; the explicitly designated research branch remains this checkpoint's source. No PR reopening or operational authority change occurs.

## Sources and inclusion

Original saved artifacts were read directly, not reconstructed from Git:
- `GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip` (persistent source `libfile_5d1408a5ee8081919992fa996312cf98`), members under `NCAAFB_SPPLUS_BASELINE/`: `README.md`, `NCAAFB_MODEL_COMPARISON_REGISTRY.json`, `BASELINE_IMPORT_VERIFICATION.json`, `install_sp_baseline.py`, `SPPLUS_FORECASTS.csv`, `SPPLUS_FORECAST_ACCURACY.csv`, `SPPLUS_PERFORMANCE_SUMMARY.csv`, and original `sources/SPPLUS_2026_3b055a2030034ae1.xlsx`.
- `NCAAFB_WEEK12_FROZEN_FORWARD_FUTURE61_V2.csv` (`libfile_940e7fc113308191ab28389072680782`), SHA-256 `fca61cfa25ede6ca6374ddc1bf7f1de17d09f1d6adba3c3312855a516bb7a70a`.
- `NCAAFB_WEEK12_COHERENT_SHADOW_V3_PREGAME.csv` (`libfile_c02ee03063a081919bb5056b9659cd27`), SHA-256 `d6313cff7d1fa3663ebaa07e32864f9165b7fbe09c2a9c5bb33bf11d17dd607c`.
- Later snapshot `NCAAFB_20261119_011437Z_CURRENT_RESEARCH/{SPPLUS_BASELINE.csv,SPPLUS_CURRENT_META.json,SPPLUS_CURRENT_SOURCE.xlsx}` inside the rolling archive.
- Saved `GAMBLING_PROJECT_SETTINGS_EXPORT_20261128.zip`, members `source_texts/39_NCAAFB_SPPLUS_RETROSPECTIVE_SUMMARY_20261119.json` and `source_texts/40_NCAAFB_SPPLUS_ML_INTEGRITY_AND_RETROSPECTIVE_REPORT_20261119.md`.

Published source: [Connelly SP+ workbook](https://docs.google.com/spreadsheets/d/1vwoVl-Dxy0es87Z9I1RTvFzr72Lb1fAkREfbLxbK-eg/edit). This audit uses preserved snapshot bytes, not a current download. Original workbook SHA-256 `3b055a2030034ae179829753df2a1003e47bdd89a06971c2ddd5c001b1c13fe3`.

Include every game in the immutable fixed61 roster, November 19–21, 2026 CT; one forecast per physical game, regardless of model tier, direction or result. Exact forecast IDs locate source sheet/row; canonical team aliases follow the original importer. All 61 teams pairs are in its 138-team FBS ratings reference, so no FBS/FCS exclusion is required **for this fixed roster**. This is snapshot classification, not a universal historical division map. No later games, refresh duplicates, or outcome-selected subset is added. The original 812 rows across weeks 0–12 and older retrospective cohorts are separate denominators.

## Identity, units and method

External model: `NCAAFB-SPPLUS-PUBLISHED-BASELINE-V1-20261117`, published SP+ benchmark, not a production betting model. Shadow: `NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119`; frozen coefficient 0.3930206998877582 is unchanged. Champion V2 and Continuous challenger are not re-scored.

Read the importer as text; do not execute its database-writing entrypoint. Reproduce its source-row transformations independently:
1. Projected winner at home: positive published projected margin; winner away: negative margin. Thus SP+ is **home minus away points**. Shadow and market fields are **away minus home points**; a later margin comparison must negate SP+ once.
2. Projected total = source reference O/U plus signed published O/U difference (Over plus, Under minus), not rounded score sum.
3. Home win probability = published winner probability when home wins, otherwise its complement. This rounded probability supports a separate ML benchmark only.
4. Compare source identities, values, source kickoff, declared observation, fixed quote and Shadow freeze fields. Preserve clock conflicts separately from team/value matches. No fuzzy join or clock repair.

| New source-support result | Fixed61 result |
|---|---:|
| Unique fixed games / exact source-row mappings | 61 / 61 |
| Margin, total, home win probability matches | 61 / 61 each |
| Team identity or forecast-value mismatches | 0 |
| FBS-vs-FBS / broader FBS-FCS | 61 / 0 |
| Workbook kickoff matches / conflicts versus fixed roster | 60 / 1 |
| Declared SP+ observation before frozen kickoff | 61 |
| Declared SP+ observation before original quote | 0 |
| Available source publication timestamps | 0 |
| New independently certified chronology/prospective admissions | 0 |

The later workbook has a different byte hash, `672861d73f3002d099ac70300301b84279458efc85bee625252a3cd745c412a8`, and metadata capture `2026-11-19T01:18:00.279043+00:00`. All 61 margin/total/probability values equal the original snapshot within 1e-12. It is not substituted for the original forecast or treated as an independent observation receipt.

## Chronology and uncertainty

| Event | Retained time or limit |
|---|---|
| Original quote, all61 | 2026-11-17 13:44:23.846721 UTC |
| SP+ recorded observation, all61 | 2026-11-18 03:21:35.780155 UTC |
| Observation after quote | 13.6199815 hours (about 13h37m) |
| Observation before fixed kickoff | 45.1401–96.1401 hours |
| Shadow freeze | 2026-11-19 14:49:08.979391 UTC |
| Freeze before fixed kickoff | 9.6808–60.6808 hours |
| Frozen feature declaration | Completed 2026 week11 on Nov15; independent input availability remains unverified |
| SP+ publication time / internal training cutoff | Unavailable |

Crucially, importer line 66 derives `captured` from `datetime.fromtimestamp(source.stat().st_mtime, timezone.utc)`. Its persisted observed timestamp is a **file-metadata-derived declaration**, not independent native acquisition evidence. Hashes authenticate reviewed bytes, not when they existed. README/import verification/registry are corroborating saved declarations, not three independent clocks. No original capture receipt is established by the reviewed artifacts.

Texas A&M at Oklahoma, game `401856752`, forecast source `FBS Week 12` row22: workbook kickoff November21 **17:00 UTC**, fixed/Shadow kickoff **20:45 UTC**, difference **−225 minutes**. Same teams/date/forecast values; preserve both clocks. Do not certify an exact-time official join or silently move the event. The observation/freeze still precedes either declared start, but that inequality does not settle which schedule clock was correct.

SP+ spread and total probabilities, EV and Kelly remain **UNSUPPORTED_NO_VALIDATED_CONVERSION** under PROBABILITY_OUTPUT_CONTRACT.md. Rounded published ML probabilities are uncalibrated; no artificial residual SD, p=.5 fallback, calibration refit or eligibility expansion. Margin MAE/RMSE, paired error intervals and any new return metrics were **not calculated this run**. A source-support audit has no predictive performance uncertainty interval.

## Earlier evidence, separated from this run

The source's existing forecast-accuracy report already contains a **122-game retrospective** margin MAE 13.44918 and RMSE 17.72893, plus ML Brier .208202 and log loss .606686. Its preserved Week10/11 report compares SP+ versus market ML Brier .208202 versus .197864 and log loss .606686 versus .579778. These are earlier post-result snapshot diagnostics, not recomputed results, not the fixed61 cohort, and not prospective evidence. The initial baseline summary reports zero verified paired quote games. An old archive import-verification file is not a new modeldata import receipt.

The previously reviewed 61 official finals remain accepted; no website verification, settlement import, outcome replay or historical ledger integration was repeated.

## Validation, decision and next task

Source assertions pass for workbook hashes, 812 unique forecast IDs, 138-team reference, 61 unique fixed/Shadow IDs, team orientation, all three numeric transformations, exact fixed/Shadow quote and observation clocks, and declared quote < observation < freeze < fixed kickoff. Source workbook kickoff discrepancies are recorded rather than forced to pass. A second full audit produces byte-identical JSON. These are source/data assertions, not unit/model regression tests; no production or research scorer code changed.

[Per-game source and timing evidence](evidence/20261212_spplus_source_support/source_support.json) records exact workbook rows, both clocks, source hashes and later-snapshot differences. Documentation/evidence only. GitHub checks are inspected after synchronization; no new CI success is asserted without a run.

This narrow prerequisite is complete. B5 SP+ benchmark remains Partial; B1–B5/B8 overall Partial, B6/B7 Pending. Standing per-run reporting instructions already persist in docs/handoff/MODEL_ANALYSIS_REPORTING.md and remain intact. No model, probability, tier, eligibility, sizing, operational sheet, source archive, cash P&L or modeldata authority changes.

**Next:** implement a research-only, hash-pinned paired margin MAE/RMSE evaluation on the original fixed61 SP+/market/Shadow game IDs, using the existing all61 primary verification ledger. Preserve the one clock conflict and home/away sign distinction; report game-level paired uncertainty and label retrospective diagnostics. Do not convert margins to cover probabilities or call this a same-time/prospective test. Historical independent feature/training observation receipts and Week13 exact native quote/feature execution evidence remain the gates for genuine multiweek validation.
