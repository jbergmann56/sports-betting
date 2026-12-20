# NCAAFB postseason challenger · December 20, 2026

**Keep in research.** The change had little effect on typical margin errors and made pooled win forecasts slightly worse. No change to the existing betsheet, settlement records, prices, model roles, R13 calibration, earlier predictions, Phase 6, Phase 7, scheduling or allocation.

## Scope and lineage

[Protocol](../ncaafb/POSTSEASON_CHALLENGER_PROTOCOL.md) committed at 6138478 on base 31c118cd8bf118b9dcd3e22b8c08fa0cc08081b8 before fitting. This is the isolated modeling follow-up to the user's request. Keep the following separate.

- The original Week 8+ spread release NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028 remains the regular-season reference. Its exact higher-slope underdog gate requires absolute Z of 1.243 or higher. Neither the gate nor its conditional probability table was refit. The original 70 spread decisions for the current 35 games were checked. All failed the Z gate. Maximum absolute Z was 1.08744. Only one of 119 historical bowl games reached that Z threshold even before testing underdog status.
- The [original postseason release](../../operational/ncaafb-postseason-recovery.md) is blocked. The earlier scorer, coefficients and tier registry have not been verified. Local recovery records, archived packages, Drive searches and the available early-season scoring workbooks did not provide the complete release. Require the source release, hash, original rules and point-in-time fixture before comparing it. Do not give its identity to R1.
- [December R1](2026-12-18-ncaafb-bowls.md) is the verified separate bowl study NCAAFB_BOWLS_SRS_PFPA_20261218_R1. Preserve its win and margin equations. Its total was already rejected. Include a strength-only comparison to isolate trend value.
- NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220 adapts the late-season **feature** for postseason win and margin forecasts. Each team's last four played weekly rating observations supply the same linear slope weights as Week 8+. The 2026 final three provider weeks contain 69, 10 and 1 FBS games. Teams with byes can still move through opponent updates. Active weeks avoid counting those as games played. Keep the historical 2.5-point non-neutral adjustment, sum-zero cumulative least squares ratings and earlier completed game restriction. Require a rating in four played weeks starting at week 4. Fit the separate two-coefficient no-intercept margin and ridge logistic win equations only to postseason outcomes. This is not a replacement spread probability table. No EV, Kelly, tier or production authorization follows from these projections.

## Results

Training used 274 first postseason appearances in 2015–19 and 2021–22, omitting disrupted 2020. Mask targets. The historical ESPN observations were retrieved later. The retrospective 2023–25 test has 119 games, one per participating team each season. Baselines were examined previously. No claim of untouched validation.

| Model | Margin MAE, points | Win Brier | Win log loss | Away win forecast minus observed |
|---|---:|---:|---:|---:|
| R1 | 13.1868 | .243390 | .678505 | +8.10 pp |
| Strength only | 13.1702 | .243565 | .678892 | +8.06 pp |
| Active weeks | 13.1766 | .244088 | .680003 | +8.50 pp |

Lower errors are better. Active minus R1 Brier by year was +.012771, −.007381 and −.003913. Across all 27 ordered resamples of three seasons, pooled Brier change ranged from −.00738 to +.01277, log loss from −.01613 to +.02769 and margin error from −.1593 to +.2162 points. These are descriptive ranges. Three clusters, recurring teams, multiple metrics and no multiplicity adjustment preclude a strong conclusion.

The separate retrospective December sample matches eight finals against the December 15 22:18:26 UTC Bovada capture. Normalize both moneyline sides to remove vig. Use negative away spread as the margin benchmark. No actual ticket or paper return is inferred.

| Comparison | Margin MAE | Win Brier | Win log loss |
|---|---:|---:|---:|
| R1 | 11.5933 | .167325 | .509188 |
| Strength only | 11.4919 | .167396 | .509289 |
| Active weeks | 11.4545 | .165687 | .504255 |
| Market | 10.5625 | .158667 | .485101 |

The market performed better on all three measures in this very small sample. The 31 new forecasts differ from R1 by 1.55 percentage points on average in absolute win probability. UTSA at Air Force still has 52.04% versus R1 53.10% and no-vig 24.23%. The time window alone does not resolve extreme disagreements. Evaluate roster changes and market calibration separately before considering any promotion. Keep the current commitment unchanged.

## Forward run and checks

Private root `data/daily/NCAAFB/postseason_w8_active_20261220_v1`. Started 17:56:58 UTC and sealed 17:56:59 UTC December 20. R13 features through December 15 22:18:26 UTC. Bovada capture 20261220T135038Z_c22375, quoted December 20 13:45:26 UTC and received at 13:50:38 UTC. These earlier prices are an archived benchmark. Retain event, market, outcome, source and quote evidence. Score 31 first-appearance games only. Exclude Miami Florida–Utah, Iowa–Notre Dame, BYU–Georgia and Texas–Wake Forest because one team in each already played a postseason game. All 31 identity pairs and kickoff times match the corresponding original 34-game cohort. No edits to that cohort. No outcomes at the initial review. Run the new evaluator manually on later sealed ESPN evidence. It ignores replays and pre-seal evidence, deduplicates repeated scores and quarantines conflicts.

| Evidence | SHA-256 |
|---|---|
| R13 archive | 01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247 |
| Input snapshot receipt | 3924ef94ae5edc0b343542230dde0f45694ee2dd83a607c327f79f701d9f417e |
| R1 history receipt | 5d1f6df9ed21e282c7f95b28acfe560adb426ad3a2d1936c471e60a8e26fff03 |
| R1 coefficients | c24438cbf5e3bc4e5eee7f15e53016cc8a5abf42dd551a53fb2dd0f54766981e |
| Comparison coefficients | ffd560d67c42378ec1385fa12b986bf9d4cac4a43991d72458812ee35f6f2577 |
| Forward CSV | 2a216c8bf30b1c92e436cbcb9a0c4ad5d95c92064223dc68ace20db9739973d1 |
| New study receipt | 9965e0480e0686632fc46a49f397ba96372d6c58c06bea2f7dc610139bf4ab17 |
| Untouched Phase 7 lock | c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b |

Use the model environment with NCAAFB_DATA pointing at the private data root and OPENBLAS_NUM_THREADS=1. The first temporary R1 check showed a 2.52e-8 logistic coefficient drift after recomputing features. Retaining the original serialized R1 inputs after verifying the recomputation resolved it without relaxing tolerance. The archived R1 scorer reproduced all 119 held-out results. Independent scalar checks matched win and margin equations across all 119 historical, eight December and 31 forward records. A separate synthetic grader check counted 31 finals once, retained 31 on repetition and quarantined one conflicting final. Synthetic evidence was discarded.

- `python -B -m unittest scripts.research.test_ncaafb_postseason scripts.research.test_ncaafb_p6 scripts.research.test_ncaafb_p7` passed 24 tests.
- `python -B -m unittest discover -s tests -p "test_ncaafb*.py"` passed 253 tests. Repository-wide discovery was not repeated.
- `python -B -m tests.golden.replay --fixture NCAAFB_20261102 --require-execution` passed.
- `python -B -m scripts.research.ncaafb_postseason NEW_STUDY_DIR` wrote the private study. The prospective cutoff prevents resealing after kickoff.
- `python -B -m scripts.research.ncaafb_postseason_review STUDY_DIR RECEIPT_SHA256 NEW_REVIEW_DIR` wrote an initial review with 31 awaiting new observations. Use the stored study and digest for subsequent reviews. Never refit when grading.
