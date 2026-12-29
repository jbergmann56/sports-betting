# None of eight disputed moneylines has a unique pregame match

December 29, 2026 from 4:01:30 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at a355864f1e4fa7b1cd3058c00a0523c6b823bca3. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**The original rebuild chose the first eligible pair in spreadsheet row order.** We reproduced all 301 choices. Among the eight games with conflicting moneylines, seven have no exact match in any available version saved before their scheduled start. The eighth has two pregame versions containing both alternatives. Neither side of any dispute can be certified from those versions. No changes to prices, models or authorization.

## Eight games on four dates

Applied the [preregistered checks](2026-12-29-nhl-workbook-conflict-protocol.md), SHA-256 ed2a74b8bf95f25f64350bcb8b1c815916fd3deb0bf4ad9c08a9fab7f9543653. Reread the [Gambling conversations and archived training sources](2026-12-29-nhl-original-training-sources.md). The 2022–23 selection season was already inspected. The original six-track base used preceding seasons through 2021–22. All comparisons here concern source records. No forecast evaluation or outcome screening.

| League date | Games disputed | Pregame versions with matching rows | What the evidence shows |
|---|---:|---:|---|
| Oct 18 | 3 | 0 | All 22 later versions agree on the original date. The alternate rows carry Oct 19 dates and repeat complete prices from three other games. |
| Oct 23 | 1 | 0 | Columbus at New York Rangers started on the schedule at 21:00 UTC. Both rows show +260/−320 in 24610, saved 5 min 49 s later. In 24673 the second row shows +250/−320. All 19 versions after 24610 conflict. |
| Nov 4 | 2 | 0 | All 17 later versions disagree within each game on ML, PL and OU. Buffalo at Carolina changes favorite. Columbus at Colorado changes the total from 6.5 to 7. |
| Nov 19 | 2 | 2 for NYR at SJS only | All 17 versions for Chicago at Boston are late. At San Jose, 27021 and 27037 each contain −160/+135 and −160/+145. The first home price was selected. PL and OU agree in both versions. |

The [eight-game ledger](../reproduction/nhl-2026-12-04/workbook_conflict_games.csv) counts physical games. In the [176 version comparisons](../reproduction/nhl-2026-12-04/workbook_conflict_versions.csv), 24 precede scheduled start. Of those, 22 have no exact rows and two have conflicting moneylines. Zero versions uniquely support the selected pair, uniquely support the alternate or contain only a different pair before start. Of the 152 later comparisons, 67 agree with the selection and 85 conflict. Repeated saves of a sheet are dependent observations.

## What changed between rows

The original rebuild excludes opponent repairs and identities marked for review, orders the remaining records by source row, handles orientation and takes the first complete pair whose combined implied probability is in [0.94, 1.25]. This order does not establish observation time. The [19 underlying rows](../reproduction/nhl-2026-12-04/workbook_conflict_rows.csv) include eight selections, three identical repeats and eight alternatives. Five alternatives differ in all three markets and three differ only in moneyline. Every game used a single selected row across markets. We checked the literal cells, original normalized prices, master row, eligible source order, ordered teams and scheduled start in both teams' archived league schedules.

The [cross-game check](../reproduction/nhl-2026-12-04/workbook_conflict_collisions.csv) compared each alternate against exact game identities on the written date. Each of the following rows repeats all six prices and both lines in all 22 saved versions. This establishes duplication. Its cause remains unknown.

| Shifted row and Oct 18 identity | Exact Oct 19 row and identity |
|---|---|
| 2069 · Anaheim at New Jersey | 2066 · Philadelphia at Florida |
| 2070 · Boston at Ottawa | 2067 · Winnipeg at Colorado |
| 2071 · Philadelphia at Tampa Bay | 2068 · St. Louis at Seattle |

The shifted rows were not selected for these games. No rows were reassigned. None of the eight game IDs appears among the [63 independently checked 2022–23 Bovada pairs](../reproduction/nhl-2026-12-04/schema_market_bovada.csv) across 21 games. No new historical quote, verified issuance, correction, profit estimate or sizing change. Next [check the full workbook for duplicate price sets and overlapping training records](2026-12-29-nhl-workbook-duplicate-protocol.md).

## Source availability and reproducibility

- Rechecked the [source sheet](https://docs.google.com/spreadsheets/d/1NuuKXsfCao6cbL1b9KbKbD94J8CKqBa4pjjJruqGsis/edit). Live listings varied between 16 and 17 revisions. Earlier ID 26989 returned HTTP 404 at 22:02:29 UTC. Re-fetch attempts for 27021 and 27037 returned HTTP 404 at 22:04:05 and 22:04:08 UTC. No version was substituted. The latter two survive in the earlier pinned projection. Each separate Excel copy listed only a 2025 revision.
- Revalidated [all 22 version IDs, UTC save times and projection digests](../reproduction/nhl-2026-12-04/schema_market_revisions.csv) from the private first-sheet projections, columns C, K, L and O–U from row 1981. The three additional June projections end before row 1981. Original individual download times are unavailable for the 22 projections. Their folder timestamps are batch labels. Drive save times indicate the latest possible presence of the displayed values in each version. They do not date a quote receipt or forecast. No other tabs were recovered.
- Rechecked SQLite 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20 and [2,043 registry objects, 3,901 payloads](../reproduction/nhl-2026-12-04/market_coverage_registry.csv). The known older generator remains the only matching payload. The v0.1 endpoints, boundaries, missing-value logic, precedence, original dispatcher and verified issuance remain unresolved. Replay and dependent discovery stay blocked.
- [Pregame check at 4:02:10 p.m. Central](2026-12-29-nhl-prospective-watch.md) confirmed all 11 December 29 games still scheduled, first starts at 6 p.m. Central. All 11 pairs remain frozen. No outcomes used.

In [the research folder](../reproduction/nhl-2026-12-04/workbook_price_conflicts.py), run `python workbook_lookup_scope.py`, `python schema_market_support.py` and `python schema_market_projection.py` with the preserved local files. Reproduced five lookup digests, seven market digests and the packed 17-version projection. The [lookup report](2026-12-29-nhl-workbook-lookup-results.md) and [market inventory](2026-12-29-nhl-schema-market-results.md) record original source hashes. Rebuild SHA-256 761bd9e1a345672f79edd2f150dc1aeca5b06b8c7ffcf633e29f0005ee337b3b. `python -m unittest test_workbook_price_conflicts test_workbook_lookup_scope test_schema_market_support -q` passed 34 tests. Seven market coverage checks, four pre-2023 and eleven run-pin tests passed. `python workbook_price_conflicts.py` and the subsequent `--save` run agreed.

| Output | SHA-256 |
|---|---|
| Rows | 98f2fe614fe597051e271cb577555c5781a060c6ff240e0e1768450c14bd1d94 |
| Versions | 1cff281fcebd3cbb9ac5508926d4a1ff3c76308400bd2713d98b4d6ebe885d28 |
| Games | 35ae916106a124325996434e41cd0c7761762ebb903fd79ae6db9e17c948ab57 |
| Repeated prices | a9d9c512bf89aac21b04b326b5e0d9e739ef741360e79e1f0c4d00932be079c4 |

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 801 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 4:08:41 p.m. Central.
