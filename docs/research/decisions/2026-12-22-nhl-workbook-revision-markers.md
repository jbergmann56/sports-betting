# Historical NHL workbook revision marker audit

PR #80 base e6bb76e131dd9b151b925f8c091a44a878b5fcc4. Relisting NHL_DB_Gamble_2021 returned 17 revision IDs, including three earlier November 20 revisions absent from the [previous listing](2026-12-22-nhl-drive-revision-leads.md). The earliest now visible is 02:04 UTC. These are observed provider listings, not proof that the entire revision history is accessible.

Fetch each listed revision with exportMimeType text/csv. For each successfully screened export, confirm the returned revision ID, check the first-sheet header starts Year,WEEK,Date, and search the returned text case-insensitively for PL_EARLY_COMPOSITE, OU_LATE_OVER_CONSENSUS, SEGMENT_ROUTER and literal v0.1. Character counts describe returned text rather than original workbook bytes. No private rows or account values were copied into the repository.

| Revision ID | Provider revision UTC | Export characters | Marker matches |
|---|---|---:|---|
| 27021 | 2022-11-20 02:04 | 491121 | 0 |
| 27037 | 2022-11-20 02:37 | 491219 | 0 |
| 27064 | 2022-11-20 03:40 | 491346 | 0 |
| 27095 | 2022-11-20 14:40 | 491511 | 0 |
| 27115 | 2022-11-20 15:51 | 491855 | 0 |
| 27144 | 2022-11-20 22:10 | 493197 | 0 |
| 27172 | 2022-11-21 01:55 | 507654 | 0 |
| 27185 | 2022-11-25 16:53 | 508802 | 0 |
| 27193 | 2022-11-25 17:37 | Unavailable | Unverified (HTTP 429 on retry) |
| 27276 | 2022-11-25 18:38 | 503767 | 0 |
| 27311 | 2022-11-27 17:21 | Unavailable | Unverified (HTTP 429 on retry) |
| 27451 | 2022-11-27 19:01 | 509491 | 0 |
| 27458 | 2022-11-28 00:40 | Unavailable | Unverified (HTTP 429 on retry) |
| 27463 | 2022-12-07 03:33 | Unavailable | Unverified (HTTP 429 on retry) |
| 27468 | 2022-12-21 17:19 | 509492 | 0 |
| 27474 | 2022-12-26 00:46 | Unavailable | Unverified (HTTP 429 on retry) |
| 27485 | 2023-01-11 21:07 | 509490 (earlier retrieval) | Unverified (HTTP 429 on retry) |

Eleven revisions completed the content check; none returned a marker. Revision 27485 was separately retrievable, but its content was not screened on that request and the later attempt was rate-limited. Six marker checks remain unverified. The single-sheet CSV format also leaves historical formulas and other tabs outside this audit. These observations neither authenticate a v0.1 rule set nor establish pregame timing of model records. Continue the search for a complete frozen payload and its pre-evaluation identity. No segment replay or holdout comparison occurred. Ten repository registry audit tests passed with python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q.
