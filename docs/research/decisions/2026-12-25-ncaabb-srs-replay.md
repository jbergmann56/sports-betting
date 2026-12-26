# NCAABB V4 | Prior and replay acceptance evidence | December 25, 2026

Research handoff for NCAABB_V4_PROD_THROUGH2025. Current-season certification remains open. No application or authorization change.

The [main estimator](https://github.com/jbergmann56/sports-betting/blob/b4c8f4f3cf421d2fd503e00eb162a9338ff6c92c/gambling/features/ncaabb_current_srs.py) matches the source reviewed at 22:00, SHA-256 3c1e3f3eb3ffc15e0a9669da0c530049dc9ab4a19a3e736ee0cab14366742053. These findings apply to that implementation. They do not establish which inputs a particular live forecast used.

## Recommendation for the application owner

1. For November 1 fixture compatibility, supply the reconstructed 2025 anchor and center the 2026 solve on the 2025 scoring mean. Preserve the separately reported 2026 mean. Verify exactly 365 IDs and all three ratings within 1e-9 of the frozen CSV. With those inputs the tested solver met the target. Its default zero anchor and 2026 centering missed all 1,095 cells. [Prior comparison](../implementations/2026-12-25-ncaabb-22-anchor.csv) SHA-256 32a8ca07a56310154b1e48f5650c3d5e347a87e92328bea509e50e516d5620cf.
2. Record the intended schedule-day convention and actual feature build time. Preserve timestamped input snapshots or result availability evidence. Retain only eligible prior games whose final scores were known by the declared build cutoff. Require exact event IDs and team counts, invariant to excluded scores and conflicting duplicate order, or explicitly reject conflicting IDs. Compare ratings to an independent solve within 1e-9. Keep unknown availability outside certified coverage. The scheduled-start filter alone cannot reconstruct final status as of a past instant.
3. Verify source week, 28-day histories, pre-tip forecasts and native quotes separately under the [chronology gate](2026-12-14-ncaabb-independent-chronology-gate.md). Do not silently switch to the schedule's calendar field. Neither calendar convention supplies result publication times.

[Cutoff cases](../implementations/2026-12-25-ncaabb-23-cases.csv) SHA-256 8f8634181c227eae1a238279150f32ab9ecd69af7e9a24d7c9e9afcf9b9fe0a1. [Archived dates](../implementations/2026-12-25-ncaabb-23-dates.csv) SHA-256 7e0c04b5e02c6faa0091d1dd4d6e6562078bcad799d91005ade763297ca5693d. [Methods and limits](../implementations/2026-12-25-ncaabb-23.md).
