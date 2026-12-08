# Week12 research probability-contract adapter — 2026-12-05

## Objective and hypothesis

Continue from PR #26 head `d7767e4dc911c4548bf2465cdead7da496cea771`, after reading VERIFICATION_LEDGER_EVALUATOR.md, current PLAN_B.md and PROBABILITY_OUTPUT_CONTRACT.md. The previous bounded export recovery pass is complete; no finals verification, ledger integration, source search or model replay is repeated.

Hypothesis: immutable archived estimates can be expressed on a full game/side/model coverage grid with probability support separate from original policy eligibility, while preserving exact probabilities, declared versus verified timing and missing-release states.

**Result:** the new research-only adapter emits 488 records over 61 games, two sides and four labels. All 122 Shadow side probability vectors match the archive exactly. Two additional three-way records are available on the original half-point selected side, one each for Champion and Challenger1. The two integer-line conditional estimates remain conditional, with unconditional three-way probabilities null. No model, scorer, operational policy or authority changes.

## Exact data sources and population

Use the original five-file frozen bundle recovered in [artifact recovery](SHADOW_V3_ARTIFACT_RECOVERY_20261204.md):
- NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json — persistent ID libfile_f285bba8d3d881919ab7ddaf9296caf4.
- NCAAFB_WEEK12_FROZEN_FORWARD_FUTURE61_V2.csv — libfile_940e7fc113308191ab28389072680782.
- NCAAFB_WEEK12_COHERENT_SHADOW_V3_PREGAME.csv — libfile_c02ee03063a081919bb5056b9659cd27.
- NCAAFB_SLOPE_SIGNAL_FORWARD_VALIDATION_ROWS.csv — libfile_eed8b4ea59f48191a2cbb102a61d7b71.
- NCAAFB_SLOPE_SIGNAL_FORWARD_AUDIT_V0.json — libfile_b20bb8d3f40081919a8ebb43c9196f15.

The adapter pins the original manifest SHA-256 and validates all four dependency hashes before reading the frozen game and prediction tables. Historical feature/parameter files are verified as dependencies; they are not used to train or recalculate anything. [Aggregate acceptance evidence](evidence/20261205_probability_contract/acceptance.json) records every input hash and the generated output checksum.

Include every original 61-game frozen row and both spread sides, regardless of EV, tier, Pass or missing-model state. This is the already selected frozen Week12 population, not the whole 66-game original board or a new independent sample. Event identity uses original GameID and retains the distinct Bovada EventID separately.

## Model family, release and timing

| Label | Release identity | Output boundary |
|---|---|---|
| Shadow V3 | NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119 | Copy archived three-way estimates, both sides |
| Champion V2 | NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028 | Preserve original selected-side estimates and Pass labels |
| Challenger1 | FROZEN-CONTINUOUS-v1-20261023 | Provisional numbered alias; preserve original selected-side coverage |
| Challenger2 | null | Coverage placeholders with MISSING_RELEASE_ARTIFACT; no model fabricated |

scorer_version=ARCHIVED_OUTPUT_COPY; adapter_version=NCAAFB-W12-PROBABILITY-ADAPTER-v1. The adapter version is not a new model release.

The saved quote time is Nov17 13:44:23.846721 UTC. Original Champion/Challenger score time is copied from ModelScoredUTC; Shadow score-as-of uses the saved Nov19 freeze time. All are checked before the corresponding saved kickoff. The raw declared cutoff text, Completed 2026 week 11 on Nov15, is preserved. Exact feature_cutoff_utc stays null for all 488 records with DECLARED_CUTOFF_NOT_INDEPENDENTLY_VERIFIED. No midnight, timezone or publication time is invented from that declaration.

Quote IDs are explicitly derived local content keys, not fabricated native bookmaker market-side IDs. Native Bovada event identity and physical schedule identity remain separate. Records sort by UTC kickoff, then physical game ID, with deterministic side/model ordering.

## Method and comparison baseline

Implementation: [ncaafb_week12_probability_contract.py](../../../scripts/research/ncaafb_week12_probability_contract.py). Standard library only; no source CLI, probability model, optimizer, fitting routine, network capture, database or settlement loader executes.

For Shadow, copy away win/push/home win from saved output; reverse win/loss for the home side, retaining the same push probability. Validate bounds, finite values and sum-to-one within 1e-10. Keep both positive and nonpositive research sides.

For selective models, preserve the source HigherSlopeSide and FrozenSpreadQualifier instead of recomputing or relaxing a gate. Only the recorded selected-side probability is eligible for projection:
- On Iowa State +2.5, decisive settlement is exhaustive: p_push=0 and p_loss=1-p_win. This creates a valid three-way representation without fitting.
- On Tennessee +1, retain p_win_given_decisive only; set p_win/p_push/p_loss null and PUSH_PROBABILITY_UNAVAILABLE. Do not borrow Shadow's push probability.
- All other sides remain OUTSIDE_ORIGINAL_SELECTED_DOMAIN; no opposite-side complement is manufactured outside the selective model's domain.

The comparison baseline is each exact archived value and original support/eligibility label, not a newly estimated probability. Champion's recorded Pass stays PASS on its original strategy side even when a numeric probability exists. A provisional Challenger tier does not authorize a wager. Shadow is BLOCKED for research-only authorization independently of its probability support. Opposite sides do not inherit the selected side's tier; original_strategy_tier separately preserves that game-level source label.

## Quantitative results

| Label | Grid records | Supported three-way | Unsupported three-way | Conditional values retained |
|---|---:|---:|---:|---:|
| Shadow V3 | 122 | 122 | 0 | 0 |
| Champion V2 | 122 | 1 | 121 | 2, including its half-point record |
| Challenger1 | 122 | 1 | 121 | 2, including its half-point record |
| Challenger2, unidentified | 122 | 0 | 122 | 0 |
| Total | 488 | 124 | 364 | 4 |

For Champion and Challenger1, the 121 unsupported records each comprise 120 outside the original selected domain plus one integer-line case lacking push calibration. This does not erase the stored conditional estimate.

| Probability support | Original policy PASS retained | Research authorization BLOCKED |
|---|---:|---:|
| SUPPORTED | 1 | 123 |
| UNSUPPORTED | 119 | 245 |

This cross-tab demonstrates why Pass is not a probability-coverage state. All 488 records have wager_authorized=false and approval_state=UNREVIEWED; supported does not mean approved.

| Acceptance check | Result |
|---|---:|
| Independent physical games | 61 |
| Unique record IDs | 488/488 |
| Shadow side-vector values preserved | 122/122 |
| Maximum Shadow probability difference | 0.0 |
| Exact feature cutoff null with reason | 488/488 |
| Authorized rows / newly joined outcomes | 0 / 0 |
| Synthetic unit tests | 14 passed |
| Source-corruption rejection checks | 3 passed |
| Complete deterministic output replays | Identical |
| Chronological output order | Verified |

Grid rows, opposite sides and model labels do not increase the independent-game count. Missing Challenger2 coverage is not another fitted model or another forecast.

## Settlement and missing-state semantics

This adapter projects the immutable pregame snapshot. settlement_status=UNSETTLED and actual_outcome/settled_at_utc=null describe the output record before any outcome join; settlement_reason=PREGAME_SNAPSHOT_NO_OUTCOME_JOIN makes that explicit. The existing separately verified 61 finals remain intact and are not reverified or loaded here. This is not a claim that the actual games remain unfinished.

Unsupported probabilities are null, never 0.50, zero EV or assumed losses. Exact integer results still refund under the standing settlement rule; no integer-line conditional probability is converted into an unconditional one without its own push estimate. Original tiers remain original labels, not rewritten probability support.

## Uncertainty, calibration and limitations

This is a data-contract and deterministic projection result. No new Brier score, log loss, calibration slope/intercept, ROI, actual P&L, drawdown or statistical performance interval is estimated. Existing Week12 statistical evidence and its interval including zero are unchanged. No new out-of-sample/prospective games are added.

SUPPORTED means an archived three-way estimate can be represented by this contract. It does not validate historical features, calibration or stale-price availability. All records remain EXPLORATORY. Historical training chronology, exact feature cutoff and Week13 quote/build timing remain unresolved. The adapter is fixed to a checksum-pinned Week12 spread bundle; it is not a generalized live scorer or a complete historical backfill.

The conditional-field extension p_win_given_decisive is explicitly separate from the required three-way fields. The contract still lacks complete ML/totals projection for this cohort. The local derived quote key cannot substitute for missing native market/outcome IDs.

## Decision impact and next task

B8 priority1's fixed-cohort spread adapter substep is complete. General implementation/backfill, B8 broad ML/totals coverage and B2/B5 validation remain Partial. No B6 sizing or B7 promotion work is advanced.

Next safe task: inventory the archived Week12 ML and totals output records for this same research contract, retaining selective coverage, unsupported probability components and original timing/authorization. Recover only inputs actually needed for that inventory. Do not rerun completed finals checks or relax existing model gates. Broader multiweek validation still requires the missing timing/source evidence.

No frozen model, source artifact, original tier, eligibility gate, sizing rule, operational betsheet, release registry or actual-account record is modified. No modeldata import/receipt is claimed.

## Reproduction and validation

With the five original files in SRC:

```sh
python3 scripts/research/ncaafb_week12_probability_contract.py --source-dir SRC --out new_records.jsonl
python3 -m unittest discover -s tests -p test_ncaafb_week12_probability_contract.py -v
```

Output uses exclusive create, refuses overwrite, and emits a summary to stdout. Full generated records remain a derived research output outside the frozen archive; aggregate evidence and synthetic tests are committed.

Fourteen tests cover opposite-side vectors, supported Champion Pass, integer conditional-only handling, selective-domain boundaries, missing release, unknown cutoff, unique IDs, no inferred outcomes, nonfinite/invalid probabilities, duplicate IDs, price/team conflicts, late/naive times, quarter-line rejection and source-gate conflicts. External acceptance checks verify all real-source Shadow values exactly, fixed coverage, null cutoffs, no authorization, chronological order and byte-identical repeated JSONL. Three separate corrupted-manifest/frozen-input/saved-output cases fail before projection. GitHub documentation/regression/frozen-history checks are inspected for the new commit separately.
