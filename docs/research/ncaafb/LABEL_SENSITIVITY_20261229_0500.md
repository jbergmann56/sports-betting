# December 28 night · 5 AM checkpoint, December 29, 2026

Resumed branch HEAD e022a5c253705b00350f4696d9c2b1509d806f1d. Read the required evaluator, latest PLAN_B final pending item, probability contract and reporting instructions first. PR #26 remains closed and unmerged. The opening plan continues across midnight. Preanalysis was recorded before analysis in evidence/label_preanalysis_20261229_0500.md.

## Objective, plan and hypothesis

1. N28-2g trace the Memphis–Tulane original-date discrepancy against primary evidence, preserving its exclusion until original identity/date meaning is resolved.
2. Independently test how repaired labels change probability error with archived predictions held fixed. The hypothesis is that materially different grades can change the historical probability diagnostic, even without a new model.
3. N28-4 test and publish the new research diagnostic and update the existing Page. Final close remains pending at 6 AM. N28-3a receipt/source recovery remains open without new source bytes.

Baseline score-evidence coverage is 1,938 of 1,939 forecasts, with Memphis–Tulane excluded. Prior 30 nightly unit methods and six interactive tests remain separate. Expected deliverables are a date-check receipt, fixed-probability label sensitivity, source hashes, code/tests and this checkpoint.

## Memphis date finding

Opened Memphis’s official box score at https://gotigersgo.com/sports/football/stats/2024/tulane/boxscore/19002. Its final table and game-information date confirm Memphis 34–Tulane 24 on November 28, 2024, matching saved event 401645376 and its November 29 00:30 UTC start. The original row records November 26.

This confirms the actual fixture date and score but does not establish the meaning or accuracy of the original Date field or historical quote capture. Original fields remain unchanged, and the forecast stays excluded. See evidence/memphis_date_check_20261229_0500.json. No original repair receipt explaining the date was recovered.

## Eligible sources, population and probability check

Reused original Gambling early/late forecast exports, score-updated master, final audited master, the November fixture archive and October calibration archive. These came from the prior original NCAAFB build/cleanup recovery. Exact original chat titles, fit membership, preprocessing and execution chronology remain unverified. No broad original search or completed finals verification was repeated.

Exact filenames and complete SHA-256 pins are in evidence/label_sensitivity_20261229_0500.json:
- FINAL_EARLY_PROSPECTIVE_AUDIT.csv and FINAL_LATE_PROSPECTIVE_AUDIT.csv.
- NCAAFB_DB_CLEAN_2025_SCORES_UPDATED.csv and NCAAFB_DB_MASTER_FINAL_AUDITED_2026.csv.
- NCAAFB_HISTORICAL_FIXTURE_RECONCILIATION_20261118.zip.
- NCAAFB_LATE_SEASON_CALIBRATION_RECONCILIATION_20261023.zip.

Retain early 2022/2024 and late 2021/2022/2024. Exclude the separately studied early-2025 period. Late includes its archived postseason week codes. After exact duplicate removal, the fixed population is 1,939 distinct key/side/line/probability/return records.

Outcome resolution follows the previously documented evidence tiers in order: original unique score, later unique repaired score, exact fixture overlay, October audit, primary original-line UTSA record and pinned saved event pool. No source conflicts are resolved by row order. The Memphis date conflict remains unresolved.

Before scoring, require finite archived probability strictly between zero and one, an exact selected-side Team line, one finite original selected-side line price and agreement with the archived EV equation to absolute tolerance 1e-9. For positive American price a, net payout per unit is a/100; for negative a, 100/abs(a). EV must equal p × payout − (1 − p). This verifies scalar/side/price arithmetic consistency, not calibration or a production three-outcome probability contract.

| Coverage step | Records |
|---|---:|
| Distinct archived forecasts | 1,939 |
| Unlinked original-date conflict excluded | 1 |
| Verified-score pushes excluded from binary comparison | 32 |
| Ambiguous or missing original selected-side prices excluded | 11 |
| Included fixed-probability decisive forecasts | 1,895 |

All included probabilities pass the archived line/price/EV identity. No estimate was filled, regenerated or fitted. The archived scalar is evaluated as a binary research output on the same decisive observations under both label sets. Pushes are not assigned binary losses or borrowed push probabilities.

## Method and new results

For each included forecast, compare Brier error (p − y)² using the archived grade sign versus the repaired selected-side outcome. Average forecasts within each original season/week/team game key, then weight each key equally. These 1,736 keys are not certified distinct physical games. Cross-week duplicate identity can remain a limitation.

Use 5,000 paired resamples of original game-key mean error differences, seed 20261229. The interval is descriptive sensitivity over these keys. It assumes exchangeability of keys and does not account for every season/time dependence or unresolved fit overlap. It establishes no predictive-superiority confidence claim.

| Archived test cell | Forecasts / original keys | Original-label Brier | Repaired-label Brier | Difference |
|---|---:|---:|---:|---:|
| Early 2022 | 473 / 459 | 0.251601 | 0.251601 | 0 |
| Early 2024 | 320 / 298 | 0.249893 | 0.249893 | 0 |
| Late 2021 | 327 / 327 | 0.257393 | 0.257726 | +0.000334 |
| Late 2022 | 367 / 283 | 0.250334 | 0.250334 | 0 |
| Late 2024 | 408 / 369 | 0.248836 | 0.247073 | −0.001763 |
| All included keys | 1,895 / 1,736 | 0.251605 | 0.251293 | −0.000312 |

There are 123 changed decisive labels in this included set, 2 in late 2021 and 121 in late 2024. Overall descriptive 95% game-key bootstrap interval for repaired minus original Brier is [−0.001204, +0.000580], including zero. Late 2024’s interval is [−0.005984, +0.002460], also including zero.

The diagnostic shows that repairing many labels produces a small net change in this aggregate probability-error measure. It does not rehabilitate the original grades, establish model calibration or justify promotion. Source evidence tiers are unchanged and are not new independent trials. Exact training and historical feature chronology remain unresolved, so this is explicitly retrospective sensitivity, not an untouched historical test.

## Decision, limitations and frozen baseline

Keep original grade defects documented and retain repaired research outcomes separately. Do not infer an approved probability model from EV arithmetic. A market probability comparator, newly verified calibration slope, held-out/prospective advantage, actual cash P&L, portfolio return and modeldata import receipt are unavailable for this exercise.

The fixed December cohort stays at 34 games/204 contracts for December 21, 2026–January 3, 2027, with 10 admitted, 23 pending and one quarantined. No December game or probability was added. P6 remains NCAAFB_JOINT_ANALOG_P6_20261219_V1 and P7 NCAAFB_P7_JOINT_TILT_20261219_V1. Their declared feature cutoff is December 15 22:18:26 UTC and manual quote December 20 03:41:49 UTC. P7 score/seal times are 04:48:28.347240/04:48:29.002828 UTC. Active NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220 retains separate 13:45:26 quote and 17:56:59.454892 freeze times. Independent clocks remain unverified.

Prior n=10 decisive Brier P6/P7/market is unchanged: moneyline 0.240552/0.241449/0.180895, spread 0.338015/0.342881/0.246815, totals 0.225356/0.231722/0.248936. Prior P7-minus-market spread difference is +0.096066, nominal 95% interval [+0.006843, +0.195727]. All P7-minus-P6 intervals include zero. No fitting, promotion, wager, operational authority, tier, eligibility, sizing, private account disclosure or import change occurred.

## Tests, plan and next task

Five new unit methods passed with zero skips. They test the selected-side probability/price identity, incorrect EV, ambiguous price, incorrect selected line and equal weighting of original game keys. Real-data checks pass the population and inclusion arithmetic and stored score pin. Prior tests were not rerun. The nightly distinct unit-method total is 35; the six interactive tests remain separate. Primary score/date verification is an evidence check, not a unit test or a new December game.

Reproduce with PYTHONPATH=. python scripts/research/ncaafb_label_sensitivity.py . and python -m unittest discover -s tests -p test_ncaafb_label_sensitivity.py -v. Aggregate results, exclusions, evidence tiers, exact hashes and bootstrap settings are in the JSON receipt.

| Plan | Status and remaining work |
|---|---|
| N28-1 | Bounded original audit complete, BYU alias open |
| N28-2g | Primary date checked, original-date exclusion retained; label sensitivity complete |
| N28-2 | Original fit, runtime, quote and chronology evidence open |
| N28-3a / N28-3 | Receipt/source unavailable, new-only December validation pending |
| N28-4 | 5 AM checkpoint recorded, final analysis/reconciliation pending at 6 AM |
| B1 Segmentation | Partial, identity and stage work open |
| B2 Spread | Partial, probability label sensitivity completed, tier validation open |
| B3 Moneyline | Partial, price, consistency and tier work open |
| B4 Totals | Partial, ranges and calibration open |
| B5 Validation | Partial, membership and independent timing open |
| B6 Portfolio and sizing | Pending |
| B7 Promotion and release | Pending |
| B8 Probability and eligibility | Partial, supported-source coverage open |

Blockers include Memphis’s original date meaning, blank original dates, unverified original fit membership and clocks, missing manifest Parquet, postseason repair receipt, Dec 27 receipt/snapshot, manual quote writer/digest, three P6 runtime identities, ordered 415 P7 tuples, Active fit, four November 2 variants, Week 11 final bundle, Texas–Wake/BYU crosswalks, quarantined kickoff and later eligible finals. No user input is needed.

Next N28-4 close preparation: reconcile each verified slot and test once, and verify this diagnostic’s dependence on forecast/key weighting with a bounded paired check before the final overnight summary. Carry unfinished source/chronology work forward. Preserve the December 28 night and previous completed-night summary until the 6 AM close replaces it.
