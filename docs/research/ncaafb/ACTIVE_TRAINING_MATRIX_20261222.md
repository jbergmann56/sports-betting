# Active training-feature reconstruction — December22,03:00 Central

Continues the December21 night plan at parent259123aade57269adfa34b0395f822b38b09993d. The required evaluator,latest PLAN_B,probability contract andreporting instructions were read first. N21-2g was the final pending item. PR26 remains closed/unmerged historical context.

## Objective and hypothesis

Determine whether the declared274-row active training-feature matrix can be reconstructed from the original pinned historical panels without estimating predictive coefficients. Baseline is the original R1 training input and the source-defined active feature construction. Derive an auditable matrix and inspect its feature coverage against the existing31 forward rows. Preserve the distinction between a current reconstruction and the original execution's in-memory matrix.

A bounded saved-source screen found only the previously reviewed13:00UTC run in the December21 folder. Exact-name search returned no December22 folder. This does not establish current game status or universal absence of later evidence. Advance the authorized independent matrix work.

## Exact sources and population

History receipt5d1f6df9ed21e282c7f95b28acfe560adb426ad3a2d1936c471e60a8e26fff03 andR1 parametersc24438cbf5e3bc4e5eee7f15e53016cc8a5abf42dd551a53fb2dd0f54766981e were restored from saved Drive originals after newer scratch copies were missing. Bounded Library title searches returned no matching parent filenames. Training.csv andseven season schedules were already available andmatched their parent pins.

Source definitions are scripts/research/ncaafb_postseason.py andncaafb_p6.py at2760d8762897afcd1b4c1a14a3cbdf052f8e3bc2. The isolated feature helper from259123a is checked againstSHA8d448e84e6bcaeb94da499fb2c68f45a1a139a356474d846a402e4818f7a89b8 before loading. No original model module is imported.

Include all274 original training records in their original row order. Season counts2015/16/17/18/19/21/22 are40/40/39/38/39/37/41. Exclude2020 andall119 evaluation rows fromtraining reconstruction. Training target starts spanDecember19,2015 19:00UTC throughJanuary2,2023 22:00UTC. Include all31 stored active forward rows only for descriptive feature comparison. Their4 exclusions remain unchanged. Exact references are in[source_manifest.json](evidence/20261222_training_matrix/source_manifest.json).

## Method and reconstructed artifact

Recalculate84 cumulative rating feature systems across7 seasons andweeks4–15,using5111 prior schedule rows. Preserve the original three-game minimum,24-hour prior-result lag,sum-zero rating equation and2.5-point non-neutral adjustment. All274 postseason targets must remain masked. Active trend uses each team's last4 played observations andweights[-.3,-.1,.1,.3]. Check independently recalculated SRS/calendar slope against the serialized R1 values,then retain those original serialized values exactly as the producer did.

[training_matrix.json](evidence/20261222_training_matrix/training_matrix.json) contains274 derived rows,with ID/year/start/cutoff,SRS,calendar slope,active slope,team-week sequences andtheoriginal archived training targets. This is a research audit artifact. No modeldata import occurred.

Matrix SHAe9f071d4ad093f72c427db89961054f962ad048899ec6760c3c4cb4b8c37dbad is a derived reconstruction fingerprint. No original fit-time matrix digest exists in the inspected receipt. Platform numerical-library differences may affect recomputed floating-point bytes.

| New construction check | Result |
|---|---:|
| Derived training rows / masked targets |274/274|
| Prior schedule rows / rating systems |5111/84|
| Training team-week sequences |548|
| Exactly calendar12/13/14/15 |17/548|
| Maximum inherited SRS difference |1.4033219031261979e-13|
| Maximum inherited calendar-slope difference |6.206146707654625e-14|
| Predictive coefficients fitted / new probabilities |0/0|

The original training cutoffs areDecember16,2015 07:30UTC,December14,2016 07:30UTC,December13,2017 07:00UTC,December12,2018 07:15UTC,December14,2019 10:00UTC,December14,2021 18:30UTC andDecember13,2022 18:15UTC. These are retrospective construction cutoffs. Historical sources were assembled later anddo not establish pregame possession.

## Feature comparison and fixed-coefficient diagnostics

| Feature | Training mean / SD,n274 | Forward mean / SD,n31 | Training range | Forward outside range |
|---|---:|---:|---:|---:|
|SRS difference|−0.6731 /8.1376|−4.4050 /7.6161|[−21.0420,21.6476]|1|
|Calendar slope|0.02405 /0.79738|−0.00580 /0.80553|[−2.14003,2.35653]|1|
|Active slope|−0.04100 /1.33676|0.05870 /1.11919|[−3.83921,3.60832]|0|

East Carolina–South Carolina401874424 has SRSdifference−25.99736. James Madison–Pittsburgh401874418 has calendar slope2.475106. Each exceeds one original training feature range. All31 active slopes remain within their univariate training range. Range inclusion does not establish joint support,calibration orreliability.

Calendar/active slope correlation is0.600398 in training and0.539313 in the forward population. These are descriptive fixed-population diagnostics,without statistical significance orpredictive benefit claims.

A supplemental fixed-coefficient calculation evaluates original OLS normal-equation residuals andthe original ridge-logistic objective gradient onthis reconstructed matrix. No optimization occurs. Maximum absolute margin residuals forR1/strength/active are1.97e-12/3.48e-14/6.40e-12. Logistic gradient maxima are2.55289e-5/2.89606e-5/3.35025e-5. These are numerical consistency diagnostics withno new solver-acceptance threshold ororiginal-execution certification. A finite-difference oracle verifies the gradient implementation.

Release remains NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220,research only. Forward feature cutoffDecember15,2026 22:18:26UTC,quoteDecember20 13:45:26UTC,received13:50:38.607544UTC,andseal17:56:59.870634UTC remain unchanged. This run uses no new market observations.

## Validation and decision

Seven focused tests pass,including duplicate/target-leak rejection,inherited-feature mutation,source corruption,derived row-order sensitivity andindependent finite-difference gradient verification. Aggregate andmatrix replays are both byte-identical. No paired119-game performance experiment orfinals verification was repeated. Original coefficients,predictions,gates,tiers,eligibility,sizing andoperational authority remain unchanged.

External layout requires historical_inputs,training_matrix_originals,forward_originals andthe pinned forward_feature_replay.py helper in the execution directory:
```sh
OPENBLAS_NUM_THREADS=1 python -m unittest test_active_training_matrix -v
OPENBLAS_NUM_THREADS=1 python active_training_matrix.py --output replay.json --matrix matrix_replay.json
cmp result.json replay.json
cmp training_matrix.json matrix_replay.json
```
GitHub file readbacks andcheck availability are reported separately. No full application-suite orCI-pass claim.

This supports reproducible training-feature reconstruction andidentifies two univariate forward extrapolations. It does not recover original in-memory execution,timing orheld-out/prospective predictive validation. New Brier/log-loss,calibration,error-versus-outcome,ROI andactual cashP&L metrics are unavailable. Zero new outcome games orprospective admissions. No source ormodel promotion.

## Full plan and next action

N21-2a–2f remain complete within recorded limits. N21-2g bounded observation screen,274-row reconstruction anddescriptive support audit are complete. N21-1 manual normalizer anddistinct originalP6runtime/fulltuple recovery remainopen. Later target observations andindependent historical timing remainopen. N21-3 incremental evaluation remainsconditional. N21-4 synchronization and6AM reconciliation continue.

BroadB1 segmentation,B2 spread,B3 ML,B4 totals,B5 validation andB8 probability/eligibility remainPartial. B6 portfolio/sizing andB7 promotion remainPending. Original active fit-time matrix identity andprovider crosswalk remainunverified.

NEXT N21-3a inspect fixed31 active forecasts' SRS andtrend contributions in their original margin/logit equations,with thetwo support exceptions explicit. Baseline each original stored variant,withnofitting,new probabilities,performance scoring orcausal attribution. This is an authorized descriptive feature-attribution diagnostic. Continue seeking later saved scoreboard evidence independently. No userdecision is required.
