# NBA live history and modeldata integration — December 3, 2026

This records an operational data change to the user's local `data/gambling.sqlite`. The database and its backup are not committed. The original archived evidence, observed quotes, scores, release coefficients and account ledger were not edited. NBA Plan A remains 24/33 certified milestones.

## Backup and copy-first proof

- Pre-import live file SHA-256: `079909939257066adc745266ab604645d98444f5c894f5952a9987681a71667b`.
- SQLite online backup outside the repository: `Documents/ChatGPT/Gambling/backups/nba-plan-a-20261203/gambling-pre-modeldata.sqlite`, SHA-256 `55892b770e0037f56ef738b00658e76e6bfbbb24e710b350e35a98b1cb862222`; integrity check `ok`. A second copy under the ignored local daily data was used for validation.
- Before the import, the live file had migrations 0001–0009, 10,173 model scores, 10,158 market quotes, 235 official results across sports (NBA results through November 27) and zero modeldata datasets. The copy accepted migration 0010 and the NBA import. Original score, quote, batch, cohort and wager-link row hashes were identical before and after the copy test.

## NBA history master

The existing modeldata importer published the frozen portable history through November 27 (10,505 rows), then append-only ESPN deltas for November 28–30 (22), December 1 (8), and December 2 (11). The live file has four published versions, 10,546 cumulative rows and no retracted version. Each version passed lossless reparse verification. The exported master SHA-256 is `7291f54d8862f74d124c66bc7284838f7582ad2062ccdda1b9f86e7bc57c55ef`, byte-identical to the independently derived December 2 history. The original December 1 09:32 CT cutoff selects no later version; importing later never backdates a morning score.

On the live file, the existing ESPN collector separately recorded 41 finals, with zero conflicts:

| Game date | Finals | New retrieval UTC | Raw response SHA-256 |
|---|---:|---|---|
| November 28 | 5 | 2026-12-04 04:41:59 | `fe4d2fb1da4ff6f136dd7823962e8998b0f1068d24375351e6a87572159343bd` |
| November 29 | 10 | 2026-12-04 04:41:59 | `ae50c55bfc55802487a57b74c61584f4eeba669662a063b113f80bf90ff8821f` |
| November 30 | 7 | 2026-12-04 04:42:00 | `5e9c50e9c03a880fd03c7f1eb945e65441910980629e46d5fdaefc8ea77b8db5` |
| December 1 | 8 | 2026-12-04 04:42:00 | `53ac9f4fd7a24e6d36879c2200c5b6d77348a01a90a2ce7e09e7b1b6b99c626d` |
| December 2 | 11 | 2026-12-04 04:42:00 | `7057f28aaf88860e1be7ad7e7940eff2efc679141da23738c631e5d5368385ee` |

All responses came from `https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=YYYYMMDD` with the indicated date substituted. The live collector retains each full response, URL and retrieval timestamp. Its newly generated history has SHA-256 `baaffb2ac3e01b1651b8293c98dd9a6460d0edac87e237c9f0d2f39150572aff`. Compared by `game_key` to the modeldata master, all 10,546 rows and every result/model field agree; 41 `source` cells alone differ because these are new ESPN captures with new capture identifiers. Both provenance chains remain available, with no source token overwritten.

## Verification and remaining work

`python -m gambling.modeldata --db data/gambling.sqlite verify` reported four lossless versions. `PRAGMA integrity_check` returned `ok`, `PRAGMA foreign_key_check` returned zero rows, and the five observed score/quote/batch/cohort/link tables retained their row hashes. `python -m gambling results conflicts` returned `[]`. November 11 replay retained 41 games, 269 Pass, 11 production-qualified and nine research-positive rows. The separate accounts database was not written.

December 3 was still in progress at this cutoff (two of three finals observed in the isolated store), so no December 4 operational score can use December 3 history yet. The split Clippers historical identity, outside forecast sources and complete account exposure/cash attribution remain open Plan A work.
