# NBA Plan B — 1 AM checkpoint, December29,2026 Central

Night **20261228**, slot **1AM December29**. Resume verified manual evaluator recovery at8801af5b35fcc8b09f9143b6951c8b9c10a8323c, preserving the [same opening plan](PLAN.md). Read live Page and no Agent Instructions were present. [Protocol](PROTOCOL_0100.md) recorded before analysis. Highest unfinished supported task is N28-04 source admission/normalization. Manual61-group evaluator and11-group exact reference are earlier verified work, not rerun or counted again here.

## Objective, hypothesis and baseline

Check for newly available target-window source records; otherwise test an exact, fail-closed research normalization step before candidate hashing/admission. Hypothesis: frozen structural predictions can be mapped from original paired CSV schemas without substituting selected-side or market probabilities, and diagnostics can retain missing individual game counts explicitly. Baseline is no implemented exact normalizer and zero certified untouched pairs.

R4 **NBA_PREVIOUS_PRODUCTION_R4_20261030** remains baseline, R3 **NBA_AUTHORITATIVE_R3_20261029** challenger, V3 **NBA_V3_FULL_MARKET_20261122** separate. Source/config fingerprints remain fixed by the admission protocol. No scoring/refitting, feature recomputation, promotion or operational change.

## Sources and coverage

Fresh scoped Drive metadata returned **16 backup folders**, no continuation cursor. Latest remains **db_backup_20261228T160646Z**. NBA daily/runs has **23 date folders**, latest **December28**. A scoped search for capture folders created/modified after the pinned snapshot returned **0**, no cursor. No new timestamped target-window source was identified in these scopes. This is not a claim that every mutable export is identical or that operational captures failed.

The already verified Dec28 snapshot SHA256 `cc5c0384e97f20b293f0605986ec1574f509c1830a4845d107215337165a2056` still supplies the prior inventory of57 NBA LIVE manifests and zero Dec29–Jan25 records. Those counts are carried forward, not re-audited.

Only four CSV **headers** were inspected from the latest previously audited NBA run in that snapshot, with exact byte hashes checked. No row-level predictions/results were extracted, scored or graded.

| Original stage path | Candidate evidence field | Header columns |
|---|---|---:|
|features_r3.csv|features_R3|36|
|features_r4.csv|features_R4|36|
|forecasts_r3.csv|forecasts_R3|34|
|forecasts.csv|forecasts_R4|34|

[Safe schema references and hashes](RESULTS_0100.json) record exact file SHA256 and all headers. Raw CSV/database/account content remains private. Frozen producer source at legacy_models/nba_r3/scoring_core.py and nba_r4/scoring_core.py was read only to verify the schema/season-stage formula. No reviewed replay or historical attribution was repeated.

Eligible real population remains the fixed **December29–January25** slate window, with original pregame source/feature/quote chronology and immutable selection required. No target candidates were normalized or admitted. The tests use **one fictional base game**, repeatedly modified across cases; these are synthetic controls, not additional observations. Actual target game count and capture completeness remain unavailable.

## Exact mapping and new schema finding

The normalizer reads the candidate's pinned bytes, requiring exact supported headers, row widths, paired game identities, frozen releases, unique feature rows and exactly Moneyline/Spread/Total forecast rows. It maps:

| Normalized field | Raw structural column | Deterministic forecast-row anchor |
|---|---|---|
|p_home|Structural_Home_Win_P|Moneyline|
|margin|Model_Home_Margin|Spread|
|total|Predicted_Total|Total|

Require all three raw forecast rows to agree with the selected feature row within the existing absolute1e-8 tolerance. Canonical market anchors keep normalization independent of CSV row order. **Model_P, Selected_NoVig_ML_P, odds, EV and tiers are not substitutes.** Changing selected-side/market probabilities in tests leaves structural normalized outputs unchanged.

All selected feature fields must be finite. Raw forecast Result must be blank, including other rows in the supplied source file, before any normalized candidate is produced. Source-byte changes, outcome contamination, bad game/release/market identities, nonfinite values or mismatched structural predictions fail closed. Selected freeze times must match the candidate's maximum per release, with all selected rows between scoring start and model registration. Independent receipt/provider/history/authentication remains external; no PASS flag or digest shape alone proves eligibility.

**The feature f_season_stage is the arithmetic mean of two teams' game counts.** Individual game-count fields are absent in these headers. Both(20,20) and(19,21) yield an average20, but the predeclared categories differ:

| Independently supplied team counts | Average stage | Fixed diagnostic |
|---|---:|---|
|20 /20|20|BOTH_AT_LEAST_20|
|19 /21|20|MIXED|
|No individual counts|20|UNAVAILABLE|

Therefore the average is never used to infer the fixed stage category. Optional individual counts require matching game identity/history digest, explicit audit digest, nonnegative integers and consistency with each model's stored average. These are provenance consistency checks; actual count authentication must still be supplied separately. Without counts, primary prediction normalization remains available and the stage diagnostic is explicitly unavailable. Paired0/1 B2B fields must agree across features and forecast rows for the fixed fatigue diagnostic.

Enrich a deep copy with predictions, segment metadata and source/schema provenance **before** admission canonical hashing. Reject already normalized/locked candidates. The normalizer never admits a game, computes a forecast, sets tiers or writes a database.

## Numerical findings and validation

[Research normalizer](../../../../scripts/research/nba_prospective_normalization.py) at **6ecc9a8310a5a4fc174a05976f82484153afa0b0** and [tests](../../../../scripts/research/test_nba_prospective_normalization.py) at **cab885c97b28b36d2eb5f9d4d41573f2a5157965** passed **57 check groups**. Exact GitHub-source repeat reproduced the entire test summary.

Controls cover hash mismatch, missing files, header/width errors, duplicate or missing games/markets, wrong releases, nonfinite/out-of-range predictions, contaminated Result/candidate fields, inconsistent B2B/freezes/predictions, ignored selected-side probabilities, deterministic market anchoring, missing and pinned individual counts, immutable inputs and prediction/segment inclusion in the selection hash. An initial56-group version was refined before publication to make tolerated rounding differences independent of row order; the saved57-group version is the verified result.

| Result | Count/status |
|---|---:|
|New normalization controls passed|57|
|Schemas pinned/inspected|4|
|Feature/forecast column counts|36 /34|
|Synthetic base games|1|
|Real target admissions/evaluations|0|
|Target outcomes read|0|
|Certified untouched R3/R4 pairs|0|

No new real MAE/RMSE, Brier, log loss, calibration, paper returns or actual cash-P&L metrics were computed. All such prospective metrics are **unavailable**. Synthetic mapping checks are not evidence of model accuracy, profitability or complete source authentication.

## Changes, decision and remaining work

New: exact source normalization function with57 passed controls/source repeat; explicit missing-stage handling; fresh source metadata confirming no new inspected target source. Earlier manual evaluator61/11 and source-trace13 checks remain separate completed work. Earlier failed executor attempts remain historical and are not reclassified.

Decision: the research normalization substep is verified on synthetic schemas. **Do not certify or grade real prospective pairs without source authentication and private selection locks.** Preserve2,632 historical replay pairs,154 graded retrospective captures(65+89,unpooled),four pending Dec28 finals and zero certified untouched pairs. No refit or promotion.

N28-01 scoped discovery and N28-03 synthetic eligibility complete. N28-02 original fit/selection execution open. N28-04 normalization tests complete as a substep, real source authentication/admission and independent evaluation remain open. N28-05 remains the6AM close. Opening,11PM,midnight and1AM checkpoints exist; this new scheduled slot is counted once, manual continuations separately.

Formal39-task status unchanged:0 complete,1 in progress,7 partial,31 pending. MOD-01 in progress; MOD-02–05,MOD-07–08,FEAT-01 partial. MOD-06/MOD-09,EXT-01–10,FEAT-02–11,SIZE-01–09 pending.

Exact next task: at the next slot check scoped newer-source metadata. If target candidates appear, authenticate original source/clock evidence and team-count provenance, normalize bytes before candidate lock, then query only admitted finals. If none, advance the independent source-authentication report contract tying exact artifact hashes, game/run identity and clock witnesses to normalized candidate fields, using synthetic fixtures and existing verified audit schemas; do not accept bare PASS flags or invent actual records. Original fitting/selection and nested execution remain blocked by missing authenticated evidence, with original-chat access unavailable. No user action needed for the next independent test.

Do not repeat completed57 normalizer,61 evaluator,11 finite reference,13 source-trace,25 calendar groups or reviewed cohorts without changed inputs/new failure. Keep frozenR3/R4/V3 and PlanA; no registry,runtime,capture,tier,sizing or promotion changes. Update/read back the same Page with1AM, both headings, last completed night, all manual notes and all39 tasks. Keep the existing hourly handoff active.
