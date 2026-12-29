# December NHL input receipts and historical market evidence

December 29, 2026 · Started 10:58:20 a.m. Central · [Research PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at db670e768d4b74a143c269126045dd2ae8273410 · main a49a4a255f3df1a775e8b55cc466081980d8decd

**All 12 original non-native result imports recovered. All 210 individual market sides match the five archived pastes. No authenticated bookmaker receipt was recovered for any of those sides.** Keep Day-0 as champion. No probability, release, sizing, authorization, cash or application changes.

## Question and evidence

Did the 35 unique forecasts selected by the December 23 transfers use reproducible result histories, and can the corresponding prices be dated? Applied the [prespecified protocol](2026-12-29-nhl-v11-history-protocol.md) at SHA-256 1f40dcd6a14959865d30a10d45a0ebcc53834bf03cc91109f0c30bff50c813f0 to the [December 14–18 V11 editions](../reproduction/nhl-2026-12-04/v11_boards_transfer.csv). Excluded duplicate and superseded editions, Grand Salami and the sealed prospective cohort. Historical inputs to NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22 only. The [previous V15 replay](2026-12-29-nhl-v11-features.md) verified calculations. This run tests historical provenance. No outcome selection, holdout inference, cluster tests, multiplicity adjustment, uncertainty interval or model improvement estimate applies to these exact matches.

Revisited [Gambling cleanup, model progress and the archived NHL Model](2026-12-29-nhl-original-training-sources.md) and dated delivery conversations. The cleanup thread describes the distinct workbook and SportsbookReview roles. Drive returned betsheet exports and no additional raw evidence in the targeted searches. Local digest screening covered NHL and related exports in Gambling, Downloads and the repository, including nested archives. File matches below were verified directly against registered state. No chat description or local modification date was used as a capture timestamp.

## Result history

[File hashes and timestamps](../reproduction/nhl-2026-12-04/v11_history_imports.csv) preserve source versions. The [five selected snapshots](../reproduction/nhl-2026-12-04/v11_features_chronology.csv) use 558 distinct September 29–December 17 results in total. The reference is the [official schedule archive](../reproduction/nhl-2026-12-04/v11_history_manifest.json). Checked ordered teams, date, both goals, period, available official IDs, result-before-forecast cutoffs and imports against the dated state for each run. Import ordering alone cannot certify the result's publication time.

- The frozen V11 archive 9a07e822a91341d8a4f48825e48bba278ca67a7af401f8a69953f88c35ef879a retains both exact CSVs. The November 23 fixture contributes 377 games. The 384-row current_results file repeats those 377 identically and adds seven. Both remain classified as staged.
- The original files under Gambling/outputs/NHL-Dec03-04/finals and NHL-Dec05/finals match all ten recorded JSON digests and their parser copies. Eight files from November 24 through December 2 cover 63 games. The November 26 feed has no games. Its empty response contributes no result. The eight files match the December 29 NHL responses byte for byte. No separate original retrieval receipt found for them.
- December 3 and 4 cover 16 games. Separate, locally saved URL and hash receipts show captures on December 5 at 13:13:50.1971855 and 13:13:50.4305084 UTC, each before its import. The [December 3](https://api-web.nhle.com/v1/score/2026-12-03) and [December 4](https://api-web.nhle.com/v1/score/2026-12-04) rechecks differ in one and two shots-on-goal fields respectively. No scoring input changed. Preserve USER_SUPPLIED_NHL_JSON_UNVERIFIED on all 79 games. The comparison files with separate receipt times reside in Gambling/outputs/NHL_V11_ARCHIVED_CHECK_20261229T1702Z.
- The other 95 games have native HTTP provenance. One December 14 digest was imported at two times. December 15 has two versions of the same 11 games with five changed shots-on-goal values across four games. Neither altered goals or period. The import ledger lists both versions. Do not add their rows to count physical games.

### How often did a rolling input have only an import timestamp?

| Original evidence | Last five positions | Unique games | Last ten positions | Unique games |
|---|---:|---:|---:|---:|
| Native HTTP | 320 | 91 | 337 | 91 |
| User file with separate receipt | 27 | 13 | 71 | 16 |
| Import time only | 3 | 3 | 292 | 85 |
| Total | 350 | 107 | 700 | 192 |

[Summary](../reproduction/nhl-2026-12-04/v11_history_windows.csv) · [Each prior game and its rank](../reproduction/nhl-2026-12-04/v11_history_positions.csv). Each window contains two teams per forecast. The five-game window is nested within the ten-game window. Repeated uses are dependent. Three forecasts have an import-only result in fifth place, Florida at Philadelphia, Utah at Colorado and Washington at Dallas. All 35 have at least one in the last ten. Of the 292 positions, 258 are from supplied files and 34 from staged CSVs. This is a documentation limit. It does not demonstrate an input error.

## Individual markets

[Five board receipts](../reproduction/nhl-2026-12-04/v11_history_quotes.csv) tie original text to the recorded input, normalized board and intake receipt. Reconciled 70 moneyline, 70 puck-line and 70 totals sides, including line, direction, both American prices, EVEN and displayed start. The December 15 text places Calgary at Buffalo before Carolina at Columbus. The normalized board reverses those two games with identical listed times. Matching by date and ordered teams resolves both. The official NHL ID is a schedule identifier. The local event keys have no bookmaker event, market, side or price IDs. No original bookmaker response or observed or received clock accompanies these boards. Schedule capture and model ingestion times remain separate. All 708 NHL market_quotes rows in the checked SQLite snapshot belong to 13 November batches. **Zero of 210 sides qualify for timed replay.**

The 479-file registered source screen found no v0.1 composite dispatcher. All ten outstanding [workbook versions](../reproduction/nhl-2026-12-04/june_revisions.csv) again returned 404. The three retained versions reproduced. Keep 1,086 missing original fields open. Leave the frozen replay and dependent discovery blocked pending full definitions, endpoint and missing-input rules, dispatch order and eligible historical receipts. [Pregame check](2026-12-29-nhl-prospective-watch.md) confirmed 11 December 29 pairs. Outcomes remain sealed.

## Reproduction and next work

Run [v11_history.py](../reproduction/nhl-2026-12-04/v11_history.py) with the verified private files. From the reproduction folder, `python v11_history.py` reproduced four identical SHA-256 digests twice. Initial strict checks caught the separate official ID, same-time board order and multiple imports and versions. The comparison now preserves those distinctions and checks each game against the schedule. Corrected an intermediate timestamp collection type error before generating ledgers. An exploratory query assumed a sport column on quote_cohorts. The completed scope check uses market_quotes directly. `python june_revisions.py` reproduced the frozen ledger. `python -m unittest test_v11_history -q` passed seven tests. From the root, `python -m unittest discover -s tests -p "*pre2023*.py" -q` passed four and `python -m unittest discover -s tests -p "test_nhl_run_pins.py" -q` passed eleven.

Next [measure how much of the three-season schedule the historical boards represent](2026-12-29-nhl-slate-composition-protocol.md). No change to the existing selection or frozen registry.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 503 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 11:11 a.m. Central.
