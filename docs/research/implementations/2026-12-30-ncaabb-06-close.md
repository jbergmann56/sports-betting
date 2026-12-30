# NCAABB Plan A | December 29 night | December 30, 2026, 6 AM Central

[Opening plan](2026-12-29-ncaabb-night-plan.md) · [5 AM M7i specification](2026-12-30-ncaabb-05.md) at dc3e1b7345aedc349954dd115b7843afdbef3125 · [draft PR 78](https://github.com/jbergmann56/sports-betting/pull/78) · main a49a4a255f3df1a775e8b55cc466081980d8decd

## M7i | Recorded before calculation

Hold all M7h seasonal resamples fixed. Does the adjusted interval still exclude zero after removing the random pairing of 2025 with 2024 (primary) and 2023 (secondary)? Compute every 10,000 × 10,000 difference per pair for Brier and natural log loss. Compare the nonpositive fraction and linearly interpolated percentile bounds at 95% and 97.5% to M7h. Preserve its sign and deletion checks. Require both losses to retain adjusted exclusion for a stable comparison. This checks pairing only. No new games, tuning, changes to M7a or new validation claims.

**Additional diagnostic after the pairing test.** The secondary adjusted bounds remained close to zero. Estimate first-order Monte Carlo error of the nonpositive fraction from the variation in row and column proportions. This diagnostic quantifies finite simulation precision only and leaves the registered criteria unchanged.

## Closing finding | 9 of 9 scheduled slots verified

The relative advantage of reducing confidence weakened from 2024 to 2025. The direct change survives every pairing check. The secondary comparison with 2023 passes numerically but remains too close to the threshold for a firm conclusion. Neither a general improvement from broader segments nor a standalone benefit from increasing confidence in 2025 was established. Keep NCAABB_V4_PROD_THROUGH2025 frozen and V5 in shadow.

[Results](2026-12-30-ncaabb-06-effects.csv) · [Code](../../../scripts/research/ncaabb/spread_calendar_pairing.py) · [Synthetic checks](../../../scripts/research/ncaabb/test_spread_calendar_pairing.py)

| 2025 minus | Loss | Shift | All-pair 95% | All-pair 97.5% | Nonpositive share 5 → 6 AM | Simulation SE, percentage points |
|---|---|---:|---|---|---|---:|
| 2024 | Brier | +.001442 | .000384 to .002585 | .000228 to .002768 | .3400% → .4188% | .0348 |
| 2024 | Log | +.002888 | .000768 to .005177 | .000455 to .005543 | .3400% → .4197% | .0349 |
| 2023 | Brier | +.003189 | .000427 to .006044 | .00000612 to .006538 | 1.2500% → 1.2371% | .0915 |
| 2023 | Log | +.006423 | .000872 to .012160 | .00002649 to .013153 | 1.2400% → 1.2225% | .0910 |

Each cell uses 100 million combinations of the existing 10,000 independent whole-week resamples per season. Seed 27052025 advances through 2022. Draw 21 Monday positions with replacement, share draws across metrics. No pooling. All 42 single-week omissions stayed positive for each comparison, including 21 informative deletions for 2024 and 19 for 2023 against 2025. Bonferroni correction covers two comparisons per loss. The two losses share games and both comparisons share 2025.

The 2023 Brier nonpositive share is only .0129 percentage points below the 1.25% cutoff. Its estimated simulation SE of .0915 points is seven times that gap. We used the square root of the sum of row and column proportion sample variances each divided by 10,000. The 100 million combinations are dependent. The shares describe the empirical bootstrap distribution, not p-values. Few informative weeks, repeated teams and overlapping training histories may undermine the independence assumptions. All comparisons are retrospective and exploratory.

## Opening plan reconciliation

| Slot and record | Result |
|---|---|
| [10 PM M7a](2026-12-29-ncaabb-22.md) | Replication failed. Reductions contributed more than increases in 2023 and 2024. Both 2025 intervals included zero. |
| [11 PM M7b](2026-12-29-ncaabb-23.md) | Within-week forecast standard deviation fell 16.9%, 23.6% and 23.4%. No clear improvement in within-week correlation or between-week covariance. |
| [Midnight M7c](2026-12-30-ncaabb-00.md) | Price and calendar changes largely offset. Net 2023 Brier contrast change +.000040, 95% −.000282 to +.000515. |
| [1 AM M7d](2026-12-30-ncaabb-01.md) | 2024 held across four calendars. Removing 339 inferred Week 8 games moved 2025 from +.000153 to +.000043, still uncertain. |
| [2 AM M7e](2026-12-30-ncaabb-02.md) | The 2024 per-affected-game Brier difference was −.001118, 95% −.001921 to −.000287. |
| [3 AM M7f](2026-12-30-ncaabb-03.md) | Standardizing weeks retained 5,849 games. One 2024 increase had 9.95 times equal weight. |
| [4 AM M7g](2026-12-30-ncaabb-04.md) | Fixed effects cut that peak to 1.28 times. The 2024 contrast retained 90.6% of its magnitude. |
| [5 AM M7h](2026-12-30-ncaabb-05.md) | Direct 2025 minus 2024 shift supported. Secondary Brier lower bound +.00000234 prompted the pairing check. |
| 6 AM M7i | Both shifts retained adjusted exclusion of zero. The secondary finding remains sensitive to finite simulation precision. |

M7f–i were registered extensions. No missing, failed or unverified slots. [Previous close](2026-12-29-ncaabb-06-close.md) includes manual M6c once. The 2,465 earlier 2023 games overlap this night's sample.

## Population and baseline

Compare archived V4 Segment_Rule with the historical reconstruction dropping venue and 28-day slope agreement. Loss change equals broader minus V4 on each game. Constant .5 yields .250000 Brier and .693147 log. None of the three full-season paired differences excluded zero for either score. Differences use unrounded inputs.

| Eligible dates | Screened − pushes − opening − other prior phase | Pre-tip lead seconds | Brier V4 → broader | Log V4 → broader | M7g reduced / raised and Brier contrast |
|---|---|---|---|---|---|
| Jan 8–Apr 3, 2023 | 5515 − 112 − 273 − 2158 = 2972 | 21–29002 | .252610 → .251773 | .698398 → .696715 | 925 / 929, −.002804 |
| Jan 7–Apr 6, 2024 | 5486 − 94 − 311 − 2032 = 3049 | 81–14782 | .250751 → .250373 | .694652 → .693894 | 1551 / 467, −.001057 |
| Jan 12–Apr 6, 2025 | 5655 − 83 − 295 − 2321 = 2956 | 201–65062 | .249783 → .249858 | .692713 → .692864 | 1294 / 683, +.000385 |

[M5 coverage](2026-12-27-ncaabb-22-coverage.csv) counts 8,977 eligible D1 games with earlier results, safe inferred model Week 8+ and opposing pre-tip lines. Exclude side changes, unchanged forecasts and ties for M7e's 5,850 same-side confidence changes. Exclude the single reduction in the March 6, 2023 week with no increase. In each shared week subtract the mean change for increases in distance from .5 from the mean for reductions. Weight by the product of group counts divided by their sum. These groups contain different games. There were 9, 11 and 10 informative weeks. The 2025 standalone 95% Brier interval was −.000238 to +.001186. No new out-of-sample, prospective, calibration or cash evidence. Missing 2024–25 paired executable prices preclude ROI and Kelly conclusions.

## Evidence and checks

Gambling searches for [NCAABB bet Modeling](https://chatgpt.com/g/g-p-69f09a5b720c8191bd605c0001167452/c/6ac4fa4c-3c50-83e9-af27-6abbe7ce2a55) and [Clean NCAA Dataset Modeling](https://chatgpt.com/g/g-p-69f09a5b720c8191bd605c0001167452/c/6ac3c75f-3ac0-83e9-8945-7099aac7162d) recovered partial October 5–6 excerpts on CB_Results, model design and Week 8 switching from prior to current SRS. [M6c](2026-12-28-ncaabb-m6c.md) verified NCAABB_DB_Gamble_Excel2.xlsx. NCAABB_INITIAL_MODEL_V1_ANALYSIS.md line 11 documents 2022 settings selection, 2023–24 chronological validation and 2025 reserved evaluation. NCAABB_V4_MODEL_REVIEW.md lines 13–15 confirm subsequent inspection and separate production refit through 2025. Full transcripts, original week labels, complete learner membership and intraday publication times remain unverified.

Replayed M7h using NCAABB_V4_COMPLETE_PACKAGE.zip libfile_a9f877c956448191bfbfdf9cfe17724b SHA-256 e02a0a4a128fd6879e549fff292f7f115da28194ae7c3ba0312a429d23a6924c. Checked training_cache/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv (29,008), SPREAD_CORE_OUT_OF_FOLD.csv (22,697), prior-season court and segment fits and V4 walk-forward scoring and prediction ledgers (21,593 spread checks). Four estimates and 168 omissions matched. M7i analyze() uses pinned [M7e weeks](2026-12-30-ncaabb-02-weekly.csv) and [M7h effects](2026-12-30-ncaabb-05-effects.csv). Independent weekly indexing and rank searches matched all 16 endpoints at 1e-12 and four exact tail counts.

Verified 40 prior hashes. Local tests 155 passed including seven new synthetic tests. Two adapter tests skipped for missing external golden environment. Integrity OK, zero foreign-key errors. [All-sports reporting policy](../../engineering-policy.md#model-analysis-reporting--all-sports-and-runs) already present.

## Carryover

No new matching saved titles since 5 AM. Rechecked libfile_9f19703d4d988191ab1d661129f15713 and three CSV hashes against MANIFEST.json. [November 1 prior replay](2026-12-14-ncaabb-prior-rating-reproduction.md) complete, 365 × 8 exact at 1e-9. A7/A12 partial at 157 UTC cutoffs pending original November 8–10 week and eligibility records, timestamped results, 28-day histories, independent builds and quote-linked forecasts. A9-S3 needs 763 event/side pre-tip prices for December 22, 2025–January 10, 2026. M3q–M6k complete for available evidence.

Next, check for those sources. If still blocked, M8a will measure overlap in starting V4 confidence and movement size between the two groups inside each shared week. Report coverage and imbalance by season before estimating any adjusted effect. Preserve M7g as the baseline. No changes to model authorization.

## SHA-256

```
4e8a592ab2fb3f718f0b50fa60a856f36969027d0dc9d430991305de5097ea22  scripts/research/ncaabb/spread_calendar_pairing.py
91b5d458cd93a55c67382d6c3b4412ceda79d34134e87a3ec557b23551bc51c6  scripts/research/ncaabb/test_spread_calendar_pairing.py
a5573ef28a30cffe5a3e8c8068ae1b12631351557f2e669e1bb3e7b0efd9c7e0  docs/research/implementations/2026-12-30-ncaabb-06-effects.csv
```
