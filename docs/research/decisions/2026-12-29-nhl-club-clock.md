# Historical NHL market coverage before the first scheduled game

December 29, 2026, 1:42-1:46 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) base a94df8095c7f0a82086d33a28ddf4ce128b1ec35. The [paired research report](2026-12-29-nhl-gs-dependence-results.md) records base, tests, scope and run details.

**All 30 complete dates have at least one single archived Bovada response with all six sides for every game before the first scheduled start.** The original selection combined different capture times on one complete date. The new same-response cohort is separately identified. No original quote, forecast, rule or authorization changed.

## Reconciliation

Using the [96 NHL club receipts](../reproduction/nhl-2026-12-04/gs_v13_receipts.json), matched both clubs on physical ID, ordered teams, date, game type and scheduled UTC start across 3,936 regular games and 262 playoff games. The complete set agreed with the recovery index. Checked the original [cleanup and model sources](2026-12-29-nhl-original-training-sources.md) and [Bovada archive](2026-12-29-nhl-alternate-bovada-editions.md). Reproduced all eight input ledgers from the private cache, including 1,584 sides from 264 snapshots in 39 responses. Only nonlive main-market pairs count. The postponed Chicago at Buffalo listing remains excluded. No new price fetch or forecast calculation.

| Season | Games | Dates | Recovered games | Before first start | Complete dates | Partial dates | Complete date and response combinations |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2022-23 | 1,400 | 222 | 21 | 14 | 2 | 7 | 2 |
| 2023-24 | 1,400 | 232 | 93 | 80 | 12 | 7 | 13 |
| 2024-25 | 1,398 | 224 | 104 | 92 | 16 | 3 | 25 |
| All | 4,198 | 678 | 218 | 186 | 30 | 17 | 40 |

[Date inventory](../reproduction/nhl-2026-12-04/nhl_club_clock_coverage.csv). Among 218 recovered games, 32 have no retained six-sided board before the first league start. Of the 186 with earlier coverage, 18 are on incomplete dates. On 17 partial dates, 50 of 137 games have individual coverage. A further 631 dates have no retained board. Overall 3,980 games have no retained six-sided board in this archive. These counts do not imply absence at market.

[Complete response list](../reproduction/nhl-2026-12-04/nhl_club_clock_receipts.csv). Forty date and response combinations map to 28 distinct bodies and 204 game snapshots with 1,224 sides. Six dates have several complete editions. Some bodies span dates. Do not treat editions or sides as new independent samples. Preserve each capture, source URL, response digest, retrieval request and completion. Archive clocks range from 16.82 minutes to about 39 days before the first scheduled start. Availability at capture does not establish availability later.

[Latest complete response members](../reproduction/nhl-2026-12-04/nhl_club_clock_members.csv). Choose the latest single complete response per date, retaining 168 games, 504 paired markets and 1,008 sides on 23 regular and seven playoff dates. Join on game ID, book event ID, original URL, capture UTC, response SHA-256 and both retrieval timestamps to the [source side ledger](../reproduction/nhl-2026-12-04/alternate_bovada_sides.csv) for market IDs, outcome IDs, price IDs, lines and prices. The [receipt ledger](../reproduction/nhl-2026-12-04/alternate_bovada_sources.csv) identifies raw body paths. Compare to the [original game-level selection](2026-12-29-nhl-selected-game-boards.md). Exactly 167 of the 168 games retain their selected capture.

**December 27, 2024.** For Colorado at Utah, game 2024020564 and event 14451531, the complete eight-game response at 21:59:46 UTC contained ML -133/+112 in away/home order. The original selection used 22:20:26 UTC with -135/+115. PL and OU were unchanged. Keep both clocks. No change to the original crosswalk or historical scoring.

Thirteen complete 2024-25 regular dates cover 86 games in seven weeks. They have 22 complete date and response combinations including alternate editions. This is constituent ML coverage. Only [four later regular boards](2026-12-22-nhl-gs-v13-market-inputs.md) previously established direct aggregate spread and same-response input evidence. These samples must remain distinct. No new replay eligibility. Original v0.1 definitions, endpoint conventions, ordered dispatch and forecast issuance at quote remain unverified.

## Reproduction

[Clock audit](../reproduction/nhl-2026-12-04/nhl_club_clock.py) and [six tests](../reproduction/nhl-2026-12-04/test_nhl_club_clock.py). A separate in-memory SQL join verified all 40 combinations and latest response choices. See [commands and test results](2026-12-29-nhl-gs-dependence-results.md). Descriptive inventory only, with no holdout inference, multiplicity tests or outcomes used in quote selection. The input index LF SHA-256 is 604a13e8975fc72729fded2796e6bb439f95ecf2be4606d22f7d0dd3da3a0861. Archive side ledger LF SHA-256 is e68c5491a42e59b2a229506f8873ea9d0801428a8adef94a85f322ce0e0cd79d. Output hashes for inventory, receipts and members respectively.

```text
675408d2578b838de02702285d90e7fbec6259667ab0d8aca3e96d0500d2addd
623f3bef532ed3a4ada62019146cadf91908bee41a18be1cb29381cc9ab7c9b4
9fafd18bb6a0292c68d635758e2ce1f9b7bd0dee285fcce6f723235aed4f7930
```
