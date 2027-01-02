# NCAABB Plan A | December 30 night, closing December 31, 2026 at 6 AM Central

[Opening plan](2026-12-30-ncaabb-night-plan.md) · [5 AM specification](2026-12-31-ncaabb-05.md) at b055b18d55952b1d3e3918a6eb0e2d982a9a52e9 · [draft PR 78](https://github.com/jbergmann56/sports-betting/pull/78) · main a49a4a255f3df1a775e8b55cc466081980d8decd

## M8i | Recorded before analysis

Test whether the positive 2025 contrast survives removing one active week and one forecast profile together. Keep M8g coefficients and denominator unchanged. Subtract both contributions, add back their intersection and compare with direct complementary sums to 1e-12 for all ten weeks × seven direction-specific profiles on both losses. Report every reversal and the January 13 × 449-game case. Use the existing 10,000 paired calendar draws for descriptive pointwise limits. This is an influence check only. No selection of an exclusion rule or change in authorization.

## New result | M8i complete

**One of 70 joint removals reversed both estimates.** The week beginning January 13, 2025 (235 games) and the confidence-increase profile with 449 games shared 57 games. The union removed 627 distinct games (31.7%), leaving 1,350. The profile starts 0.876129248 percentage points from 50% and moves 0.554929915 points farther away. The result is sensitive to concentration. Neither direction has a reliable advantage.

[All combinations](2026-12-31-ncaabb-06-joint.csv) · [Calculation](../../../scripts/research/ncaabb/spread_calendar_joint.py) · [Synthetic tests](../../../scripts/research/ncaabb/test_spread_calendar_joint.py)

| Removed | Remaining games | Brier contrast [95%] | Natural log contrast [95%] |
|---|---:|---:|---:|
| None, M7g | 1,977 | +.000385 [−.000238, +.001186] | +.000771 [−.000478, +.002375] |
| January 13 week, M8h | 1,742 | +.000057 [−.000309, +.000396] | +.000113 [−.000619, +.000792] |
| Increase profile, M8h | 1,528 | +.000144 [−.000278, +.000678] | +.000287 [−.000558, +.001358] |
| Both, M8i | 1,350 | −.000055 [−.000309, +.000203] | −.000112 [−.000619, +.000406] |

Loss change is broader reconstruction minus archived V4 Segment_Rule. Contrast is reductions minus increases, so positive favors increases relatively. Broader drops venue and 28-day slope agreement in memory. For weekly counts T reductions and A increases, multiply game loss changes by A/(T+A) for reductions and −T/(T+A) for increases. Divide by the original sum of TA/(T+A), 441.168788. Each draw keeps its own full denominator. Keep direction and nine-decimal starting distance and movement as profile keys.

In millionths of loss, the Brier calculation is 385.333 − 328.469 − 241.571 + 129.291 = −55.416. Log loss gives 770.821 − 657.722 − 483.402 + 258.722 = −111.581 (rounded terms). The changes from baseline were −.000441 and −.000882. These are remaining contributions at fixed weights. They do not estimate a refitted model or a renormalized comparison among survivors.

Used 10,000 paired draws of 21 Monday weeks, seed 27052025 advancing from 2022. Ten weeks contributed. All 69 other combinations retained positive estimates. For each loss 66 of 70 pointwise intervals spanned zero. Four were positive on both scores, removing January 27 with the 430- or 118-game reduction profile, or February 24 with the 118- or 549-game reduction profile. No negative interval excluded zero. These correlated diagnostic comparisons lack multiplicity adjustment. The single reversal, the four positive intervals and the fraction of positive signs cannot justify selecting a rule. The original two-score interval and omission criteria remain unmet.

## Population and training evidence

[Screening](2026-12-27-ncaabb-22-coverage.csv) requires D1 opponents, earlier results, safe inferred Week 8+ and opposing pre-tip spreads. Remove pushes, opening week and other prior-rating games in order. Exclude unchanged forecasts, ties, switches and weeks without both directions. Calendar blocks differ from inferred model weeks. Quote leads describe the parent sets.

| Year | Screened less exclusions | Lead seconds | Shared dates | Reductions / increases |
|---|---|---|---|---|
| 2023 | 5515 − 112 − 273 − 2158 = 2972 | 21–29002 | Jan 8–Mar 5 | 925 / 929 |
| 2024 | 5486 − 94 − 311 − 2032 = 3049 | 81–14782 | Jan 7–Mar 16 | 1551 / 467 |
| 2025 | 5655 − 83 − 295 − 2321 = 2956 | 201–65062 | Jan 12–Mar 16 | 1294 / 683 |

The 5,849 same-side changes are a subset of 8,977 eligible games. M8i reuses only the 1,977 games from 2025. No cross-week pairs enter loss comparisons.

[NCAABB bet Modeling](https://chatgpt.com/g/g-p-69f09a5b720c8191bd605c0001167452/c/6ac4fa4c-3c50-83e9-af27-6abbe7ce2a55) and [Clean NCAA Dataset Modeling](https://chatgpt.com/g/g-p-69f09a5b720c8191bd605c0001167452/c/6ac3c75f-3ac0-83e9-8945-7099aac7162d) searches at close returned file evidence and prior summaries only. Earlier excerpts and [M6c](2026-12-28-ncaabb-m6c.md) trace NCAABB_DB_Gamble_Excel2.xlsx, CB_Results and the Week 8 transition from prior to reconstructed current SRS. Rechecked NCAABB_INITIAL_MODEL_V1_ANALYSIS.md line 11 and NCAABB_V4_MODEL_REVIEW.md lines 13–15. V1 selected settings on 2022 and validated chronologically in 2023–24, fitting through 2024 with 2025 reserved. V4 subsequently inspected 2025. The production refit through 2025 is separate from the frozen historical evaluation. Full transcripts, exact learner membership, original week labels and intraday availability remain incomplete. 22,481 master week codes were inferred and seven conflicts excluded. Retrospective evidence only.

Checked NCAABB_V4_COMPLETE_PACKAGE.zip libfile_a9f877c956448191bfbfdf9cfe17724b SHA-256 e02a0a4a128fd6879e549fff292f7f115da28194ae7c3ba0312a429d23a6924c. [Reconstruction](../../../scripts/research/ncaabb/spread_coarser.py) uses training_cache/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv (29,008), training_cache/SPREAD_CORE_OUT_OF_FOLD.csv (22,697) and NCAABB_V4_WALK_FORWARD_SCORING.csv (21,593 spread checks). Segment_Rule uses earlier-season fits, with venue and 28-day slope agreement removed in memory for the broader variant.

## Validation

Verified all 42 preceding hashes. Run analyze() from scripts/research/ncaabb/spread_calendar_joint.py at repository root and export without index. Independently reconstructed the original game records with spread_calendar_cell_loss.cohort, then masked each union directly and summed the remaining signed rows. All 140 score rows matched counts, intersections, estimates and interval bounds at 1e-12. Direct complementary sums agreed in every draw. Of 212 calendar, equal-weight, NCAABB and path tests, 210 passed including six synthetic M8i tests. Two external adapter tests skipped for missing GOLDEN_EXTERNAL_DIR and pinned environment. Audit integrity OK, zero foreign-key errors. [Reporting policy](../../engineering-policy.md#model-analysis-reporting--all-sports-and-runs) already in force.

## Overnight summary

All nine scheduled checkpoints accounted for, no gaps or failed slots. Eight earlier completions matched Git history. The December 28 manual work belongs only to that earlier close.

| Slot | Work and outcome |
|---|---|
| [10 PM M8a](2026-12-30-ncaabb-22.md) | Only 2025 supplied half-point joint matches. Maximum 449 disjoint pairs. |
| [11 PM M8b](2026-12-30-ncaabb-23.md) | Half-point bins retained 691 reductions and 449 increases. Every reduction moved farther than every increase. |
| [Midnight M8c](2026-12-31-ncaabb-00.md) | Restricted Brier +.000502, log +.001004. Neither interval excluded zero. |
| [1 AM M8d](2026-12-31-ncaabb-01.md) | Six grids yielded only 998 or 1,140 games or no support. Narrow estimates +.000443 and +.000886. |
| [2 AM M8e](2026-12-31-ncaabb-02.md) | Coverage complete. No 2024 joint match among 77,784 within-week pairs at one point. Restricted season difference unavailable. |
| [3 AM M8f](2026-12-31-ncaabb-03.md) | No match across 646,533 further different-week pairs. Minimum joint distance 1.091279 points. |
| [4 AM M8g](2026-12-31-ncaabb-04.md) | All three disjoint groups contributed positively. Recomputing direction and weekly weights outweighed the contribution removed. Subsequent cell weighting added zero. |
| [5 AM M8h](2026-12-31-ncaabb-05.md) | No single reversal. January 13 contributed 85.2% of the Brier contrast, one overlapping profile 62.7%. |
| 6 AM M8i | Only their joint removal reversed both estimates. Both intervals span zero. |

M8f–h were specified at 2 AM and M8i at 5 AM. Available M3q–M7i work stands. No new calibration, untouched evaluation, prospective, executable ROI, sizing or cash estimates. Keep NCAABB_V4_PROD_THROUGH2025 frozen and V5 in shadow.

A7 prior replay complete. Rechecked libfile_9f19703d4d988191ab1d661129f15713, both manifest inputs and prior CSV bytes. [Prior replay](2026-12-14-ncaabb-prior-rating-reproduction.md) matched 365 × 8 with zero maximum error at 1e-9. No new saved files since 5 AM. A7/A12 partial at 157 UTC cutoffs pending original November 8–10 eligibility, weeks, publication times, 28-day history, independent build times and quote-linked forecasts. A9-S3 needs 763 event/side pre-tip prices for December 22, 2025–January 10, 2026. Paired executable 2024–25 prices remain unverified.

Next check for new original evidence first. If still blocked, proposed M9a tests movement size directly on the existing within-week sample. Decompose the Brier change exactly into twice the original forecast residual times the signed probability change plus the squared change. Reconcile to M7g by season, direction and paired draw before interpreting the relative effects of movement size and outcome alignment. No new cutoffs or tuning.

## SHA-256

```
9cb9dfda297077a1e616a9e514e6ab68d9ba0be1dad1a58dc38807ccad49d503  scripts/research/ncaabb/spread_calendar_joint.py
ed9856fe5b9d810ffae486c73f4604f5c3b86d9d6f9fc9059a121f250f46860d  scripts/research/ncaabb/test_spread_calendar_joint.py
d74cf9da4d437c5267f7c2952ed9b2b4ead2a21a4909f7727632665ebbefb4eb  docs/research/implementations/2026-12-31-ncaabb-06-joint.csv
```
