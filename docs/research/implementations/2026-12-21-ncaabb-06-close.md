# NCAABB Plan A | December 21, 2026, 06:00 Chicago | Night of December 20

[Opening plan](2026-12-20-ncaabb-night-plan.md) 2a0a9ab, [M3g specification](2026-12-21-ncaabb-05.md) 1546c2a, [draft PR 78](https://github.com/jbergmann56/sports-betting/pull/78). Main 1c3f89b141a2367a383e0f66af3eea3edea7163e. All-sport reporting persists in docs/engineering-policy.md. No changes to NCAABB_V4_PROD_THROUGH2025, V5 shadow, historical scores, roles, tiers, sizing or authorization.

## Closing analysis M3g | Could V4 distinguish covers from noncovers?

The V4 forecast gap ranked the cover above the noncover with half credit for ties 52.05% of the time in 2022 and 49.57% in 2023 at the common price mix. The decline of 2.48 percentage points passed the predeclared negative upper bound and 44 negative omissions. The 2023 interval includes chance. It does not justify reversing the model.

[AUC results](2026-12-21-ncaabb-06-auc.csv) · [Pair counts and ties](2026-12-21-ncaabb-06-support.csv) · [Week omissions](2026-12-21-ncaabb-06-omissions.csv) · [Analysis script](../../../scripts/research/ncaabb/spread_week_auc.py)

### Provenance, selection and timing

NCAABB_V4_COMPLETE_PACKAGE.zip, libfile_a9f877c956448191bfbfdf9cfe17724b, SHA-256 e02a0a4a128fd6879e549fff292f7f115da28194ae7c3ba0312a429d23a6924c. [Member hashes](2026-12-20-ncaabb-00.md) for training_cache/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv, training_cache/SPREAD_CORE_OUT_OF_FOLD.csv, NCAABB_V4_WALK_FORWARD_PREDICTIONS.csv and NCAABB_V4_WALK_FORWARD_SCORING.csv.

Of 29,008 master games, 24,714 met D1, safe stored week, both pregame SRS and verified pre-tip spread requirements. Exclude 2,017 initial games, 1,104 partial 2021 history games, 396 evaluation pushes and 10,964 nonpush decisions without complete paired prices in 2024–25. Retain 10,233 decisions, 5,097 away covers, 283 dates and 44 weeks. An away cover requires away margin plus away spread above zero.

Archived V4 Segment_Rule walk-forward forecasts use prior ratings before stored week 8, current pregame SRS thereafter, earlier-only court fits and earlier out-of-fold history with Beta(25,25) calibration. Broader removes the detailed venue and 28-day slope key, retaining court adjustment. No refit. Ratings as of game date, known maximum result dates earlier, 226 unknown retained. Opposite spreads and paired prices from the same archived book and snapshot per game across 14 books, 21–79,500 seconds before scheduled tip, median 263. Normalize implied away probability by the pair sum. Maximum discrepancy 1.11e-16 against side-aligned scoring ledger. Native side receipts, result publication times and independent feature build times remain unverified.

| Season | Date range | Games | Covers | Equal / unequal | Unpairable | Opposite-outcome pairs | V4 higher / tied / lower |
|---|---|---:|---:|---:|---:|---:|---:|
|2022|2021-11-09 to 2022-04-04|4,830|2,475|3,118 / 1,712|2|184,002|66,685 / 58,174 / 59,143|
|2023|2022-11-07 to 2023-04-03|5,403|2,622|4,882 / 521|1|333,805|153,353 / 24,420 / 156,032|

### Calculation and results

For each season, Monday–Sunday week and equal/unequal price group, compare each away cover with each noncover on forecast probability minus no-vig market probability. Give one point for a higher gap on the cover and half for exact ties. Pool points and pair counts within each season and group before division. Combine group AUCs using fixed 8,000/10,233 and 2,233/10,233 weights. Hence raw pooled pair fractions need not equal the fixed-mix estimates. Chance is 0.5. A constant forecast has a varying gap when market prices differ. These are overlapping comparisons among 10,230 pairable games, not 517,807 independent observations or a prediction hit rate. [M3f](2026-12-21-ncaabb-05.md) weighted games and [P3](2026-12-20-ncaabb-02.md) used raw forecasts within dates across four seasons.

Resample 22 weeks per season independently with replacement, shared draws across groups and forecasts. Each repeated week contributes its own counts without cross-copy pairs. Seed 27052025, 10,000 draws, percentile 95% intervals, zero undefined draws. Remove each of 44 weeks separately.

| Fixed mix | 2022 AUC [95%] | 2023 AUC [95%] | Change [95%] | Negative omissions |
|---|---:|---:|---:|---:|
|V4 primary|0.520514 [0.506174, 0.534439]|0.495726 [0.480277, 0.510704]|−0.024788 [−0.046007, −0.003974]|44/44|
|Broader|0.520514 [0.505531, 0.534956]|0.499626 [0.484282, 0.514194]|−0.020888 [−0.042278, +0.000034]|44/44|
|50%|0.500204 [0.493924, 0.505969]|0.502999 [0.498321, 0.506653]|+0.002795 [−0.004764, +0.010314]|0/44|

V4 moved from 2.05 points above chance to 0.43 points below. Deletion changes ranged from −2.89 points without the week of January 9, 2023 to −1.97 without February 14, 2022. Equal-price change −2.48 points [−4.74, −0.35], unequal −2.47 [−7.75, +2.98]. Unequal 2023 includes only 521 games and 4,366 pairs. The broader rule's upper bound is slightly positive. No direct superiority test between rules.

V4 fixed-mix tie frequency fell from 31.90% to 6.38%, applying the same weights to the per-group tie fractions. Equal prices had 51,276/141,255 then 24,298/329,439 ties. Unequal prices had 6,898/42,747 then 122/4,366. More distinct gaps coexisted with worse ordering. Attribution requires a separate test.

### Verification

At repository root use OPENBLAS_NUM_THREADS=1 and PYTHONPATH=legacy_models/ncaabb_v4 with python -B. Call analyze(*verified(package)) with the ZIP pathlib.Path and export each result via to_csv(index=False). Both pinned M3f tables and the earlier checkpoints in their verification chain reproduced. Pair totals match [M3e](2026-12-21-ncaabb-04-pairs.csv). All three new tables repeated byte-for-byte. Independent W-SUN labels, direct comparison matrices, sklearn ROC AUC, resampling multiplicities and direct week removal verified 12 support rows, nine estimates by group and forecast, 54 interval endpoints and 132 fixed-mix omissions within 1e-12. Synthetic mixed ties, all ties and one-sided cells passed.

python -B -m unittest discover -s tests -p 'test_ncaabb*.py' passed 38 with two external adapter skips without GOLDEN_EXTERNAL_DIR and pinned model environment. Six test_research_path_guard.py tests passed. python -B -m gambling audit integrity OK, zero foreign-key errors.

- Script SHA-256 abc9853861970cd9a208dc57bd75ebd5400707bbc0004a8a287f401dfbfa0b6c
- AUC d666d76c7b5b9a7d0167618ea0ea4d1e18d8193a68631599d67650a7ebb38644
- Support 7458845b6f84e538c0532657331736136618b6963121fbe1340247cc60979b9b
- Omissions 68cf23811622ed46a3bd9a5810cbadd78aaa6ac918db41bee21d72ed5fd9b64a

## Overnight summary

One cohort, nine slots. No missing analytical checkpoints. Both GitHub workflows passed on each of the eight earlier result commits. The separate plan-only commit had no individual workflow record. No change to opening priorities. M3a–g extend the sensitivity work under priority 4. The M3e pair audit was added after seeing the control.

1. A7/A12 and A9-S3 remain blocked. Main unchanged from 05:00. No new candidate titles since December 21 11:00:34 UTC for NCAABB, college basketball, GAMBLING, spreads and mbb_schedule. Rechecked GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip libfile_9f19703d4d988191ab1d661129f15713, both CSV pins and golden prior digest. [November 1 replay](2026-12-14-ncaabb-prior-rating-reproduction.md) previously complete 365 × 8, maximum error zero at 1e-9. Current-season SRS requires original week, timed results and 28-day histories, independent builds, native receipts and linked pre-tip forecasts. The separate 763 games December 22, 2025–January 10, 2026 need event- and side-matched pre-tip spreads.
2. [22:00 M1](2026-12-20-ncaabb-22.md) 92ecba8 verified all 10,233 archived pairs. Market probabilities 46.753%–56.332%, 8,000 exactly 50%.
3. [22:00 M2](2026-12-20-ncaabb-22-market.csv) 92ecba8 found pooled Brier 0.251119 V4, 0.250887 broader, 0.250017 market and 0.250000 constant. Log losses 0.695401, 0.694934, 0.693181 and 0.693147. Mean overprediction 0.750, 0.681, 0.187 and 0.191 points. V4 minus market Brier +0.001102 [+0.000346, +0.001848], log +0.002220 [+0.000702, +0.003718]. Neither rule improved both losses in both seasons.
4. Sensitivity and attribution completed as follows.

| Chicago slot | Evidence | Verified result |
|---|---|---|
|23:00|[M3](2026-12-20-ncaabb-23.md) cd181a3|V4 excess Brier +0.001106 excluding 226 unknown maxima. 2023 deficits survived all 14 book omissions.|
|00:00|[M3a](2026-12-21-ncaabb-00.md) b0da47d|V4 excess Brier rose +0.002703 at common price weights vs +0.002639 raw.|
|01:00|[M3b](2026-12-21-ncaabb-01.md) 28e9198|Centered alignment accounted for 62.02% and gap variance 26.03% of the fixed-mix change.|
|02:00|[M3c](2026-12-21-ncaabb-02.md) 2376d23|Within-week alignment cost rose 0.001554, 57.51% of total, included in the preceding alignment term.|
|03:00|[M3d](2026-12-21-ncaabb-03.md) b48a23e|Standardized within-week correlation fell 0.04598.|
|04:00|[M3e](2026-12-21-ncaabb-04.md) b7a252c|Rank decline 0.06121. Shared market subtraction ordered 27,505 same-outcome pairs for the constant control.|
|05:00|[M3f](2026-12-21-ncaabb-05.md) 1546c2a|Tying identical outcomes reduced the measured decline by 26.64% to 0.04491.|
|06:00|M3g above|Pair-weighted V4 ranking fell 2.48 percentage points. No reliable 2023 advantage.|

These exploratory historical walk-forward folds have repeated teams, possible cross-week dependence and multiple unadjusted comparisons. No fresh holdout, prospective validation, V5 comparison, conditional calibration improvement, actual cash P&L, ROI or Kelly inference. Preserve all roles and authorization.

Carry forward source verification first. Independent next test M3h under priority 4. Within each price group decompose AUC minus chance into the product of non-tie share and accuracy above chance among untied pairs. Use the mean of the two seasonal shares times the change in untied accuracy, plus the mean excess accuracy times the change in share. Recombine with M3g fixed weights. Reconcile the sum to M3g in each paired draw and omission, report undefined cells including the all-tied control, avoid imputing conditional accuracy. Retain the same 10,000 draws and 44 omissions. Require an upper bound below zero and all-negative omission changes for a negative V4 ordering contribution. No tuning or subgroup selection.
