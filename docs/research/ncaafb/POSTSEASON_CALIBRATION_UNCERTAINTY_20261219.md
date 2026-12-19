# Postseason calibration uncertainty

December 19, 2026 midnight checkpoint, continuing the night beginning December18. Plan item N18-2c, parent `21aa4dca8e0322a26d1b5f310c2b373a49cba55d`. Read latest evaluator integration, PLAN_B, probability contract and reporting instructions first. The same [nightly plan](NIGHT_20261218.md) remains in effect. No model/threshold refit.

## Objective and eligible evidence

Test whether the archived win model's overall calibration gap and Brier gain are stable by held-out season and probability range. Baseline is the unchanged training away-win fraction, 0.4744525547445255, used in the original study. There are no historical bookmaker prices in this population. The comparison cannot establish betting profitability.

Use the original Drive validation files documented in the [recovery manifest](evidence/20261218_postseason_recovery/manifest.json). Holdout CSV SHA256 e8575ace5a7895e7ce473e756d065d04dcfdabb6e343180c9730ebd453d06c3a, parameters c24438cbf5e3bc4e5eee7f15e53016cc8a5abf42dd551a53fb2dd0f54766981e. Both exact originals were available in the workspace and rechecked before parsing. No scratch reconstruction, source substitution or new game population.

Release NCAAFB_BOWLS_SRS_PFPA_20261218_R1 has a regularized logistic win component on SRS and slope, trained on274 games in2015–2019/2021–2022. Include all119 held-out games in2023/2024/2025 (41/39/39), each school's first postseason appearance. Actual starts span December16,2023 to January3,2026. Exclude canceled, repeat playoff,2020 and exploratory2014 records under the original population definition. Do not select by current result, eligibility, price or estimated EV.

Original source observations are December18,2026,19:53–19:55UTC. Retrospective feature cutoffs fall before their target starts. Exact historical quote and pregame forecast capture evidence remain absent. Source-to-feature and forecast/outcome reproduction were completed previously; they were not rerun or counted as new games. The estimates remain held-out with respect to the original chronological split, subject to retrospective sourcing limitations.

## Method

Define overprediction as mean(predicted away-win probability minus binary outcome). Evaluate all seasons, each leave-one-season-out population, and the previously recorded bins [0,.4), [.4,.6), [.6,1]. No optimized cutpoints. Reuse the original training-constant baseline and saved predictions.

Calculate nominal95% Wilson intervals for observed win proportions. Bootstrap20000 paired game samples within seasons, keeping each season's size fixed, NumPy seed20261219. Report2.5/97.5 percentiles of average calibration residual. These condition on three seasons and fixed parameters, assume exchangeable games within each season and omit shared-team and parameter uncertainty. They do not estimate uncertainty across future seasons.

For an additional conditional sensitivity, convolve the119 forecast Bernoulli probabilities to derive a Poisson-binomial win-count distribution under independent calibrated outcomes. Report exact predictive count quantiles and tail probability. This diagnostic was prompted by the known calibration gap and is exploratory, not a predeclared rejection test.

## New results

| Holdout season | n | Expected / observed wins | Overprediction, percentage points | Nominal residual interval, pp |
|---|---:|---:|---:|---:|
| 2023 |41 |19.34 /17 |+5.71 |[−9.98,+21.35] |
| 2024 |39 |18.42 /17 |+3.64 |[−12.13,+18.74] |
| 2025 |39 |17.88 /12 |+15.07 |[+.67,+28.78] |
| Pooled |119 |55.64 /46 |+8.10 |[−.64,+16.69] |

Mean probability46.75%, observed38.66% (nominal Wilson95%30.39–47.63%). The independent forecast count has mean55.64, SD5.277 and central95% count range45–66. Observed46 is inside the range. Lower-tail P(N<=46)=.04116. Dependence, retrospective data and selected diagnostics limit interpretation.

| Omitted season | Remaining n | Calibration gap, pp | Brier gain (baseline minus candidate) |
|---|---:|---:|---:|
| 2023 |78 |+9.35 |+.009771 |
| 2024 |80 |+10.27 |+.001351 |
| 2025 |80 |+4.70 |−.006515 |

The original pooled Brier gain is+.001467 (.244856 baseline/.243390 candidate). Its sign reverses when2025 is excluded. The candidate's smaller pooled loss therefore does not demonstrate stable calibration.

| Preserved probability band | n | Mean predicted / observed rate | Observed Wilson95% | Brier gain |
|---|---:|---:|---:|---:|
| Below40% |35 |31.75% /31.43% |18.55–47.98% |+.047238 |
| 40–below60% |68 |49.88% /42.65% |31.60–54.48% |−.001611 |
| 60% and above |16 |66.30% /37.50% |18.48–61.36% |−.085579 |

High-band season cells are1/6 wins in2023 (3.97 expected),3/7 in2024 (4.70 expected),2/3 in2025 (1.93 expected). The apparent high-probability shortfall is driven by2023/24, while2025 contributes the largest overall calibration gap. Low-band pooled agreement also masks a6/12,3/12,2/11 observed split across seasons. Tiny cells and previously selected bins prevent a general probability haircut or tier decision. All results and cells are in [result.json](evidence/20261219_postseason_calibration/result.json).

## Decision, validation and plan

Preserve frozen candidate parameters and operating policies. This completes N18-2c descriptive calibration uncertainty. The evidence supports further composition/neutral-site investigation and independent prospective collection. It supports neither promotion nor a new calibrated probability transform. Calibration intercept/slope were not fitted. EV, Kelly, market ROI and actual cash P&L remain unavailable.

Five focused tests passed, including fair-coin and deterministic Poisson-binomial references, invalid inputs, original hash rejection and frozen cohort/exclusion checks. Complete result replay was byte-identical. [Script](evidence/20261219_postseason_calibration/calibration_uncertainty.py), [tests](evidence/20261219_postseason_calibration/test_calibration_uncertainty.py). Run python3 calibration_uncertainty.py recovered and python3 -m unittest -v test_calibration_uncertainty from the evidence directory with manifest-listed originals under recovered/. NumPy required. No full application/scorer suite run; research-only utilities changed.

N18-1 recovery, N18-2a prediction/outcome parity, N18-2b source/feature parity and N18-2c calibration uncertainty complete. N18-3 remains open; bounded connected Drive searches for NCAAFB/pregame files modified after05:00UTC and saved-title search NCAAFB_20261219 found no new packet. N18-4 updated this checkpoint. Original pregame timing, four provider crosswalks, distinct Challenger2 and original R47 ledger/receipt remain separate blockers.

Full Plan B status remains B1 segmentation Partial, B2 spread Partial, B3 moneyline Partial, B4 totals Partial, B5 validation Partial, B6 portfolio/sizing Pending, B7 promotion Pending, B8 probability coverage/eligibility Partial. Prior130 verified finals and111 regular-season paired games are unchanged prior evidence. Prospective admissions remain zero. No modeldata import, private account access, wagers or production changes.

Next N18-2d. Audit neutral-site/homeAway metadata and matchup composition in the same119 original postseason events. Establish classification coverage and orientation before any segmented calibration metric. Preserve unknown states, fixed bins and original outcomes, with no threshold optimization or refit. Keep N18-3 pregame screening open under the same December18 night plan.
