# Fifteen additional Bovada fixtures identified, all live

December 29, 2026 from 2:27:05 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) base 75949f6ff92a2e2ee6c116d6116bf2014f2ec06c. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**129 of 636 schedule IDs now have a verified fixture.** The [predeclared check](2026-12-29-nhl-schedule-id-protocol.md) recovered every known control and linked 15 of the 522 open IDs. Each new match was live and after scheduled start. No additional pregame quote pairs, historical training rows, pre-2023 repairs or verified forecast issues. Keep all 507 remaining IDs unresolved. This audit tests record linkage only.

| Season | Known games matched | Known captures by game | New live identities | New ML / PL / OU sides |
|---|---:|---:|---:|---:|
| 2022-23 | 1 | 1 | 0 | 0 / 0 / 0 |
| 2023-24 | 72 | 76 | 9 | 0 / 0 / 0 |
| 2024-25 | 41 | 43 | 6 | 0 / 0 / 0 |

## What qualified

Revisited the [Gambling training and cleanup conversations](2026-12-29-nhl-original-training-sources.md). Kept the multi-book reconstruction separate. Reverified the [schedule sources](2026-12-29-nhl-archive-residual-results.md) and matched complete digit runs to actual Bovada game IDs. Required hockey, competition 23142, ordered team names and a unique official fixture within the [existing one-hour allowance](../reproduction/nhl-2026-12-04/alternate_bovada_editions.py). The [135 records](../reproduction/nhl-2026-12-04/schedule_identity_links.csv) cover 23 responses and exactly 129 distinct games. Four IDs had two captures and one had three. Every control reproduced its original game key, pregame cutoff and three complete main-market pairs. No postponed event was remapped.

An exact start match would find only 27 of the 120 control observations. In 82 cases the book listed a time eight minutes later. The new live records had book times 10–21 minutes later. We never use this difference to extend eligibility.

- The [February 11, 00:03:44 UTC receipt](../reproduction/nhl-2026-12-04/summer_coupons_sources.csv) requested pregame only. Four events still had the live flag. The response arrived 224 seconds after scheduled start, even though the book time was still 496 seconds away. These are Pittsburgh at Winnipeg, New Jersey at Carolina, Tampa Bay at Columbus and Seattle at Philadelphia. Reject all four as pregame inputs.
- Three [live-only archived responses](../reproduction/nhl-2026-12-04/schedule_identity_sources.csv) added four games January 5, one May 17 and six December 15, 2024 UTC. Verified exact replay timestamps, original URLs, index digests, HTTP success and byte equality with retained copies. Each retrieval has its own receipt. Keep all live pricing outside evaluation.
- The [existing Florida at Boston iframe](2026-12-29-nhl-archive-residual-results.md) repeated a known ID. Of 261 file-level ID hits, 136 distinct response and ID combinations remained after removing duplicate copies, including that iframe.

## Search coverage and limits

The [inventory](../reproduction/nhl-2026-12-04/schedule_identity_scope.csv) covers 19,912 Gambling output files across sports, 9,610 selected data files and 32 hockey or Bovada downloads through 20:27:05 UTC. Excluded the schedule source folders, account and wager paths and other sensitive names. Screened gzip, ZIP and nested payloads. Four ZIP paths encountered decoding failures, including two identical November 7 downloads and the V9 package and its nested archive. No absence claim for unread material. The 128 MiB limit flagged two cases. Separately checked the large rolling archive's 4,209 additional payloads, excluding 85, and read only event ID columns from the [two oversized SQLite members](../reproduction/nhl-2026-12-04/schedule_identity_tables.csv). Neither the 965 nor the 802 distinct keys matched. No recovery or journal replay on the backup.

Current SQLite SHA-256 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20. No matches in 4,687 event or 28,122 quote keys, or in 3,896 checked payloads across 2,043 registered market and model objects. Five nested entries excluded from the ID scan. The separate registry signature check retained its original 3,901-payload scope. Two local delta files and a targeted Drive search yielded no new dispatcher.

## Decision

The [218-game historical market sample](2026-12-29-nhl-market-coverage.md) stays unchanged. Keep v0.1 and dependent discovery blocked until the frozen October 7 rules, order, endpoints, missing-value behavior and matched pre-quote issuance are verifiable. Run unchanged first. No statistical comparison, tier assignment, probability change, sizing change, cash inference or operational action. Day-0 remains champion. Keep [all prospective pairs](2026-12-29-nhl-prospective-watch.md) sealed. Next [check remaining live-only sources for identity](2026-12-29-nhl-live-identity-protocol.md).

## Reproduction

From the reproduction directory with the original private archives, Gambling/outputs/NHL_SCHEDULE_ID_20261229T2027Z and the registered SQLite snapshot. [Audit](../reproduction/nhl-2026-12-04/schedule_identity.py) and [tests](../reproduction/nhl-2026-12-04/test_schedule_identity.py). The first serial inventory was stopped for speed. Two complete concurrent scans reproduced private inventory SHA-256 b243cd9ea1e436142ca8ebfa5a4495b3767dd660648d50bcbef396bb3cac7005. File paths remain local. Use `--rescan` on the original snapshot to recompute. The default verifies the sealed inventory and rereads the historical source receipts.

```powershell
python market_coverage_registry.py C:/Github/Sports-Betting/data/gambling.sqlite
python market_coverage.py
python -m unittest test_schedule_identity test_archive_residual test_early_quotes -q
python schedule_identity.py
python schedule_identity.py --save
```

All 27 focused checks passed. Both audit executions matched all four output digests. Links SHA-256 7476254ae4d1a41668159daa0db7a347f4d51ad6411f4883aabd631c047a1f6c. Scope 199d452f80547e5664ab0833d84aa4a139e53f76ab2faafd90975020e671b9cf. The seven market coverage tests, four pre-2023 checks and 11 run-pin checks passed.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 701 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 2:40 p.m. Central.
