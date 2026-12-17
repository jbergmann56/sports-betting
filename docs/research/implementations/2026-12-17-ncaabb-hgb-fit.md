# A11 historical totals calibration replay

December 17, 2026. Reviewed main 56f331b and draft PR 78 at 47aa952. Objective was to distinguish weak historical HGB signal from optimizer sensitivity behind the nearly constant V4 Over probabilities. Both contribute. Releasing the uncalibrated forecasts would have worsened aggregate walk-forward accuracy. Changing the optimizer tolerance alone did not improve it.

## Evidence and method

Saved NCAABB_V4_COMPLETE_PACKAGE.zip, libfile_a9f877c956448191bfbfdf9cfe17724b, SHA-256 e02a0a4a128fd6879e549fff292f7f115da28194ae7c3ba0312a429d23a6924c. Its code/build_matchup_model.py and code/ncaabb_models.py matched the repository. The builder imports the production base and calibrator from NCAABB_PRODUCTION_V1.joblib. We verified the resulting V4 production and validation artifacts against the repository and independently reconstructed the earlier fits. Training cache input SHA-256 values follow.

- NCAABB_DB_CLEAN_REBUILT_2021_2025.csv 9d2e77c0ebf2815c3a2b073f1959e1d5372b043e47c36c0b5793d111100bf179
- TOTAL_CORE_OUT_OF_FOLD.csv d98ebef52737d64abfeafb16c90012b4d7b377ea8c106974ec8f6f28b60dbb1c
- NCAABB_WALK_FORWARD_PREDICTIONS.csv 02c5918379987a867f074dc04b48ca65f1bc26ddcc087861ea2e2e36a14d44a4

Call scripts/research/ncaabb/hgb_fit_audit.py audit(package, root) with Paths. Python 3.12.16 and sklearn 1.8.0. All fitting was in memory. Filter D1 versus D1, safe model week, both pregame SRS values, present total and verified pre-tip status. All 24,714 snapshots preceded scheduled tip and passed the archived no-future flag. 511 missing maximum result dates remain unverifiable. All populated dates preceded game day. Both prices were complete for 13,574 games through 2023 and none in 2024–25. No price filter or return calculation.

Use 2,017 eligible games from November 25, 2020 through February 6, 2021 as the initial training population. Refit HGB before each later season on all preceding eligible games, omitting pushes from classifier fits. The first fit had no observed slope_gap and sklearn skipped its median-imputed value. All 22,697 subsequent raw probabilities matched the cache within 5.56e-17, including pushes. Actual total minus line reproduced all labels. From February 7, 2021 to April 6, 2025, 252 pushes left 22,445 decisions including 11,414 Overs.

Apply the archived logistic fit (C=10, maximum 500 iterations) to earlier out-of-fold logits only. Cumulative fits through 2024 and 2025 reproduced both frozen parameter pairs within 6.3e-18. The latter has intercept 0.0341189871 and slope 0.0011798737. Both stopped after two iterations. Tightening tolerance to 1e-12 gave 2025 cumulative slope 0.010941, still far below one. Individual season slopes from 2021 through 2025 were −0.09886, 0.02029, −0.04946, 0.00058 and 0.58033. The 2025-only fit uses that season's outcomes and cannot grade those same games as unseen.

## Comparison

All 21,592 walk-forward probabilities for seasons 2022–25 matched within 1.12e-16. Across 21,356 nonpush decisions on 580 dates, lower is better. Each comparison uses the same games and an expanding history. The rate baseline uses all earlier out-of-fold decisions.

| Method | Brier | Natural log loss | Brier minus archived calibration |
|---|---:|---:|---:|
| Raw HGB |0.251438|0.696086|+0.00147337|
| Archived calibration |0.249965|0.693076|0|
| Tighter tolerance |0.249965|0.693077|+0.00000029|
| Earlier Over frequency |0.249947|0.693042|−0.00001721|
| Constant half |0.250000|0.693147|+0.00003538|

Paired game-weighted date bootstrap, seed 27052025, 10,000 draws of 580 whole dates with replacement. Raw minus calibrated Brier 95% percentile interval [0.000792, 0.002167]. Every other contrast includes zero. Dates may be dependent across teams and seasons. This diagnostic conditions on the fitted predictions and excludes refitting uncertainty. These inspected historical folds are retrospective, with no new prospective, cash, Kelly or model promotion evidence. The archived fit helps versus raw overall, but the simple rate is competitive. Next isolate the change in raw dispersion and early stopping after training crossed 10,000 decisions, checking season and regime sensitivity with identical folds.

## Checks

Repeated the November 1 offline prior from libfile_9f19703d4d988191ab1d661129f15713. Package and two source hashes passed. All 365 rows and eight columns matched exactly. Current-season SRS remains separate. NCAABB tests passed 38 with two external skips. Frozen audit OK and zero foreign-key errors. No authorization or runtime changes.

- hgb_fit_audit.py fbc1cb0f700aa6ae7a16aac48eb7b1f09644350d339db55ce2d0b24673e93d14
- 2026-12-17-ncaabb-hgb-fit.csv b90f3aced92c9cd9981546a0c6e1a11f0c9e9e5f447950c78181cdf4f5a391ec
- 2026-12-17-ncaabb-hgb-comparison.csv 588c636822518ff83c4a44dfda54d07fd35f721f5ec165d71e804151e125e7e8
