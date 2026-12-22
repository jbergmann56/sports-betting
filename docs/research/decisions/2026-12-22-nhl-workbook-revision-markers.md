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

## Six outstanding CSV marker checks completed

At PR #80 base b4ceb0e213444efac449ac79e15fa600a00a4770, all six previously rate-limited exports succeeded. Each returned the requested revision ID and the expected first-sheet header. Applied the same four literal marker checks as above. Only metadata and counts were retained.

| Revision | Export characters | Matches |
|---|---:|---:|
| 27193 | 503537 | 0 |
| 27311 | 507566 | 0 |
| 27458 | 509489 | 0 |
| 27463 | 509492 | 0 |
| 27474 | 509490 | 0 |
| 27485 | 509490 | 0 |

Across the 17 listed revision IDs, all 17 first-sheet CSV exports are now screened and none contains any of the four searched identifiers. A separate request for revision 27485 with the XLSX MIME type returned a text rendering starting with the first-sheet data header. It did not yield an inspectable XLSX container. Historical tab structure, formulas and differently named rule definitions remain unverified. This closes the rate-limit gap for the listed CSV exports only. The complete frozen rule set, dispatch order and its pre-evaluation identity are still missing. Ten repository registry audit tests passed with python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q.

The independent [official scoreboard](https://api-web.nhle.com/v1/score/2026-12-21?check=20261222T052743Z) at 05:27:43 UTC still reported Carolina–Vegas LIVE and four other games OFF. Raw score.json in private Gambling/outputs/NHL_FINAL_20261222T052743Z has SHA-256 a3dba276f81472f7fe919ed1cf07e27298c8afba50a751df9e33b05def70a685. The fifth settlement remains pending.
