# Neutral-site rank discrimination and uncertainty

December19,2026,03:00 Central checkpoint, continuing the night beginning December18. Item N18-2f, parent `0694a247683bf07071bcb41011112ecfe885602a`. Read evaluator integration, live PLAN_B, probability contract and reporting instructions first. The [same night plan](NIGHT_20261218.md) remains in effect. No completed finals, feature replay or original pooled loss comparison repeated.

## Objective, sources and model identity

Test whether the fixed postseason win candidate ranks neutral-site winners above losers more reliably than archived SRS strength ordering. AUC=.5 is the uninformative rank reference. Compare candidate probability to raw away-minus-home SRS, with ties worth one-half. SRS supplies a rank benchmark, not a new probability estimate.

Use original holdout.csv SHA256 e8575ace5a7895e7ce473e756d065d04dcfdabb6e343180c9730ebd453d06c3a and parameters c24438cbf5e3bc4e5eee7f15e53016cc8a5abf42dd551a53fb2dd0f54766981e. The site/orientation artifact is pinned at b0726a956fe9ff5fcbca86c7496393449e1666e75396cc103c1e2957d42daf05. Its local bytes match the authoritative GitHub file exactly. Original source/Drive references are in [the source manifest](evidence/20261218_postseason_recovery/manifest.json), with [prior site coverage](POSTSEASON_SITE_COMPOSITION_20261219.md).

Release NCAAFB_BOWLS_SRS_PFPA_20261218_R1 is the existing regularized logistic candidate on SRS and slope, trained on274 games in2015–2019/2021–2022. Read its saved held-out probabilities unchanged. No model fit, scoring runtime, coefficient change, missing-probability fill or alternate quote.

Begin with all119 held-out games in2023–2025, and include the108 explicitly source-neutral events independent of probability, result or eligibility. Exclude11 source-non-neutral events for this declared segment. All108 retain known source flags and matched IDs. There are43 away wins and65 losses. Under the original population definition each school contributes its first postseason appearance. Canceled/repeat playoff,2020 and exploratory2014 records remain excluded. Actual starts span December16,2023 to January3,2026.

Archived source responses were observed December18,2026 around19:55UTC, with retrospective feature cutoffs before target starts. Independent historical quote/forecast capture remains absent. This is retrospective, chronologically held-out evidence subject to the previous provenance limits. Prospective admissions remain zero.

## Method

Construct one win-versus-loss comparison matrix per fixed score. The empirical AUC is its mean. Keep both candidate and SRS scores paired on identical games. Resample winners and losers separately within each season, keeping all season/outcome counts fixed,20000 bootstrap draws in batches500, NumPy seed20261222. Report2.5/97.5 percentile intervals for each AUC and their paired difference. This conditional bootstrap measures ranking uncertainty for the observed case/control composition. It omits shared-team dependence, future-season variability and training-parameter uncertainty.

Repeat the same fixed calculation for each season and each leave-one-season-out cohort. No score selection or probability threshold optimization. The sample is108 games. Its2795 win/loss comparisons share observations and are not2795 independent trials.

## Results

| Neutral-site sample | Games (away wins) | Candidate AUC | SRS AUC | Candidate gain |
|---|---:|---:|---:|---:|
| All neutral |108 (43) |.543470 |.541682 |+.001789 |
| 2023 |40 (17) |.488491 |.496164 |−.007673 |
| 2024 |34 (16) |.559028 |.559028 |0 |
| 2025 |34 (10) |.587500 |.575000 |+.012500 |

Pooled candidate interval [.432916,.651887], SRS [.431485,.650089], paired gain [−.003220,+.007156]. All per-season candidate intervals also include.5. The small positive pooled difference is not reliable evidence of improvement over SRS.

| Omitted season | Remaining games | Candidate AUC | SRS AUC | Gain interval |
|---|---:|---:|---:|---:|
| 2023 |68 |.568681 |.565934 |[−.005495,+.012821] |
| 2024 |74 |.540583 |.538219 |[−.005516,+.011820] |
| 2025 |74 |.521064 |.521803 |[−.007391,+.005913] |

Removing2025 reverses the incremental point gain to−.000739. This is consistent with the previously observed season sensitivity, without supplying new independent forecasts.

Among2795 paired comparisons, candidate ordering is better on10, worse on5 and equivalent on2780 relative to SRS. Only15 pairs change (0.537%). The candidate's U statistic1519 and SRS1514 were independently reproduced with scipy.stats.mannwhitneyu. This verifies the point arithmetic only; no test p-value is used. A near-equal ranking does not imply equal calibration or equal betting value.

[Full results and108 IDs](evidence/20261219_postseason_ranks/result.json) retain every group, pair count, point estimate and interval. These are exploratory diagnostics prompted by the prior neutral-site calibration findings. Repeated segment investigations and small season cohorts limit inferential conclusions. No multiple-testing superiority claim is made.

## Decision, tests and remaining work

The evidence does not justify promoting the win model or recalibrating its average probability in isolation. Weak/inconclusive neutral-site ranking means a probability shift cannot create missing discrimination. The current study does not determine a superior replacement or causal role for slope.

Six focused tests passed: analytical rank references, monotonic-transform invariance, invalid/single-class handling, exactly paired identical-score intervals, hash rejection and frozen neutral sample coverage. The complete result replay was byte-identical. NumPy required for [the audit](evidence/20261219_postseason_ranks/neutral_discrimination.py) and [tests](evidence/20261219_postseason_ranks/test_neutral_discrimination.py); SciPy used only for the separate U-statistic cross-check. To reproduce, restore manifest-pinned originals under recovered/ and copy the exact prior site result to site_result.json, then run python3 neutral_discrimination.py recovered site_result.json and python3 -m unittest -v test_neutral_discrimination from the evidence directory. No full application suite was needed or run.

N18-1 original recovery and N18-2a through N18-2f retrospective checks are complete within their bounded scopes. N18-3 remains open. Bounded Drive NCAAFB/pregame filename searches for changes after08:00UTC and saved-title query NCAAFB_20261219 found no new packet. Missing independent pregame chronology, four provider crosswalks, distinct Challenger2 and original R47 ledger/receipt remain unresolved.

Full Plan B remains B1 seasonal/site segmentation Partial, B2 spread Partial, B3 moneyline Partial, B4 totals Partial, B5 validation Partial, B6 portfolio/sizing Pending, B7 promotion Pending, B8 comprehensive probability/eligibility Partial. Prior130 finals and111 regular-season paired games are unchanged prior evidence. No operational model/tier/eligibility/sizing change, wagers, modeldata import or actual cash inference. Price-based EV/ROI, Kelly and actual cash P&L remain unavailable.

Next N18-2g. Analyze original held-out margin and total candidate residuals by site and season against their original SRS/PFPA baselines. Preserve all119 saved predictions, paired coverage and uncertainty, without fitting or changing models. Continue N18-3 screening under the same December18 night plan.
