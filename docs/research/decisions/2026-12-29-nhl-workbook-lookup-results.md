# The workbook lookup shifted 83 away-win estimates. Day-0 market controls reconcile separately.

December 29, 2026 from 3:50:24 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 10f62184c06c85fb63880d16daa210f007f3661a. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**The saved workbook used the preceding row in 83 of 301 games (27.6%).** In each, the stored away probability was 0.979 percentage points higher than the value at the displayed tenth. The older six-track market input came from workbook prices. V3 and the Day-0 market controls used a separate historical price source. We reproduced both market inputs without the spreadsheet win estimate. No production probability correction is supported.

## What the original workbook stored

Executed the [protocol](2026-12-29-nhl-workbook-lookup-protocol.md), SHA-256 1b22bd6fff155e9098d674b7f4d331da70aa6e5aac242a9f1cf5c40881a6bd80. Revisited the [Gambling training conversations and archive](2026-12-29-nhl-original-training-sources.md) and reproduced [both 19-game reports](2026-12-29-nhl-workbook-forecast-results.md). Drive returned 18 listed revisions, 26989 through 27485. Exact October revision 24673 still returned HTTP 404. The previous price extract cannot recover its model columns. The 13 November 25 probability cells remain blank in the saved pregame version.

The [2022–23 selection season](2026-12-29-nhl-schema-market-results.md) had 301 original moneyline games of 1,400. All fall between October 11 and November 27. The [601 underlying rows](../reproduction/nhl-2026-12-04/workbook_lookup_rows.csv) contain 596 exact date matches and five unique date shifts across four games. One of the selected source rows required a shift. All [301 game mappings](../reproduction/nhl-2026-12-04/workbook_lookup_games.csv) agree across duplicate rows on ratings, spread, offense total, probability input and cached away estimate. Eight games have signed price conflicts. Seven also differ in the away edge column. We retained the original selection.

- The home rating plus 0.2 minus the away rating is rounded to a tenth in Z. All stored spreads are within half a step, including 24 selected rows at the rounding boundary. AB contains an equal literal. The formula does not link AB to Z.
- AC uses approximate VLOOKUP. We used the greatest raw G key at or below AB, checked the cached H formula and compared the displayed tenths only afterward. Fourteen selected inputs (27 underlying rows) themselves carry additional precision. An independent reverse search by unique cached H value and a full scan of eligible keys agreed for all 601 rows. The discrepancy occurs in all seven [calendar weeks](../reproduction/nhl-2026-12-04/workbook_lookup_groups.csv). It is a difference between table rows, with no test of forecast accuracy.
- The checked rating cells are literals. No checked formula references a later rating label or final score. Eight games have same-day rating labels. Three source rows carry a literal T outside the formula path. Of 601 offense totals, 591 are literals and ten use team goals-for lookups. The snapshot cannot establish when the literals were entered or whether the ratings included later information.

| Rating column | First to last game | Games | Preceding row | Same-day rating label | Price conflicts |
|---|---|---:|---:|---:|---:|
| AJ, 2022 EOY | Oct 11–Nov 12 | 207 | 57 | 0 | 6 |
| AK, Nov 13 | Nov 13–19 | 49 | 14 | 6 | 2 |
| AL, Nov 20 | Nov 20–27 | 45 | 12 | 2 | 0 |

## Which input reached each model?

The [source fingerprints](../reproduction/nhl-2026-12-04/workbook_lookup_sources.csv) and [game-level comparisons](../reproduction/nhl-2026-12-04/workbook_lookup_lineage.csv) distinguish recorded fields from inferred relationships.

1. The rebuild script reads AC into original_away_probability in the 2,654-row normalized source. The field does not appear in the 97-column clean master, 138-column six-track base, 142-column V3 direct master, 26-column V3 population, 185-column V13 file or 16-column Day-0 controls.
2. Both copies of the clean master agree byte for byte. All six-track games use fits through 2021–22 and retain the selected workbook row and both signed prices. The home market input equals home implied probability divided by the sum for both teams. All four checked feature tables agree on previous-season SRS in 296 games through analysis week seven and current pregame SRS in five week-eight games. The cutoff excludes the game date.
3. V3 preserves the original prices in its previous-source columns. The new source references 43 SportsbookReview page digests. The selected observations comprise DraftKings 103, FanDuel 58, BetMGM 51, Caesars 47, bet365 21 and BetRivers Colorado 21. The ledger labels 300 as latest consistent on the final page and one as an opening fallback (2022020150, BetMGM). Both signed prices happened to equal the workbook in 22 games, five of which had a shifted lookup. Those equalities do not establish provenance.
4. Both sides, observation ID, selected book, edition and margin-adjusted home probability reconcile from the observation ledger to V3 and V13 for all 301 games. The archived expanded Day-0 script derives the market input from these prices. All 602 Day-0 side controls matched the source prices and probabilities. The controls match the original golden fixture exactly. The original V3 fitting script remains unavailable in the mounted package. The earlier eight-path replay covers 1,399 games in 2022–23. This audit checked that report and did no refitting. The evidence covers the inspected inputs and cannot rule out undocumented transformations elsewhere.

## Limits and follow-up

These are previously inspected development games. There are zero newly authenticated pregame bookmaker quotes or issued forecasts. No new scores, holdout results, profitability estimates, tier decisions, Kelly changes or application changes. The registry search covered 2,043 objects and 3,901 payloads with one known earlier generator. Exact v0.1 endpoints, boundaries, missing-data behavior, precedence, original dispatcher and verified issuance remain unresolved. Keep replay and dependent discovery blocked. Next [check the eight conflicting games against dated evidence](2026-12-29-nhl-workbook-conflict-protocol.md).

[Pregame watch](2026-12-29-nhl-prospective-watch.md) at 3:50:42 p.m. Central verified all 11 December 29 pairs before the first 6 p.m. starts. Outcomes remain sealed. SQLite SHA-256 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20.

## Reproduction

In [the research folder](../reproduction/nhl-2026-12-04/workbook_lookup_scope.py), with the original local archives, run `python -m unittest test_workbook_lookup_scope test_workbook_forecast_evidence test_schema_market_support -q` (31 passed) and `python workbook_lookup_scope.py`. The first run and the subsequent `--save` run agreed. Seven market coverage checks, four pre-2023 tests and eleven run-pin tests passed.

| Output | SHA-256 |
|---|---|
| Rows | 3e3d69562fb5292e5021287bafafd633c9f9550ff8851a3b5a7c38f5c231c0de |
| Games | aa9e6b564c968fada5393ef949590fcf40bfed0c19bfc0d11ee2ba1d0dd3657b |
| Groups | 80496677dad78bebcc4130dde98e9ee6a820b04e4394f3c0d3b5c5f0c421d679 |
| Lineage | 9b0afcdf1ff2cbed9240995d74ad1cb58e2e3feb83c7446d5e35ba6c720a020e |
| Sources | 64323ab4f77e51da7d0228c68e702ffdbb3c851bf42973dd583c3e3e61046cf8 |

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 789 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 4:01 p.m. Central.
