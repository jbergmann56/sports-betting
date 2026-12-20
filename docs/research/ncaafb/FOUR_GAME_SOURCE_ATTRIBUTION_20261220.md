# Four-game source attribution — December20,2026

03:00 Central checkpoint, same night beginning December19. Parent c0269e7cabe287c904ebc92ee660033691cedc51. N19-3f complete. [Night plan](NIGHT_20261219.md) continues; PR26 closed/unmerged historical context. No completed finals/ledger/outcome work repeated.

## Objective, hypothesis and baseline
Decompose the previously observed fixed-quote probability change among the four additional prior games. Hypothesis: one or two additions may dominate endpoint movement while interactions remain small. Baseline is the823-row Dec19 compatibility schedule with all four additions removed (819rows). Compare all16 inclusion subsets, including full823-row input, holding Dec19 quotes and frozen feature/probability mathematics fixed. This is deterministic source-input attribution, not causal outcome inference.

## Exact sources, population and rules
Original [Dec19 run20261219T130003Z_c48912d6](https://drive.google.com/drive/folders/1189Sv118dy2Obg6BcpT60eaN_-gklWaa):
- model_input.csv, Drive13qDFDmQC0LDPn95fuJeEEEIy5m-J8kDK, recovered this run; SHA256df354741739a4d114e28494d97562b7bc97f164cf77d04d319d05c3b4ddfd681;
- features.csv SHA3a3ba4c4aab61432daaea72a0654e22962fb987577cff3c1b4b9dfd7133a4849;
- all.csv SHAe0af286c31794ace55669742bb07c80b5b89caa06ed0bb68281f6d7d4342ec8d;
- receipt SHA4573a271ad460d7cae3596f8cd8730bacb7632f9ab026fc03c158f658db2f0b2.
Original [Dec15 v4](https://drive.google.com/drive/folders/1mR3A8sJsg-mzgFDFbTOf1G9qxcH6Ssii) features SHAad36c3bb248a68737550b2a353af2669ef07d3019ba6136215690edfa704416d.

Exact R13 model-only archive SHA01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247. Source hashes: cfb_features.py855ca8bb81c1d119b26d59bfda02564b6d2226ecbd09db22ace5abe4955a5ab4; contracts.py0d3a4efaa53d204713e588830dec704aeccbd327d9c6234c5f22bf8a3d330565; ncaafb_shadow.py564dcc972cf9ee0f5d1fcc8e004bf0d269cb1e9a7859e19c4df12788598ca0fe. Original initializer checks its parameter/freeze/historical-feature dependency hashes. Both local helper modules match branch source bytes.

The4 source additions are Week13 IDs401860926 Boise State–Colorado State,401860927 Oregon State–Fresno State,401860928 Texas State–Utah State,401860929 San Diego State–Washington State. All other input rows/phase labels remain unchanged. Each subset removes only the designated added rows, with exact819+k schedule rows and431+k intermediate feature rows. Original files remain immutable; temporary copies implement counterfactual deletions.

Include only the same34 supported Shadow games/68 sides from390 ledger rows. All16 subsets reuse those games, producing544 canonical game vectors (1632 probability cells), **not544 independent validation games**.321 missing-probability rows remain untouched; the1 totals row is outside this slope experiment. No live lines, account/cash data, outcomes or eligibility expansion. Prior archived starts span Dec19,2026–Jan3,2027.

## Model, cutoff and method
Frozen Shadow release NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119: beta0.3930206998877582,sigma15.803,key3/7 multipliers3.091/2.853. Execute only pinned UTC helper, original feature compute function and FrozenShadow class AST; no scorer entry points or source refresh. Weekly feature-rating least squares reconstructs the original feature definition; no probability-model parameters are estimated.

Original declared feature cutoffDec15 22:18:26UTC; source observedDec19 13:00:03.825338UTC; quote-as-ofDec19 12:59:52UTC; score13:00:14.116281UTC. Feature receipt remains explicitly retrospective; subset dates/serialization authenticate no earlier input possession.

For every subset, regenerate raw slopes and fixed-quote three-way probabilities. Average each source's incremental effect over all possible insertion orders, equivalently Shapley weighting all subsets: weights1/4,1/12,1/12,1/4 for prior-set sizes0,1,2,3. Compute attribution for all three probability components and raw slope. Validate that four contributions sum to full-minus-empty vector. Compare joint change with the sum of four singleton additions from the empty baseline to measure aggregate nonadditivity. This arithmetic allocates fixed input sensitivity, not predictive value.

## New findings
Original feature endpoints reproduce within5.85e-14 (empty) and5.73e-14 (full). Current saved probability vectors reproduce within6.11e-16. The mean/max absolute away-cover changes remain0.048617/0.572845 percentage points (pp), matching the previous endpoint experiment within floating-point precision.

| Added source game | Mean signed contribution,pp | Mean absolute contribution,pp | Maximum absolute contribution,pp |
|---|---:|---:|---:|
|Boise State at Colorado State|−0.002369|0.004833|0.072839|
|Oregon State at Fresno State|−0.012665|0.038096|0.569582|
|Texas State at Utah State|+0.008797|0.016412|0.290148|
|San Diego State at Washington State|−0.001629|0.002642|0.040848|

Signed contributions add to the canonical-away mean change−0.007866pp. Mean absolute contributions do not add to net absolute change because opposing contributions cancel.

Stanford–Oregon State, the largest endpoint change, decomposes as follows:

| Added source | Away-cover contribution,pp |
|---|---:|
|Boise State–Colorado State|−0.000450|
|Oregon State–Fresno State|−0.569582|
|Texas State–Utah State|−0.001933|
|San Diego State–Washington State|−0.000880|
|Total|−0.572845|

The Oregon State–Fresno State addition dominates this selected descriptive example; it is not proof that any inclusion improves future accuracy. Maximum joint-minus-sum-of-singletons effect is0.001367590pp (San Diego State–UNLV); mean absolute nonadditivity0.000132496pp across34 games. These are exact observed interaction diagnostics, not uncertainty bounds. Maximum probability-attribution efficiency residual8.67e-19; raw-slope efficiency5.55e-17. All16 subsets, all34 vectors and per-game attribution are retained in [result.json](evidence/20261220_four_game_attribution/result.json).

## Interpretation, uncertainty and decision
This establishes which source additions drive the known endpoint differences. It supports keeping explicit source-input lineage and immutable original forecasts. Small interaction magnitudes do not validate chronology or calibration, and do not justify dropping any original game.

This is synthetic counterfactual attribution within retrospective research. No new held-out/out-of-sample evaluation, prospective admission, account settlement or actual cash evidence. No confidence intervals, Brier/log-loss, calibration, accuracy, ROI or cash P&L metrics were estimated because no outcomes or sampling model enter this analysis. No parameter refit, promotion, original probability/quote/tier/eligibility/sizing/betsheet or modeldata change.

## Validation and reproduction
Six focused test methods pass: additive contributions; symmetric interaction/dummy source; independent24-permutation Shapley check; invalid subset population; original16-subset endpoint/row-count/efficiency integration; input corruption. Two full16-subset results are byte-identical. No full application-suite claim. Use OPENBLAS_NUM_THREADS=1 for deterministic rating reconstruction.

Put original five files under originals/, exact archive under inputs/Sports-Betting/, and prior probability_replay.py/feature_probability_sensitivity.py helpers plus new audit/test on PYTHONPATH (or copy research code into external scratch):
```sh
OPENBLAS_NUM_THREADS=1 python3 -m unittest test_four_game_attribution -v
OPENBLAS_NUM_THREADS=1 python3 four_game_attribution.py --archive inputs/Sports-Betting/NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip --originals originals --output fresh_result.json
```
Outputs use exclusive creation; originals stay external. GitHub publication/readback and available checks are inspected after commit and reported directly.

## Plan status and next task
N19-1 originals,N19-2a/b phase/source/features,N19-3a–e packet/drift/native quotes/probability replay/endpoint sensitivity completed previously. N19-3f all-subset attribution completes here. N19-4 tests/evidence/sync is current;6AM once-counted overnight reconciliation remains pending. B1 segmentation,B2 spreads,B3 ML,B4 totals,B5 validation,B8 probability/eligibility all Partial;B6 portfolio/sizing,B7 promotion/release Pending.

N19-3g next: measure the original raw-slope probability contribution relative to the same frozen key-aware market anchor (zero slope shift) at these34 Dec19 paired quotes. Compare its magnitude with the already-measured source sensitivity, retaining three-way push treatment, near-zero denominator states and original forecasts. This is a fixed-parameter retrospective decomposition, not a new market model, eligibility gate, calibrated uncertainty interval or outcome benchmark. No new user input required.

Independent historical feature/training chronology, older canonical provider-ID authority, Challenger2 identity and R47 native-ledger recovery remain separate blockers to broader validation.
