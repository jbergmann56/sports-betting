# N28-04 — Evaluator recovery and completed synthetic-control checkpoint

Manual continuation **2026-12-29T00:57:11-06:00**, night **20261228**, after the scheduled midnight slot. Same approved plan. No additional scheduled run credit. Latest predecessor is the verified decision-source audit.

## Objective and plan adjustment

Finish the pending synthetic evaluator validation for MOD-01/MOD-07/MOD-08 while preserving outcome-blind prospective admission. R4 NBA_PREVIOUS_PRODUCTION_R4_20261030 remains the baseline, R3 NBA_AUTHORITATIVE_R3_20261029 the challenger, and V3 NBA_V3_FULL_MARKET_20261122 separate/frozen. This tests research evaluation arithmetic and integrity boundaries; no frozen model scoring or parameter fitting.

The executor initially remained unavailable. Existing verify.yml and research-path-guard.yml were inspected read-only: they do not invoke the scripts/research evaluator suite. No exposed connector dispatch route was available, and no workflows, runtime code or tests outside research paths were modified. One targeted lookup of original membership records in the named Gambling chats returned INVALID_ARGUMENT; it supplied no source text. This remains an access limitation.

The [recovery protocol](EVALUATOR_RECOVERY_PROTOCOL.md) added an independent exhaustive unequal-week reference while execution was pending. The executor then recovered. The harmless connection probe completed, the previously published55-group suite repeated successfully from GitHub sources, the six planned additions/two guards passed, and the expanded61-group version was saved and repeated from GitHub. Earlier failed-to-start attempts remain distinct historical interruptions, not retroactive passes.

## Sources, populations and chronology

- Saved admission assembler `scripts/research/nba_prospective_admission.py`, unchanged.
- Evaluator `scripts/research/nba_prospective_evaluation.py` at **7cea4887f75026a11d62c490b74f18ca6df0a987**.
- Suite `scripts/research/test_nba_prospective_evaluation.py` at **ae9c3f52420e58701cfc18a03d455ab61b43ce30**.
- Exhaustive reference `scripts/research/nba_unequal_cluster_reference.js` at **11015ddfceb5adcd56ecc6ed660aa07b58d2e62b**.
- [Prior evaluation protocol](PROSPECTIVE_EVALUATION_PROTOCOL.md), unchanged fixed Dec29–Jan25 window, paired margin-MAE endpoint and secondary error/probability/calibration methods.

All inputs are synthetic. The primary fixture reuses four fictional games on December29,January5,January12 and January19, with105–100 finals and directly assigned R3/R4-label predictions. Those are not outputs from frozen model scorers. Auxiliary tests mutate the same fixture; they are not additional observed games. The unequal-week math reference has ten fictional paired-loss observations in four blocks and256 equally likely ordered block resamples.

Synthetic clocks require pregame inputs/receipts/freezes and per-decision lock before each final's analysis-access time. A simulated January26 report clock exercises fixed-close behavior. No actual target finals, account data, private source rows or historical game cohorts were queried. Upstream release/feature/quote source authentication remains separate; digest-shaped fixtures and PASS markers cannot establish it.

## Newly completed controls and results

The suite now passes **61 groups**, up from55. Count this as six additional controls, not116 tests or additional model-validation games.

| Added control | Verified result |
|---|---|
| Nonconstant total errors0 and3 | RMSE **2.1213203436 = sqrt4.5**, rather than MAE1.5 |
| Away-win probability0 boundary | Finite zero log loss for the correctly certain event |
| Unequal-size calendar weeks | Paired game-weighted point difference **−0.6**; seeded interval **[−2,1.3333333333]** |
| Opposite and zero primary differences | Conditional R4-favoring result and inconclusive zero boundary |
| Outcome/account-contaminated admission bundle | Rejected |
| Admission outcome_status changed from PENDING | Rejected |

The two explicit lock-contamination/status guards are now in the saved evaluator. All earlier55 controls still pass, including source/receipt immutability, unadmitted outcomes, missing/conflicting finals, duplicate handling, per-game lock clocks, incomplete-sample gating and zero/one probabilities without silent clipping.

The base four-game arithmetic fixture remains unchanged:

| Metric | Synthetic R3 label | Synthetic R4 label | Difference |
|---|---:|---:|---:|
|Margin MAE|3|5|−2|
|Total MAE|0|1|−1|
|Total RMSE|0|1|−1|
|Brier|0.16|0.25|−0.09|
|Natural-log loss|0.510825624|0.693147181|−0.182321557|
|Fixed-band ECE|0.4|0.5|−0.1|

These are expected arithmetic values, not NBA findings or performance forecasts.

## Unequal-week reference

Four synthetic blocks have (paired loss delta,game count): **(−2,1),(+2,2),(0,3),(−2,4)**. The original game-level statistic is(−2+4+0−8)/10=**−0.6**. Giving every week's mean equal weight would produce **−0.5**, which is a different statistic.

Enumerate all **4^4=256** ordered resamples of four blocks. Recompute loss sums divided by game counts for each sample, preserving all games in sampled blocks, with the existing linear percentile convention:

| Reference | Original point | Exhaustive2.5th/97.5th interval |
|---|---:|---|
| Correct paired game weighting |−0.6|[−2,1.3333333333]|
| Deliberately incorrect equal-week means |−0.5|[−2,1]|

The actual Python3000-draw seed2911 test returned **[−2,1.3333333333333335]**, matching its independent seeded oracle and the exhaustive upper value to floating-point precision. The exhaustive reference passed **11 groups** and a saved-source repeat. It supplements the predeclared seeded method and changes neither draws nor decision criteria.

## Verification and decision

The complete saved61-group output equals the pre-publication expanded output as a parsed object. Source readbacks match exactly. [Safe results](EVALUATOR_RECOVERY_RESULTS.json) retain the55-group repeat,61-group result and repeat,11-group exact reference, source commits and zero-real-data classification. Import the saved admission/evaluator/test modules and call `run_tests()`; no CLI, runner, capture automation or database writing was introduced.

**Decision: close the pending synthetic evaluator-control substep.** The executor-repeat blocker for this substep is resolved. This does not close prospective MOD-01, certify upstream source/time authenticity, produce new model-performance evidence or authorize promotion. Actual normalized source records must be created and authenticated before a real admission lock.

Real evidence remains separate and unchanged: **2,632 historical replay pairs**, **154 graded retrospective captures**(65 prior+89 Dec15–27,unpooled), **four pending Dec28 finals**, **zero certified untouched pairs**. Latest inspected actual snapshot remains Dec28T160646Z,57 verified LIVE manifests,zero target-window records. No new source check is claimed since the00:18:53 metadata refresh. Actual prospective MAE/calibration/returns and cash P&L remain unavailable.

## Full status and next task

N28-01 scoped discovery and N28-03 synthetic eligibility controls complete. N28-02 original fit/selection execution open. N28-04 synthetic evaluator controls/repeat complete as a substep; actual target-source normalization/authentication, private admission and prospective evaluation remain open. N28-05 remains December29 6AM. The next scheduled slot is1AM; this manual continuation adds no slot.

Formal39-task status remains0 complete,1 in progress,7 partial,31 pending. MOD-01 in progress; MOD-02–05,MOD-07–08,FEAT-01 partial. MOD-06/MOD-09,EXT-01–10,FEAT-02–11,SIZE-01–09 pending.

Exact next task: at the next scheduled slot inspect scoped latest NBA source metadata for target-window candidates. If present, pin/authenticate original bytes and pregame evidence, derive normalized predictions plus fixed segment metadata **before** hashing/locking candidate selection, then query only admitted unique finals. If no new records exist, advance the research-only forecast/feature normalization specification and fail-closed schema tests using already verified schemas or synthetic records, without rescoring or regrading reviewed games. Keep the original fit/selection and nested-probability evidence gaps explicit.

Do not repeat the completed61/11 controls,13-group citation trace,25 calendar tests or reviewed source/historical/paper cohorts without changed inputs or a new failure. Preserve the repaired MOD-01 descriptive decision, frozenR3/R4/V3 and PlanA. No runtime, registry, capture, tier, sizing or promotion changes. Refresh/read back the same Page, previous completed night, dated manual entries and all39 tasks, and update the existing active hourly handoff.
