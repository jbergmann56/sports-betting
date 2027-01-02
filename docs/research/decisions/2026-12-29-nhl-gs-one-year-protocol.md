# Does the V13 margin pattern persist with one prior season?

December 29, 2026 · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting at b6e60d7d8c7ce151bca5fc78e59063520cbca13c. Fixed before computing any one-season predictions. The 2024–25 V13 results, including the four handicap comparisons, are known. The earlier season informed that fit. This tests historical stability on previously examined data. It does not create an independent holdout.

## Version and inputs

Use a separate research candidate NHL-GS-MARGIN-1Y-v1. One prior regular season only, unchanged [V13](2026-12-29-nhl-gs-margin-protocol.md) five away-probability bins, 100 pooled pseudo-observations per bin, home margin axis, independent convolution, official outcome and historical ML selection. Use a separate pooled baseline estimated on that same preceding season. No fitted change to the original V13 or original roles. Reproduce the two-season method against the [four fixed thresholds](2026-12-29-nhl-gs-handicap-protocol.md) as a positive control. No outcome from a target season enters its fitting.

| Preceding season | Eligible training games | Target | Complete dates | Target games |
|---|---:|---|---:|---:|
| 2022–23 | 1,311 | 2023–24 | 181 | 1,300 |
| 2023–24 | 1,310 | 2024–25 | 178 | 1,312 |

Complete dates require every official regular game to have both ML prices in the pinned source. Exclude all twelve games across January 18 and March 29, 2024 from evaluation because of two missing pairs. Retain every eligible training game from those dates in the subsequent fit. Preserve the source clock flag on 2022020949. Verify exact identities, season cuts and full slates. Recheck all probabilities by a second convolution method. Keep source and forecast timing limitations visible.

## Scores and inference

One observation per date, equally weighted. Compare (1) ranked probability score for the entire margin distribution, (2) average Brier score over the four fixed home cover thresholds +1.5, −0.5, −4.5 and −7.5 and (3) conditional home log loss on decisive dates. Report ties, counts and per-threshold mean forecasts and observed rates for each season descriptively. No tuning, threshold selection or subgroup discovery.

Compare one-season candidate minus one-season pooled separately for each season. Compare the candidate minus the original two-season V13 only on 2024–25. Apply one Holm family to all nine two-sided tests. Use calendar weeks starting Monday, centered paired cluster sums, G/(G−1) correction, t intervals with G−1 degrees of freedom and leave-one-week-out ranges for each comparison. Withhold tests under 12 weeks, zero variance or unsupported finite losses, counting them as p=1 for adjustment. No pooling the two season tests. Reusing prior evaluation dates makes this a diagnostic only. No cash, authorized probability, sizing, segment or operational changes.
