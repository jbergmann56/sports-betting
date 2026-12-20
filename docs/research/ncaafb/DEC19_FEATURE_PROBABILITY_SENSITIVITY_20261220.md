# Fixed-quote source-feature probability sensitivity — December20,2026

02:00 Central checkpoint, continuing night beginning December19. Parent d930273b1b9d41e321dccbacf48e70635569263a. N19-3e complete. [Opening plan](NIGHT_20261219.md) unchanged in scope; PR26 is closed/unmerged historical context.

## Objective, hypothesis and comparator
Quantify how the source-coverage change from Dec15 to Dec19 affects Shadow probabilities at identical Dec19 paired prices and lines. Hypothesis: the four added prior games can propagate through raw slope features into probabilities even though model parameters and quotes stay fixed. Comparator is a **counterfactual Dec15-feature calculation at Dec19 quotes**. It is not an original Dec15 forecast, a model alternative or evidence of prices possessed on Dec15.

## Sources, population and provenance
Original Dec15 features recovered from [v4 folder](https://drive.google.com/drive/folders/1mR3A8sJsg-mzgFDFbTOf1G9qxcH6Ssii), file1EIpkmybbhbQb55-dH3Uacli39A67lSrx, SHAad36c3bb248a68737550b2a353af2669ef07d3019ba6136215690edfa704416d. Original Dec19 [run20261219T130003Z_c48912d6](https://drive.google.com/drive/folders/1189Sv118dy2Obg6BcpT60eaN_-gklWaa): features1VI-DIVdFbJFjkNLN0u48ZBP4EIBSAmox, SHA3a3ba4c4aab61432daaea72a0654e22962fb987577cff3c1b4b9dfd7133a4849; all.csv1IbZXlUdy0UfEyAeZlaX2HL0oa-dRGTbS, SHAe0af286c31794ace55669742bb07c80b5b89caa06ed0bb68281f6d7d4342ec8d.

Archive NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip SHA01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247; original Shadow source src/sports_platform/models/ncaafb_shadow.py SHA564dcc972cf9ee0f5d1fcc8e004bf0d269cb1e9a7859e19c4df12788598ca0fe. Exact dependencies validated by original initializer; no source entry point executes. Reuses the published probability_replay.py helper from the prior evidence directory; local bytes compared exactly with current branch before publication.

All48 feature IDs/week/away/home identities agree across the original files. Include only the34 games/68 sides with saved supported Shadow probabilities from390 ledger rows.16 games have whole-point spreads,18 half-points. Preserve321 missing-probability rows; the1 existing totals vector is outside this slope-only experiment. No missing support inferred, old outcomes joined, eligibility expanded, live lines retrieved or account data examined. Archived event starts span Dec19,2026–Jan3,2027; the comparison uses the fixed Dec19 capture, regardless of later event status.

## Model and timing
Frozen release NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119; beta0.3930206998877582, sigma15.803, key3/7 multipliers3.091/2.853. The same key-aware distribution and paired-price market anchor are used for both feature snapshots; only raw slope_diff changes. Expanding Z changes were explained previously but are not this model's probability input.

Declared feature cutoff remains Dec15 22:18:26UTC. Original Dec15 observation/generation22:45:02.786839UTC; new source observation Dec19 13:00:03.825338UTC. Dec19 quote-as-of12:59:52UTC, selected response received13:00:08.667782UTC, scored13:00:14.116281UTC. Original records remain retrospective; these times do not establish earlier input possession or prospective qualification.

## Method
For each exact supported game, hold its original away line and both American prices fixed, compute the original Shadow vector once per feature snapshot, and measure new-minus-old win/push/loss deltas. Match the current-feature calculation to original saved vectors as an invariant (maximum error2.22e-16). Reduce to one canonical away observation per physical game; opposite sides are dependent. Total variation is half the sum of absolute three-vector deltas. Report changes in percentage points (pp), not percent relative changes.

The prior [input deletion audit](DEC15_FEATURE_PARITY_AND_DRIFT_20261219.md) established that deleting the four added Week13 games restores all48 original features under fixed code. This experiment propagates those already-established endpoint differences into probabilities; it does not isolate each added game's individual contribution.

## New quantitative results

| Population | Games | Mean absolute away-win change,pp | Median absolute change,pp | Maximum absolute change,pp |
|---|---:|---:|---:|---:|
|All supported|34|0.048617|0.020278|0.572845|
|Whole-point|16|0.076857|0.031111|0.572845|
|Half-point|18|0.023515|0.017968|0.097730|

Canonical-away signed mean change−0.007866pp;16 increase and18 decrease. Three games change by more than0.1pp; one more than0.5pp; zero more than1pp. These are descriptive sensitivity counts, not tuned policy thresholds. Mean total variation0.048689pp; maximum0.572845pp. Maximum absolute push change0.000643pp; all half-point push deltas remain exactly zero. Maximum win+push+loss delta-sum error3.89e-16.

| Largest absolute away-cover changes | Fixed away line | Counterfactual Dec15-feature P(win) | Dec19-feature P(win) | Change,pp |
|---|---:|---:|---:|---:|
|Stanford at Oregon State,34655198|+1|48.949807%|48.376962%|−0.572845|
|Western Michigan at Texas State,34651802|+14|48.899598%|49.144846%|+0.245248|
|Houston at Oregon,34650603|+3|45.966109%|46.072628%|+0.106519|

Stanford–Oregon State raw slope_diff moves0.0133547336 to−0.6271282584 (change−0.6404829921). This is an input-sensitivity explanation, not a retrospective recommendation or result. All34 exact rows/paired quotes/deltas are retained in [result.json](evidence/20261220_feature_probability_sensitivity/result.json).

## Uncertainty, interpretation and decision impact
The deterministic changes are generally small on this fixed cohort, with the largest concentrated in one game. This says nothing about which source snapshot predicts outcomes better. New feature observations follow the retained cutoff; modest numerical drift does not authenticate chronology. Original prospective probabilities, tiers, eligibility, sizing and betsheet authority remain unchanged.

This is a synthetic counterfactual within a retrospective diagnostic. No new held-out/out-of-sample evaluation games or prospective admissions; no actual cash evidence. Confidence intervals, Brier/log loss, calibration, accuracy, ROI and cash P&L are unavailable for this experiment because no outcomes were used and no random-sample inference was attempted. Opposite sides and overlapping analyses cannot be counted as additional sample size.

## Tests, code and verification
Six focused methods passed: fixed34 original game pairs; unchanged/reversed input-vector invariants; invalid probability checks; duplicate feature IDs; line-type partition/half-point total-variation identity; corruption of each original input. Result JSON is byte-identical on repeat. Current-feature saved-vector and probability conservation checks also pass. No full application regression-suite claim.

To reproduce, put probability_replay.py from ../20261220_probability_replay/ and the two new audit/test files on PYTHONPATH (or copy the three code files into external scratch). Keep original features.csv/all.csv plus dec15_features.csv under originals/, and the exact archive under inputs/Sports-Betting/:
```sh
python3 -m unittest test_feature_probability_sensitivity -v
python3 feature_probability_sensitivity.py --archive inputs/Sports-Betting/NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip --originals originals --output fresh_result.json
```
Outputs use exclusive creation; originals remain unchanged. GitHub readback and available checks are inspected after publication and reported directly.

## Plan status and next task
N19-1 original recovery,N19-2a/b phase/source/feature parity,N19-3a–d packet/drift/native quote/probability replay complete previously; N19-3e fixed-quote sensitivity complete now. N19-4 current code/evidence/test/sync checkpoint completes with readback;6AM once-counted reconciliation remains pending. B1 segmentation,B2 spreads,B3 ML,B4 totals,B5 validation,B8 probability/eligibility all Partial. B6 portfolio/sizing and B7 promotion/release Pending.

N19-3f next: decompose the four added prior games' individual and joint contributions through all16 inclusion subsets at these same34 fixed Dec19 quote pairs, using unchanged feature and Shadow formulas. Recover the exact823-row Dec19 model_input.csv from original run, verify its receipt hashdf354741739a4d114e28494d97562b7bc97f164cf77d04d319d05c3b4ddfd681, and preserve the prior four-ID deletion/phase/cutoff contract. Label deterministic source attribution and interactions; no causal outcome, parameter refit, promotion, quote refresh or authoritative forecast changes. No additional user input is required for this bounded analysis.

Independent historical feature/training chronology, older canonical provider-ID authority, Challenger2 identity and R47 native-ledger recovery remain separate validation blockers.
