# P7 stored calibration displacement and provenance — December21,2026

2AM checkpoint for night beginning December20. Research parenta2a4774d554d53954acf8dcb340625e6455dba4f;diagnostic plan recorded before calculations at25d9bce3cffeb353a41a7af836097f0e93ff33cc. Same branch research/ncaafb-plan-b-20261129;PR26 closed/unmerged,historical only. Analysis completed02:05 Central.

## Objective,hypothesis and plan addition

N20-3b3:inspect saved legacy.txt,golden.txt,evaluation.json for exact source/training dependency locations. N20-3b4,recorded before analysis:add an explicitly retrospective prediction-only diagnostic of archived P7 calibrated-minus-raw vectors at the same quotes. Hypothesis:stored calibration changes may differ materially across markets while preserving opposite-side coherence. Baseline is each row's own raw vector,not market accuracy or performance. No refit,model-source reconstruction,new probability estimate,outcome join,tier/eligibility/sizing change or live line retrieval.

## Exact sources,coverage and provenance

Original saved Drive files:
| File | File ID | SHA256 |
|---|---|---|
|legacy.txt|1-JumbfJlrJphRNcr1Y6VGTVyFtdAJZfl|9474e9f9d7a4d8e95d57175decf47ae26d0d381535881d95d76351b6f372d463|
|golden.txt|1yjeYhEtFA0zyfUSqhM95SlE8Kylja13i|a3e06df5d29f39f56622c5ee377cd6002fa88fab405f744d6696b9dc35463237|
|evaluation.json|1suaIaVFv6wXxJemdPenKJsKvIUEbx7pn|f3884c7aacf722fdabc842642b7e7b80c6553ccd08182b19d8b8b1aff21d92ab|

Evaluation hash exactly matches P7 lock. All3 contain0 source/training64-hex tokens and no P6/P7 source-code locations. Golden report describes fixtureNCAAFB_20261102 and9 output comparisons,not a P7-specific test. Legacy transcript reports227 tests;these were not executed this run and are not adopted as present validation. Evaluation has24 aggregate summary records across November,bowls,years,phase andpooled views;its accuracy/return claims are not adopted or rerun. None supplies missing source/training bytes. This is a bounded inspection,not universal source-unavailability.

Prediction source:original commitment forward.csv,Drive18-Ys_FKOqICCRxDODPqr09Xc8Afm25Q-,SHA4b8bf279c2e85e02ceea1aa51446713b9fbc862c5d50c75f98c8eafdd9b8b9c9,under lock SHA c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b. [Safe provenance summary](evidence/20261221_p7_displacement/provenance.json). Source payloads remain external and immutable.

Include all204 contracts/34 exact event IDs across3 markets andboth sides. For statistics use one canonical observation per game/market:Away forMoneyline/Spread,Over forTotal. Thus34 per market,102 dependent market observations,not102 independent physical games. Opposite sides are checked,not counted as additional performance evidence. No unsupported row is filled;different Texas–Wake Forest provider IDs remain unmerged. Recorded startsDec21,2026–Jan3,2027;no outcomes loaded.

## Release and chronology

Stored candidate NCAAFB_P7_JOINT_TILT_20261219_V1,base label NCAAFB_JOINT_ANALOG_P6_20261219_V1,production NO. The P6 exact model/receipt and native quote binding were verified previously;source math and P7 training construction remain unrecovered.

Feature cutoffDec15 22:18:26UTC;quote snapshotDec20 03:41:49UTC;response receipt03:43:08.110644;candidate score04:48:28.347240;seal04:48:29.002828. These are retained original clocks,not independent temporal attestation. Late source observations do not certify historical possession. No promotion/prospective claim.

## Method and new quantitative results

For each canonical win/push/loss vector,compute100*(calibrated-raw) in percentage points(pp). Summarize signed/absolute win shifts,median/max and threshold counts. Total variation is0.5*sum(abs(component changes)),also inpp. Check raw andcalibrated opposite-side win/loss complements andequal push probabilities. Inputs are finite,bounded andsum1. No inferential model or parameter fitting.

| Market (canonical side) | Games | Mean signed win change,pp | Mean absolute,pp | Median absolute,pp | Maximum absolute,pp | Above1pp |
|---|---:|---:|---:|---:|---:|---:|
|Moneyline (Away)|34|−0.539563|0.802137|0.617706|2.068979|12|
|Spread (Away)|34|−0.382871|0.641976|0.478838|2.037667|7|
|Total (Over)|34|−2.306644|2.386536|2.389306|4.748653|29|

No canonical win change exceeds5pp. Counts above0.1pp:32ML,28Spread,34Total. Mean canonical raw→calibrated win probabilities:ML42.296153%→41.756590%;Spread48.357159%→47.974288%;Over55.646881%→53.340237%. Side orientation matters;these signed means are not game-win rates or accuracy.

| Component diagnostic | ML | Spread | Total |
|---|---:|---:|---:|
|Maximum absolute push change,pp|0|0.244224|0.239201|
|Mean total variation,pp|0.802137|0.658633|2.392457|
|Maximum total variation,pp|2.068979|2.037667|4.748653|

Opposite-side coherence residual is exactly0 for all102 game/market pairs in both stored versions. This confirms pairwise representation coherence,not joint cross-market feasibility or correct model mathematics.

LargestML/Spread shifts:Stanford–Oregon State,event34655198. Stored AwayML27.124589%→25.055610%(−2.068979pp);AwaySpread29.585838%→27.548170%(−2.037667pp). LargestTotal shift:Oklahoma–Wisconsin,event34650612,Over68.669017%→63.920364%(−4.748653pp). All forecasts and quoted contracts remain unchanged.

## Interpretation,uncertainty and limitations

Totals carries the largest mean stored transformation and29/34 Over probabilities move by more than1pp. This identifies where to prioritize source/calibration-construction review;it does not establish improvement or deterioration. No bootstrap intervals are added:these are exact fixed-snapshot changes,not a sampled accuracy effect.34 games are shared across markets and opposite sides are dependent.

No new Brier/log-loss,calibration accuracy,ROI,return,held-out or prospective validation metric is available;0 new outcome games scored. Old evaluation-file metrics remain unverified here. Synthetic tests check arithmetic/failure handling only. No actual cash inference,private wagering disclosure or modeldata import occurred. Frozen roles,tiers,eligibility,sizing and operational betsheets unchanged.

## Tests and reproducibility

Five focused test methods pass:analytic5pp mass transfer,unchanged-vector zero,duplicate/missing/incoherent pair rejection,original receipt/population bindings,and2 source-corruption subcases. Independent arithmetic uses explicit synthetic expected values;byte-identical deterministic replay passes.

From evidence directory with external new_sources/phase7:
```sh
python3 -m unittest test_p7_displacement -v
python3 p7_displacement.py --output replay_fresh.json
cmp result.json replay_fresh.json
```
No historical227-test/golden claim is counted as this run's work. No full-suite/CI-pass claim;postpublication GitHub readback/workflow/status inspection reported to user.

## Plan status and next task

N20-1a formats/N20-2a manual raw-feature lineage complete;N20-1b/N20-2b original writer/reference population unresolved. N20-3a archive screen,N20-3b1 exact P6/native binding,N20-3c daily native audit complete. N20-3b2 source/training recovery remains unresolved. N20-3b3 saved-report dependency inspection complete with no code/training recovery. N20-3b4 stored displacement diagnostic complete this run. N20-4 checkpoints/sync/6AM reconciliation ongoing.

B1 segmentation,B2 spread,B3 ML,B4 totals,B5 validation,B8 comprehensive probability/coherence Partial;B6 portfolio/sizing,B7 promotion Pending. Completed finals,ledger andexisting paired outcome analyses remain closed. No user input needed for eligible diagnostic work;independent timing andTexas–Wake Forest source crosswalk remain open.

NEXT N20-3b5:check necessary cross-market nesting constraints between stored ML andSpread probabilities on these same34 event IDs,using the exact signed spread andraw/calibrated states separately. Positive Away handicap implies ML-win event is contained in spread-win;negative handicap reverses that nesting;zero-line treatment must retain push convention. Treat findings as structural diagnostics only,not source reconstruction,model fixes,accuracy or operational approval. Continue exact original code/training recovery when new leads arise.
