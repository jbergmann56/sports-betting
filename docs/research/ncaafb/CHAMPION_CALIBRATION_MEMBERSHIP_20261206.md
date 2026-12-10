# Champion calibration population recovery — 2026-12-06

## Objective and result
Continue PR #26 from 231e9bf9ccd18c755be7cab2e8aea7fbdc5c503d. Test whether the exact original 45-contract Champion calibration membership can be recovered without substituting Shadow's historical cohort or rebuilding a population. The original frozen 41-game ledger and four explicit Week8 additions are recovered from saved source packages. Their group/outcome counts reconcile exactly to the frozen V2 authority. This closes the membership-inventory subtask, not historical point-in-time certification.

## Sources and scope
- Original saved NCAAFB_CONTINUOUS_SCORING_SUPPORT.zip, Library ID libfile_2fe83dd63f1481918ebd0b5a64020a86; created 2026-10-24T04:52:32.847787Z, independently rechecked against current file metadata.
- Member slope_calibration_oct23/frozen_primary_population.csv, SHA256 cb85b4d2119d18e9dbfcece2f8db5fc079a806541797c6660860cf2fd50041c2. The package's continuous_scoring_oct23/source_hashes.json records this exact hash.
- Original NCAAFB_CONTINUATION_AND_FROZEN_VALIDATION_20261028.zip, Library ID libfile_7c9b3a02a1788191b9f3e437d0b96739. Member current_baseline/week8_model_result_ledger.csv SHA256 ec3518dc39b1e9f19a1b8b4317e0ca319982d6ea7741480769717fd8667091e7.
- Retained NCAAFB_CALIBRATION_CLOSURE_20261023.zip, Library ID libfile_e967d562c3208191a8f7bb8850a73d54, inventories audit/final_selected.csv (66 rows) and audit/all_final_features.csv (1857 rows); these are next-step lineage candidates, not adopted replacements.
- [Aggregate machine-readable evidence](evidence/20261206_champion_calibration_membership/review.json) pins all three archive hashes and selected member hashes.
- Current Git authority legacy_models/ncaafb/authority.json blob f64f7b1a71eeeb5f17ce9236b56ad7385996a164.

Only nonfinancial source members/fields are analyzed. Archive account transactions, exposures, bankrolls and ticket records are excluded. Broad Library searches included calibration/frozen41 and exact titles; the NCAAFB ZIP-title inventory located the original support and closure packages. Earlier rolling/recovered daily packages carry authority/normalization sources but do not replace the original calibration ledger.

## Model and chronology
Champion: NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028. Original 41 rows are 2023–25 named explicit-close higher-slope underdogs at |Z|>=1.243: 15 in 2023, 16 in 2024, 10 in 2025. All 41 identify ESPN BET 58 / close; these are not verified historical Bovada captures. Group boundaries remain Moderate [1.243,1.75), Strong >=1.75.

The four 2026 Week8 additions are selected exclusively by the saved CalibrationEligible=True field from 168 market rows over 56 games. No alternate model, price gate or reconstructed selection is used. Source FeatureMaxWeek=7, source save time above and original continuous forecasts precede the four saved kickoffs. Exact native bookmaker capture is blank. The V2 family was adopted after those outcomes; this is sequential calibration evidence, not untouched V2 prospective validation.

The original41 ledger has no per-game quote-capture, feature-observation or score-execution timestamp columns. A source ZIP save time cannot authenticate the 2023–25 feature-generation chronology. No new independently timed prospective games are admitted. Shadow's separate 762-training/142-holdout population is untouched.

## Method and quantitative findings
Read ZIP member bytes without executing included scripts. Verify original41 hash against its retained receipt, unique game IDs, group labels against stored Z boundaries, original outcome counts, and four saved admission flags. Compare count totals against authority.json; do not fit posteriors or recalculate probabilities, eligibility, EV or Kelly.

| Population | Moderate W–L | Strong W–L | Total W–L |
|---|---:|---:|---:|
|Original frozen41 |14–14 |11–2 |25–16 |
|Four Week8 additions |0–3 |0–1 |0–4 |
|Combined calibration45 |14–17 |11–3 |25–20 |
|Frozen V2 authority |14–17 |11–3 |25–20 |

| Week8 selected side | Game ID | Group | Saved outcome |
|---|---|---|---|
|Ole Miss |401856732 |Moderate |L |
|Houston |401856837 |Strong |L |
|Tulane |401862811 |Moderate |L |
|Western Michigan |401866450 |Moderate |L |

These are recovered source counts, not independently reverified finals or a new backtest. No return, actual cash P&L, calibration slope/intercept, Brier/log-loss, uncertainty interval or superiority claim is calculated in this run. The count reconciliation explains the population update; it does not quantify predictive quality or justify a model change.

## Verification, limitations and impact
Read-only assertions passed for original hash receipt, 41 unique original IDs, four admissions, stored group/Z consistency and exact combined authority counts. Current saved-file metadata independently matches the Week8 artifact-save declaration. No new application or scorer code and no new unit tests; earlier 111 combined research tests remain prior evidence, not rerun here. Documentation/evidence only. No financial records are published.

Missing: exact historical rating/reference-population source lineage, per-game as-of observation evidence and native quote/execution receipts. Stored provider58 close labels do not establish current operational bookmaker authority. Aggregate group equality is necessary provenance evidence, not a substitute for per-game feature/timing validation.

B1–B5/B8 remain Partial, B6/B7 Pending. No frozen model, probability, tier, eligibility, sizing or daily betsheet change, wager, modeldata import or actual cash inference.

## Exact next task
Match the recovered41 identities and stored slope/Z values to the original closure/support feature/reference frames and manifests. Record exact inclusion/exclusion and reference membership by season/week; audit independent timestamps separately. Keep later reconstructions and source-distinct prices explicit, do not run a scorer or refit, and do not silently select among alternative reference populations. The66-row closure selection is only a source lead until an exact41 crosswalk passes.
