# NFL B06/B07/B09 — joint-tail support attribution boundary

Recorded December 5, 2026 (America/Chicago). Starting checkpoint: `df94d84d42d2f76ee80ba0d2f048a55cdacf0402`, PR #28, branch `research/nfl-plan-b-20261129`.

## Objective and hypothesis

Objective: trace zero and near-zero physical joint probabilities to either immutable prior support or the V1 target-projection constraint, while leaving every frozen output unchanged. Then define an ex-ante boundary for any tail-support candidate before tuning.

Hypothesis: because V1 selects `positive = prior > 0` and redistributes mass only over prior-positive settlement patterns, a joint cell that is zero in the prior cannot be created by V1; a cell that is positive in the prior can become zero only when the constrained projection places its containing pattern at a boundary. Near-zero cells require the same comparison with a declared tolerance.

## Exact data and model identity

The only retrospective evidence used is the committed aggregate receipt [2026-12-04-scenario-dependence-results.json](2026-12-04-scenario-dependence-results.json), plus the source and code identities already pinned there:

| Artifact | SHA256 / identity |
|---|---|
| `nfl_calibration_v2.py` | `9bd4d4535de6af1c8da96ac240d68f12838e22801618fc9862a977e5e8c6b3e2` |
| `results/WALK_FORWARD_ALL_CONTRACTS.csv` | `0c2d933eaf4755aba772460373e0aaf079aa24893f3b0b1c06a7f65cc5c042a9` |
| `results/OUTER_FITS.json` | `f3b2a2585e030ddba519c4bb405e21d7a0eb4c5cfdc8f4cf5f5c276f519ae1fc` |
| `results/PREGAME_FEATURES.csv` | `198974ba30d5c94851718090374bc4500d3484988d5d280518fa51c13724fcc8` |
| Candidate | `NFL_TARGET_PROJECTION_FIXED_PUSH_V1_RESEARCH_20261204` |
| New diagnostic | `NFL_JOINT_TAIL_SUPPORT_ATTRIBUTION_V1_RESEARCH_20261205` |

Population carried forward from the prior audit: 974 previously inspected regular-season games from 2020–2025; 2,922 branch/game projections and 8,766 market-pair cases. All three unchanged branches are included. No new games, quote receipts, features, account records, stakes or cash P&L were used. The aggregate receipt contains no per-game prior/projection weight vectors or settlement-cell identifiers, so a row-level origin count cannot honestly be computed in this run.

## Method

The committed V1 implementation was inspected rather than rerun against unavailable private bytes. Its support construction is explicit: it masks `prior > 0`, derives settlement patterns from the retained support, and returns weights only at those retained positions. It then solves for nonnegative pattern masses subject to fixed push masses and requested targets; a pattern can therefore lose mass at the projection boundary even when the prior contained that pattern.

`research/nfl/support_attribution.py` now provides two research-only functions:

1. `classify_joint_tail(...)` aggregates prior and projected physical weights by a keyed two-market settlement cell and labels exact/near-zero origin as `IMMUTABLE_PRIOR_SUPPORT`, `V1_PROJECTION_CONSTRAINT`, the corresponding near-zero categories, or no tail event. The observed cell selects a diagnostic only; it is never used to fit a probability.
2. `validate_prior_only_boundary(...)` requires disjoint training and validation game IDs, point-in-time feature/forecast/outcome ordering, all training outcomes before all validation forecasts, and an audit cutoff. It returns a boundary receipt and performs no fit.

Comparator: the prior vector is the immutable empirical support; the projected vector is the frozen-output-preserving V1 candidate. No independent calibration, smoothing, target change, optimizer, Kelly, tier or production comparator was modified.

## Results

### Structural result

The source-level implication is established for every valid input to the V1 projector:

| Prior cell mass | Projected cell mass | Attribution |
|---:|---:|---|
| 0 | 0 | Immutable prior support |
| >0 | 0 | V1 projection constraint/boundary |
| ≤ declared near-zero tolerance | ≤ tolerance | Prior near-zero support |
| > tolerance | ≤ tolerance | V1 projection near-zero boundary |

This is an attribution rule, not a claim that all observed aggregate rows have been classified. The committed receipt reports floor-affected rows but not the vectors required to apply the rule.

| Branch / pair | Floor-affected rows | Observed joint-zero rows | Row-level origin available now? |
|---|---:|---:|---|
| calibration Spread / ML | 34 | 1 | No — aggregate receipt only |
| market Spread / Total | 9 | 4 | No — aggregate receipt only |
| market ML / Total | 3 | 2 | No — aggregate receipt only |
| market-only Spread / Total | 9 | 5 | No — aggregate receipt only |

Carried-forward retrospective sensitivity remains material: calibration Spread/ML mean log-loss delta is 0.111650, 0.352783 and 0.593916 at floors 1e-6, 1e-9 and 1e-12; market Spread/Total is 0.084966, 0.148796 and 0.212625. These are not new results and were not used to choose a floor.

### Synthetic correctness

Eight new tests cover inherited prior zeros, projection-created zeros, near-zero labeling, invalid probability inputs, clean chronological boundaries, overlap rejection, outcome-after-validation leakage and feature-after-forecast rejection. These are synthetic correctness tests; they are not retrospective performance evidence.

## Tail-support candidate and fitting/validation boundary

No smoothing constant or tail parameter was selected. The pre-registered candidate boundary is:

- **C0 — immutable-support diagnostic baseline:** keep the V1 support exactly as observed; classify zeros and near-zeros; do not repair them. This is the required attribution comparator.
- **C1 — prior-only generated support candidate:** if support expansion is later justified, generate the allowed physical-score support and any mass/tail parameters using training rows only. Select any grid, smoothing amount, lattice bound or other hyperparameter only on an earlier chronological training sub-split. Freeze the candidate before the next validation period.
- **Validation:** use disjoint validation games, with every training outcome observed before every validation forecast and no validation outcome, price or post-kickoff feature available to fitting or hyperparameter selection. Compare unchanged V1, C0 and C1 on the same contracts and rows using joint log loss, nine-cell Brier, marginal-preservation error, support violations and target movement. Any prospective claim requires a later untouched period.
- **Promotion boundary:** no candidate may alter operational probabilities, tiers, Kelly allocations, releases or actual cash P&L until independent chronological validation, source/quote provenance, uncertainty and exposure checks are separately complete.

C1 is a protocol, not a fitted model. The current run does not establish that support expansion is needed; for some zeros the correct explanation may be V1 boundary mass rather than missing empirical support.

## Limitations and decision

Retrospective cohort, potentially closing prices and possibly revised features remain limitations. The private source root and game-level rows are not present in the branch, so the actual 34/9/3/9 floor-affected rows cannot yet be classified. The aggregate report cannot distinguish a prior-zero cell from a projection-zero cell. No out-of-sample or prospective performance result is computed; no actual cash performance is computed.

Decision: the next independent task is a row-level attribution run after the private source/export is supplied or located. It must emit counts by branch/pair and origin, with prior/projected cell masses, support-state counts and exact row IDs. If no new evidence appears, repeating the aggregate audit would be unchanged work and should remain blocked.

## Full current 14-item Plan B

| ID | Workstream | Current status | Completed this run / next requirement |
|---|---|---|---|
| B01 | Prospective Champion/Challenger comparison | Pending / blocked | Four archived DBs inspected; current private snapshot, SHA256 and original quote/feature receipts required |
| B02 | Market/segment calibration | Partial | Marginals and joint-tail failure documented; authenticated calibration export and independent validation remain |
| B03 | Integer-spread pushes | Promising candidate | Descriptive 24/457 audit complete; no calibrator or production change |
| B04 | Integer-total pushes | Unresolved | Descriptive 10/410 audit complete; independent validation remains |
| B05 | Moneyline ties | Unresolved | Descriptive 2/974 audit complete; independent calibration remains |
| B06 | Joint score/outcome distribution | Pending | Physical integration, dependence audit and structural attribution boundary complete; row-level attribution and prior-only validation remain |
| B07 | Adjusted Kelly defect correction | Identified | Exact defects, keyed candidate and physical integration tested; adoption and independent validation remain |
| B08 | Probability uncertainty/Kelly adjustment | Pending | Calibrated joint uncertainty and exposure evidence required |
| B09 | Same-game/cross-game exposure modeling | Pending | Same-game retrospective diagnostic complete; real exposure and cross-game validation remain |
| B10 | Comparative nfelo performance | Pending / blocked | Input boundary/tests complete; authenticated paired nfelo export required |
| B11 | Features/alternative models | Ongoing | No new feature tuning; independent validation design and source provenance remain |
| B12 | Tier/segment profitability reassessment | Pending | Archive recovered; independent validation before any threshold decision |
| B13 | Walk-forward/prospective validation | Pending / blocked | Current private snapshot and original quote/feature receipts required; no cohort admitted |
| B14 | Champion–Challenger promotion evaluation | Pending | Blocked by joint-tail validation, prospective evidence, uncertainty and exposure evidence |

## Reproducibility and handoff

New code: [support_attribution.py](../../research/nfl/support_attribution.py) and [test_support_attribution.py](../../research/nfl/tests/test_support_attribution.py). The next CI run must execute the new tests and the existing scientific suite at the new branch head. The source report and JSON receipt will record that no model outputs, source bytes, operational probabilities, allocations or cash P&L changed.

## Verification update

Final branch head after newline correction: `09a0b5913d3b5fae3f34d1c47bb3becfc92a6f5d`.

GitHub Actions run [47477238725](https://github.com/jbergmann56/sports-betting/actions/runs/47477238725) completed successfully. The documentation gate passed; 128 repository unit/offline tests passed; the frozen-history audit passed; and 53 NFL research tests passed, including all eight new support-attribution/boundary tests. The preceding failed run was caused solely by a literal-newline packaging error and is superseded by this successful run.
