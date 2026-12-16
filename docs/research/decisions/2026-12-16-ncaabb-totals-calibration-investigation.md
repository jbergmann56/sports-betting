# NCAABB totals investigation - 2026-12-16 checkpoint

Status: RESEARCH. Plan A is parked. Objective: explain the nearly constant V4/V5 total probabilities and establish an independent totals challenger evaluation.

## Evidence and chronology

- Run date 2026-12-16 Central Time; local main and independently verified GitHub main: 895bb76ae4a3e09e01b4620641457542437c1560. Remote sport/ncaabb: d8ad121d81dfde752782be6ed652325401d56da0. Local fetch failed because .git/FETCH_HEAD was read-only and direct GitHub DNS failed; connector confirmed remote heads.
- Registry (SQLite schema 15): NCAABB_V4_PROD_THROUGH2025 CHAMPION (inferred authority), NCAABB_V4_VALIDATION_FROZEN2024 RESEARCH, NCAABB_V5_PROSPECTIVE_SHADOW SHADOW.
- Production candidate binary SHA256 0f5f198fdc448755fd4dd0be48e32434097d14635aa9b868f093d1c402e4fd90. Validation binary SHA256 198776b003600aaf98cee263bbfd957ed46fc7b70eed082b655f99d2dfcff955. Pinned sklearn 1.8.0. Verified every scorer and expected-file hash in tests/golden/fixtures/NCAABB_V4_20261101/MANIFEST.json.
- Frozen November 1 fixture: 13 normalized games, nine verified totals (four outside the market mask); quote capture 2026-11-01T20:34:07.379540Z. Full precision totals selected probability replay agrees with nine archived values exactly. This is an estimator replay from archived normalized inputs.
- Observed scoring history: data/gambling.sqlite, SHA256 f1d4cc54014e2cc8a9c0b06a10eb16f4ef0f061c33a0d37684d76d662a4114d5, read-only.
- Historical review: saved NCAABB_V4_MODEL_REVIEW.md, Library ID libfile_2dab189197dc819186246fd259db7cc0. The 2025 frozen retrospective results were previously viewed; paired executable prices absent. Exact SRS snapshot timestamps remain unverified. Historical reported results are distinguished from newly reproduced results.

## Stage-level diagnosis

Nine verified totals, percentages in probability scale:

| Candidate | Raw P(over) min–max (%) | Raw range (pp) | Calibrated range (pp) | Calibration slope |
|---|---:|---:|---:|---:|
| Logistic | 46.4242–48.7084 | 2.28428 | 0.213130 | 0.0930943 |
| HistGradientBoosting (global V4 route) | 50.7070–51.0743 | 0.367280 | 0.000433357 | 0.00117987 |
| RandomForest | 50.1397–55.2992 | 5.15957 | 0.00571036 | 0.00110281 |
| SRS_Projection | 25.1487–66.3226 | 41.17396 | 1.51802 | 0.03434691 |

V4 calibrated and final P(over) = 50.8537259–50.8541593%. Five unique raw and final values. Raw SD 0.1158537 pp, calibrated SD 0.000136696 pp. Compression factor ≈847. The calibrator is logistic on logit(raw probability), with intercept 0.03411899 and slope 0.00117987, and correct positive class 1. Training and scoring both use the same logit transform. The frozen 2024-fit validation model also routes all totals to HGB and has slope 0.0000227513 (58 trees vs 15 in the through-2025 fit). Thus compression exists in the actual serialized model across two releases. No evidence of a display rounding cause.

All nine feature vectors have varying rating, offense and allowance gaps and sums, and rating-total edge (−11.1377 to +13.7955 points). Quoted totals vary 149.5–161.5. Slope is deliberately missing before week 8; games-before count is zero in the fixture. V4 feature_table does not include explicit pace or possession-normalized efficiency, only SRS components and a prior scoring baseline. End-to-end source freshness and later-season completeness remain unverified.

Counterfactual (first frozen game, hold other features fixed; diagnostic only):

| Quoted total | Raw P(over) % | Calibrated P(over) % |
|---:|---:|---:|
| 115 | 51.809687 | 50.855027 |
| 135 | 50.827791 | 50.853868 |
| 155 | 50.827791 | 50.853868 |
| 165 | 51.007805 | 50.854081 |
| 175 | 50.695046 | 50.853712 |
| 195 | 50.695046 | 50.853712 |

The raw tree model is weakly line-sensitive and nonmonotonic in this stress test; calibration reduces even that response. V5 source legacy_models/ncaabb_v5/score_ncaabb_v5_shadow.py lines 137–138 returns the same V4 probability as its totals anchor with no independent successor. No change to the production route or authorization is proposed from sensitivity alone.

## Outcome evidence

Previously archived 2025 retrospective review on 5,603 non-push totals, frozen fits through 2024:
- V4 Brier 0.249976, log loss 0.693099, hit rate 50.597894%.
- Constant 0.5 benchmark Brier 0.250000, log loss 0.693147, hit rate 50.597894%.
- 2023 archived champion total price simulations (1,758 positive-EV opportunities): ROI −6.746630%, date-bootstrap interval [−10.732304%, −2.771587%]. Hypothetical results only; no cash attribution.

Current SQLite: 2,143 total score rows with 228 distinct stored game keys, November 6–10 quotes. Release_id is NULL in these records; the model version and provenance fields provide archival labels only. For descriptive comparison filter V4_THROUGH2025 exact frozen executable, matched graded quote, quote before score before start; 139 rows. Choose earliest recorded quote per game key, verify tied records agree on line/Over probability/outcome, and take one per game. 43 games with no pushes at selected lines (24 Over, 19 Under), start Nov 8–10 UTC. P(over) range 50.8489323–50.8543345%, mean 50.8533341%.

| Forecast | Brier | Log loss |
|---|---:|---:|
| V4 conditional probability | 0.249082361 | 0.691311732 |
| Constant 0.5 | 0.250000000 | 0.693147181 |
| Constant logistic(calibration intercept) | 0.249081008 | 0.691309024 |

This narrow, date-clustered selected cohort is descriptive and insufficient for inference/promotion; point estimates are essentially identical to intercept-only. No verified independent wager P&L or EV conclusion follows. The raw estimator's historical predictive power and calibrator fitting cohort still need recovery.

## Reproduction

From repository root, use .venv/Scripts/python.exe with sklearn 1.8.0. Import the frozen scorer modules from legacy_models/ncaabb_v4; load the verified production joblib and the expected V4_scoring_inputs.csv fixture. Recreate model_week, model_early_season (week <8), model_postseason (>90), and model_week_rule_safe as in score_ncaabb_v4.py. Filter market_mask(d,"Total"); call feature_table, predict_base(spec["base_models"][candidate], d, "Total"), calibrate(spec["calibrators"][candidate], raw), and score_bundle. Compare conditional Over p to p_positive and selected probability to archived total rows. Report min/max/unique count/population SD before and after calibration. Hold first game constant and set total_line to 115,125,...195 for stress test.

SQLite cohort uses model_scores s JOIN market_quotes m USING(quote_id) JOIN events e ON e.batch_id=m.batch_id AND e.event_id=m.event_id AND e.sport=m.sport JOIN quote_outcomes q USING(quote_id). Filter s.sport='NCAABB', s.market='Total', s.model_version='NCAABB_V4_THROUGH2025', s.model_probability_provenance='EXACT_FROZEN_EXECUTABLE', s.quote_captured_utc<=s.scored_at_utc AND s.scored_at_utc<e.start_utc. Convert Under scores by 1-p and Under grades by complementary outcome; exclude pushes from Brier/log loss. Deduplicate as above.

Verification: .venv/Scripts/python.exe -m unittest discover -s tests -p 'test_ncaabb*.py' -v — 40 tests, 38 passed, 2 skipped (external golden input directory absent). No application code or archived evidence changed.

## Plan and next task

| Step | Status |
|---|---|
| 1. Reproduce 124-game slate | Partial. Exact slate/run not identified; analogous frozen November fixture and archival evidence reproduced. |
| 2. Identify compression stage | Complete for frozen release: small raw range then extreme calibrated shrinkage; final scorer parity. |
| 3. Feature and threshold audit | Partial: frozen fixture and stress test done; full season source/feature integrity open. |
| 4. Frozen estimator and historical calibration | Partial: both binaries inspected, archived 2025 validation and 43-game descriptive cohort compared. Raw chronological prediction/calibrator fit not yet independently replayed. |
| 5. Independent V5 totals candidate | Pending verified master, feature and residual chronology. |

Historical master located as NCAABB_DB_CLEAN_REBUILT_2021_2025.csv, Library libfile_8f51fcca445081919fdb146485f9a54e (51,585,899 bytes; expected SHA256 9d2e77c0ebf2815c3a2b073f1959e1d5372b043e47c36c0b5793d111100bf179), and reproducibility package libfile_9f19703d4d988191ab1d661129f15713. Local modeldata datasets do not contain NCAABB master. Library materialization helper failed at hosted apps DNS, so original master bytes could not be independently verified in this run.

Next: materialize and hash the master plus cached chronological predictions, determine why HGB's fit/calibration learned almost no signal, model actual combined points via prior/current offense and defense with independently verified pace where available, estimate residuals only from preceding seasons, and compare non-push probability and push mass to V4 and a constant baseline on identical chronological cohorts. Evaluate 2025 as previously inspected retrospective; reserve subsequently available independent evidence for confirmation. Include total-points MAE/RMSE, Brier/log loss, calibration slope, date-cluster uncertainty and market-line monotonicity. Verified contemporaneous prices required for price-level analysis. No promotion decision yet.
