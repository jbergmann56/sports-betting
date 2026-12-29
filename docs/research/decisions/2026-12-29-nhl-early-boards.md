# Can the 2021–22 workbook prices be tied to a timed board?

December 29, 2026 · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 380e6b15763f2268e75891f42548a2326e5355c7. [Run and tests](2026-12-29-nhl-mean-ratio-results.md).

**One complete six-sided price match, zero verified forecast receipts.** Edmonton at Calgary on May 18, 2022 has the same lines and both prices across ML, PL and OU in workbook row 1945 and [Bovada event 10251944](https://web.archive.org/web/20220517213752id_/https://www.bovada.lv/services/sports/event/coupon/events/A/description/?selectedPaths=1%2C227%2C2100&marketFilterId=def&eventsLimitByPath=6&preMatchOnly=true&lang=en). This is a lead for original model provenance. The capture was 28 hours 13 minutes before the reported start minute. No evidence dates the original spreadsheet forecast to that time.

## The earlier search gap

Revisited [the Gambling project conversations and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Searched returned text from those three threads, [NHL Bet Model](https://chatgpt.com/c/6ac4f9bb-3918-83ea-8b87-5916eaaf1d5f) and [the older betsheet](https://chatgpt.com/c/6ac7cf6c-09fc-83e9-a8eb-aa21009499ae) for the two game IDs 2021030241 and 2021020191, event IDs 10251944 and 9385688, game dates in ISO or English month form, and row references to 1945 and 707. No hits in 171 turns, ten turns per page, 20,000 character limit per item, all five final cursors reached. This does not cover unavailable attachment contents.

The [previous file search](2026-12-29-nhl-october-expected.md) skipped 14 large text entries. Repeated the NHL, hockey, archive and betsheet path search in Gambling and Downloads, within five archive levels and 275 MB per archive. The 14 entries reduce to ten copies of modern_nhl_schedule.json and four of workbook_payload.json. The same damaged V3 ZIP still failed in two locations.

Read both unique files in full from NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip. The schedule hash is 79ddbe13affd746bb33044494258bcd51a80018c38f933072cca6338daa260e8. The workbook payload hash is d636be8a99598493515b1a760ceef6d1628061828ed575dd4bcafc3f3a8e721b. Neither contains v0.1, net10, segment_router, segment_registry or the named composite prefixes checked by the [verifier](../reproduction/nhl-2026-12-04/early_boards.py).

The payload is dated October 5, before the [October 7 proposal](2026-12-29-nhl-october-registry-delivery.md). Its recorded workbook digest matches the original XLSX bytes, 4a3373161a80740f350b020ad3bf970b63025d9fa4e7e05452a94da161696159. All 2,654 raw rows have blank Date2 and Time. The normalized source labels original feature timing unverified throughout. In the 6,551-game master, all 2,100 workbook moneylines, 1,992 puck lines and 1,714 totals carry capture_time_unknown. Closing records from an unspecified book are separate. This closes the large-entry search gap within that archive scope only.

## Rechecked archived quotes and prior inputs

[Four receipt pairs](../reproduction/nhl-2026-12-04/early_boards_receipts.csv) · [50 official reports](../reproduction/nhl-2026-12-04/early_boards_reports.csv) · [Game times](../reproduction/nhl-2026-12-04/early_boards_timeline.csv) · [60 paired markets](../reproduction/nhl-2026-12-04/early_boards_pairs.csv)

Replayed the exact four archive URLs from [the pre-2023 inventory](../reproduction/nhl-2026-12-04/wayback_pre2023_gap_multisport_manifest.json) at 15:02:52–15:02:59 UTC on December 29. All returned HTTP 200 with original capture timestamps in Memento-Datetime. Three responses matched the archived bytes. The May 17 response was returned compressed. Its 7,213 wire bytes decoded to the same 49,945 bytes as the existing snapshot. Both hashes and each separate request and receipt time are retained. The new retrieval timestamps do not replace the historic captures or the original retrieval requests.

Verified 120 open pregame sides against the four original bodies, archive digests, both clubs' official schedule entries, side orientation and exact event, market, outcome and quote IDs. All captures preceded bookmaker and league starts and fell 1,220–101,588 seconds before the official start minute.

For both teams, find the last game on a strictly earlier league date in the same season. Reuse 12 verified reports and retrieve 38 more, including the target games. Require the previous game's full reported end minute to have elapsed. Nineteen games clear this team check. The March 1 New Jersey at Columbus quote came at 02:41:22 UTC while the [previous New Jersey game](https://www.nhl.com/scores/htmlreports/20212022/GS020847.HTM) was still in progress. Its conservative finish was 03:09 UTC. Exclude this board from comparisons requiring that result. This is a team history check only. League-wide strength availability and release-specific model inputs remain separate.

| League date | Archived games | Scheduled games | Before first scheduled start | Both team histories ready |
|---|---:|---:|---:|---:|
| Nov 7, 2021 | 5 | 5 | 5 | 5 |
| Nov 9, 2021 | 5 | 10 | 0 | 5 |
| Feb 28, 2022 | 1 | 3 | 0 | 1 |
| Mar 1, 2022 | 5 | 9 | 5 | 4 |
| May 17, 2022 | 2 | 2 | 2 | 2 |
| May 18, 2022 | 2 | 2 | 2 | 2 |

Nine games on three complete dates pass both timing checks above. The two May dates share one response and cannot be treated as independent captures. These earlier games stay separate from the 218 selected games in seasons 2022–23 to 2024–25.

## Same game, same terms?

Compare against the normalized original source row before later repairs. Use ordered away/home or Over/Under prices. EVEN means +100.

| Market | Exact | Different price | Different line | Incomplete original |
|---|---:|---:|---:|---:|
| ML | 4 | 16 | 0 | 0 |
| PL | 6 | 10 | 2 | 2 |
| OU | 5 | 12 | 2 | 1 |

Fifteen exact pairs span nine games. The blank puck-line prices on rows 692 and 693 have separate Bovada observations of +195/−235 and −250/+210. Their cleaned master already used an unspecified closing source, so these are outside the original 1,086-field gap list. Row 707 for Seattle at Vegas matches both ML and PL pairs and the total line and Over price. Its raw Under fragment is malformed. The [archived Under 5.5 at −120](../reproduction/nhl-2026-12-04/pre2023_gap_observed_under_2021020191.json) remains a separate observation. Do not impute any of these cells or equate price agreement with bookmaker identity.

Reproduce with `python early_boards.py` from the NHL reproduction folder. Requires the private Downloads bundle and Gambling/outputs caches NHL_WAYBACK_COUPON_RECOVERY, NHL_V13_SELECTION_CLOCK_20261229T140525Z and NHL_2022_RECEIPTS_20261229T150252Z. All four ledgers repeated by hash. Pair SHA-256 3de6861221d75a8a2d5782c7634648ec65b06a1ea52e2a779b9ab9b4d2a7ee8e. This deterministic provenance audit has no model estimates or statistical tests. No verified forecast issuance, v0.1 execution, rule assignment or historical settlement.
