# Bovada schedule records identify 522 additional NHL event IDs

December 29, 2026 from 2:08:51 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) base 10c3085b4707ad0928ef67c26098641cfb2b8c07. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**No new verified prices.** The archive's player-props schedules list 636 distinct NHL event IDs. Of those, 114 match known Bovada game boards. The other 522 lack a verified fixture mapping in this comparison. Preserve them as leads. Each schedule entry carries an ID, league and status, sometimes an in-play capability flag. None includes the ordered teams, game time, main-market pair or price IDs. An event count cannot be added to physical-game coverage.

## Where the leads came from

The [protocol](2026-12-29-nhl-archive-residual-protocol.md) extends the [earlier URL inventory](2026-12-29-nhl-day0-market-control-results.md). Revisited the [Gambling training chats](2026-12-29-nhl-original-training-sources.md). The October cleanup explicitly separates the historical multi-book archive from Bovada. Used only Bovada here. The [prior historical timing audit](2026-12-29-nhl-early-quotes.md) still applies.

A [single five-year archive query](https://web.archive.org/cdx/search/cdx?url=www.bovada.lv%2Fservices%2Fsports%2Fevent%2F%2A&output=json&fl=timestamp%2Coriginal%2Cstatuscode%2Cdigest&filter=statuscode%3A200&limit=3000&showResumeKey=true&from=20200701&to=20250630) returned the identical set of 1,285 unique capture, URL and digest records as eight contiguous windows between July 1, 2020 and June 30, 2025. The result was below the 3,000 limit and had no continuation key. Seven weekend checks were a subset of 145 captures. These are observations within one host and path. They cannot establish that the public archive captured every game.

[Quarter reconciliation](../reproduction/nhl-2026-12-04/archive_residual_quarters.csv) verified 1,020 earlier broad-query rows. October–December 2023 and 2024 each hit 250. Later queries contained another nine and 79 respectively, including three original-filter candidates from October 2024. The latter had four, ten and 19 NHL listings and all three were already in the [verified inventory](../reproduction/nhl-2026-12-04/summer_coupons_sources.csv). Another 177 rows were outside those 14 earlier broad query periods. Nine of ten narrower attempts had failed. The broad index shows two matching URLs on November 28, 2023 for the failed date probe, with the eight other failed prefixes yielding no matches within their respective windows.

[All 1,285 entries](../reproduction/nhl-2026-12-04/archive_residual_entries.csv). Reproduced all 64 earlier selections, including 18 in the two earlier seasons. Rechecked encoded selectors, repeated keys, team names and numeric IDs. Of the 1,221 remaining entries, 529 were live-only, 489 were unrelated routes and five were navigation or stream configuration. The only shared content digest between selected and excluded sets represented the empty array, matching 38 exclusions. No quote was transferred.

| Additional route | Indexed | Exact capture verified | Unresolved |
|---|---:|---:|---:|
| League 141 schedule | 9 | 9 | 0 |
| Other league schedules | 158 | 150 | 8 |
| Event-specific schedules | 13 | 8 | 5 |
| Other hockey competitions | 7 | 7 | 0 |
| Parlay promotions | 11 | 9 | 2 |
| **Total** | **198** | **183** | **15** |

[Request and retrieval ledger](../reproduction/nhl-2026-12-04/archive_residual_attempts.csv). The first five combined index attempts failed to connect. The sixth returned SHA-256 173a7f2c0201bbb10126fa6b2aaa3cd313209318cf66817904025280b82e994b. For each replay require the exact archive URL and matching Memento timestamp. Preserve the original transfer bytes and SHA-256. For 26 captures the archive digest matched those bytes. For 157 the service applied gzip in transit. Verified the archive digest on the decoded payload, checked original length where supplied, and retained both hashes. Across 483 requests including retries and index checks, 283 connection or timeout failures, ten redirects and six missing-page responses were recorded. The redirects and missing pages correspond to ten and five distinct captures. None was replaced by another timestamp.

## How the IDs relate to previous evidence

[Schedule rows](../reproduction/nhl-2026-12-04/archive_residual_events.csv) · [Unique IDs](../reproduction/nhl-2026-12-04/archive_residual_identities.csv) · [Ten direct or nearby references](../reproduction/nhl-2026-12-04/archive_residual_links.csv).

- Of 167 exact schedule responses, 141 capture times yielded 1,011 NHL appearances from May 7, 2023 through December 15, 2024. The nine requests explicitly targeting league 141 contained 78 unique IDs. **558 of the 636 IDs would have been missed by using only that parameter.** The response's league ID and title must both agree. Mixed-league responses occurred under other league selectors.
- Matched 258 appearances to 114 of the 222 known bookmaker event IDs, covering 114 games. All 258 were earlier than scheduled start. For 78 IDs the first schedule mention preceded the first retained game board. Seventy-two appeared in the same second as a board at least once. These categories overlap. No quote timestamp, forecast issue or availability was backdated. The 753 remaining appearances represent 522 unlinked IDs.
- The June 15, 2024 player-props request for Florida at Edmonton referenced event 13572605 one second after the original main-market capture at 00:17:05 UTC. The archive returned 404 for the extra request. Preserve the original [three paired markets](../reproduction/nhl-2026-12-04/selected_market_provenance.csv) only. Direct URL evidence is distinct from verified response content.
- [Checked 279 retained Common Crawl files](../reproduction/nhl-2026-12-04/archive_residual_crawl.csv) against the event IDs. The only numeric match was 13440414 in the player-props iframe on the Florida at Boston page, SHA-256 8126c2ce7ee03face3852cfe88a623ad23bbba1ccc6536190ed27584eaa53f71. That page was captured May 19, 2024 at 07:26:35 UTC, after the May 17 scheduled start at 23:00 UTC. Preserve the existing May 17 01:20:22 UTC coupon separately.

## Decision and reproduction

The [three-season market audit](2026-12-29-nhl-market-coverage.md) still covers 218 games, 272 observations and 1,632 sides in 41 responses. Zero newly verified games, quote sides, pre-2023 repairs or dated forecasts. Retain the [original field dispositions](2026-12-22-nhl-original-field-disposition.md). The unchanged SQLite snapshot 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20 again yielded 2,043 objects and 3,901 inspected payloads. No new v0.1 evidence surfaced in two local delta files since 20:00:27 UTC or the targeted Drive title search. The original October 7 definitions, dispatch order, endpoint and missing-value rules and matched pre-quote issuance evidence remain incomplete. Leave v0.1 and dependent discovery blocked. [Pregame pairs](2026-12-29-nhl-prospective-watch.md) stay sealed. This is a source audit. No outcome grading, statistical test, market edge, tier, sizing, cash result, behavioral change or promotion. [Next check the unlinked IDs against retained sources](2026-12-29-nhl-schedule-id-protocol.md).

From the reproduction directory, with Gambling/outputs including NHL_RESIDUAL_WAYBACK_20261229T2011Z and its PAGES, RECHECK, MORE, RETRY, FINAL and REMAIN folders. The [audit](../reproduction/nhl-2026-12-04/archive_residual.py) pins the receipt manifests, original source tables and [design](2026-12-29-nhl-archive-residual-protocol.md) 2d449ba2bf2be4039a31ff60a969ca6af4addeed06501c7fd302a919cbf01d71.

```powershell
python market_coverage_registry.py C:/Github/Sports-Betting/data/gambling.sqlite
python market_coverage.py
python -m unittest test_archive_residual test_prior_coupons test_early_quotes test_day0_market_control -q
python archive_residual.py --save
```

Initial checks exposed a trailing wildcard in broad query URLs, absent digests for failed connections and a synthetic redirect missing its original URL. Corrected the comparisons and fixture. All 30 focused checks passed, including eight [archive tests](../reproduction/nhl-2026-12-04/test_archive_residual.py). Two executions reproduced all seven hashes. Entries b7d1a024b405f826d1a0c121eb10b60dade669d85488a93d98c1edc3398f69ce. Events 9705f0ee0c9eb566447186b39ab19ac6a60f134497709ac1aee8d802543b1693. Identities 1eedc0a3e5eb0a361d8d5f2ec01a232c2973816ea1370104953321a6e87968c1. From root, unittest discovery under tests passed four pre-2023 checks and 11 run-pin checks.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 691 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 2:26 p.m. Central.
