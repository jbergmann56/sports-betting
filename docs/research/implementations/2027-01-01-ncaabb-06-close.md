# NCAABB Plan A | December 31, 2026 night | January 1, 2027 at 6 AM Central

[Opening plan](2026-12-31-ncaabb-night-plan.md) · [5 AM M9h](2027-01-01-ncaabb-05.md) at 0af6b6cf248340e625b56665fbcc768e6df8767d · [Draft PR 78](https://github.com/jbergmann56/sports-betting/pull/78) · main a49a4a255f3df1a775e8b55cc466081980d8decd

## Closing design recorded before calculation

Independently verify M9a–h from the weekly aggregates, including paired draws, component identities, informative omissions and M8i overlap. Preserve the planned tolerance of 1e-12, season weights and original draws.

**Additional simulation precision check.** The 2023 adjusted comparison was borderline in [M7i](2026-12-30-ncaabb-06-close.md). For both losses and both baselines, enumerate all active-week multiplicities under the original independent 21-position resampling law. Collapse inactive positions, track zero-support probability separately and bound the probability that the 2025 minus earlier total is nonpositive. Bin scores at 1e-7 and count equal and adjacent bins as ambiguous. Report conditional bounds and worst-case bounds allowing unsupported draws either sign. Require upper bounds below 1.25% for both losses to call an adjusted positive shift stable to simulation. Lower bounds above 1.25% indicate failure of adjusted exclusion. Preserve M9e estimates and intervals as recorded. This is a retrospective precision diagnostic, with no new games, thresholds for model use or claims about causality.

## Closing result

The relative benefit of moving spread probabilities toward 50% weakened in 2025 against both earlier years. The [M9e](2027-01-01-ncaabb-02.md) increase in the linear term exceeded the signed remaining change on both losses. The starting-confidence contribution shifted reliably. Outcomes had the larger 2024–25 point contribution but the direct comparison is uncertain. The 2025 contrast by itself still spans zero. Keep NCAABB_V4_PROD_THROUGH2025 frozen and V5 in shadow.

### New precision result

[Bounds CSV](2027-01-01-ncaabb-06-tails.csv) · [Enumeration](../../../scripts/research/ncaabb/spread_calendar_enumeration.py) · [Synthetic tests](../../../scripts/research/ncaabb/test_spread_calendar_enumeration.py) · [Independent checks](../../../scripts/research/ncaabb/test_spread_calendar_m9_close.py)

| 2025 minus | Score | Shift [original adjusted interval] | M9e nonpositive | M7i all pairings | Enumerated range including unsupported mass |
|---|---|---:|---:|---:|---:|
| 2024 | Brier | +.001442 [.00022510, .002730] | 0.3400% | 0.4188% | 0.37725–0.37801% |
| 2024 | Log | +.002888 [.00045070, .005468] | 0.3400% | 0.4197% | 0.37827–0.37873% |
| 2023 | Brier | +.003189 [.00000234, .006507] | 1.2500% | 1.2371% | 1.19406–1.19559% |
| 2023 | Log | +.006423 [.00002120, .013090] | 1.2400% | 1.2225% | 1.18015–1.18137% |

Ranges rounded outward. These are bootstrap frequencies, not p-values. The uncertain effect of finite simulation on the 2023 cutoff is now resolved under this resampling law. Even the 2023 Brier upper bound is below 1.25% by at least 0.0544 percentage points. This says nothing about independence of successive weeks, repeated teams or generalization to new seasons.

For each season draw 21 times from 21 Monday positions with replacement. Collapse empty positions into one category of probability (21−k)/21 for k active weeks. Each active week retains probability 1/21. For counts c and empty count e, weight each vector by 21! × (21−k)^e divided by (21^21 × e! × product of c factorials). Excluding all-empty vectors leaves 14,307,149, 129,024,479 and 44,352,164 vectors for 2023, 2024 and 2025. Compute weighted histograms of season contrasts. Sum the later cumulative probability through two bins below each earlier bin for the lower bound and through one bin above for the upper bound. Allow 1e-10 numerical slack and assign unsupported probability to either side. Pairwise zero-support mass is 0.000144% versus 2024 and 0.000914% versus 2023. Halving bin width gave nested bounds for all four comparisons. No new independent observations.

### Baseline and seasonal results

Compare broader minus archived V4 Segment_Rule error. Subtract the change among increases from the change among reductions within the same week. Negative favors reductions relatively. A positive shift means this advantage weakened. With T reductions and A increases use normalized weekly weights proportional to TA/(T+A). For archived probability p, shift d and binary cover y, Brier change equals 2(p−y)d + d². Natural log loss uses (p−y)d/[p(1−p)] and its exact remainder. Split the Brier linear term into 2(p−.5)d and (1−2y)d.

| Season | Brier [95%] | Log loss [95%] |
|---|---:|---:|
| 2023 | −.002804 [−.005584, −.000144] | −.005652 [−.011237, −.000308] |
| 2024 | −.001057 [−.001883, −.000222] | −.002117 [−.003771, −.000444] |
| 2025 | +.000385 [−.000238, .001186] | +.000771 [−.000478, .002375] |

The original 10,000 paired draws share calendar positions across terms and scores within each season, independently across seasons, seed 27052025 advancing from 2022. Adjusted 97.5% intervals apply Bonferroni over two baselines per term. Multiple exploratory terms, previously inspected outcomes and unmatched movement profiles limit interpretation.

## Overnight summary

December 31 at 10 PM through January 1 at 6 AM Central. All nine slots accounted for. The separate opening plan commit adds no slot. No missing or failed slot. At 5 AM a local missing-column error was corrected before export and both outputs regenerated identically.

| Slot and evidence | Completed result |
|---|---|
| [10 PM M9a](2026-12-31-ncaabb-22.md) | Brier linear change +.001517 vs 2024, squared movement −.000075. |
| [11 PM M9b](2026-12-31-ncaabb-23.md) | Log linear +.003041, remainder −.000153. |
| [Midnight M9c](2027-01-01-ncaabb-00.md) | Starting confidence +.000418 and outcomes +.001099 explain the Brier linear shift. |
| [1 AM M9d](2027-01-01-ncaabb-01.md) | Weekly means +.000719 and covariance +.000380 comprise the outcome shift. |
| [2 AM M9e](2027-01-01-ncaabb-02.md) | Signed linear minus remaining shifts +.001592 Brier and +.003193 log vs 2024. Adjusted intervals exclude zero against both years. |
| [3 AM M9f](2027-01-01-ncaabb-03.md) | Starting term intervals [.000391, .000446] vs 2024 and [.002633, .003175] vs 2023 exclude zero. Exploratory outcome minus start vs 2024 +.000681 [−.000541, .001965]. |
| [4 AM M9g](2027-01-01-ncaabb-04.md) | No single week reversed either total shift. Largest Brier reductions 22.23% vs 2024 and 34.20% vs 2023. Covariance vs 2023 reversed twice. |
| [5 AM M9h](2027-01-01-ncaabb-05.md) | In 2025 the January 13 week and the increase profile removed 235 + 449 − 57 = 627 games. Outcomes +.000558 and other terms −.000117 contributed +.000441. The remaining 1,350 contributed −.000055 Brier and −.000112 log with both intervals spanning zero. |
| [6 AM verification](2027-01-01-ncaabb-06-tails.csv) | Independent aggregate reconciliation passed. Additional enumeration placed all four upper bounds below 1.25%. |

M9h retained the original denominator of 441.168788. The 449-game profile started 0.876129248 percentage points from 50% and moved 0.554929915 points farther away. This was the only reversal among 70 previously examined combinations. Either January 27 or February 24 removal reversed both signs again. Allocation of outcome covariance to individual games affected whether its interval excluded zero. No exclusion rule follows.

### Data and chronology

[Screening](2026-12-27-ncaabb-22-coverage.csv) requires D1 opponents, earlier results, safe inferred Week 8+ and opposing pre-tip spreads. Remove pushes, opening week and other prior-rating games in order. Exclude unchanged forecasts, ties, switches and weeks without both directions. Calendar blocks differ from inferred model weeks. Quote leads describe the parent sets.

| Year | Screened less exclusions | Lead seconds | Shared dates | Reductions / increases |
|---|---|---|---|---|
| 2023 | 5515 − 112 − 273 − 2158 = 2972 | 21–29002 | Jan 8–Mar 5 | 925 / 929 |
| 2024 | 5486 − 94 − 311 − 2032 = 3049 | 81–14782 | Jan 7–Mar 16 | 1551 / 467 |
| 2025 | 5655 − 83 − 295 − 2321 = 2956 | 201–65062 | Jan 12–Mar 16 | 1294 / 683 |

The 5,849 same-side changes are a subset of 8,977 eligible games. M9a–g use all three seasons, with 9, 11 and 10 contributing weeks respectively. No cross-week pairs enter loss comparisons.

Rebuilt from NCAABB_V4_COMPLETE_PACKAGE.zip (libfile_a9f877c956448191bfbfdf9cfe17724b, SHA-256 e02a0a4a128fd6879e549fff292f7f115da28194ae7c3ba0312a429d23a6924c). The [reconstruction](../../../scripts/research/ncaabb/spread_coarser.py) uses training_cache/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv (29,008 rows), SPREAD_CORE_OUT_OF_FOLD.csv (22,697), earlier-season court and segment estimates and V4 walk-forward prediction and scoring ledgers (21,593 spread checks). Broader segmentation drops venue and 28-day slope agreement from historical Segment_Rule. No refitting of the production release.

Searches for [NCAABB bet Modeling](https://chatgpt.com/g/g-p-69f09a5b720c8191bd605c0001167452/c/6ac4fa4c-3c50-83e9-af27-6abbe7ce2a55) and [Clean NCAA Dataset Modeling](https://chatgpt.com/g/g-p-69f09a5b720c8191bd605c0001167452/c/6ac3c75f-3ac0-83e9-8945-7099aac7162d) recovered the October 5 CB_Results cleanup and missing 2025 reconstruction request plus October 6 Week 8, postseason and control rules. Prior checkpoints document the original cleanup request. Proposed challenger designs do not establish execution. [M6c](2026-12-28-ncaabb-m6c.md) checked original NCAABB_DB_Gamble_Excel2.xlsx. Observed week takes precedence. Weeks below 8 use priors, 8–90 reconstructed pregame SRS, above 90 postseason. Rechecked NCAABB_INITIAL_MODEL_V1_ANALYSIS.md line 11 and NCAABB_V4_MODEL_REVIEW.md lines 13–15. V1 used 2022 tuning and 2023–24 chronological validation, fit through 2024 and reserved 2025. V4 later inspected 2025, with separate through-2025 refit. The 22,481 inferred week codes and seven excluded conflicts limit provenance. Complete original chats, exact learner membership, original publication times and paired executable 2024–25 prices remain unverified. Historical comparisons are retrospective. No new calibration, untouched, prospective, return, Kelly or actual cash results.

### Verification, gaps and next priority

All 36 earlier hashes and the prior nine commits' GitHub checks matched or passed. The archive reconstruction independently reproduced the weekly counts and directional terms. Direct indexing verified the M9a–d identities and intervals, 28 distinct seasonal contrasts, 560 informative omission rows and all 104 M9h estimates using 336 weekly rows. These are overlapping checks. The synthetic enumeration tests include a comparison with every ordered draw of a five-position example. The bounds CSV regenerated identically.

Use PYTHONPATH=.:legacy_models/ncaabb_v4:scripts/research/ncaabb and OPENBLAS_NUM_THREADS=1 at repository root. Call analyze() in spread_calendar_enumeration and export without index. Ran python -m unittest scripts/research/ncaabb/test_spread_{equal,calendar}*.py tests/test_ncaabb*.py tests/test_research_path_guard.py. 268 passed, including five new synthetic tests and three aggregate checks. Two external adapter tests skipped for absent GOLDEN_EXTERNAL_DIR and pinned environment. python -B -m gambling audit returned integrity OK with zero foreign-key errors. [Standing reporting requirements](../../engineering-policy.md#model-analysis-reporting--all-sports-and-runs) are already in place.

No new saved files since 5 AM. [November 1 replay](2026-12-14-ncaabb-prior-rating-reproduction.md) complete for 365 × 8 with maximum difference 0 at 1e-9. Verified the exact libfile_9f19703d4d988191ab1d661129f15713 package, two CSV hashes, prior bytes, four scorer pins and V4 archive hash. A7/A12 partial at 157 UTC cutoffs, pending November 8–10 eligibility, weeks, publication times, 28-day histories, independent builds and quote-linked forecasts. A9-S3 needs 763 event/side pre-tip prices for December 22, 2025–January 10, 2026. M3q–M8i complete for available data. No matched 2024 sample for M8e. Keep NCAABB_V4_PROD_THROUGH2025 frozen and V5 in shadow.

Recheck original source evidence first. If the timing and price gaps persist, proposed M10a tests whether dependence between neighboring weeks affects the adjusted comparisons. Record the two-week block design and handling of boundary and empty weeks before running, retaining both scores and the same cohort. No change to calibration, sizing or authorization.

## SHA-256

```
e916c8770e75660e52040c8466e15bf684a84a24ed5decd28d064b5784abfceb  scripts/research/ncaabb/spread_calendar_enumeration.py
ff2f391bd7f0a30dc794bc817efa3dc21938fc2d8b1937d1dcf621706bb0d027  scripts/research/ncaabb/test_spread_calendar_enumeration.py
411860733d09bfed4a97efe02c83b954b63300f6979aa0f7bd22e2604e942e68  scripts/research/ncaabb/test_spread_calendar_m9_close.py
b65d7109da5ddfd3e254c2c57542b7df2c87d5650478830e40378ecd454e4623  docs/research/implementations/2027-01-01-ncaabb-06-tails.csv
```
