# NCAABB November 1 source package recovered — 2026-12-14

A7 source discovery checkpoint. The exact external package named by `tests/golden/fixtures/NCAABB_V4_20261101/MANIFEST.json` was found in the owner's saved files: `GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip` (Library ID `libfile_9f19703d4d988191ab1d661129f15713`). Its 18,786,561 bytes have SHA-256 `77d7637777806501e8bf47b62003e7d48864d85bf0a4cd63ee5e23287f2ac46a`, matching the fixture manifest.

Read-only inspection of ZIP members confirmed all three directly relevant members match the manifest exactly:

| ZIP member beneath `GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112/NCAABB/` | Bytes | SHA-256 |
|---|---:|---|
| `basketball_audit/v4/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv` | 51,585,899 | `9d2e77c0ebf2815c3a2b073f1959e1d5372b043e47c36c0b5793d111100bf179` |
| `nov01_v4_inputs/mbb_schedule_2026.csv` | 29,557,108 | `4d3a8671fe8cfd2c4d4c2faaff4d70460afc4b55880e89d3d9bb8a4797639ac6` |
| `nov01_v4_inputs/prior_2026_ratings.csv` | 61,041 | `e1e3cc4dbef8a08b30154e0d68069df1a3ea9966854ecd9808e00889acb16efa` |

The first CSV also exists separately in saved files (`libfile_8f51fcca445081919fdb146485f9a54e`) with matching SHA-256 and size. The schedule and prior ratings are present within the package. This resolves the **source-location and hash** blocker for the November 1 prior-rating replay. It does not itself certify independent reproduction or current-season SRS for November 8–10. No private source bytes, user-observation flags or account data are committed.

Next: run the manifest's original offline rebuild with pinned environment on a copy, compare all 365 rows and columns with tolerance 1e-9, document actual results. Inspect the archived inputs for original week and feature cutoffs separately; do not generalize November 1 prior ratings to A7/A8 current-season certification.
