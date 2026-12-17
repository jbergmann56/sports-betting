# A8 opening dates and lagged ratings

December 16, 2026. Main 56f331b, draft PR 78 at 45226bf. Frozen NCAABB_V4_PROD_THROUGH2025. The January comparison had complete lag coverage. This test asks when slopes become available and whether a team missing from an eligible lag graph uses its prior.

## Inputs and replay

Library libfile_9f19703d4d988191ab1d661129f15713, GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip, SHA-256 77d7637777806501e8bf47b62003e7d48864d85bf0a4cd63ee5e23287f2ac46a. Both CSVs verified against tests/golden/fixtures/NCAABB_V4_20261101/MANIFEST.json. Re-executed the rating portion of NCAABB/nov01_v4_inputs/prepare_and_score.py in memory under Python 3.12.16 using the 2021–25 rebuilt master and mbb_schedule_2026.csv. The 5,752 distinct final games with both conference IDs (November 3, 2025 through April 6, 2026) produced all 365 ordered rows. Numeric differences were zero for team_id, rating_season, srs, osrs, def_allowance and league_baseline_per_team. No team or method string mismatch. Exact expected/prior_2026_ratings.csv SHA-256 e1e3cc4dbef8a08b30154e0d68069df1a3ea9966854ecd9808e00889acb16efa. This reconfirms the earlier rating result only.

## Opening-window diagnostic

scripts/research/ncaabb/opening_slope.py SHA-256 1b1725e7fb3b513e3014320f6440103ee2c29cdd023a361f52addacd7812d2ff. Call verify_windows with package and manifest Paths. Used NCAABB/basketball_audit/v4/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv. Fixed the first 42 calendar days of season 2025 before comparison, then extended to four earlier seasons as exploratory checks. Included both sides of every distinct D1 versus D1 game, without price or outcome selection. No quotes used.

At each date solve the weight-five SRS graph from strictly earlier games in that season. Substitute the stored team prior at an absent endpoint. Predict missing slope until date minus 28 days reaches the first D1 game date, then subtract lagged from current SRS. Compare with a zero rating for absent lag teams and with simply leaving them missing. Counts after games are team appearances.

| Window | Games | Early blanks | Absent lag | Rated lag | Zero matches on absent lag |
|---|---:|---:|---:|---:|---:|
| 2020-11-25 to 2021-01-05 |1282|1902|205|457|2|
| 2021-11-09 to 2021-12-20 |1777|2668|139|747|5|
| 2022-11-07 to 2022-12-18 |1852|2746|89|869|0|
| 2023-11-06 to 2023-12-17 |1733|2590|104|772|1|
| 2024-11-04 to 2024-12-15 |1731|2526|133|803|0|

All 16,750 current ratings matched (maximum error 1.07e-14 rounded). All reference dates and missingness matched. All 4,318 available slopes matched within 1e-9 (maximum error 7.55e-15 rounded). Leaving absent lags missing loses 670 values. Zero misses 662. This identifies a compatible reconstruction within the same archive. The repeated teams and shared inputs provide no independent predictive validation or publication-time evidence.

Targeted tests passed 38 with two external environment skips. Frozen audit integrity OK, zero foreign-key errors. Reporting already covered by JOB_SCOPE_RULES.md and engineering-policy.md. No probability, calibration, return or cash inference. A8 remains partial. Next test days 43 through season end across all five seasons, specifically dates where no D1 game was played exactly 28 days earlier. Compare exact calendar cutoff with the last observed game date. Independent 2026–27 event availability and feature timestamps are still required.
