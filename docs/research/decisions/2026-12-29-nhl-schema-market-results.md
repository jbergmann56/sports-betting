# Two 2022 NHL slates have complete prices in a workbook saved before the first start

December 29, 2026 from 3:29:30 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 3a7bd70e894a3fab0adf52a4d55e683dbf1475c5. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**October 24 and November 25, 2022 have one saved version apiece with all three matching markets for all 19 games combined.** Across the season, 85 distinct game-market pairs on 29 games matched at least one version saved before the individual scheduled start. None of those 29 games overlaps the independently retained Bovada responses. Preserve these as workbook evidence. No new authenticated bookmaker pairs, forecast issuance, results or original market fills.

## What the model comparison used

Executed the [source protocol](2026-12-29-nhl-schema-market-protocol.md), SHA-256 e81a6d485dce86c15bbc7dae01fc3f8702577227723668a38c002a7da6fd1cfc. Revisited the [Gambling cleanup and progress conversations and archived NHL Model](2026-12-29-nhl-original-training-sources.md). NHL Data Clean remains an unconfirmed title. Verified the original October 6 package against [both preserved copies](2026-12-29-nhl-champion-registry-lineage.md), the October 5 workbook payload and the original XLSX cells. The [earlier audit](2026-12-29-nhl-gap-training-support.md) covered the 2020–21 and 2021–22 development seasons. This audit checks the next two seasons. Reviewed no performance from the 2024–25 test or the current prospective holdout.

| 2022–23 market | Priced | Used for selection | Complete dates | Partial dates | Absent dates | Earlier matching pairs before scheduled start |
|---|---:|---:|---:|---:|---:|---:|
| Moneyline | 301 | 301 | 39 | 4 | 179 | 27 |
| Puck line | 300 | 300 | 38 | 5 | 179 | 29 |
| Totals | 301 | 287 | 39 | 4 | 179 | 29 including two pushes |

[Selection counts](../reproduction/nhl-2026-12-04/schema_market_counts.csv) agree for all three candidate schemas in each market. The original analysis trained on seasons ending 2021 and 2022, with base fits through 2022 for the 2023 selection year. All 902 market pairs used literal cells. Of these, 888 contributed to the three price tracks. The 14 priced pushes remain in completeness counts. The November 22 Buffalo at Montreal entries on rows 2507 and 2548 showed an away line of −2.5, outside the ±1.5 track. Three opponent corrections had no retained prices. The other 1,096 games had no mapped source rows. One used game, Los Angeles at Vancouver, retains its November 19 source date and November 18 league date. It is outside the 85 earlier matches.

[Game ledger](../reproduction/nhl-2026-12-04/schema_market_games.csv) and [schedule coverage](../reproduction/nhl-2026-12-04/schema_market_dates.csv) use both clubs' archived schedules, including ordered teams, ID, phase, league date and UTC start. The 1,400 games include 88 playoff games. All coverage fell within seven of 37 Monday weeks, on 43 of 222 playing dates, October 11 through November 27. Two games preceded this interval, 40 inside it lacked every price, and 1,057 followed it. October 13, October 22 and November 21 were entirely absent within the interval. October 20 and November 10, 16 and 17 were partially covered across markets. November 22 was partial only for PL. In the separate 2023–24 forward season, all 1,400 games across 232 dates lack original price support. The older price tracks have no independent forward comparison there.

## What the dated versions establish

Compared [22 versions](../reproduction/nhl-2026-12-04/schema_market_revisions.csv) of [NHL_DB_Gamble_2021](https://docs.google.com/spreadsheets/d/1NuuKXsfCao6cbL1b9KbKbD94J8CKqBa4pjjJruqGsis/edit). Five October projections already existed in the archive. This run added 17 restricted first-sheet projections for versions saved November 20, 2022 through January 11, 2023. The available revision listing can vary. Three archived June versions ended before this season. The comparison uses the recorded source date and ordered team names, then requires every matching row in that version to agree on the complete signed market and both prices. A malformed date in version 27311 was excluded. Ambiguous duplicates and malformed prices were left unresolved. No other exact league-date and name match surfaced for games without original quotes.

[First observed agreement](../reproduction/nhl-2026-12-04/schema_market_first.csv) means first among the 22 examined versions. Of 902 pairs, 888 have a clean match somewhere and 14 lack one. This count of 888 is coincidental with the nonpush count above. The pregame subset has 85 distinct pairs, of which 83 entered original price selection. There were 138 agreeing observations including repeat versions. All 85 used an exact original game identity. A second parser independently checked all pregame observations from the projected cells.

| League date | Games scheduled | Games matching all three markets before their starts | Version giving first agreement | Time relative to first scheduled start |
|---|---:|---:|---:|---|
| Oct 23 | 5 | 1 | 24610 | 3 h 06 min after |
| **Oct 24** | **6** | **6** | **24673** | **20 h 42 min before** |
| Nov 19 | 15 | 2 | 27021 | 8 h 04 min after |
| Nov 20 | 2 | 1 | 27144 | 50 min before |
| **Nov 25** | **13** | **13** | **27193** | **22 min before** |
| Nov 27 | 5 | 4 | 27451 | 1 min 43 s after |

[All nine relevant date-version combinations](../reproduction/nhl-2026-12-04/schema_market_slate_versions.csv) distinguish a saved version preceding every scheduled game from one preceding only the remaining games. Twenty-seven games have all three markets. Two more have PL and totals only. Availability in a saved version cannot establish when a cell was entered, which bookmaker supplied it or when a model ran.

[Two disputed moneylines](../reproduction/nhl-2026-12-04/schema_market_prestart_disputes.csv) illustrate why a row number alone is insufficient.

- Rangers at Sharks, November 19. Versions 27021 and 27037 both held away −160 with home +135 and +145 in duplicate rows. The original training record used +135.
- Florida at Columbus, November 20. Version 27144 had −270/+220. The training workbook has −270/+300. First unambiguous +300 among these versions appeared on November 27. Preserve the conflict without assuming a price move or correcting either source.

The [version exceptions](../reproduction/nhl-2026-12-04/schema_market_exceptions.csv) include pregame comparisons and all observed conflicts, invalid entries and differences. The original parser accepted an unbalanced parenthesis on November 26 row 2545. The stricter version parser gives that total no clean match. No price was inferred.

## Independent bookmaker check and current decision

Reverified archived responses and [all 63 market pairs](../reproduction/nhl-2026-12-04/schema_market_bovada.csv) on 21 physical 2022–23 games against the [full price and receipt ledger](../reproduction/nhl-2026-12-04/edition_market_pairs.csv). The archive retained no additional edition for these games. Nineteen games had no corresponding workbook pair. Of the six remaining markets on games 2022020070 and 2022020071, five had different prices and one had the opposite signed puck line. Zero exact agreements. Neither a timing-qualified forecast nor a new complete Bovada slate can be inferred.

The [3:29:44 p.m. prospective check](2026-12-29-nhl-prospective-watch.md) kept all 11 December 29 pairs and 16 across two dates sealed. The first scheduled starts remain 6 p.m. Central. The SQLite source remains 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20. The 2,043-object, 3,901-payload registry search retained one known older generator. The targeted Drive search surfaced the previously inspected November 23 workbook. The October 7 registry bytes, endpoints, missing-input rules, precedence and historical issuance evidence remain missing. Keep v0.1 replay and dependent discovery blocked. No changes to Day-0, tiers, application, cash records, staking or authorization. This deterministic reconciliation uses no fitted comparison or hypothesis tests. Intervals, clustering and multiple testing are inapplicable. Next [check original forecast fields on the two fully documented dates](2026-12-29-nhl-workbook-forecast-protocol.md).

## Reproduction

From [the research directory](../reproduction/nhl-2026-12-04/schema_market_support.py) with original private evidence in place, run

```powershell
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python market_coverage_registry.py C:/Github/Sports-Betting/data/gambling.sqlite
python market_coverage.py
python -m unittest test_schema_market_support test_champion_registry_lineage test_workbook_market_origins test_edition_market_provenance -q
python schema_market_support.py --save
python schema_market_projection.py
python schema_market_prestart.py --save
```

The [projection verifier](../reproduction/nhl-2026-12-04/schema_market_projection.py) also accepts a directory of original first-sheet CSV exports named by revision ID. For each of the 17 listed versions, check the returned file ID, revision ID and revision modification time. Project columns C, K, L and O through U from row 1981 onward. Retain full row order and duplicates. Only the restricted projection was saved privately to Gambling/outputs/NHL_WORKBOOK_FIELDS_20261229T2130Z/fields.json. SHA-256 b339b175e7e7fdb63f61c8f5bdc432d9a32eecd9484c0c484dd2002c2dc1f724. The private replay verified all 17 hashes and the combined digest. Individual versions and first-sheet coverage are bounded by provider availability. The [pre-start verifier](../reproduction/nhl-2026-12-04/schema_market_prestart.py) requires the original source rows and exact first scheduled start.

October 6 training base efbe22cf54d97d5c88ae32f216ab5df22988371716290c650eb4f64d9b22289b. Original XLSX 4a3373161a80740f350b020ad3bf970b63025d9fa4e7e05452a94da161696159. Workbook payload d636be8a99598493515b1a760ceef6d1628061828ed575dd4bcafc3f3a8e721b. Schedule receipt index db8a42eca28e8302457b2dcd2aa72cb4427f78160dd719ce116d5d0c42b9929e. Price ledger c01d044e0fd7a91fc0f2ea065faea65f1b85bf35bd840b3ddb80929848b227fb.

Both audit runs reproduced each digest. Two projection tests initially failed on an incorrect import of the CSV reader. Corrected the import and all 24 focused tests passed. Seven market coverage, four pre-2023 and eleven run-pin checks passed.

| Output | Rows | SHA-256 |
|---|---:|---|
| Counts | 6 | aeab3750ccd753948998caf1f622602a5d88a5e6e38e7cd97e6a204100ba2735 |
| Games | 2,800 | dfe897c380d8b8695e3cbc1606e15c552377c47d2d6c1ed74f9947a46cb3baab |
| Dates | 454 | 82f7dc44d6e9e236e909eca7a30d2b3476d9ecd81247f879474358414ce11674 |
| Revisions | 22 | 9e69bc2a2e58fbb3b20f1cdb148ef0fcb7ade9c3bb166f1bb697c1063b24d0e9 |
| First match | 902 | 8e7abeb60db265c9a16225b18237469826c39b1888e83554a0c527a25705cb41 |
| Exceptions | 410 | 52e568f482ef8e5503aab8547262b0bfab82fc9841d8da966ff89d255ac5d2b4 |
| Bovada | 63 | 5db8f89595c1f4c79aaf9e93e2093717ee60d0eedbaa8199c6817dbc7c5752dc |
| Date versions | 9 | 30055f2b92ea91dbd56277f6cb339678b473405807d6ded8216b9e8601560e82 |
| Disputes | 3 | 374b210cf7c4286db22506b9f66be31de960d48cf92836abb37e0509f8153aab |

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 771 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 3:40:52 p.m. Central.
