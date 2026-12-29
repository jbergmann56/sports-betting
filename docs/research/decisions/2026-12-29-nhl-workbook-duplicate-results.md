# Five pairs of distinct games shared complete prices in the historical model data

December 29, 2026 from 4:09:10 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 910178955e3a9d878e0cc12b734fa6a05e9f9162. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**Ten distinct games entered the historical price cohorts with all six prices and both lines identical to another game on the same date.** All five pairs were present in later saved copies. None has a verified pregame observation in the audited sources. Distinct games can legitimately share prices. The records establish equality, with no basis to delete games, change prices or claim a duplicate wager.

## What entered the original research

Executed the [source protocol](2026-12-29-nhl-workbook-duplicate-protocol.md), SHA-256 0954ac89efb93203ea09b8ab3e048af4fc2585548aaf9f422b50fed9086afa2b. Reread [Cleanup NHL Dataset Modeling and Continue NHL Model Progress in Gambling and archived NHL Model](2026-12-29-nhl-original-training-sources.md). The exact title NHL Data Clean remains unconfirmed. The first four pairs were in 2021–22 development. November 3 was in 2022–23 schema selection. The 2023–24 forward year had zero original price records. Kept the inspected 2024–25 test separate.

| Written date | First game | Second game | Saved versions with both / examined | Original usage |
|---|---|---|---:|---|
| Nov 27, 2021 | BUF at DET | OTT at LAK | 8/8 | Both, all three markets |
| Dec 14, 2021 | CBJ at VAN | SEA at SJS | 8/8 | Both, all three markets |
| Jan 25, 2022 | BUF at OTT | VGK at CAR | 8/8 | Both, all three markets |
| Mar 26, 2022 | CAR at STL | CBJ at MIN | 8/8 | Both, all three markets |
| Nov 3, 2022 | ANA at VAN | FLA at SJS | 17/22 | Both, all three markets |

The [eight distinct pairs](../reproduction/nhl-2026-12-04/workbook_duplicate_pairs.csv) also include the [three October 19 cases](2026-12-29-nhl-workbook-conflict-results.md). In each, an unselected row linked to an October 18 game repeated the full prices for an October 19 game. Only the October 19 game used those prices. The two November 3 games each had a repeat within the same physical game. We counted their single cross-game match once. Of 2,501 mapped rows, 1,967 have all eight numeric values, 1,966 also have a written date. The missing date on row 1460 was left missing.

For cohort membership we required the actual original source row and market eligibility. For the eight earlier games, checked the [prior totals eligibility flag](../reproduction/nhl-2026-12-04/day0_totals_training.csv) only at the identical workbook row, teams, date and total. None was excluded as a push. For 2022–23 verified the [original selected price cohort](../reproduction/nhl-2026-12-04/schema_market_first.csv) separately. No model outputs, target residuals or performance were compared.

## Reproducing every source decision

The [2,654-row ledger](../reproduction/nhl-2026-12-04/workbook_duplicate_rows.csv) retains 150 specials, two postponed entries and one unresolved row outside physical games. The other 2,501 rows map to 2,131 games. Of those rows, 2,480 have exact identity, nine have a unique date shift, eight have opponent repairs, one requires identity review, one has reversed teams, one has a two-day correction and one has a missing written date. Repairs and the review row were excluded from selection. We reversed both teams' prices and the sign of the puck line only for the reversed game. The 22 ambiguous puck-line mappings remain excluded.

[All 6,551 games](../reproduction/nhl-2026-12-04/workbook_duplicate_games.csv) matched the October 5 master and October 6 base across **19,653 source decisions**, including all absent markets. Normalized fields were reconstructed from the original XML, preserving signed American prices, EVEN, missing cells and the original pair filter. The first eligible workbook row is selected per market. For totals the first valid line takes precedence even with one side missing. Only a line missing both prices could fall back to a closing line if available. The archive supplies only the Under price for totals. The [33 source groups](../reproduction/nhl-2026-12-04/workbook_duplicate_summary.csv) distinguish source choices from completeness and training eligibility.

| Market | Workbook selected | Unspecified-book closing archive | Absent source | Complete before push exclusions | Games with competing eligible rows |
|---|---:|---:|---:|---:|---:|
| ML | 2,100 | 581 | 3,870 | 2,681 | 14 |
| PL | 1,992 | 661 | 3,898 | 2,653 | 7 |
| OU | 1,714 | 990 | 3,847 | 1,707 | 12 |

- The 5,806 workbook market selections span 2,133 rows. Eleven selected PL rows in the test season contain derived cells. Keep those distinct from direct observations. Four mapped ML rows and five PL rows failed the pair filter. For game 2021021075 the alternative +115/+120 pair failed the filter. Its different total still counts as a totals conflict.
- Twenty games had at least one market with two distinct eligible workbook choices. **Thirteen of those games retained 23 complete, uncontested markets** (6 ML, 13 PL and 4 OU). Excluding entire games would discard these as well. Five games had conflicts in all three markets. These counts concern price integrity only.
- Matched the [original gap ledger](../reproduction/nhl-2026-12-04/gap_edition_fields.csv) on every missing field across the two earlier seasons and reconciled the [training support counts](2026-12-29-nhl-gap-training-support.md). All 1,086 remain missing. No fill or quote certification.

## Timing and limits

[120 version comparisons](../reproduction/nhl-2026-12-04/workbook_duplicate_versions.csv) include three retained June and five October projections for earlier games, then five October and 17 subsequent versions for 2022–23. Only the archived columns C, K, L and O–U were used. Each match requires both ordered team pairs, the written date including year and one complete row for each game. All 115 matches were after both scheduled starts. A repeated version is not an independent quote. The other five comparisons precede the November 3 games and lack the rows. Exact retrieval times are missing for the historical first-sheet projections. Neither the [60 early Bovada pairs](../reproduction/nhl-2026-12-04/early_boards_pairs.csv) nor the [792 later observations](../reproduction/nhl-2026-12-04/edition_market_pairs.csv) contains any of the 16 game IDs. No matching pregame workbook pair was found for those IDs in the 2022–23 cohort.

The [registry check](../reproduction/nhl-2026-12-04/market_coverage_registry.csv) again found only the existing earlier generator in 2,043 objects and 3,901 payloads. The new Drive listing started at revision 27095 and contained 14 versions. No new registry. The [v0.1](2026-12-29-nhl-champion-registry-lineage.md) endpoints, boundaries, missing-data handling, precedence, dispatcher and verified issuance remain unresolved. Replay and dependent discovery stay blocked. No promotions, sizing decisions or application changes. Next [measure whether source concerns change the older hierarchy's sample support](2026-12-29-nhl-price-support-protocol.md).

[Pregame check](2026-12-29-nhl-prospective-watch.md) at 4:09:21 p.m. Central confirmed 11/11 December 29 pairs before the first 6 p.m. starts. Outcomes sealed. Unchanged SQLite SHA-256 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20.

## Reproduction

Use the [verifier](../reproduction/nhl-2026-12-04/workbook_duplicate_audit.py) from its directory with the preserved local sources. Pins include both copies of the original training package, XLSX, normalized rows, rebuild script, historical projections and earlier ledgers. The 2,809-row closing archive SHA-256 is 878c961c544c1b291c1f0dae1649e876b42452a4bacfc6ed1d16f40d6edb8a1d. Original team mapping SHA-256 is 455aa613d1f9d643b9874f107c63b4784eabff4240c51d6c17f3303cbabacda8. Reused the three original archive exclusion IDs and original season-date repair. No outcome screening.

`python workbook_price_conflicts.py` reproduced the four earlier digests. `python -m unittest test_workbook_duplicate_audit test_workbook_price_conflicts test_gap_training_support -q` passed 32 tests. Seven market coverage checks, four pre-2023 tests and eleven run-pin checks passed. Two runs of the full verifier, including `python workbook_duplicate_audit.py --save`, agreed.

| Output | SHA-256 |
|---|---|
| Rows | 5e310f878821e769eda24edcab72af13d85742630559e725e48cad39f68f0d6d |
| Games | e8fe011aae289e28ccd074dd5d0fb4b83e6ab1847d729ba9da3497f4ab4afceb |
| Summary | db51fab8b12638e66bfd11652d049e8134024d51a49adf64ecd03e80e328562d |
| Pairs | 98c7bdb2b64ebf90731867b530f250ff4ee2aa9246cfd4856b7ce2e3106569df |
| Versions | ba1bba1a1f7bdb4a61077f4f8cfe49663ccac3a94cbf4c3cea8038ea46f2d59c |

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 815 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 4:18:32 p.m. Central.
