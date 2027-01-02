# NCAABB Plan A | 06:00 Chicago, December 20, 2026 | Night of December 19

[Opening plan](2026-12-19-ncaabb-night-plan.md) ed46107 unchanged through midnight. Main 0e1032a83cbeee3cdd3a4186cc8581c84aa15277 and [draft PR 78](https://github.com/jbergmann56/sports-betting/pull/78) at b9fab24 before close. All-sport reporting is already in docs/engineering-policy.md. NCAABB_V4_PROD_THROUGH2025 and V5 shadow remain frozen. No changes to scores, releases, roles, tiers, sizing or authorization.

## P7 | Does the detailed adjustment predict errors left by broader segments?

[Specified at 05:00](2026-12-20-ncaabb-05.md). On the 14,477 games using full segments, let d be V4 minus broader away-cover probability and r be the outcome minus broader probability. The broader rule removes venue and 28-day slope agreement from the key and preserves the court adjustment, contextual role, core, global fallback, Beta(25,25), effective n of at least 100 and 20 dates for nonglobal levels. It sends 14,381 games to context and 96 to core.

Estimate beta = sum(d r) / sum(d²), the through-origin slope of r on d. A value of 0 shows no linear alignment, 0.5 gives equal Brier scores and 1 corresponds to the full magnitude in this projection. Require the lower 95% bound and each season omission above 0.5 to support the full adjustment. No parameter tuning. The identity V4 Brier minus broader Brier = mean(d²) − 2 mean(d r) reverses the sign used for the [P6 results](2026-12-20-ncaabb-05-blocks.csv). P7 decomposes that same contrast. It supplies no additional independent games.

### Data and timing

NCAABB_V4_COMPLETE_PACKAGE.zip, libfile_a9f877c956448191bfbfdf9cfe17724b, SHA-256 e02a0a4a128fd6879e549fff292f7f115da28194ae7c3ba0312a429d23a6924c. [P1 member pins and eligibility](2026-12-20-ncaabb-00.md) cover training_cache/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv, training_cache/SPREAD_CORE_OUT_OF_FOLD.csv, NCAABB_V4_WALK_FORWARD_PREDICTIONS.csv and NCAABB_V4_WALK_FORWARD_SCORING.csv. Used historical Segment_Rule folds, prior before stored week 8 and current pregame thereafter, court fitted from earlier games, segment evidence from strictly earlier out-of-fold seasons starting with 1,087 decisions in partial 2021.

Of 29,008 master games, 24,714 D1 pairs with safe stored week, both pregame SRS values and verified pre-tip spreads passed. Exclude 2,017 initial and 1,104 partial 2021 games from evaluation. Of 21,593 forecasts remove 396 pushes. The 21,197 decisions include 10,575 away covers from November 9, 2021 to April 6, 2025 on 580 dates. No price screen. Median quote lead 262 seconds (21–79,500). Both prices available on 10,233 in 2022–23 only. Populated maximum result dates strictly precede the game date, 447 missing. As-of dates equal game dates.

P7 excludes 6,720 unchanged forecasts. Primary 7,177 covers over 435 dates and 65 weeks from November 9, 2021 through March 16, 2025. Median lead 262 seconds (81–65,062), 4,944 complete prices, 362 missing maximum result dates. Actual publication and feature construction times remain unverified. P6's missing-date restriction left a weekly interval spanning equal performance.

### New results

[Season, pooled and omitted-season results](2026-12-20-ncaabb-06-adjustment.csv). Resample observed Monday–Sunday weeks within each season with replacement, maintaining the observed week count. Recompute ratios of summed products with fixed forecasts for 10,000 draws, seed 27052025, percentile 95% intervals. Leave one season out of evaluation at a time without refitting.

| Season | Games | Weeks | Mean d² | Twice mean d r | Beta [95%] | V4 minus broader Brier |
|---|---:|---:|---:|---:|---|---:|
|2022|695|9|0.00006106|−0.00027472|−2.250 [−6.219, 2.219]|+0.00033578|
|2023|4249|18|0.00045774|−0.00004525|−0.049 [−0.727, 0.741]|+0.00050299|
|2024|4561|19|0.00014860|−0.00003663|−0.123 [−1.286, 1.237]|+0.00018523|
|2025|4972|19|0.00008268|+0.00004237|+0.256 [−1.528, 1.950]|+0.00004032|
|Pooled|14477|65|0.00021249|−0.00002346|−0.055 [−0.623, 0.534]|+0.00023595|

V4 0.25078279 vs broader 0.25054684, difference +0.00023595 [−0.00001356, +0.00050186]. The squared size of adjustments accounts for 90.06% of the observed difference. Their alignment with residuals adds the remaining 9.94% to loss. Season 2023 contributes 62.57% of the net difference. Only 2025 had positive alignment. Its estimate still falls short of break-even. The 2022 estimate has little precision with only nine weeks.

Omitting 2022, 2023, 2024 or 2025 yields beta −0.0245, −0.0651, −0.0360 or −0.1032. Neither predeclared condition passed. The pooled interval includes zero and 0.5 and excludes 1. The adjustment lacks evidence for its full magnitude. Reversal and replacement remain unsupported. Four inspected seasons, shared training history, dependence beyond a week, incomplete prices and unadjusted multiple comparisons limit inference. No fresh holdout, prospective validation, comparative V5 performance, cash P&L, ROI or Kelly inference.

### Verification

With OPENBLAS_NUM_THREADS=1 and PYTHONPATH=legacy_models/ncaabb_v4 from repository root use python -B and call analyze(checked_games(package)) in [spread_adjustment.py](../../../scripts/research/ncaabb/spread_adjustment.py) with a pathlib.Path to the package. Export with to_csv(index=False). Reconstructed both P5 tables byte-for-byte and verified the P6 file hash, point estimate and interval endpoints. The P7 CSV repeated byte-for-byte. Nine no-intercept least-squares slopes, 18 sklearn Brier scores and 36 bootstrap endpoints matched within 1e-12 using a second calculation from residual norms, week periods and draw counts. Maximum Brier identity discrepancy below 1.14e-16.

- Script SHA-256 2577dbd988b75194ba51a368b2d773d820723413df7886826e34021154050b4a
- CSV SHA-256 feb9db2343e676ac738296cb3ccf115ea3d5fbf55f328a10029069ee38bf760e

python -B -m unittest discover -s tests -p 'test_ncaabb*.py' passed 38, two external skips without GOLDEN_EXTERNAL_DIR. Six test_research_path_guard.py tests passed. python -B -m gambling audit returned integrity OK and zero foreign-key errors. All eight earlier dated reports are present in the branch history. The 12 earlier aggregate CSVs and eight distinct scripts matched their recorded SHA-256 values. All nine slots accounted for. At 23:00 an independent check initially counted 732 games using the wrong calendar origin and was corrected to 675. Midnight's mixed-date parsing failure was resolved before publication. No unresolved failed slot. The 04:00 external replay passed separately. External master append unrun.

## Overnight summary

Earlier current SRS improved raw margin accuracy but supplied no reliable additional spread signal. The historical spread probabilities trailed simple controls. The detailed adjustment did not earn its additional complexity in these games. The broader alternative also lacks evidence for promotion.

| Chicago slot | Plan and evidence | Result |
|---|---|---|
|[22:00](2026-12-19-ncaabb-22.md) 01c2d84|A9-S1/S2 complete|2,117 matched games, raw MAE prior 10.4210, current 9.3855, market 8.7650. Current minus prior −1.03553 [−1.26850, −0.80007]. Centered slope on 2,116 games −0.00297 [−0.09307, 0.08996].|
|[23:00](2026-12-19-ncaabb-23.md) 4b932bf|A9-S3 historical complete|All 13 sensitivity intervals included zero, including nine bookmaker omissions. Independent replication blocked on 763 games.|
|[00:00](2026-12-20-ncaabb-00.md) 0bf1417|Priority 4 P1|21,197 decisions. V4 Brier 0.250700 vs earlier rate 0.250100 and constant 0.250000.|
|[01:00](2026-12-20-ncaabb-01.md) 2a3c2fa|P2|Within-season forecast variation added 0.000669 Brier vs fixed seasonal forecast means. 2023 contributed 82.10% of that difference.|
|[02:00](2026-12-20-ncaabb-02.md) a0a4ec6|P3|21,150 decisions on 553 dates with both outcomes. Game-weighted same-date AUC 0.50519 [0.49774, 0.51266].|
|[03:00](2026-12-20-ncaabb-03.md) b799b87|P4|Full share rose from 14.39% to 78.64% in 2023. Full contributed 71.86% of P2 excess with 68.30% of games.|
|[04:00](2026-12-20-ncaabb-04.md) 43103fd|P5|21,593 historical forecasts reconstructed within 5.56e-17. For 14,477 full decisions, broader minus V4 Brier −0.000236, date interval [−0.000465, −0.000011].|
|[05:00](2026-12-20-ncaabb-05.md) b9fab24|P6|Weekly interval [−0.000502, 0.000014] crosses zero. Overall broader minus 50% +0.000538 [0.000146, 0.000941].|
|06:00|P7 complete|Beta −0.055 [−0.623, 0.534]. Zero of four season omissions above 0.5.|

The [opening source](2026-12-14-ncaabb-source-package-recovery.md) GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip, libfile_9f19703d4d988191ab1d661129f15713, SHA-256 77d7637777806501e8bf47b62003e7d48864d85bf0a4cd63ee5e23287f2ac46a, both CSVs, prior digest and scorer modules were checked. [Prior reproduction](2026-12-14-ncaabb-prior-rating-reproduction.md) 365 × 8 on 5,752 finals, maximum difference zero within 1e-9, predates this night. A9 used the historical master, day 50 to before stored week 8, December 28, 2021–January 11, 2025. Excluded 14 missing and 46 unverified lines of 2,177. Quotes 202–6,562 seconds before tip, 40 pushes retained, no home correction in raw arms. Overlapping samples are never summed.

A7/A12 remains blocked. The opening XLSX and HTML December 19 exports represent the same 83 matchups, 996 slots, 80 timing matches and three discrepancies. The export reports 82 scored. Zero newly certified. No new NCAABB-titled saved file found since 10:58:20 UTC. Need original source week, timed results and 28-day histories, independent build times, native quote receipts and linked pre-tip forecasts. A9-S3 needs event-matched, side-consistent pre-tip lines for December 22, 2025–January 10, 2026. No further November 1 source recovery required.

Next check those sources first. If unavailable, check for duplicate work then compare archived V4 and broader estimates with the same paired no-vig spread market on eligible 2022–23 games. Start with 10,233 complete price flags. Require matched events, spread sides, same book and snapshot, pre-tip chronology, valid two-sided prices and reconciliation with archived market probabilities. Exclude mismatches and report coverage. Freeze paired Brier and log loss comparisons with whole-week within-season intervals before calculation. Restrict conclusions to historical diagnostics.
