# Original calibration fold integrity audit — 2026-12-11

## Objective and hypothesis
Continue draft PR #26 from 73561477635cb02697359d9f84a278ceb675b804 at the next uncompleted independent B5 task. Audit original outer/prequential denominators, training/test season separation and training-only model selection without fitting probabilities or repeating old performance scores.

Hypothesis: the78 outer and138 inner saved records represent duplicated candidate/fold observations of smaller physical-game populations, with strictly earlier seasons/weeks used by the declared training procedure. Findings: counts and source-declared boundaries reconcile; there is no same-fold physical-game overlap. Continuous is the minimum stored training-prequential log-loss candidate in both outer folds. This is structural evidence, not independently timed execution certification or untouched prospective validation.

## Exact source and scope
Recovered NCAAFB_SLOPE_CALIBRATION_SUPPORT.zip, saved ID libfile_8700a0ed5de481918c47e70ee9416d8d, SHA256d26edebb597baa5aafa9a470380546fda084d5aba9f6041ad79c1dc16aab84c5.

Read the following original members as data/text only:
- slope_calibration_oct23/analyze.py
- frozen_comparison.json
- frozen_primary_population.csv
- outer_predictions.csv
- training_prequential_predictions.csv
- nested_choices.csv

[Machine evidence](evidence/20261211_fold_integrity/review.json) pins all six full member hashes, source membership counts and per-fold/per-week training-target counts. The original frozen41 hash remains cb85b4d2119d18e9dbfcece2f8db5fc079a806541797c6660860cf2fd50041c2. Source archives are unchanged; no account/wager/financial-return records are exported.

The source population is the original41 selected2023–25 higher-slope underdog spread contracts with |Z|>=1.243, using the retained explicit-close source. No new games, prices or outcomes are added. Membership is taken from the frozen ledger, not rediscovered by retuning a signal gate.

## Model identity and timing limits
The archived comparison identifies itself as slope-calibration-comparison-2026-10-23. Its candidates are Pooled, Partial pooling and Continuous, with the original fixed priors and1.75 group split. These are the historical comparison candidates, not a new replay or validation of the later45-contract NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028 Champion. Shadow V3 is not present and no candidate is relabeled as it.

Source code defines outer training as Year<test_year, and inner weekly training as earlier years or earlier weeks within the same year. Archived files have no independent per-game feature observation, native quote capture or score-execution receipt. Original retrospective threshold/split/model-family design remains disclosed. Neither source code nor clean saved split membership proves that an original job executed solely on authenticated point-in-time inputs.

## Method
Without importing/execing the archived program:
1. Read the six members, preserve hashes and reconstruct only the source-declared membership sets.
2. Verify all outer/inner rows refer to original frozen IDs, exact season/week/team/selection/price/grade/stage fields and matching Z values.
3. Require exactly one saved row per game/model within each outer fold and the matching three-model populations.
4. Check outer train/test game-set disjointness and inner earlier-season/week exclusion.
5. Average the existing saved inner LogLoss fields solely to reconcile nested_choices.csv, using the source's fixed candidate-order tie break. Do not calculate new outcome losses, fit or regenerate forecasts.
6. Separate physical games, candidate rows and outer-fold repetitions.

This is deterministic source/metadata validation, not a new backtest or fresh estimate of performance.

## Results
|Outer test season|Training seasons|Training games|Test games|Outer candidate rows|Inner candidate rows|Same-fold train/test overlap|
|---|---|---:|---:|---:|---:|---:|
|2024|2023|15|16|48|45|0|
|2025|2023–24|31|10|30|93|0|

|Denominator|Count|Interpretation|
|---|---:|---|
|Outer saved predictions|78|26 games ×3 candidates|
|Outer physical test games|26|16 from2024,10 from2025|
|Inner saved predictions|138|46 outer-fold/game occurrences ×3 candidates|
|Inner physical games across folds|31|15 from2023 and16 from2024|
|Unique physical games across outer and inner|41|26+31−16 overlapping IDs|
|Earlier test games reused in later training|16|2024 outcomes may enter2025 training; no2025 outcome enters2024 training|
|Selected candidate matching saved training-only criterion|2/2 folds|Continuous in both|

There are six inner season/week target groups for the2024 outer fold and thirteen for2025:19 fold/week groups,13 unique season/week groups because2023 weeks recur. Each group's target IDs are excluded from its declared prior training IDs. The first2023 Week8 group uses zero prior selected calibration games; those prior-only forecasts are retained, not dropped after observing outcomes.

The sixteen2024 test games entering2025 training are expected expanding-history reuse. They are not extra independent test games or same-fold leakage. Dependence from repeated candidates, reused training games, weeks and teams remains relevant to uncertainty.

## Uncertainty and decision impact
This completes the narrow source/fold integrity subtask. It supports using26 physical games as the original outer evaluation denominator, with candidate-paired comparisons and the original retrospective caveats. It does not independently certify historical feature or quote availability, actual fitted-parameter execution, untouched model-selection design or calibration superiority.

No new Brier/log loss, calibration slope/intercept, confidence interval, ROI, drawdown or actual cash P&L is calculated. Training LogLoss means are metadata reconciliation of existing saved fields only; old performance findings are not presented as new results. Probability coverage stays separate from eligibility and source candidates do not gain operational authority.

All frozen releases, probabilities, original tiers, eligibility, sizing and daily betsheets remain unchanged; no modeldata import, wager or account access. B1–B5/B8 remain Partial; B6/B7 Pending.

## Verification and exact next task
Read-only assertions passed for41 frozen IDs,78 outer rows,138 inner rows, exact member identity fields/Z, one game/model record per fold, matching model populations, same-fold train/test disjointness, all19 inner group memberships and both saved selection choices within1e-12. No archived model fitting/scoring runs. Documentation and aggregate evidence only; no repository executable/test change. Do not claim prior tests as newly run; inspect the new commit's workflow state after publication.

Next original B5 item: assess identifiability of descriptive calibration slope/intercept on the matched26-game original outer population. Inventory distinct forecast values, season/week clusters and outcome support before choosing a diagnostic estimator; keep diagnostic calibration separate from a forecast-model refit, frozen probabilities and any promotion decision. Historical observation/execution chronology remains separately blocked pending original independent receipts.
