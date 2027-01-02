# Historical forecast delivery and game-date overlap

Run at 07:04 UTC on December 22, 2026, on PR #80 base f96628cece13b88754468507d75439e6820d1340. Starting from the [quote-time audit](2026-12-22-nhl-forecast-issuance.md), join eligible game IDs to the historical recovery index. The 206 distinct games split 21 / 91 / 94 across the three target seasons. Three games were on October 20–21, 2022. The next eligible game was February 20, 2023.

A Drive filename search for NHL or nhl with creation time before July 2, 2025 returned NHL_DB_Gamble_2021. The earliest [listed workbook revision](2026-12-22-nhl-workbook-revision-markers.md) postdates the three October games. To test the other 203, retrieve each listed revision as text/csv and extract only the third field from rows beginning with two comma-delimited fields followed by an M/D/YYYY date. The maximum parsed game date across the 14 fully screened first-sheet exports was November 27, 2022. No dated row could be joined to the 203 subsequent games.

| Latest parsed game date | Revision IDs |
|---|---|
| November 19 | 27021, 27037, 27064, 27095 |
| November 20 | 27115 |
| November 21 | 27144, 27172 |
| November 25 | 27185, 27193 |
| November 27 | 27311, 27458, 27463, 27468, 27474 |
| Full date scan unavailable on retry (HTTP 429) | 27276, 27451, 27485 |

The first sheet is the scope of this test. Accessible historical mail searches from September 2022 through June 2025 returned zero candidates for NHL plus SegmentChampion, GradientResidual, Day-0, Conditional Count or structural challenger. A separate search for NHL betsheet, NHL bet sheet or NHL segment registry also returned zero. These searches cannot rule out differently named or privately stored forecasts. No private ledger values were exported.

The two December 22 timestamp directories previously found in Drive contained zero visible children and one sync run.log respectively. Neither yielded a new Day-0/V15 forecast pair. All four requested December 21 pairs remain documented in the pregame ledger. No registry or authority change. Validation passed 34 scoped research tests and 10 registry audit tests. Next finish the three rate-limited date scans when available and look for original archived model deliveries outside the first-sheet exports.
