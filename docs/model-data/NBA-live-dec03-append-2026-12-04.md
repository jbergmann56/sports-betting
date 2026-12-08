# NBA live modeldata append — December 3 finals

**Recorded:** 2026-12-04 18:08 CT (2026-12-05 00:08 UTC)  
**Scope:** publish the three previously reconciled December 3 NBA finals into the existing local modeldata master. No scorer, release, quote, account, or frozen archive was changed.

## Source and copy-first proof

The existing ESPN reconciliation documented capture `d9de5214d35d49845444ffa56dee1e3abdab526a1c997fe893ed4444266a293d`, retrieved `2026-12-04T06:07:50.488773+00:00`, with three finals and zero conflicts. Its derived history is `data/daily/nba-history-20261204/nba-history-through-2026-12-03.csv`, SHA-256 `2c3c1cc18468cd5895c66e28631ea973ba85f34ba0fe0d95d65c19b3b7ea6d86`.

Before import, the live `nba-dec01-retrospective-history` master had 10,546 rows through December 2, SHA-256 `7291f54d8862f74d124c66bc7284838f7582ad2062ccdda1b9f86e7bc57c55ef`. Its columns and all 10,546 rows matched the prefix of the derived history exactly. The only new rows were Washington at Miami, Cleveland at Chicago, and Utah at Portland on December 3.

An SQLite online backup was written outside Git to `Documents/ChatGPT/Gambling/backups/nba-plan-a-20261204/gambling-pre-dec03-modeldata.sqlite`, SHA-256 `af2842ec8cbde1a0331ada176d1a5d4c8793184f15223127bb0293b1b2b776af`. The backup passed `PRAGMA integrity_check` and `foreign_key_check`. A separate working copy accepted the full derived CSV through the unchanged `modeldata append` command: three new records, five chained versions, 10,549 total rows. All five versions reparsed losslessly, and its exported master matched the derived history byte-for-byte.

## Live append and point-in-time boundary

The same append was then applied to `data/gambling.sqlite` as version 5 (`nba-history-through-2026-12-03`). It stores three rows, parent version 4, source SHA-256 `1cfa998d8c08f0a8bfd309e6297b1e14157ead1459f2b5699c6920897cccb6a3`, and is published. `available_from_utc` is the verified ESPN retrieval time, while `created_utc` is `2026-12-05T00:08:54.524164+00:00`. Both times gate as-of reads. Consequently, an as-of export at the December 4 board's approximate `2026-12-04T23:19:17Z` quote time still returns 10,546 rows; it does **not** silently include the later-published version. The December 4 operational sheet used its separately captured pregame ESPN history through December 3 and remains labelled provisional.

After import, `modeldata verify` reports five lossless versions. The current exported master has 10,549 rows and SHA-256 `2c3c1cc18468cd5895c66e28631ea973ba85f34ba0fe0d95d65c19b3b7ea6d86`. SQLite integrity is `ok`, foreign-key violations are zero, and row counts/hashes for `model_scores`, `market_quotes`, `capture_batches`, `quote_cohorts`, and `wager_links` match the pre-import backup. No model P/EV/tier or actual cash P&L changed. Plan A remains 24/33 certified; timely automatic publication, outside forecasts, strict tiered cash, complete exposure coverage, and final operational validation remain open.

The full unit suite passed 299 tests with four expected skips (`python -m unittest discover -s tests -v`, workspace `TEMP`/`TMP`). `python -m gambling audit` returned integrity `ok` with zero foreign-key errors. The November 11 frozen replay retained 41 games, 269 Pass, 11 production-qualified and nine research-positive rows. No code or golden fixture changed in this operational data append.
