# A7 November 8–10 result coverage and recorded clocks

December 17, 2026. Main 56f331b and draft PR 78 at aa3fc2e. Test whether the archived finals could account for all team histories on the three fixed boards, and whether the recorded clocks support pre-tip use. The history requirement fails even under generous eligibility.

## Sources and repeat checks

Rechecked Library libfile_9f19703d4d988191ab1d661129f15713, GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip and both CSVs against tests/golden/fixtures/NCAABB_V4_20261101/MANIFEST.json. The NCAABB_V4_PROD_THROUGH2025 rating stage in prepare_and_score.py on Python 3.12.16 reproduced 365 rows and eight columns from 5,752 final games with both conference IDs, November 3, 2025 to April 6, 2026. Maximum error zero on all six numeric columns at 1e-9, no text mismatches. Byte-identical prior SHA-256 e1e3cc4dbef8a08b30154e0d68069df1a3ea9966854ecd9808e00889acb16efa. See [prior carry-forward](2026-12-15-ncaabb-prior-carry-forward.md) for the archived prior equality on all 636 rating cells.

Use scripts/research/ncaabb/result_coverage.py (SHA-256 8aaf11cbb65ce99547e265e8f48749e445186708b8a724347174a181032ac105) audit(path) and audit(path, prior_path) with the rolling ZIP and golden prior CSV. Immutable pins from paired_ml_projection.py:

- data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip a6ab7b0a36a0bedf6c55a769396034208b1fc98fe83edf4e6ced00b81effa9e1
- GAMBLING_ROLLING_SCORING_HISTORY.sqlite 55e8774b2c286df6d9f80c12b6afd81b2960ae8d37a63366df666a4868773577
- exports/official_game_results.csv a8819e6357e75ad34f2c035535ad6c461d6aa48c06cb7485b62d788db5ea721c

## Recorded sequence

All board events including missing markets. Each row identifies NCAABB_YYYYMMDD_HHMMSSZ_UPDATE by quote second. Times UTC, truncated to milliseconds for display. Comparisons used original precision.

| November | Events | Games count observed | Quote | Run complete | First scheduled tip | V4 / V5 rows |
|---|---:|---|---|---|---|---:|
| 8 |16|13:38:13.972|13:38:17.867|13:43:32.167|17:00|48 / 92|
| 9 |34|20:37:03.665|20:37:07.884|20:38:15.488|23:00|199 / 194|
| 10 |56|13:26:04.323|13:26:10.941|13:26:57.547|23:00|331 / 326|

All 636 quote rows and 1,190 scores agreed with their event quote timestamps. All events had scores. NCAABB_V4_THROUGH2025 and NCAABB_V5_PROSPECTIVE_SHADOW recorded run completion only. No score had model_probability_asof_utc. The count observation is not an SRS build timestamp. Native quote timestamps remain independently unverified.

## Coverage bound

155 distinct NCAABB finals, 36/50/69 by date, November 8/9/10. Require an earlier game date and observed_utc strictly before games_count_observed_utc. Count each team ID in either orientation. For each board side, cap the available count at its saved games_before. Sum over appearances, not unique games. Allowing all finals overstates possible D1 regular-season coverage. As a sensitivity require both IDs in the 365-team prior, an imperfect proxy for eligibility.

| Date | Available finals all / proxy | Saved appearances | Covered at most all / proxy | Positive sides short all / proxy |
|---|---:|---:|---:|---:|
| Nov 8 |0 / 0|39|0 / 0|30 / 30|
| Nov 9 |36 / 29|112|2 / 1|66 / 67|
| Nov 10 |86 / 63|205|10 / 10|110 / 110|

At most 12/356 (3.37%) covered, or 11/356 (3.09%) with the proxy. Of 212 sides, 207 have positive counts. One zero-count side has an earlier final under permissive eligibility and none under the proxy. These are archive limitations, not evidence that saved counts were wrong. The export omits dates before November 8. The graph also needs games involving teams absent from these boards. No partial graph was passed off as current SRS.

Both coverage regressions passed. Targeted suite 38 passed with two external environment skips. Frozen audit integrity OK and zero foreign-key errors. No new predictive, out-of-sample, prospective, cash or sizing metrics. Next inspect the earlier November 7 count-correction batches for source manifests, dated inputs and team-count agreement. Independent certification still needs the season-opening D1 schedule, final availability, exact build times and a distinct current rating snapshot. Frozen roles unchanged.
