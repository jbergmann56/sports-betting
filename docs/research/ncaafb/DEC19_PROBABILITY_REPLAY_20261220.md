# Dec19 supported probability replay — December20,2026

01:00 Central checkpoint, same night beginning December19. Parent429f881d056be9a05dadf79a3ea73dbddfdb08e4. N19-3d complete. Opening plan remains [NIGHT_20261219.md](NIGHT_20261219.md); PR26 is closed/unmerged historical context.

## Objective, hypothesis and baseline
Independently reproduce the69 already-supported Dec19 probability vectors from exact original R13 definitions and saved features/paired prices. Hypothesis: immutable source definitions explain the stored outputs without fitting or filling unsupported rows. Baseline is original all.csv, not a new training sample, replacement forecast or calibrated outcome benchmark.

Workspace maintenance removed scratch inputs. Recovered the archive from saved Library and the exact original receipt/features/ledger from Drive before analysis. No sources were declared unavailable on Git-only evidence.

## Exact sources, population and coverage
Original run [20261219T130003Z_c48912d6](https://drive.google.com/drive/folders/1189Sv118dy2Obg6BcpT60eaN_-gklWaa):
- run_receipt.json, Drive1ixHJLCsQ17-ptvYKKpoJyq9zrAKX0v7c, SHA4573a271ad460d7cae3596f8cd8730bacb7632f9ab026fc03c158f658db2f0b2;
- features.csv, Drive1VI-DIVdFbJFjkNLN0u48ZBP4EIBSAmox, SHA3a3ba4c4aab61432daaea72a0654e22962fb987577cff3c1b4b9dfd7133a4849;
- all.csv, Drive1IbZXlUdy0UfEyAeZlaX2HL0oa-dRGTbS, SHAe0af286c31794ace55669742bb07c80b5b89caa06ed0bb68281f6d7d4342ec8d.

Original NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip, Library libfile_480e9b6317b48191bbeefbd85cc4f172, SHA01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247. Probability source src/sports_platform/models/ncaafb_shadow.py SHA564dcc972cf9ee0f5d1fcc8e004bf0d269cb1e9a7859e19c4df12788598ca0fe; original totals rule tools/score_all.py SHAc9ad7ae5dd8c2aec4b9b7b377bfdfc0cf6695e4e6e6273caa8714d2ee9fa4547.

Include all69 populated win/push/loss vectors from390 saved rows, matching direct event IDs into48 saved target feature rows. Shadow requires both archived sides and paired prices; preserve all321 rows without probabilities. No account/cash/paper-settlement fields, outcomes, live lines, fitted parameters or expanded eligibility. The69 vectors cover34 physical games and are overlapping sides/models, not69 independent games. Archived offered-event starts span Dec19,2026 through Jan3,2027; exact native quote/start lineage was completed at the prior checkpoint and was not repeated.

## Model identity, provenance and chronology
Shadow release NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119, using immutable normal/key-mass distribution and paired-price market anchor plus frozen raw-slope shift. Existing totals source identity EXISTING-OU-RESEARCH-UNCHANGED uses the legacy empirical54/99 scalar only when its original Under PFPA-minus-line<=−5 gate holds. The one supported total is half-point, so no missing push probability is filled.

| Frozen Shadow parameter | Value |
|---|---:|
|sigma|15.803|
|beta|0.3930206998877582|
|key3 multiplier|3.091|
|key7 multiplier|2.853|

Original initializer validates three dependencies: parameters aee4ca9e0623199ce0f823e179a31e3f27e2d4cce12dfc8e724c243b5bc784f3; original freeze output d6313cff7d1fa3663ebaa07e32864f9165b7fbe09c2a9c5bb33bf11d17dd607c; historical features3e9f0027c5e4e5a11aa1d373c07eef0df7712888dad63847ecf67bbf95f1ad30. Their hashes were checked, with no repeat of the completed61-game finals or outcome analysis.

Feature source remains retrospective postseason extrapolation. Declared cutoff Dec15 22:18:26UTC; source observed Dec19 13:00:03.825338UTC. Quote-as-of Dec19 12:59:52UTC; recorded score13:00:14.116281UTC. Independent historical source/training possession at cutoff remains unverified. Manifest dates/hash parity do not repair this gap.

## Method and results
Execute only the checksum-pinned FrozenShadow class AST in an isolated temporary directory with exact original dependencies. Scorer imports, CLI entry points, feature refresh and replay entry points are never executed. The class's root finder inverts the market anchor; it does not estimate new model parameters. Execute the original totals54/99 scalar AST after verifying the complete scorer hash and original gate definition. Validate source row state, exact pair identity, finite probability bounds/sums and207 probability cells at absolute tolerance1e-10. Produce aggregate replay evidence only.

| Model / comparison to original stored output | Vectors | Max absolute probability error | Replay P(win) range |
|---|---:|---:|---:|
|Shadow V3|68|2.220446049250313e-16|0.4464683826–0.5167061288|
|Existing totals Under|1|0|0.5454545455|
|Missing probabilities preserved|321|Not imputed|Unavailable|

There are32 whole-line Shadow vectors across16 physical games; all32 retain positive push probability. The other36 Shadow vectors are18 half-point game pairs. Original loss and push fields reproduce along with win probability. No EV/Kelly/tier recalculation or authorization change was performed. These values add no evidence of forecasting superiority.

## Uncertainty, interpretation and decision
New evidence is functional correctness for the saved69 vectors. Prior midnight evidence authenticated native quote lineage; the earlier checkpoint authenticated feature drift. These results concern the same saved games and cannot be added as independent validation samples.

The scalar totals value is an original empirical rule, not new calibration. Source compatibility beyond the original regular FBS domain, historical training chronology, feature possession at cutoff and independent prospective qualification remain unresolved. No new held-out, out-of-sample, prospective or actual cash evidence was created. Brier/log loss, calibration slope/intercept, accuracy, return and actual cash P&L metrics are unavailable in this run. No probabilities replaced, missing cells filled, model fitted/promoted or operational tiers/eligibility/sizing/betsheet/modeldata modified.

## Tests and reproducibility
Six focused methods pass: original69-vector replay; three original-file corruption cases; wrong archive; probability mismatch/nonfinite/sum checks; totals gate and integer/half-point separation; roundoff tolerance. Full result JSON compares byte-identically on repeat. Development corrected NumPy aggregate serialization and a floating-point exact-equality test expectation; no original data or model change was needed. Full application regression suite not claimed.

With original three files under originals/ and archive under inputs/Sports-Betting/, execute this evidence directory's code from external scratch:
```sh
python3 -m unittest test_probability_replay -v
python3 probability_replay.py --archive inputs/Sports-Betting/NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip --originals originals --output fresh_result.json
```
Output uses exclusive creation. Original bytes remain external and immutable. [Aggregate result](evidence/20261220_probability_replay/result.json) includes exact input/source/dependency hashes and parameters. GitHub readback and workflow/status results are checked after publication and reported directly.

## Full plan status and next action
N19-1 originals, N19-2a/b phase/source/feature parity and N19-3a–c packet/drift/native quote audit were complete previously; N19-3d supported probability reproduction is complete now. N19-4 current tests/evidence/sync checkpoint completes upon verified publication;6AM overnight reconciliation remains pending. B1 segmentation,B2 spreads,B3 moneylines,B4 totals,B5 validation,B8 probability/eligibility remain Partial; B6 portfolio/sizing,B7 promotion/release remain Pending.

N19-3e next: compare fixed Dec19 paired-quote Shadow outputs under original Dec15 versus Dec19 raw slope features for the same34 already-supported games. Quantify probability sensitivity to the4 added prior games, retaining original quotes, frozen parameters and all authoritative forecasts. Clearly label counterfactual retrospective sensitivity; no outcomes, recalibration, model refit, gate expansion or prospective replacement. Recover original Dec15 features from saved folder1mR3A8sJsg-mzgFDFbTOf1G9qxcH6Ssii (feature file1EIpkmybbhbQb55-dH3Uacli39A67lSrx, SHAad36c3bb248a68737550b2a353af2669ef07d3019ba6136215690edfa704416d).

Separate blockers persist: independent historical feature/training chronology, older canonical provider-ID authority, Challenger2 identity and R47 native-ledger recovery. The next bounded source-sensitivity analysis needs no new user input.
