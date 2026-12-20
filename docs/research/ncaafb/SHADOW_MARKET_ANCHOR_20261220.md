# Shadow slope contribution versus fixed market anchor — December20,2026

04:00 Central checkpoint, continuing night beginning December19. Parent048bdda464474886efd0910f5fcde93ec5b9c812. N19-3g complete. [Opening plan](NIGHT_20261219.md) remains in force; PR26 closed/unmerged historical context.

## Objective, hypothesis and baseline
Compare the original frozen raw-slope probability contribution with the previously measured source-update sensitivity on the same34 Dec19 quoted games. Hypothesis: the aggregate source change may be small relative to the slope contribution while individual small-contribution games can be sensitive. Baseline is the same frozen key-aware distribution and paired-price market anchor with zero raw-slope shift. This is an internal model decomposition, not an independent market model or an outcomes benchmark.

## Exact sources and inclusion
Use the previously recovered immutable R13 archive NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip SHA01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247; Shadow source src/sports_platform/models/ncaafb_shadow.py SHA564dcc972cf9ee0f5d1fcc8e004bf0d269cb1e9a7859e19c4df12788598ca0fe. Execute only its class AST; original initializer checks parameter/freeze/historical-feature hashes. Two helper modules match current branch bytes.

Original [Dec15 v4 folder](https://drive.google.com/drive/folders/1mR3A8sJsg-mzgFDFbTOf1G9qxcH6Ssii) features file1EIpkmybbhbQb55-dH3Uacli39A67lSrx SHAad36c3bb248a68737550b2a353af2669ef07d3019ba6136215690edfa704416d. Original [Dec19 run20261219T130003Z_c48912d6](https://drive.google.com/drive/folders/1189Sv118dy2Obg6BcpT60eaN_-gklWaa): features1VI-DIVdFbJFjkNLN0u48ZBP4EIBSAmox SHA3a3ba4c4aab61432daaea72a0654e22962fb987577cff3c1b4b9dfd7133a4849; all.csv1IbZXlUdy0UfEyAeZlaX2HL0oa-dRGTbS SHAe0af286c31794ace55669742bb07c80b5b89caa06ed0bb68281f6d7d4342ec8d; receipt1ixHJLCsQ17-ptvYKKpoJyq9zrAKX0v7c SHA4573a271ad460d7cae3596f8cd8730bacb7632f9ab026fc03c158f658db2f0b2.

All48 target feature identities agree. Include only the34 games/68 sides with saved supported Shadow vectors from390 ledger rows:16 whole-point,18 half-point. Keep321 missing-probability rows unchanged; the1 totals vector is outside this experiment. Original event coverage spans Dec19,2026–Jan3,2027. No live line retrieval, inferred missing probabilities, outcomes, cash/paper/account fields or eligibility expansion.

## Model identity, parameters and clocks
Release NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119, beta0.3930206998877582,sigma15.803,key3/7 multipliers3.091/2.853. These remain unchanged. Each game's exact original away spread and both prices feed all three calculations: anchor(slope0), old Dec15 slope, current Dec19 slope. Zero slope is a counterfactual component evaluation, not a proposed new release.

Declared feature cutoffDec15 22:18:26UTC; current source observedDec19 13:00:03.825338UTC. Quote-as-ofDec19 12:59:52UTC; score13:00:14.116281UTC. Original Dec15 source observation22:45:02.786839UTC follows cutoff. Feature receipt remains retrospective; no independent historical possession/training timing is authenticated by this calculation.

## Method
For each canonical-away game, compute current contribution = P(current slope)−P(anchor), old contribution = P(old slope)−P(anchor), and source change = P(current slope)−P(old slope). Verify their exact decomposition identity. Preserve win/push/loss separately.

Validate anchor win/(win+loss) against the paired-price no-vig decisive-away probability; maximum discrepancy3.85e-14. Validate current vectors against original saved sides; maximum error2.22e-16.

Compare absolute source change / absolute current contribution per game. If the denominator is at or below1e-12 probability, retain null; this is a numerical precision guard, not an eligibility threshold or confidence bound. No such null occurs here. A sign reversal means the source update changes the direction of the slope contribution relative to the anchor; it does not mean a bet, outcome or eligibility reversal.

## New quantitative findings

| Population | Games | Mean absolute current slope contribution,pp | Mean absolute source change,pp | Median per-game source/contribution ratio |
|---|---:|---:|---:|---:|
|All|34|0.552956|0.048617|6.56%|
|Whole-point|16|0.606481|0.076857|10.70%|
|Half-point|18|0.505378|0.023515|3.78%|

Current slope contribution absolute range0.026481–2.265379pp; median0.507726pp. Old mean absolute contribution0.537487pp. These are magnitude diagnostics, not accuracy or calibration gains.

Source change exceeds current contribution in3/34 games, all whole-point. Direction reverses in2/34, also whole-point. Mean per-game ratio21.12%, maximum158.06%; the mean differs from the ratio of population means and is influenced by small denominators.

| Diagnostic case | Old contribution,pp | Current contribution,pp | Source change,pp | Source/current magnitude |
|---|---:|---:|---:|---:|
|Western Michigan at Texas State,34651802|−0.405522|−0.160273|+0.245248|153.02%|
|Baylor at Missouri,34654007|−0.015376|+0.026481|+0.041857|158.06%|
|Stanford at Oregon State,34655198|+0.011946|−0.560899|−0.572845|102.13%|

Baylor–Missouri and Stanford–Oregon State are the two direction reversals. Fixed anchor/current/source vectors for all34 games are retained in [result.json](evidence/20261220_market_anchor/result.json). Maximum absolute current push contribution0.010987pp; half-point push contributions stay zero. Mean three-vector total variation between current and anchor0.553776pp.

## Interpretation, uncertainty and decision impact
The source update is smaller than the slope contribution on average, but the aggregate obscures three sensitive games and two directional changes. This supports explicit input-bundle lineage and restraint in interpreting a small model-versus-anchor difference when sources differ. It supports no probability adjustment, game exclusion, eligibility threshold or production recommendation.

The anchor is constructed by the same frozen model, so this is not evidence that Shadow beats an independent market benchmark. Neither component magnitude nor the source/contribution ratio is expected accuracy, calibrated uncertainty or a confidence interval. Both feature endpoints remain retrospective postseason extrapolations.

No new held-out/out-of-sample outcome evaluation, prospective admission or actual cash evidence. Brier/log loss, calibration slope/intercept, accuracy, ROI and actual cash P&L are unavailable for this experiment. No outcomes joined; no model refit/promotion, original forecast/tier/eligibility/sizing/betsheet/modeldata change. Previously completed analyses use the same games and cannot be added as independent samples.

## Validation and reproduction
Six focused methods pass: original34-game results/sign-reversal IDs; odds-implied probability calculation; near-zero ratio null states; decomposition/half-point push identity; corruption of all four original inputs; invalid summary populations. Two complete JSON outputs compare byte-identically. Helper bytes match GitHub source. No full application regression-suite claim.

With original dec15_features.csv,features.csv,all.csv,run_receipt.json under originals/ and exact R13 archive under inputs/Sports-Betting/, put prior probability_replay.py and feature_probability_sensitivity.py plus new audit/test files on PYTHONPATH (or copy research code into external scratch):
```sh
python3 -m unittest test_market_anchor_decomposition -v
python3 market_anchor_decomposition.py --archive inputs/Sports-Betting/NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip --originals originals --output fresh_result.json
```
Output uses exclusive creation and preserves original bytes. Available GitHub checks and exact publication readbacks are inspected after commit and reported directly.

## Plan status and next task
N19-1 original recovery,N19-2 phase/source/feature parity,N19-3a–f packet/quote/replay/source-attribution completed previously. N19-3g anchor decomposition completes here. N19-4 current tests/evidence/sync checkpoint completes after readback;6AM reconciliation remains pending. B1 segmentation,B2 spreads,B3 ML,B4 totals,B5 validation,B8 probability/eligibility remain Partial;B6 portfolio/sizing,B7 promotion/release remain Pending.

N19-3h next: screen newly saved Dec20 NCAAFB original packets and independently dated feature/training receipt artifacts in the connected daily/source archive and saved project files. Admit only new original evidence; do not repeat completed quote/finals/replay analyses or infer historical possession from names/timestamps. If no new evidence qualifies, document exact search coverage and carry chronology gaps into the closing reconciliation. No new user input is required for that bounded source screen.

Separate blockers remain independent historical feature/training chronology, older canonical provider-ID authority, Challenger2 identity and R47 native-ledger recovery. They prevent broader validation claims, not all authorized read-only research.
