# NFL B06/B07/B09 — row-level tail attribution runner

Recorded December 5, 2026 (America/Chicago). This run resumes from the verified structural boundary in PR #28, branch `research/nfl-plan-b-20261129`.

## Objective and hypothesis

Objective: make the already-defined zero/near-zero attribution executable against the missing private game-level export, without refitting or changing any frozen output.

Hypothesis: an authenticated row-level export can classify each observed joint cell by comparing immutable prior cell mass with V1 projected cell mass. A projected zero with positive prior mass is a V1 projection boundary; a zero in both is inherited prior support. The runner must not use observed outcomes to fit or tune probabilities.

## Data, population and availability

Retrospective evidence remains the same pinned source set and previously inspected population:

| Artifact | SHA256 |
|---|---|
| `nfl_calibration_v2.py` | `9bd4d4535de6af1c8da96ac240d68f12838e22801618fc9862a977e5e8c6b3e2` |
| `results/WALK_FORWARD_ALL_CONTRACTS.csv` | `0c2d933eaf4755aba772460373e0aaf079aa24893f3b0b1c06a7f65cc5c042a9` |
| `results/OUTER_FITS.json` | `f3b2a2585e030ddba519c4bb405e21d7a0eb4c5cfdc8f4cf5f5c276f519ae1fc` |
| `results/PREGAME_FEATURES.csv` | `198974ba30d5c94851718090374bc4500d3484988d5d280518fa51c13724fcc8` |

Population carried forward: 974 games, 2,922 branch/game projections and 8,766 market-pair cases from 2020–2025. The committed dependence receipt contains only aggregate floor/zero counts, not the per-game prior/projected vectors, settlement cells, quote receipts or feature cutoffs. No new games, outcomes, source bytes, account data, stakes or cash P&L were accessed.

## Model and candidate identity

Frozen candidate: `NFL_TARGET_PROJECTION_FIXED_PUSH_V1_RESEARCH_20261204`. The new runner is `NFL_JOINT_TAIL_ATTRIBUTION_RUNNER_V1_RESEARCH_20261205`; it calls the existing `NFL_JOINT_TAIL_SUPPORT_ATTRIBUTION_V1_RESEARCH_20261205` classifier. No operational release, Plan A code, probability, tier or Kelly allocation is touched.

The input contract requires candidate identity, a non-empty SHA256 source manifest, audit cutoff, row ID, branch/pair/game identity, forecast/feature/quote/outcome timestamps, prior and projected weights, settlement-cell keys and observed cell. It rejects duplicate rows, post-cutoff forecasts, feature/quote timestamps after forecast, and outcomes not after forecast.

## Method and comparator

For each row, aggregate prior and projected physical mass by the supplied keyed two-market settlement cell. Compare the prior empirical-support vector with the V1 projected vector. Report counts by branch, market pair and origin, plus prior mass, projected mass and mass change. The observed cell selects the diagnostic only; there is no fitting, smoothing, target optimization or performance scoring.

The pre-registered tail boundary remains:

- C0: immutable-support diagnostic baseline; no repair.
- C1: if support expansion is later justified, fit allowed support and any hyperparameters only on earlier chronological training data, then freeze before validation.
- Validation: disjoint games; every training outcome before every validation forecast; no validation outcomes, prices or post-kickoff features in fitting; later untouched prospective period required.

## Results

No retrospective row-level result was computed because the private export is still unavailable. The runner is an executable handoff, not evidence that the missing source was found.

| Carried-forward aggregate | Rows | Row-level origin now available? |
|---|---:|---|
| Calibration Spread/ML floor-affected | 34 | No |
| Market Spread/Total floor-affected | 9 | No |
| Market ML/Total floor-affected | 3 | No |
| Market-only Spread/Total floor-affected | 9 | No |

These counts are carried-forward diagnostics, not new findings. No smoothing constant was chosen. Synthetic tests cover one projection-created zero, one inherited-support zero, duplicate-ID rejection, point-in-time ordering rejection and missing-manifest rejection. They are correctness tests only, not retrospective, out-of-sample, prospective or cash-performance validation.

## Limitations and decision

The exact row-level blocker is unchanged: the branch has no private source/export containing the per-game prior/projected vectors, settlement-cell IDs, original quote receipts and feature cutoffs needed for admission. Aggregate receipts cannot distinguish prior support zeros from projection boundary zeros. The historical cohort was previously inspected and may include closing prices or revised features.

Decision: keep C0/C1 as a protocol only. Do not create a synthetic smoothing guard, tune on inspected outcomes, or claim a model improvement. The next task is to run `research/nfl/evaluate_tail_support_attribution.py` on the authenticated private export and commit only aggregate evidence plus its manifest, if available.

## Full current 14-item Plan B

| ID | Workstream | Status | Progress / blocker |
|---|---|---|---|
| B01 | Prospective Champion/Challenger comparison | Pending / blocked | Private consistent modeldata snapshot, SHA256 and original quote/feature receipts required |
| B02 | Market/segment calibration | Partial | Marginals and joint-tail weakness documented; authenticated calibration export and validation remain |
| B03 | Integer-spread pushes | Promising candidate | Descriptive 24/457 audit complete; no calibrator or production change |
| B04 | Integer-total pushes | Unresolved | Descriptive 10/410 audit complete; independent validation remains |
| B05 | Moneyline ties | Unresolved | Descriptive 2/974 audit complete; independent calibration remains |
| B06 | Joint score/outcome distribution | Pending | Physical audit and attribution boundary complete; private row-level attribution remains |
| B07 | Adjusted Kelly defect correction | Identified | Exact defects, keyed candidate and physical integration tested; adoption remains blocked |
| B08 | Probability uncertainty/Kelly adjustment | Pending | Calibrated joint uncertainty and exposure evidence required |
| B09 | Same-game/cross-game exposure modeling | Pending | Same-game retrospective diagnostic complete; real exposure/cross-game validation remain |
| B10 | Comparative nfelo performance | Pending / blocked | Authenticated paired nfelo export required |
| B11 | Features/alternative model research | Ongoing | No new tuning; independent validation and provenance remain |
| B12 | Tier/segment profitability reassessment | Pending | Independent validation before threshold decisions |
| B13 | Walk-forward/prospective validation | Pending / blocked | Same private snapshot and original receipts required; no cohort admitted |
| B14 | Champion–Challenger promotion evaluation | Pending | Joint-tail, prospective, uncertainty and exposure evidence incomplete |

## Reproducibility and handoff

New runner: [evaluate_tail_support_attribution.py](../../research/nfl/evaluate_tail_support_attribution.py). New tests: [test_tail_support_attribution.py](../../research/nfl/tests/test_tail_support_attribution.py). The prior classifier and report remain unchanged. GitHub Actions verification is required after this commit. No models were refit, no prospective games were added, and no actual cash performance was computed.

## Verification update

GitHub Actions run [47481457118](https://github.com/jbergmann56/sports-betting/actions/runs/47481457118) completed successfully on the runner checkpoint. The documentation gate passed; 128 repository unit/offline tests passed; the frozen-history audit passed; and 58 NFL research tests passed, including the five new runner tests. No private export was present during CI, so no row-level retrospective attribution was executed.
