# P7 integer-score and push-support audit — December 21, 2026

5 AM checkpoint for the night beginning December 20. Analysis completed 05:01 Central. Parent:5c57e7af1af060e62156027dad0f256c7ac3e7e3 on research/ncaafb-plan-b-20261129. PR26 is closed and unmerged, historical context only. The evaluator, latest final plan item, probability contract and standing reporting instructions were read first. The [night plan](NIGHT_20261220.md) is unchanged.

## Objective and baseline

N20-3b7 tests whether archived score support and stored probabilities respect necessary integer-score and push identities. The baseline is mathematical support: impossible equality events must have zero push probability. Compare raw and calibrated states on the same original contracts. The earlier nesting audit did not check the complete score lattice or push domain.

No source scorer is imported or executed. No fitting, probability filling, source repair, outcome scoring or live-line retrieval occurs.

## Exact sources and population

Original model.json: Drive1g_UOe09eUNUMomS73IHnEznQXMt-nRdJ, SHA916c190201ca7d639aaf1ab519c94ead071d2b24283e419aae3a8ec4beb2a461. The P7 lock authenticates this model. Its 2,851 physical-game support rows cover 2015–19 and 2021–22. Logical margin reflections are not extra games.

Original forward.csv: Drive18-Ys_FKOqICCRxDODPqr09Xc8Afm25Q-, SHA4b8bf279c2e85e02ceea1aa51446713b9fbc862c5d50c75f98c8eafdd9b8b9c9. Lock SHA:c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b.

From 204 original contracts over 34 exact IDs, select 102 canonical contracts: Away ML, Away Spread and Over. Check both stored states, giving 204 vector-state checks over the same 34 games. Opposite sides are retained in the source but are not additional observations. No eligibility/sign filter, outcome loading, account analysis, missing-value substitution or provider-ID merging.

| Market | Canonical contracts | Integer lines | Half-point lines |
|---|---:|---:|---:|
| Moneyline |34|Not applicable|Not applicable|
| Spread |34|18|16|
| Total |34|13|21|

[Source references and external layout](evidence/20261221_p7_integer_support/source_reference.json). Previously authenticated bytes are reused; finals, ledger integration and paired performance analyses are not repeated.

## Method

For margin M and total T, require finite integers, nonzero M, T>=abs(M), and even M+T. Then Away=(T+M)/2 and Home=(T−M)/2 are nonnegative integers. This is necessary arithmetic, not full football scoring-rule reachability.

Spread push at handicap h requires a mirrored support margin M=−h. Total push at line L requires T=L. Equality is impossible at half points. No-tie ML push must be zero. A positive push at an absent support point is flagged without repairing or renormalizing probabilities.

At Away−1, ML win equals spread win plus spread push. At Away+1, spread win equals ML win plus ML push. Zero and ±0.5 identities are implemented and tested synthetically; none occurs in this cohort. Residual tolerance is1e-10 probability units, or1e-8 percentage points. Support existence alone does not determine the correct push probability.

## New findings

All 2,851 score pairs pass integer, parity, nonnegative-team-score and no-tie checks.

| Necessary check | Contracts per state | Raw violations | Calibrated violations |
|---|---:|---:|---:|
| ML push=0 |34|0|0|
| Half-point Spread push=0 |16|0|0|
| Half-point Total push=0 |21|0|0|
| Positive push at absent equality support |All102|0|0|

The first three rows cover 71 contracts per state, or 142 checks across both states. They overlap the final row; do not add them as independent evidence. All 18 integer spreads and 13 integer totals have positive push mass in both states.

| Stored whole-point push probability,% | Raw min / median / max | Calibrated min / median / max |
|---|---|---|
| Spread,18 games |1.433186 /4.223914 /6.719138|1.492896 /4.390148 /6.931154|
| Total,13 games |0.769222 /2.269221 /3.412775|0.844903 /2.458440 /3.640025|

These are stored probabilities, not observed push frequencies or calibration estimates.

The only observed ±1 boundary is USC−1–Ole Miss,event34654008. Raw/calibrated residuals are2.78e-15/−1.39e-15 percentage points, within tolerance. This reuses the previously identified tight game as an integer identity check, not a new game or outcome.

## Versions and chronology

P6:NCAAFB_JOINT_ANALOG_P6_20261219_V1. P7:NCAAFB_P7_JOINT_TILT_20261219_V1. Production:NO. Feature cutoff:December15 22:18:26UTC. Quote:December20 03:41:49UTC; response:03:43:08.110644; candidate score:04:48:28.347240; seal:04:48:29.002828. Recorded starts span December21,2026–January3,2027.

These clocks remain retained metadata, not independent temporal attestation. Later recovery and scheduled starts do not certify historical availability. Exact P6 runtime modules, ordered training-tuple digests and the manual writer/normalizer receipt remain unresolved.

## Tests, uncertainty and decision

Seven focused tests pass: score arithmetic boundaries; an independent enumerated-margin oracle; injected half-point push detection; absent integer-support push detection; incomplete/duplicate/invalid-support rejection; original coverage; and two model/forward corruption cases. Injected violations are reported, not repaired. Deterministic JSON replay is byte-identical.

From the evidence directory with external sources:
```sh
python3 -m unittest test_p7_integer_support -v
python3 p7_integer_support.py --output replay_fresh.json
cmp result.json replay_fresh.json
```

No full application-suite or CI-pass claim. Postpublication GitHub readback/workflow/status results appear in the run report.

Decision: no contradiction found in these necessary support/push checks. They do not establish full joint feasibility, scorer parity, calibration, accuracy or prospective qualification. Zero new outcome games or prospective admissions. Brier/log-loss, return and predictive confidence-interval metrics are unavailable. Synthetic tests are failure checks, not held-out validation. No actual cash analysis, modeldata import, new probabilities, promotion or operational changes.

## Plan and next task

Completed: N20-1a formats; N20-2a raw features; N20-3a archive screen; N20-3b1 P6/native binding; N20-3b3 provenance; N20-3b4 displacement; N20-3b5 nesting; N20-3b6 branch/input/population recovery; N20-3c daily native audit. N20-3b7 integer/push support is complete this run.

N20-3b2 remains Partial: exact P6 runtime bytes and full training tuples. N20-1b/N20-2b manual writer/reference population remains unresolved. Independent timing and the Texas–Wake Forest provider crosswalk remain open. N20-4 checkpoint/sync and 6 AM reconciliation are ongoing.

Broad B1 segmentation, B2 spread, B3 ML, B4 totals, B5 validation and B8 probability/coherence remain Partial; B6 portfolio/sizing and B7 promotion remain Pending. Frozen models, tiers, eligibility, sizing and operational authority are unchanged.

NEXT N20-4 at 6 AM: screen only newly saved original source/timing evidence, then reconcile the opening plan against verified commits, results, tests and limitations once. Flag missing, failed or unverified runs. Carry exact blockers forward without repeating completed analyses or counting overlapping cohorts as validation growth. No user input is needed for closing evidence work; runtime replay remains blocked pending matching original bytes.
