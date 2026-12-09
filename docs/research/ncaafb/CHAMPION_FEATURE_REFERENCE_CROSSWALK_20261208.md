# Champion original41 feature/reference crosswalk — 2026-12-08

## Objective and hypothesis
Continue draft PR #26 at 159137761d546faadf6410ffd714e0ed02ac79b8 after reading the current Plan B, external verification-ledger evaluator and probability-output contract. The narrow next task is to match the recovered original41 calibration identities/slope/Z to the retained closure feature/reference frames, without replacing frozen membership or quote sources.

Hypothesis: the original41 can be traced to the saved closure feature frame and its cumulative sample-SD reference populations. Finding: all41 match by game ID, year/week and exact away/home names. Raw slopes and stored Z match to floating-point precision;16 cumulative season/week reference sets reproduce all41 Z values. This completes the numerical source crosswalk, not independent historical availability certification.

## Exact sources and population
Original saved sources, unchanged:
- NCAAFB_CONTINUOUS_SCORING_SUPPORT.zip (Library ID libfile_2fe83dd63f1481918ebd0b5a64020a86), SHA256 021852c4f025e4696f6b6161daae37347edee8d8e430a72201a7af45f0683b2e. Its slope_calibration_oct23/frozen_primary_population.csv has SHA256 cb85b4d2119d18e9dbfcece2f8db5fc079a806541797c6660860cf2fd50041c2, matching the retained continuous_scoring_oct23/source_hashes.json receipt.
- NCAAFB_CALIBRATION_CLOSURE_20261023.zip (Library ID libfile_e967d562c3208191a8f7bb8850a73d54), SHA256 87ba4bed5ed5aa90e11d073fe12d01972914f743d2dd07a1ce8d5ecd80433ea2.
- Closure audit/all_final_features.csv:1857 rows and1857 unique IDs across2021–25; SHA256 a5b0af6a75b1bd45acd03bd6c4c0ba92e138dc45ecd9105bb9a179991514e34c.
- Closure audit/final_selected.csv:66 unique selected games; SHA256 3619a4fed8a90f2c8f44c95710cf72fd10ee763facdfe9df88d8b44797238b5a.
- The closure's SOURCE_HASHES.json authenticates those two members, the reviewed replay/all_seasons/final_markets source bytes, and all41 matched audit/oddsYEAR_GAMEID.json members.
- [Machine-readable evidence](evidence/20261208_champion_feature_crosswalk/review.json) preserves exact member hashes, every reference-population ID-set hash and the41 provider-record member hashes. No transaction, stake, account or financial-return values are included.

Scope is exactly the recovered41:15 games in2023,16 in2024,10 in2025. Its ID set equals the2023–25 explicit-close subset of the66-row selected ledger. The25 older2021–22 selected games remain excluded. The primary-season reference frame contains1158 rows:363/395/400 in2023/24/25. These rows are normalization inputs, not1158 new forecasts or independent test games.

## Model identity, feature and quote chronology
Champion remains NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028; the41 are its inherited historical population from the original Continuous lineage. The four2026 Week8 additions and Shadow's separate762-training/142-holdout cohort are not reanalyzed or pooled into this task.

The reviewed closure FROZEN_SPECIFICATION.json declares sample SD over all late-season slope differences through the current pregame slate. Recovered source expressions construct within-season Week8+ populations, exclude December from this regular-season branch, and use prior-week rating checkpoints. Here only stored feature/reference consistency is checked: no least-squares fit, forecast, eligibility gate or scorer runs.

Stored schedule start_date/date fields identify event times, not input observation times. All41 original selected quote records have provider ID58, name ESPN BET, explicit close values, matching event references, exact away lines and exact selected-side prices. The frozen41's label ESPN BET 58 versus the closure's ESPN BET is reconciled through the raw numeric provider ID; it is not a sportsbook substitution.

A recursive scan of these41 matched provider objects finds zero keys containing time/date/modified/updated/asof/captur. Therefore they do not establish native quote observation/capture time. Retained code and retrospective schedule rows do not independently prove historical feature availability or the original training execution chronology.

## Method
Read original ZIP bytes without importing/executing archived programs. Validate source receipts before comparing values. Enforce unique IDs and exact population-set equality; join by game ID and check orientation/year/week. Compare raw slope/Z to the original41. For each represented season/week, select all stored same-season frame rows with week<=target week, enforce regular-season FBS/FBS Week8+ and non-December membership, calculate sample SD (ddof1), and compare original stored Z to original slope divided by that reference SD.

For each original selected contract, inspect only its pinned raw event/provider58 close object; compare line and selected-side price. Preserve the intermediate feature-frame line separately. No outcome regrading, posterior fitting, probability/gate/EV/Kelly recalculation or cash evaluation occurs.

## Quantitative results
|Season|Original41 games|Whole-season reference rows|Max raw-slope absolute difference|Max stored-Z absolute difference|
|---|---:|---:|---:|---:|
|2023|15|363|0|4.44e-16|
|2024|16|395|4.44e-16|2.22e-16|
|2025|10|400|1.78e-15|4.44e-16|

|Season|Target week|Cumulative reference rows|Sample SD|Matched calibration games|
|---|---:|---:|---:|---:|
|2023|8|54|4.15499328764362|4|
|2023|9|108|3.71235440546362|3|
|2023|10|170|3.37440015659627|3|
|2023|11|234|3.03016938775253|2|
|2023|12|298|2.80681518955023|2|
|2023|13|363|2.63579992976216|1|
|2024|8|59|3.53296625196612|5|
|2024|9|115|3.11266238241032|5|
|2024|10|163|2.93211744670589|1|
|2024|11|213|2.79331526660880|2|
|2024|12|266|2.61042056955508|1|
|2024|13|328|2.43901742506507|1|
|2024|14|395|2.33291884734838|1|
|2025|8|59|5.15913730468523|4|
|2025|9|112|4.40208506002417|3|
|2025|10|164|3.98171354044227|3|

All16 reference sets reproduce the41 Z values within8.89e-16 (acceptance tolerance1e-12). Sample SD is a descriptive input-normalization calculation, not a fitted probability calibration.

|Additional check|Result|
|---|---:|
|Exact calibration identity/orientation/year/week matches|41/41|
|Primary closing-selection ID-set matches|41/41|
|Raw provider58 close event/line/selected-price matches|41/41|
|Intermediate feature-frame lines differing from frozen calibration lines|32/41|
|Native observation timestamps recovered from matched provider objects|0|
|New independently timed prospective games|0|

The32 line differences are a source-stage distinction: the intermediate feature CSV retains older/master-derived market fields, while the final-selected ledger and frozen41 match the pinned provider58 close objects. Do not settle, score or validate the original41 using those intermediate lines. No historical source field is repaired or overwritten.

## Uncertainty, interpretation and authority
This is deterministic numerical lineage evidence, not predictive performance evidence. It closes the original41 feature/reference-value crosswalk and prevents accidental reuse of source-distinct intermediate spreads. It does not authenticate upstream observation timestamps, schedule completeness as-of, original rating execution, selection chronology or historical bookmaker availability.

No Brier/log loss, calibration slope/intercept, confidence interval, ROI, drawdown or actual cash P&L is newly estimated. Previous model-comparison results remain previous evidence. No superiority, new betting eligibility, sizing approval or promotion follows.

B1–B5/B8 remain Partial; B6/B7 Pending. No frozen model release, probability, original tier, eligibility, sizing or operational betsheet change; no modeldata import or account access.

## Verification and next task
Read-only assertions passed for41 unique IDs,1857 unique frame IDs,66 unique selected IDs, exact41 primary-population membership, source receipt hashes, exact orientation/year/week, stored selected fields, all16 normalization comparisons,41 provider event/line/price matches and absence of timestamp keys under the stated scan. Independent rerun is byte-identical to the retained crosswalk JSON. Existing scratch analysis was verified and completed for publication; it is not counted as a second experiment.

Documentation/evidence-only repository update; no application/research executable or test change. Earlier111 research tests are prior evidence, not rerun. Previous checkpoint workflow#522 passed. Inspect this commit's repository workflow after synchronization and report its observed state.

Next source task: trace the1158 primary-season feature/reference rows back to original retained seasonal schedules and calendar-week mapping. Audit source identities, result-inclusion cutoffs and available retrieval/execution receipts, especially the2023 schedule dependency external to the closure ZIP. Do not refit ratings or use event kickoff as an observation timestamp. Recover original connected artifacts if the exact schedule source is absent locally; retain precise missing fields and source distinctions.
