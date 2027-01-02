# NCAABB Plan A | December 28 night | December 29, 2026, 6 AM Central close

All nine scheduled slots verified. The manual M6c follow-up counts once outside the nine. No gaps or failed slots identified. [Opening plan](2026-12-28-ncaabb-night-plan.md) recorded at [063bc5c](https://github.com/jbergmann56/sports-betting/commit/063bc5cb80dc8b94721886cc7babddbc8748b44c). Main a49a4a255f3df1a775e8b55cc466081980d8decd unchanged since 5 AM. [Draft PR 78](https://github.com/jbergmann56/sports-betting/pull/78) resumed at fd9af59f6a9dcae0586c13d20dc9a2dc467e72b2. The [previous close](2026-12-28-ncaabb-06-close.md) established the 4,123-game comparison. This night explains that same sample.

## Decision

Weaker alignment with outcomes within weeks explains much of V4's 2023 deterioration. Broader segments reduced probability error mainly where they reduced confidence without changing the predicted side. On those 752 games V4 assigned its preferred side 55.86% on average and only 48.40% covered. Broader estimates still averaged 53.29%. Neither forecast beat 50% on that subgroup or across the complete 2023 sample. Keep NCAABB_V4_PROD_THROUGH2025 frozen and V5 in shadow. No coefficient selection, inversion, refit, release, tier, sizing or wagering change.

## M6k | What changed at close

[Estimates](2026-12-29-ncaabb-06-effects.csv) · [Week omissions](2026-12-29-ncaabb-06-omissions.csv) · [Raw support](2026-12-29-ncaabb-06-support.csv) · [Analysis](../../../scripts/research/ncaabb/spread_equal_confidence.py) · [Tests](../../../scripts/research/ncaabb/test_spread_equal_confidence.py)

Tested the 5 AM hypothesis that lower confidence contributed more to the observed same-side Brier and log loss reduction than higher confidence. Group membership uses forecast pairs only. Exclude crossings, unchanged forecasts and exact ties from the two numerators. Preserve all games in book denominators and weekly outcome means. The table below describes raw games. Confidence means the probability assigned to the preferred side. A move away from 50% raises confidence regardless of home or away side.

| 2023 same-side group | Games | Weeks | Correct | V4 → broader confidence | V4 → broader Brier |
|---|---:|---:|---:|---:|---:|
| Toward 50% | 752 | 9 | 364 (48.40%) | 55.86% → 53.29% | .255130 → .252025 |
| Away from 50% | 771 | 8 | 396 (51.36%) | 53.57% → 54.35% | .252110 → .251982 |

Contributions below are broader minus V4 with original population weights. Negative favors broader. The contrast subtracts the contribution of increased confidence from that of decreased confidence. The reported intervals are paired 95% percentiles.

| Contribution | Brier [95%] | Log loss [95%] | Negative Brier omissions |
|---|---:|---:|---:|
| Fixed toward | −.000887 [−.001729, −.000092] | −.001787 [−.003479, −.000189] | 21/21 |
| Fixed away | −.000026 [−.000135, +.000089] | −.000049 [−.000269, +.000180] | 20/21 |
| Fixed contrast | −.000861 [−.001719, −.000086] | −.001738 [−.003462, −.000180] | 21/21 |
| Bovada toward | −.000994 [−.001662, −.000199] | −.002002 [−.003345, −.000403] | 21/21 |
| Bovada away | −.000048 [−.000127, +.000046] | −.000095 [−.000253, +.000091] | 21/21 |
| Bovada contrast | −.000946 [−.001663, −.000148] | −.001906 [−.003348, −.000302] | 21/21 |

Both direct contrasts pass for both losses. The difference between Bovada and fixed Brier contrasts is −.000084 [−.000330, +.000208]. The overlapping Bovada subset includes 724 toward and 748 away. Omitting January 30–February 5 reversed the small fixed away contribution. Lower confidence accounts for 97.2% of the fixed same-side Brier gain and 89.6% of the overall point gain. Bovada equivalents are 95.4% and 89.0%. These ratios are descriptive, especially as the overall fixed gain interval spans zero.

For probability shift d, outcome y and full group-week mean b, linear change −2d(y−.5) splits into −2d(y−b) within weeks and −2d(b−.5) in weekly means. Add the change in squared deviation from .5 to recover the Brier difference. Weekly means include both mean alignment and between-week covariance. The latter alone was isolated in M6c.

| Fixed contribution | Within weeks | Weekly means | Linear | Squared deviation | Brier |
|---|---:|---:|---:|---:|---:|
| Toward | −.000399 | +.000043 | −.000356 | −.000531 | −.000887 |
| Away | −.000144 | −.000009 | −.000153 | +.000127 | −.000026 |
| Same-side total | −.000543 | +.000034 | −.000509 | −.000404 | −.000913 |

Higher confidence improved the within-week term [−.000252, −.000033], but the added squared deviation offset most of the linear improvement. The direct within-week contrast −.000255 [−.001136, +.000532] is inconclusive. The squared-deviation contrast −.000658 [−.000756, −.000494] follows from movement direction by construction. These are descriptive subgroups with different starting confidence. The loss result cannot establish a causal policy for future games.

## Night reconciliation

| Slot and record | Plan item and verified result |
|---|---|
| 10 PM [f67505a](https://github.com/jbergmann56/sports-betting/blob/f67505a747fb36c5f87ba30e5dfde77a0069453a/docs/research/implementations/2026-12-28-ncaabb-22.md) | M6a. Fixed V4 Brier rose from .248748 to .252883, +.004135 [+.002562, +.005781]. Alignment contributed +.003025 (73.2%) and squared distance +.001110 (26.8%). |
| Same opening | M6b. Alignment exceeded distance by +.001915 [+.000392, +.003627]. Covariance cost exceeded variance change by +.001401 [+.000065, +.002808]. Both held in 42/42 deletions, 24 removing games. |
| Manual [17108a3](https://github.com/jbergmann56/sports-betting/blob/17108a3fc327f680f8c8091304532ff27b70c952/docs/research/implementations/2026-12-28-ncaabb-m6c.md) | M6c. Within-week covariance cost rose +.002429 [+.001075, +.003788], between weeks −.000002 [−.000237, +.000225]. Within-week correlation fell from +.057938 to −.021714. Its 2023 sign alone is uncertain. |
| 11 PM [1935397](https://github.com/jbergmann56/sports-betting/blob/19353977e71618cab61aecdef90e263cfbca13a3/docs/research/implementations/2026-12-28-ncaabb-23.md) | M6d. Within-week decline survived observed shares (+.002153) and Bovada (+.002327). DraftKings alone inconclusive. Direct differences against fixed shares spanned zero. |
| Midnight [f944c1e](https://github.com/jbergmann56/sports-betting/blob/f944c1e3c66d8c39361e7e373aa4752d4b8c01bf/docs/research/implementations/2026-12-29-ncaabb-00.md) | M6e extension. Broader changed 1,950 of 2,465 in 2023 and zero in 2022. Brier change −.000990 [−.002001, +.000183] fixed and −.001117 [−.001918, −.000152] Bovada. Also completed the independent November 1 fixture replay. |
| 1 AM [b531c16](https://github.com/jbergmann56/sports-betting/blob/b531c1686cdbbd79e838b53f6d8d8b53cb7050d9/docs/research/implementations/2026-12-29-ncaabb-01.md) | M6f. Narrower dispersion contributed −.000631 to within-week error. The correlation contribution was inconclusive. |
| 2 AM [78ad808](https://github.com/jbergmann56/sports-betting/blob/78ad80895ab495a67c74ef17b909cc59687101c8/docs/research/implementations/2026-12-29-ncaabb-02.md) | M6g. Halfway V4 Brier .250972 in 2023 beat V4 but lost to .250000. It hurt in 2022. |
| 3 AM [c1a7c50](https://github.com/jbergmann56/sports-betting/blob/c1a7c50646982727d2af3ea31c3d02a12d643c25/docs/research/implementations/2026-12-29-ncaabb-03.md) | M6h. Every positive retained V4 fraction up to one lost to .5 in 2023 and won in 2022 on both losses in the observed samples. |
| 4 AM [4bc12a1](https://github.com/jbergmann56/sports-betting/blob/4bc12a13e17f4c10281e5f724f8f6a64a8080d81/docs/research/implementations/2026-12-29-ncaabb-04.md) | M6i. Broader had the same full-sample result. Halfway .250613 and full .251893 in 2023. Three Bovada deletions reversed the initial slope. |
| 5 AM [fd9af59](https://github.com/jbergmann56/sports-betting/blob/fd9af59f6a9dcae0586c13d20dc9a2dc467e72b2/docs/research/implementations/2026-12-29-ncaabb-05.md) | M6j. Same-side changes contributed 92.2% of the fixed Brier point gain. The 427 switches yielded five fewer correct sides. Another 515 forecasts were unchanged. |
| 6 AM, this record | M6k. Lower-confidence moves contributed more than increases on both losses. No supported ranking for within-week alignment. |

M6a–d complete. M6e–k were recorded before their respective runs. Earlier M3q, M3r–M4f, M5a–c and available M5d.1–9 remain complete. No new independent validation sample. The 73.2% deterioration share and 97.2% improvement share refer to different comparisons.

## Source checks and limitations

Consulted Gambling's [NCAABB bet Modeling](https://chatgpt.com/g/g-p-69f09a5b720c8191bd605c0001167452/c/6ac4fa4c-3c50-83e9-af27-6abbe7ce2a55) and [Clean NCAA Dataset Modeling](https://chatgpt.com/g/g-p-69f09a5b720c8191bd605c0001167452/c/6ac3c75f-3ac0-83e9-8945-7099aac7162d) by title and ID. Partial October excerpts support prioritizing source WEEK and prior SRS through week 7, then current pregame SRS. Full transcripts and every base learner's membership remain unverified. Located NCAABB_DB_Gamble_Excel2.xlsx and used M6c's original CB_Results check. Rechecked NCAABB_INITIAL_MODEL_V1_ANALYSIS.md line 11 and NCAABB_V4_MODEL_REVIEW.md lines 13–15. V1 selected settings in 2022, validated chronologically in 2023–24, fitted through 2024 and reserved 2025. Later inspection makes 2025 retrospective.

The archived V4 Segment_Rule walk-forward predictions use earlier seasons for [court and segment fits](../../../legacy_models/ncaabb_v4/build_matchup_model.py#L60-L101). [V4 rules](../../../legacy_models/ncaabb_v4/ncaabb_matchup.py#L63-L69) use Beta(25,25) smoothing with effective counts, minimum effective n 100 and 20 dates. Broader is a research reconstruction dropping venue and 28-day slope agreement together. No backcast of the through-2025 production refit.

NCAABB_V4_COMPLETE_PACKAGE.zip SHA-256 e02a0a4a128fd6879e549fff292f7f115da28194ae7c3ba0312a429d23a6924c supplied training_cache/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv, training_cache/SPREAD_CORE_OUT_OF_FOLD.csv and NCAABB_V4_WALK_FORWARD_{PREDICTIONS,SCORING}.csv. M6e checked 21,593 predictions. Of 29,008 rebuilt games require D1 safe weeks, earlier results for current SRS, model week above 8, common Monday positions 9–20 and same-time same-book opposing pre-tip nonpush spreads. Only 2022–23 had complete pairs. Exclude 888 and 162 unequal prices respectively from 5,173.

| Dates | Away covers / games | Bovada subset | Inferred week codes | Quote lead seconds |
|---|---:|---:|---:|---:|
| Jan 16–Apr 2, 2022 | 871 / 1,658 | 1,230 | 148 | 120–79,500 |
| Jan 15–Apr 1, 2023 | 1,221 / 2,465 | 2,322 | 2,465 | 21–29,002 |

Fixed weights 544/4,123 DraftKings and 3,579/4,123 other, or Bovada alone. Draw 21 Monday weeks with replacement 10,000 times per year, seed 27052025, independent seasons and shared draws. Require complete support, paired 95% percentile interval excluding zero and unanimous omission signs. All draws supported. Only 12 populated weeks per year. Empty deletions leave estimates unchanged. Repeated teams, limited active weeks, unadjusted exploratory multiplicity, inferred weeks and unverified receipt, publication and build times limit inference. No untouched, prospective, cash, return or Kelly evidence.

## Verification, blockers and next priority

Read back the opening plan and nine preceding reports at linked commits, matching the current branch. Verified 42 preceding checksum entries. All three M6j exports matched byte-for-byte. Both directions reconcile on every draw and omission. Independent masks and weighted weekly loss sums reproduced 72 estimates, intervals and omissions within 1e-12. All three M6k exports repeated identically. Passed 56 cumulative M6 tests including six synthetic confidence tests, 38 NCAABB tests with two pinned-environment skips, six path tests, integrity OK and zero foreign-key errors. From repository root set OPENBLAS_NUM_THREADS=1 and PYTHONPATH=.:legacy_models/ncaabb_v4. Use analyze(Path(package)) and to_csv(index=False) in KEYS order. All close tables describe 2023.

A7 November 1 prior reproduction complete. Verified libfile_9f19703d4d988191ab1d661129f15713, both input hashes and the expected prior digest against fixture MANIFEST.json. Midnight replay matched 365 × 8 at 1e-9, 13 scoring inputs and 35 markets with zero maximum numeric difference. No new matching saved titles since 5 AM. A7/A12 current SRS remains partial at 157 UTC cutoffs pending November 8–10 original weeks, eligibility, timed results, 28-day histories, independent builds and linked pre-tip forecasts and quotes. A9-S3 needs event and side matched pre-tip spreads for 763 decisions December 22, 2025–January 10, 2026.

Next proposed M7a after checking for new evidence. Test whether the same-side confidence contrast recurs separately in 2024 and 2025 on [M5's current-phase games](2026-12-27-ncaabb-22.md). Rebuild comparable 2023 coverage first. Keep the broader rule and movement definitions fixed. Use equal game weights within seasons, paired week draws and omissions. Report this change from equal-price sampling. Missing paired prices preclude price-matched, return or execution claims. Both later seasons are retrospective. Do not tune or promote.

## SHA-256

```
cd8b0d6b864a24c0e983a1e2fbc2d49e60df445c4e928073ba0a70b116975cea  scripts/research/ncaabb/spread_equal_confidence.py
a33c715aca12eed6fe46b93081b81c249e5cfb00b94e10f9ba9aa4298c6954b4  scripts/research/ncaabb/test_spread_equal_confidence.py
24c3842a30a57a3ea9f3d732b4ed8d312716b8672a48005415671c1d94399b5d  docs/research/implementations/2026-12-29-ncaabb-06-effects.csv
bbedaaf11024a7f58c0cb09c1e324d608ede74257ee914315e1e5e923b75496c  docs/research/implementations/2026-12-29-ncaabb-06-omissions.csv
1e967e5986fb7e394b51094084564b967849525cb4fd792b008f8dabf3902891  docs/research/implementations/2026-12-29-ncaabb-06-support.csv
```
