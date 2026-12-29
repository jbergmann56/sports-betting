# N28-04 — Conditional locked-admission evaluator checkpoint

Manual continuation December29,2026 after midnight Central, night **20261228**. Latest scheduled checkpoint remains midnight. Same plan. No new slot or actual game evaluation is claimed.

## Objective and source boundaries

Continue MOD-01, MOD-07 and MOD-08 by preparing the fixed prospective evaluation method before target outcomes. Does the research evaluator preserve immutable selection, join unique official finals and reproduce analytically known paired metrics? The [protocol](PROSPECTIVE_EVALUATION_PROTOCOL.md) was recorded before implementation. Frozen R4 NBA_PREVIOUS_PRODUCTION_R4_20261030 remains baseline; R3 NBA_AUTHORITATIVE_R3_20261029 remains challenger. V3 NBA_V3_FULL_MARKET_20261122 remains separate. No release code, coefficients, features, tiers, capture, registry, runtime, sizing or PlanA change.

Only synthetic records were evaluated. Four fictional games use slate dates **December29, January5, January12 and January19**, spanning four calendar weeks within the fixed Dec29–Jan25 window. Each fictional final is105–100. Directly supplied test predictions are R3 margin2,total205,p_home0.6 and R4 margin0,total204,p_home0.5. These are arithmetic fixtures, not outputs from actual frozen scorers or measured model performance. Inclusion is all four locked synthetic admissions; no EV/tier/edge filters.

The tests import the existing [admission assembler](../../../../scripts/research/nba_prospective_admission.py), using fictional release/evidence metadata. Synthetic PASS markers and digest-shaped placeholders do not authenticate real source bytes. The evaluator explicitly requires separate upstream authentication and does not certify untouched status. No target finals, private/account records or raw forecast cohorts were queried.

The [latest source refresh](PROSPECTIVE_SOURCE_COVERAGE_REVIEW.md) still supplies the actual evidence boundary: Dec28T160646Z model snapshot SHA256 `cc5c0384e97f20b293f0605986ec1574f509c1830a4845d107215337165a2056`,57 verified LIVE manifests and zero target-window candidates. That reviewed inventory was not repeated.

## Method and chronology

Each immutable admission decision requires its original decision digest, a timezone-aware lock clock and an independent clock-evidence digest. Receipts are per game, so adding new admissions does not move earlier lock clocks. The selected candidate's full canonical hash must match the locked source record. Normalized forecast values and diagnostic segment metadata must already be in that candidate before lock. No later capture replacement.

Outcome metadata requires exact slate/away/home/physical identity, source digest and analysis-access clock. Each admitted game's lock must be strictly earlier than its outcome access, and access no later than the report clock. This verifies supplied-clock consistency only. Independent evidence of actual source availability and outcome blindness is still required. Pregame feature/quote timing remains the upstream admission gate, not a result inferred by this evaluator.

Duplicate consistent official scores count once. Pending, conflicting, invalid or wrong-physical finals remain ungraded; missing selected sources stay missing. Extra outcomes for rejected/unadmitted keys and changed source selections are fatal errors. The denominator separately shows locked admissions, grades and every unresolved status.

Primary endpoint is paired R3 minusR4 margin MAE. Secondary values include total MAE/RMSE, Brier, natural-log loss, mean predicted/observed home wins and fixed ten-point calibration bands. Fixed-band ECE is the preregistered auxiliary descriptor. Boundary probabilities0/1 are retained. An observed event assigned zero probability yields unbounded log loss represented as unavailable finite loss, with the affected count retained; other endpoints still include the game.

Monday-week and game-date paired cluster bootstrap use3,000 draws,seed2911 and linear2.5th/97.5th percentiles. Whole selected clusters are resampled with replacement and all their games contribute to recomputed endpoints. Uncertainty conclusions are deferred until the fixed window closes and all admitted finals reconcile. Fewer than2 clusters supplies no interval. No automatic promotion or operational action.

## Verified synthetic numerical results

| Metric | Synthetic R3 label | Synthetic R4 label | Difference |
|---|---:|---:|---:|
| Games |4|4|—|
| Margin MAE, points |3.000000|5.000000|−2.000000|
| Total MAE, points |0.000000|1.000000|−1.000000|
| Total RMSE, points |0.000000|1.000000|−1.000000|
| Home-win Brier |0.160000|0.250000|−0.090000|
| Natural-log loss |0.510826|0.693147|−0.182322|
| Mean home-win probability |0.600000|0.500000|+0.100000|
| Observed home-win rate |1.000000|1.000000|0|
| Fixed-band ECE |0.400000|0.500000|−0.100000|

The deliberately constant synthetic primary differences yield week and date intervals **[−2,−2]**, with four synthetic clusters each. This validates an arithmetic fixture, not uncertainty about NBA performance. Stage fixture counts are both-below20:1,both-at-least20:2,mixed:1; fatigue equal/unequal:2/2. Calibration bins retain all four observations. Separate0/1 controls verify unbounded log loss is not silently clipped.

## Verified tests, interruption and exact scope

**55 check groups passed before publication** for the saved [evaluator](../../../../scripts/research/nba_prospective_evaluation.py) and [test module](../../../../scripts/research/test_nba_prospective_evaluation.py). They cover hand-calculated metrics, fixed segments, order invariance, input immutability, missing/duplicate/conflicting/pending finals, physical identity, invalid scores, altered source/lock, unadmitted outcomes, lock/access ordering, incremental receipts, fixed-window gating, incomplete samples, constant-delta bootstrap, boundary probabilities and explicit no-promotion/no-certification output.

The executor then disconnected before creating the expanded test process. Error: `exec-server transport disconnected; failed to resume exec-server session: recovery timed out after45s`. **No result is claimed for the expanded61-group suite or a GitHub-source repeat.** The additional six controls and two related guard additions were not published as verified code. The original55-group tested version was recovered exactly by removing those unexecuted additions, saved on the research branch and read back byte-for-byte. The pre-publication run is evidence; readback is not a Python execution repeat.

[Safe results](PROSPECTIVE_EVALUATION_RESULTS.json) distinguish verified55 from pending6 and real-data counts. Import the three saved modules in an executor and run `test_nba_prospective_evaluation.run_tests()` to repeat the published suite. No CLI, runner or platform extension was created.

Remaining control specification:
1. Nonconstant total-error oracle: errors0 and3 must give RMSE sqrt4.5, not mean absolute error1.5; away-win p0 must produce finite zero log loss.
2. Unequal-week oracle: cluster(delta,count) pairs(−2,1),(+2,2),(0,3),(−2,4), overall paired delta−0.6. Independently resample cluster sums/counts using seed2911,3,000 draws and compare interval values. This catches accidental averaging of weekly means.
3–4. Fully synthetic positive and zero primary-delta cases must respectively favor the R4 label and remain inconclusive under the same fixed rule.
5–6. Add guards and controls rejecting outcome-contaminated admission bundles and admission outcome_status changed from PENDING. Current published evaluator already checks selected sources and per-decision hashes but does not yet include these two explicit guards.
Then repeat the complete saved sources and inspect actual output before claiming the expansion passes.

## Real evidence, decision and plan

Real validation credit is **zero**: no new admissions, predictions, prospective errors, calibration, ROI or cash P&L. Preserve2,632 historical pairs,154 graded retrospective captures,four pending Dec28 finals and zero certified untouched pairs separately. Do not infer a real R3 advantage from the synthetic table.

A concurrently published [MOD-01 descriptive decision](../manual-20261229/MOD01_DECISION.md) at798e5cb01ed8013a3653ed5a88bff987c770dec7 remains intact. It preserves in-progress prospective status and no promotion. Existing cohorts were not rerun.

N28-01 discovery and N28-03 eligibility controls remain complete. N28-02 original fit/selection execution open. N28-04 has55 verified synthetic evaluator groups, but the source repeat, six expanded controls, actual normalized/authenticated candidates and prospective evaluation remain open. N28-05 is the December29 6AM close. This is a separate manual entry, not a failed scheduled slot.

Formal39-task status unchanged:0 complete,1 in progress,7 partial,31 pending. MOD-01 in progress; MOD-02–05,MOD-07–08,FEAT-01 partial; MOD-06/MOD-09,EXT-01–10,FEAT-02–11,SIZE-01–09 pending.

**Exact next task:** briefly recheck executor recovery without replaying any possibly completed command. The expanded process was explicitly not created. On recovery first repeat the published55-group sources, then implement/run the six specified controls and two guards, save verified successors and repeat them from GitHub. If offline, continue independent source/evidence review without inventing a test result. In scheduled slots check new backup metadata, authenticate model-only target candidates and lock private admissions before target finals. No user action required for the next recheck. Update and verify the same Page and existing hourly job with this interruption, prior night and all39 tasks.
