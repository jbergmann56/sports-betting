# Actual regulation completion on archived Grand Salami boards

December 20, 12:19 UTC scheduled run. Open PR #80 base 84359020f690f64f274e29640b80405151a5c3f3. The preceding run recovered general historical hockey rules. This run checks the printed official-time requirement against NHL play-by-play without scoring aggregate winners. The eight regular-season boards contain 84 distinct scheduled games. Two playoff boards were excluded as in the original forecast cohort.

| Board date | Verified / scheduled members |
|---|---:|
| 2023-11-28 | 10 / 10 |
| 2023-12-07 | 13 / 13 |
| 2024-01-11 | 13 / 13 |
| 2024-01-16 | 8 / 8 |
| 2024-10-09 | 5 / 5 |
| 2024-12-12 | 7 / 14 |
| 2024-12-27 | 0 / 8 |
| 2025-01-16 | 0 / 13 |

All 56 retained responses matched the game ID, official slate date and regular-season game type, had normal schedule and final game status, and recorded the third-period end at 20:00. This establishes 60 minutes of regulation for each verified member, exceeding the historical 55-minute general threshold. Five complete boards pass this component. During collection the API returned HTTP 429; 28 member responses remain missing. These are unresolved records, with no finding of shortened play. No target scores or outcomes were tabulated. Completing the clock check does not establish a book settlement or resolve special aggregate tie treatment.

The [member ledger](../reproduction/nhl-2026-12-04/gs_regular_member_completion.csv) contains the exact source URL, retrieval time and SHA-256 for each retained NHL response. Private source directory Gambling outputs/NHL_GS_MEMBER_COMPLETION_20261220_1219 stores each game JSON and a per-response UTC timestamp. For reproduction, join regular book event IDs from grand_salami_archived_total_line_comparison.csv to scheduled_game_ids in grand_salami_archived_slate_scope.csv at the stated base. Require SCHEDULE_AND_COUPON_AGREE. For each retained play-by-play file, verify its hash, game metadata, final state (OFF or FINAL), schedule state OK, and a plays entry with typeDescKey period-end, periodDescriptor.number 3, timeInPeriod 20:00. Count distinct members; keep missing responses unresolved. Next resume the remaining 28 after the rate limit clears and append a new ledger version. No model fitting, baseline comparison, statistical interval, tier test or authority change in this source audit. All 30 scoped research tests passed. Previously documented wider-suite exceptions remain open.
