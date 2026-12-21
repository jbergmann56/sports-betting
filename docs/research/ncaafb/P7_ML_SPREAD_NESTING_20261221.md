# P7 moneyline/spread nesting — December21,2026

3AM checkpoint for night beginning December20;analysis completed02:57 Central. Parent9db0777781152f45787c591ef1a570c8d9634884,branch research/ncaafb-plan-b-20261129. PR26 closed/unmerged,historical context only. Required evaluator,latest plan(final N20-3b5 item),probability contract and standing reporting instructions read first. [Night plan](NIGHT_20261220.md) unchanged.

## Objective,hypothesis and baseline

N20-3b5 hypothesis:raw andcalibrated stored ML/Spread probabilities satisfy necessary event-nesting under the same signed handicap. The prior checkpoint's same-side complementary checks do not establish cross-market consistency. Compare both stored states with the mathematical inclusion bound0,not actual outcome performance. No new probabilities,model/source reconstruction,calibration fitting,outcome analysis,live-line fetch or authority change.

## Sources,population and chronology

Use original saved P7 forward.csv(Drive18-Ys_FKOqICCRxDODPqr09Xc8Afm25Q-),SHA4b8bf279c2e85e02ceea1aa51446713b9fbc862c5d50c75f98c8eafdd9b8b9c9,authenticated against lock SHA c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b. [Exact source references](evidence/20261221_p7_nesting/source_reference.json). No new source bytes were fetched and no completed source/price audit was repeated.

Original204 contracts/34 IDs retained. Select68 canonical contracts:AwayMoneyline andAwaySpread for each34 exact event IDs;exclude68Totals and68opposite-side ML/Spread rows from this diagnostic to avoid dependent side duplication. Bothraw/cal states checked:68 game-state comparisons,not68 independent games.12 Away favorites(negative handicap),22 Away underdogs(positive);18integer/16half-point lines,nozero lines. No eligibility or EV selection,no outcome loading,missing-value filling or provider-ID merging. Texas–Wake Forest crosswalk remains unresolved.

Candidate NCAAFB_P7_JOINT_TILT_20261219_V1;base label NCAAFB_JOINT_ANALOG_P6_20261219_V1;production NO. Feature cutoffDec15 22:18:26UTC;quoteDec20 03:41:49UTC;response03:43:08.110644;candidate score04:48:28.347240;seal04:48:29.002828. Recorded startsDec21,2026–Jan3,2027. Cross-market identity andsame start/quote/score/capture/feature clocks are checked before pairing. Native quote/P6 model bindings were verified earlier;source math,training construction andindependent temporal possession remain unverified.

## Method and assumptions

Let M be final Away-minus-Home margin andh the Away spread. A spread win is M+h>0,a push M+h=0. ML win is M>0,ML push M=0. Assume both main markets refer to the same final-margin settlement scope;do not infer independently certified bookmaker settlement rules.

For h>0,the spread-win event contains MLwin andMLpush:
s=Pspread(win)−PML(win)−PML(push)>=0.
For h<0,MLwin contains spreadwin andspreadpush:
s=PML(win)−Pspread(win)−Pspread(push)>=0.
For h=0,all three probabilities must match. Nozero line occurs here;test it synthetically. ArchivedMLpush is0 inboth states,but the implementation preserves it rather than assuming it away.

Slack s measures probability mass between the relevant thresholds,not model accuracy or statistical confidence. Compare with tolerance1e-10 probability units(1e-8pp). Retain exact signed floating-point residuals;do not repair probabilities. These are necessary nesting checks,not integer-lattice or full ML/spread/totals joint feasibility certification.

## New findings versus previous evidence

| Measure | Raw | Calibrated |
|---|---:|---:|
|Games checked|34|34|
|Violating games|0|0|
|Minimum slack,pp|2.78e-15|−1.39e-15|
|Median slack,pp|10.197366|10.368017|
|Mean slack,pp|13.024616|13.338700|
|Maximum slack,pp|35.108352|35.419680|
|Minimum positive-handicap slack,pp(22 games)|2.074112|2.100718|
|Minimum negative-handicap slack,pp(12 games)|approximately0|approximately0|

Zero new violations andzero resolved violations after the stored transformation. The tiny negative calibrated residual is floating-point scale,well inside tolerance. Large slack often reflects wider spreads;its magnitude is not a quality score. The prior2AM diagnostic showed exact within-market opposite-side complements;this run adds a distinct cross-market necessary-bound check on the same34 games,not new validation sample size.

Tightest game isUSC–OleMiss,event34654008,Away−1:
| State | AwayMLwin,% | AwaySpreadwin,% | Spreadpush,% | ML−spreadwin−push,pp |
|---|---:|---:|---:|---:|
|Raw|37.379845|34.915305|2.464540|approximately0|
|Calibrated|36.212563|33.733656|2.478907|approximately0|

Including push mass matters:win-only ordering can miss an inconsistent favorite vector. All original probabilities remain unchanged.

## Tests,uncertainty and decision

Seven focused methods pass:independent enumerated-margin oracle overnegative/zero/positive lines,favorite-push containment,underdog MLpush containment,zero-line equality,original population/tolerance checks,missing/duplicate/clock mismatch rejection,and2 pinned-input corruption cases. Deterministic full JSON replay is byte-identical.

From evidence directory with external new_sources/phase7:
```sh
python3 -m unittest test_p7_nesting -v
python3 p7_nesting.py --output replay_fresh.json
cmp result.json replay_fresh.json
```

No full application-suite/CI-pass claim. GitHub readback/workflow/status results are reported in user-facing checkpoint.

Decision:no structural contradiction found in these necessary nesting constraints. This does not prove a common integer-margin model,correct original code,calibration,accuracy,prospective qualification or operational eligibility. No Brier/log-loss,returns or confidence intervals for predictive benefit are available:0 new outcome games scored. Synthetic tests are arithmetic/failure checks;no actual cash evidence or modeldata import. Frozen roles,tiers,eligibility,sizing,probabilities and operational betsheets unchanged.

## Full plan and exact next task

N20-1a formats/N20-2a manual raw-feature lineage complete;N20-1b/N20-2b original writer/normalizer receipt unresolved. N20-3a archive screen,N20-3b1 P6/native binding,N20-3b3 report provenance,N20-3b4 displacement,N20-3c daily native audit complete. N20-3b2 exact source/training construction remains unresolved. N20-3b5 necessary nesting complete this run. N20-4 checkpoints/sync and6AM once-counted close ongoing.

BroadB1 segmentation,B2spread,B3ML,B4totals,B5validation,B8probability/coherence Partial;B6portfolio/sizing,B7promotion Pending. Independent timing andTexas–Wake Forest provider crosswalk remain open. Existing finals/ledger/paired outcomes stay closed. No user input needed for next eligible work.

NEXT N20-3b6:inspect connected development branch inventory and source-package pointers for exact hash-named P6/P7 source/training originals,explicitly extending prior default-branch-only searches. No branch mutation or application changes. If no source lead emerges,check additional integer-lattice/push-support constraints on these fixed stored vectors as structural diagnostics,without certifying full joint feasibility or fitting a replacement. Continue same December20 night plan.
