# 02:00 checkpoint — night beginning December 20, 2026

Recorded December 21 at 02:07 America/Chicago; night ID 20261220 and the existing PLAN.md remain unchanged. Resumed from verified 01:00 head b8dee6041e9983e695e74efe9f992ecc6c034b5a. The N20-04 history-to-feature protocol was committed before analysis at a890afd2f494d83fc0a9080a2f6ec14a32d946f3. Existing research branch research/nba-oos-metadata-20261208, draft PR60; no merge.

## Objective and hypothesis

Test whether independent reconstruction from the original selected HISTORY_ASOF snapshots reproduces all 28 saved features per model/game for the 17 November games. Baseline: model-specific archived feature CSVs. Predeclared primary method includes R3's original score-correction overlay; the control omits it. Tolerance 1e-10 in raw feature units. No fitting, outcome joining, model selection or operational scoring changes.

The 11 margin/ML inputs and 18 total inputs share season_stage once: 28 distinct features × 34 model-game pairs = 952 checks, not 986 independent values. Preserve all selected games and every feature, including failures if present.

## Exact sources and chronology

- Private original NBA_V414_CONSOLIDATED_OFFLINE.zip, Library libfile_1419ee17373481919b416e7261e861d7 version1, SHA256 52ed64a11d1befbe8d85f662bac5581edc2cccde8e02dfa2c6e027fe97f76e65.
- The fixed NOVEMBER_COHORT_0000.json selection manifest, SHA256 ee76fffe3d58fb9e5f259fe77a26e869c2cc2803361cdb1dd96c45daf6332846.
- platform/live_platform/runs/0507e090db46448dbee606da and runs/e50793d0f367aaaebc88a28c: HISTORY_ASOF.csv, PREDICTIONS.csv for game identity, frozen_r3/NBA_V27_OCT29_FEATURES.csv and frozen_r4 equivalent. Nine source paths including the correction master are pinned in NOVEMBER_HISTORY_0200.json.
- platform/live_platform/frozen_r3/data/corrected_historical_master.csv, SHA256 2b9ce96b7f63140468e2e03acecf58dff8080ce553676e4ba0f4e007858e692a; 8,909 unique correction keys. Archived frozen_r3/nba.py explicitly overlays Resolved_Away_Score/Resolved_Home_Score by Game_Key before state construction. Source inspected only, never executed.
- Independent research helpers retrieved from GitHub baseline: scripts/research/nba_margin_feature_audit.py, blob e3ff0af27ca91dfe9854e865becd25ede7df9c38, SHA256 5ca1ddb3a9ed29f5a9d03a776eeccde2862c38245c65f91c232c42cbe3c28d56; nba_rolling_feature_audit.py, blob 572e9cba0b0245bb257e8566e1941a2ffd48116d, SHA256 539a664ab0b5fa16a0247206e9feda129ccc6f38e3f1a4bda71cfdeb4da303ce.

Protected releases NBA_R3_20261029, NBA_R4_V27_20261030 and NBA_V3_FULL_MARKET_20261122 remain unchanged. Broad/V3 mapped probabilities are excluded from feature validation.

Cohort: November22 seven games, November23 ten games. Original 443 prediction rows include 11 nonBroad rows excluded from paired inventory; 216 contract pairs yield 36 game-capture observations reduced to 17 games, removing 19 repeats. Selection remains earliest timezone-aware receipt time, scoring time, batch ID, without outcomes or prices. No exclusions added tonight. Team appearances have 14–18 prior current-season games; none represent first-ten-game or zero-day coverage.

Selected receipts range 2026-11-22T19:48:30.740079+00:00 to 2026-11-23T13:45:37.169475+00:00. Histories start in 2018 and end November21/22 before their respective slates. All rows must precede the target date; duplicate history keys and ambiguous model/game keys reject. Previously verified local receipt<=score<start order is retained, not independent clock/provider-creation authentication.

## Methods and new numerical findings

Reconstruct Elo, prior/cumulative/rolling margins, EWMA, rest and fatigue from prior history with model-specific season reset, R3 fatigue signs and EWMA seeding. Reconstruct current-season rolling points for/against, league average total, rest/fatigue and season stage independently. Require the two season_stage calculations and prior-game counts to agree before combining. Team strings remain exact, with no alias merging. R3 overlay is applied only in research memory, while R4 uses the original saved history.

| Primary reconstruction | R3 | R4 | Combined |
| --- | ---: | ---: | ---: |
| Distinct feature checks |476|476|952|
| Passed within 1e-10 |476|476|952|
| Maximum absolute difference |0|0|0|

All 952 feature values match exactly. This advances 01:00's parameter arithmetic to independent history-to-feature reconstruction for this selected population.

| Predeclared control: omit original R3 overlay | R3 | R4 |
| --- | ---: | ---: |
| Passed |459/476|476/476|
| Failed |17|0|
| Failed feature |elo_diff_home|none|
| Maximum absolute difference |0.0009555258980071812|0|

The frozen overlay changes 82 historical score rows in each selected snapshot. These are overlapping histories, not 164 independent corrections, and the corrections were already part of frozen R3. Omitting an original transformation is a diagnostic control, not a challenger or a new edit. Primary parity resolves every control mismatch; original bytes and recorded forecasts are unchanged.

Earlier December reconstruction covered 1,568 distinct feature values. Combined correctness coverage is now 2,520 values across 45 unique game identities, 90 model-game pairs. Together with 270 earlier verified structural forecasts, the retained feature-to-output chains are internally reproducible. These are correctness counts, not 45 OOS admissions or pooled performance results.

## Earlier predictive evidence, unchanged

The December14 private snapshot remains SHA256 15c4ef5a8140896148eeddf22aa146b50d8799dbe834639fed63e806e2c7568d; exact original pins reside in ../night-20261219/CANDIDATE_ADMISSION_0000.json. December selection: 59 captures to 28 unique games after 31 repeats removed; six selected runs; December8=2, December10=12, December11=1, December12=8, December13=5. All 28 official ESPN final joins, zero outcome exclusions. Histories precede slates; 26 direct pregame checks plus two external December8 receipt references. Recorded fixed-clock completion-field limitation remains.

| Earlier retrospective metric, not rerun here | R3 | R4 |
| --- | ---: | ---: |
| Margin MAE |13.583007|13.631843|
| Margin RMSE |16.898746|16.891659|
| Total MAE |14.621056|14.621056|
| Structural ML Brier |0.272226|0.272618|
| Structural ML log loss |0.755830|0.754517|

Mixed rankings, sparse correlated 28-game/five-date coverage and prior ML date sensitivity prevent superiority claims. Both ML losses exceed fixed50/50 Brier0.25/logloss0.693147. No November outcomes joined. November accuracy/calibration/ROI and associated uncertainty intervals remain unavailable. New error/return evaluation games0; certified untouched OOS games0; no prospective forecast, Kelly validation or reconciled actual cash evidence.

Feature parity does not authenticate historical scores, coefficient final-fit/selection timing, quote clocks or untouched holdout status. This bounded audit requires at least ten current-season games, and observed minimum14; it does not certify opening-season fallback or all live inputs. No inference about wagering eligibility or promotion follows.

## Verification and reproduction

New script scripts/research/nba_november_history_features.py at ade8eccb46f5e7ef8fab3bd86e5483ff55e8920f; aggregate NOVEMBER_HISTORY_0200.json at c303d3b74c6c0538e145162bf0e256546e54cb2a.
Script SHA256 e10240935681f7b800235ac2a8df14c7d8777a8e304cd08d5c06449269bf7af1; aggregate SHA256 83ddb9a4ecb35147dfd2f458b14bca0611ec3498566c7491d2f35292ba09bf5f.

Reproduce from a repository checkout containing the two pinned research helpers: import the new script as module a; r=a.validate(original_archive_bytes, exact_midnight_manifest_bytes); serialize json.dumps(r,indent=2,sort_keys=True)+'\n'. No new command entry point. Standard-library only. Raw source corrections applied in memory; no database, account, fitting or original scorer execution.

Tests passed: 952 primary feature comparisons, complete result repeat, 12 analytical synthetic feature checks across both models, four negative rejections (altered archive, altered manifest, altered correction source, same-day history). Control 17 Elo deviations are reported expected diagnostic differences, not suppressed. No repository-wide operational parity suite claimed. Previous 01:00 head Research path guard and Verify repository contracts both passed, verified fresh. New-head CI separate/pending at publication. Public additions contain safe aggregates, fingerprints and research code only.

## Decision, blockers and full plan

Research-only decision: the selected November histories reproduce all saved feature inputs when original R3 corrections are respected. N20-04 feature reconstruction substep complete. Do not mark MOD-01 or full FEAT-01 certification complete.

Next bounded task: verify unique official final-result coverage for these 17 selected games without changing capture selection. If all required result/provenance checks pass, predeclare paired retrospective error/probability diagnostics; report incomplete joins explicitly and retain chronological OOS qualifications. This is independent eligible work while certification provenance remains unresolved.

N20-01: selected build/export lead inspected and closed; chronological admission blocked on original final-fit/selection records tied to frozen coefficients, 33 of47 November6–11 bridge corroborations, and recorded-clock/input-availability limitations.
N20-02: bounded synthetic boundary complete; real zero-day/first-ten validation pending.
N20-03: November selection and coverage complete as substeps; full admission pending.
N20-04: November arithmetic and independent feature reconstruction complete; official outcome coverage next.
N20-05: closing reconciliation pending06:00 December21. Same plan across midnight; opening,23:00,00:00,01:00 and this02:00 checkpoint recorded. No user file-location action needed; eligible independent work remains.

Full39 formal tasks: MOD-01 in progress; FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Canonical all-sport detailed reporting instructions remain persisted. Frozen releases, PlanA operational scoring, roles, tiers, sizing and authorization unchanged. No promotion or merge.
