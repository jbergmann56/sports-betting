# December 28 night · 4 AM checkpoint, December 29, 2026

Resumed HEAD 4ea8b7dc3d73864dee0de48abdcd1484d8073f30 on research/ncaafb-plan-b-20261129. Read the required evaluator, latest PLAN_B including its final pending task, probability contract and reporting instructions first. PR #26 remains closed and unmerged. The opening plan continues across midnight. Preanalysis was recorded before analysis in evidence/remaining_preanalysis_20261229_0400.md.

## Objective and priorities

1. N28-2f characterize the 129 unlinked forecasts by week, game key and line versions. Inspect named recovered masters for exact scores or event IDs, then pursue existing source pointers.
2. N28-3a refresh the accessible December source listing before close. Require receipt-bound source bytes before new-only final admission.
3. N28-4 test new research code, publish safe evidence, verify GitHub and update the existing Page. The final close remains pending at 6 AM.

The hypothesis was that these missing-score records fell outside the earlier overlay’s flagged population, while the saved source pool could retain their finals. Baseline coverage was 1,810 of 1,939 distinct forecast records with some retrospective score evidence, leaving 129 unlinked.

Acceptance requires an exact season and ordered normalized team pair, one event ID and consistent scores/date across matching source rows, completed status, finite nonnegative integer scores and agreement with every known original Chicago game date. Blank dates are retained as missing. Reject rematches, source conflicts and date conflicts. Original lines and probabilities remain unchanged. Deliverables are aggregate classification, source-bound retrospective joins, code/tests, this report and the current Page.

## Original sources and provenance

Reused saved Gambling original forecasts, score-updated master, final audited master and named repair versions. These were recovered through the original NCAAFB build/cleanup investigation. Exact originating chat titles, fit membership and preprocessing remain unverified. No broad chat search was repeated.

Three named masters all retain missing scores for all 129 targets:
- NCAAFB_DB_MASTER_2025_REPAIRED.csv.
- NCAAFB_DB_MASTER_FINAL_AUDITED_2026.csv.
- NCAAFB_DB_MASTER_2025_COMPLETE_2023SRS_REPAIRED.csv.

The actionable existing pointer was sources/sdv2024.csv inside NCAAFB_HISTORICAL_FIXTURE_RECONCILIATION_20261118.zip. The archive SHA-256 is 285871d69b705dfeabc0e49779844887e36d520ae55084f5752a3c5c8cf1972e. The CSV contains 3,801 schedule rows and has SHA-256 3e4f3cab542657015ff73d1b527c41df58e6a17acf5fbe7d6fb518a1aabcac61. Both the CSV and its metadata match their stored manifest pins.

Its recorded source is https://raw.githubusercontent.com/sportsdataverse/cfbfastR-data/main/schedules/csv/cfb_schedules_2024.csv with declared observation 2026-11-19T00:51:01.318304+00:00. This is a saved historical source, not a fresh external retrieval or independent clock certification. The archive’s previously identified missing sdv2024_release.parquet is separate and remains missing.

Used only the alias dictionary already explicitly present in the original reconciliation code, parsed as data through Python AST. No new aliases or fuzzy matches were introduced and no archived model code was executed. Existing source data was newly joined to the unlinked forecast population. Earlier fixture verification and earlier joins were not counted again.

## Population, inclusion and method

Reproduced only the 129 records left after the 3 AM checkpoint. Earlier linked records, the thirteen October audit records and the separately linked UTSA +7 record are excluded from new results. These 129 records span 114 game keys, all in late 2024.

| Original week label | Forecast records |
|---|---:|
| 13 | 43 |
| 14 | 37 |
| 15 | 49 |
| Total | 129 |

There are 106 keys with one archived line and eight with two line versions. Forty-three forecast records have blank original dates and 86 have recorded dates. Forecast records with different lines/probabilities remain distinct; they are not independent game trials.

Original week labels were preserved and were not assumed equal to provider weeks. Score-source event timestamps were converted to America/Chicago only for comparing known game dates. They were never treated as quote observation times. Only exact ordered team pairs and season 2024 were used. No neutral-site orientation reversal was introduced.

For each linked forecast, selected-side margin is away score minus home score plus its original away line, reversed for home selections. Zero is a push. Compare archived return signs only, without calculating stakes, returns or cash P&L.

## New results

| Result | Count |
|---|---:|
| Targets | 129 forecasts / 114 keys |
| Linked within the bounded saved source pool | 128 forecasts / 113 keys / 113 event IDs |
| Known original dates consistent with source date | 85 records |
| Linked with original date still blank | 43 records |
| Excluded date conflicts | 1 record |
| New pushes | 0 |

All linked cases had one event ID within the available source pool and a completed final with consistent scores. This does not establish that the pool is an exhaustive historical schedule or that source providers are independent.

| Grade comparison on 128 newly linked forecasts | Count |
|---|---:|
| Archived win remains win | 36 |
| Archived win becomes loss | 35 |
| Archived loss becomes win | 29 |
| Archived loss remains loss | 28 |

There are 64 win/loss reversals. The archived record changes from 71–57 to 65–63 over these forecast records. No new predictive-performance conclusion follows because training membership and input chronology remain unresolved.

Records with some retrospective score evidence increase from 1,810 to 1,938 of 1,939, or 93.35% to 99.95%. This increase is a saved-source-pool evidence tier. It does not turn all 1,938 records into freshly primary-verified outcomes or untouched out-of-sample forecasts.

## Remaining exclusion

The original key 2024|15|Memphis|Tulane records November 26, 2024. The saved source identifies event 401645376 with start 2024-11-29T00:30:00Z, which is November 28 Chicago time, and provider week 14.

The two-day original-date discrepancy is retained explicitly. This forecast remains excluded despite a unique season/team-pair candidate. No original date, week, line or probability was rewritten. The next investigation needs an explicit identity/date repair record or corroborating original source history.

## Fresh December source check

A fresh query of the authorized daily root returned 27 entries without a next token. The latest dated folder visible remains 2026-12-27, alongside postseason_w8_review_20261227T140423080769Z. No new Dec 28/29 pointer appeared. Counts are connector-visible coverage, not proof of global absence. Earlier Dec 27 children remained an unresolved source-recovery task; no new receipt or scoreboard body was claimed.

The fixed December cohort remains 34 games/204 contracts for December 21, 2026–January 3, 2027, with 10 admitted, 23 pending and one quarantined. No new December outcome or probability was added.

## Versions, uncertainty and decision

P6 remains NCAAFB_JOINT_ANALOG_P6_20261219_V1; P7 remains NCAAFB_P7_JOINT_TILT_20261219_V1. Declared feature cutoff is December 15 at 22:18:26 UTC and manual quote December 20 at 03:41:49 UTC. P7 scoring/sealing times are 04:48:28.347240/04:48:29.002828 UTC. Active NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220 retains separate 13:45:26 quote and 17:56:59.454892 freeze times. Independent clocks remain unverified.

Prior n=10 decisive Brier scores are unchanged.

| Market | P6 | P7 | Same-quote market |
|---|---:|---:|---:|
| Moneyline | 0.240552 | 0.241449 | 0.180895 |
| Spread | 0.338015 | 0.342881 | 0.246815 |
| Totals | 0.225356 | 0.231722 | 0.248936 |

The prior P7-minus-market spread difference remains +0.096066, nominal 95% interval [+0.006843, +0.195727]. All P7-minus-P6 intervals include zero.

The new evidence reinforces that archived grades need outcome verification before benchmarking. It supports a retrospective score join only. No sampling confidence interval applies to finite linkage counts. Missing original dates, selected coverage, repeated game keys and unknown fit membership remain limits. New Brier/log-loss, calibration gain, held-out/prospective advantage, portfolio results and actual cash P&L remain unavailable. No model fitting, missing-probability fill, model change, promotion, wager, operational tier/eligibility/sizing change, private account disclosure or modeldata import occurred.

## Tests, plan and next task

Six new unit methods passed with zero skips. They cover UTC-to-Chicago date conversion, conflicting original dates, rematches, nonfinal events, inconsistent source scores and invalid scores. Real-data checks reproduce 129 targets, verify CSV/metadata pins and retain the one date conflict. Prior 24 nightly unit methods and six interactive tests were not rerun. The nightly distinct unit-test total is now 30. Integrity checks and source joins are separate from physical games.

Reproduce with PYTHONPATH=. python scripts/research/ncaafb_remaining_forecasts.py . using the original files in its recorded paths. Run python -m unittest discover -s tests -p test_ncaafb_remaining_forecasts.py -v. Aggregate results, exact hashes and the excluded candidate are in evidence/remaining_forecasts_20261229_0400.json.

| Plan | Status and remaining work |
|---|---|
| N28-1 | Bounded audit complete, BYU board alias open |
| N28-2f | Classification and saved-source join complete; one date conflict remains |
| N28-2 | Original fit, runtime, quote and chronology evidence open |
| N28-3a / N28-3 | Fresh root checked, receipt/source unavailable, new-only validation pending |
| N28-4 | 4 AM checkpoint recorded, 6 AM close pending |
| B1 Segmentation | Partial, stage and identity work open |
| B2 Spread | Partial, grade provenance advanced, tier validation open |
| B3 Moneyline | Partial, price, consistency and tier work open |
| B4 Totals | Partial, ranges and calibration open |
| B5 Validation | Partial, original membership and independent timing open |
| B6 Portfolio and sizing | Pending |
| B7 Promotion and release | Pending |
| B8 Probability and eligibility | Partial, supported coverage open |

Blockers include the Memphis–Tulane date conflict, blank original dates, unknown fit membership/clocks, missing manifest Parquet, original postseason repair receipt, Dec 27 receipt/snapshot, manual writer/digest, three P6 runtime identities, ordered 415 P7 tuples, Active fit, four November 2 variants, Week 11 bundle, Texas–Wake/BYU crosswalks, quarantined December kickoff and later eligible finals. No user input is needed.

Next N28-2g trace the Memphis–Tulane original date against existing saved event evidence and original repair history, preserving its exclusion until an explicit identity/date decision is supported. Independently prepare a retrospective label-sensitivity comparison using only archived selected-side probabilities whose interpretation can be verified, with pushes excluded from decisive Brier scoring and repeated forecasts grouped by game. Do not fit, generate probabilities or claim an untouched test. Reconcile evidence tiers and unique results for the close. Keep the December 28 night and previous completed-night summary intact.
