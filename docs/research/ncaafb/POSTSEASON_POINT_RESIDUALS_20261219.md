# Postseason margin and total residuals by site

December19,2026,04:00 Central checkpoint. Night beginning December18. Item N18-2g, parent `7f2c3faf2247fac377d77a7ca0c6c2846ad6c693`. Read evaluator integration, live PLAN_B, probability contract and reporting instructions first. Same [night plan](NIGHT_20261218.md). No completed finals, feature reproduction or original pooled evaluation repeated.

## Objective, baseline and eligible data

Test whether the fixed margin and total candidates' held-out errors generalize across source site flags and seasons. Original baseline forecasts are away-minus-home SRS for margin and PFPA for total. Use saved point predictions without generating probabilities, betting eligibility or prices.

Use all119 original held-out games from2023/2024/2025 (41/39/39), with108 source-neutral and11 non-neutral classifications pinned in [the previous site audit](POSTSEASON_SITE_COMPOSITION_20261219.md). Original holdout SHA256 e8575ace5a7895e7ce473e756d065d04dcfdabb6e343180c9730ebd453d06c3a; parameters c24438cbf5e3bc4e5eee7f15e53016cc8a5abf42dd551a53fb2dd0f54766981e; site artifact b0726a956fe9ff5fcbca86c7496393449e1666e75396cc103c1e2957d42daf05. [Drive/source manifest](evidence/20261218_postseason_recovery/manifest.json) identifies exact original files.

Release NCAAFB_BOWLS_SRS_PFPA_20261218_R1 has linear margin on SRS/slope without intercept and linear total on PFPA with intercept. Training274 games in2015–2019/2021–2022. No fitting. Original first-postseason-appearance/FBS-v-FBS rules and canceled/repeat playoff/2020/invalid2014 exclusions remain. Actual holdout starts December16,2023 through January3,2026. Source observations are later, December18,2026. Retrospective feature cutoffs precede targets. Independent pregame quote/forecast capture is unavailable.

## Method

Verify all input hashes, identical IDs and source site membership. Saved predictions must equal unchanged parameter transformations within1e-10, and per-game absolute errors must equal the original stored loss columns. Compute paired MAE, RMSE, median absolute error and signed bias (forecast minus outcome). Positive margin bias overpredicts away-minus-home margin; positive total bias overpredicts total points. Positive MAE gain is baseline error minus candidate error.

Draw20000 paired game bootstrap samples within site/season, retaining original season counts, NumPy seed20261223. Report95% percentile intervals for MAE gain and candidate bias. These condition on the observed seasons/parameters and omit shared-team dependence and future-season variation. The one-game2023 non-neutral cell has no meaningful uncertainty interval and is explicitly unavailable. Examine leave-one-season-out and delete-one-game sensitivity without choosing a new model or threshold.

## New site results

| Source site / target | n | Baseline MAE | Candidate MAE | Gain | Conditional95% gain interval |
|---|---:|---:|---:|---:|---:|
| Neutral margin |108 |13.6107 |12.9689 |+.6418 |[−.0127,+1.2726] |
| Non-neutral margin |11 |12.7600 |15.3261 |−2.5661 |[−4.0826,−1.1591] |
| Neutral total |108 |13.7689 |13.8446 |−.0756 |[−.3854,+.2374] |
| Non-neutral total |11 |15.1454 |16.2753 |−1.1299 |[−1.8664,−.4969] |

The neutral margin candidate improves64 games and worsens44; non-neutral improves2 and worsens9. Its median absolute error falls12.284 to10.580 on neutral games. Non-neutral median falls10.858 to10.231 despite worse MAE/RMSE, showing larger tail errors matter. Removing any one game leaves neutral margin gain+.5715 to+.7376, and non-neutral gain−3.0483 to−1.8457. This is sensitivity to individual games, without establishing independent-season robustness.

The total candidate improves46/108 neutral games and2/11 non-neutral games. Delete-one gains remain negative in both groups. Overall fitted-total replacement remains unsupported.

| Source site / target | Baseline RMSE | Candidate RMSE | Candidate signed bias |
|---|---:|---:|---:|
| Neutral margin |16.9711 |16.4850 |+1.4711 |
| Non-neutral margin |16.8218 |19.0049 |+6.2570 |
| Neutral total |16.4738 |16.5741 |+.9594 |
| Non-neutral total |18.8812 |19.6829 |−3.9972 |

All four candidate-bias intervals include zero. The non-neutral result is11 games, with site and matchup-strength composition already documented. It cannot establish a causal field effect or a new eligibility rule. Neutral-site labels remain provider declarations, including the previously preserved venue correspondence exceptions.

## Season and exclusion sensitivity

| Season | Neutral n | Neutral margin gain | Neutral total gain | Non-neutral n | Non-neutral margin / total gain |
|---|---:|---:|---:|---:|---:|
|2023 |40 |+1.0862 |+.1576 |1 |−9.7695 /−2.1576 |
|2024 |34 |+1.0061 |−.0782 |5 |−1.8418 /−1.1766 |
|2025 |34 |−.2454 |−.3475 |5 |−1.8496 /−.8776 |

Neutral margin leave-one-season-out gains are+.3803 without2023, +.4744 without2024 and+1.0494 without2025. The last conditional interval [.2392,1.8285] excludes zero but arises from only two seasons after the known2025 reversal. Neutral margin itself worsens in2025. No stable predictive-superiority claim follows.

For non-neutral margin, omitting the single2023 game still leaves−1.8457 gain on10 games, with interval[−3.5139,−.2981]. Non-neutral total worsens in every held-out season. Fixed cohort point errors provide no calibrated ATS/total cover probabilities, pricing or return evidence.

[Result with original119 IDs and paired residuals](evidence/20261219_postseason_residuals/result.json) records all site/season/exclusion metrics. These exploratory subgroup diagnostics follow prior results and are not independent replications. The prior pooled MAEs13.5321/13.1868 margin and13.8962/14.0693 total remain reference evidence, not added observations.

## Tests, decision and plan

Five focused tests passed: analytical signed/absolute error reference, identical predictions, invalid vectors, exact weighted reconciliation to published candidate MAEs and changed-input rejection. Complete JSON replay was byte-identical. [Script](evidence/20261219_postseason_residuals/point_residuals.py), [tests](evidence/20261219_postseason_residuals/test_point_residuals.py). Run python3 point_residuals.py recovered site_result.json and python3 -m unittest -v test_point_residuals from the evidence directory with original holdout/parameters and the exact prior site artifact. NumPy required. No operational code or full application suite executed.

Retain the existing research decision: no fitted-total replacement; margin candidate merits further independent evidence without promotion. This completes N18-2g. No coefficients, production roles, tiers, eligibility or sizing changed. No new probabilities, wager, modeldata import or cash attribution. Market EV/ROI, calibrated Kelly and actual cash P&L remain unavailable. Prospective admissions remain zero.

N18-1 original recovery and N18-2a–g bounded retrospective checks are complete. N18-3 remains open; connected Drive searches for newly modified NCAAFB/pregame filenames after09:00UTC and saved-title NCAAFB_20261219 found no packet. Timing, four provider crosswalks, distinct Challenger2 and original R47 ledger/receipt remain separate blockers.

Full Plan B remains B1 segmentation Partial, B2 spread Partial, B3 moneyline Partial, B4 totals Partial, B5 validation Partial, B6 portfolio/sizing Pending, B7 promotion Pending, B8 probability coverage/eligibility Partial. Existing130 finals and111 regular-season paired games are prior evidence only.

Next N18-3a. Recover and inspect the original2026 postseason archived forecast/receipt bundle documented by the adjacent refresh handoff, particularly run20261218T200049Z_e77ffa13. Check original prediction identity, quote/feature/forecast clocks and outcome-only coverage for possible prospective evidence. Do not refresh sportsbook lines or substitute current predictions. Record precise missing artifacts if original bytes cannot be located. Continue the same December18 night plan.
