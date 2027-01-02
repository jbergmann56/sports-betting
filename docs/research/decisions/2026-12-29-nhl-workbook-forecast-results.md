# The 2022 pregame sheets do not verify issued win probabilities

December 29, 2026 from 3:41:26 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head b4d359b912b1ec04b54fb001a108c8e474c3fead. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**The November 25 version contains ratings, estimated spreads and offense totals for all 13 scheduled games. Its away-win estimate column is blank for all 13.** The October 24 price extract survives, but the exact Drive version returned HTTP 404 for its model columns. The later workbook contains all 19 estimates. Zero qualify as verified historical forecast deliveries.

## Dated evidence

Followed the [two-slate protocol](2026-12-29-nhl-workbook-forecast-protocol.md), SHA-256 a4f54b572f52d39e811a29ff2c0ba596338110609b20a64a1690eb8cfda0e7eb. Revisited [Cleanup NHL Dataset Modeling and Continue NHL Model Progress in Gambling, and archived NHL Model](2026-12-29-nhl-original-training-sources.md). The exact title NHL Data Clean remains unconfirmed. The three accessible transcripts did not supply the table coefficients, a dated named release for these estimates or a forecast receipt. The 2022–23 games were later used for historical schema selection. They are not an independent holdout.

| League date | Drive version | Saved UTC | First scheduled UTC | Price fields matched | Pregame away-win estimate |
|---|---|---|---|---:|---|
| Oct 24 | 24673 | Oct 24 02:18:19.340 | Oct 24 23:00 | 42/42 | Six inaccessible |
| Nov 25 | 27193 | Nov 25 17:37:37.446 | Nov 25 18:00 | 91/91 | Thirteen blank |

[Two-slate summary](../reproduction/nhl-2026-12-04/workbook_forecast_summary.csv) and [game-by-game evidence](../reproduction/nhl-2026-12-04/workbook_forecast_games.csv). Rechecked both club schedules and [prior version mapping](2026-12-29-nhl-schema-market-results.md). The six October games have two dated rows apiece. The 13 November games each have one dated row. The November projection excludes the postponed Colorado–Nashville entry at row 2526. For every mapped row the ordered teams, date and seven market fields agree with the retained version. Both archived rows per game agree on all inspected model and price values. Version times establish the saved sheet state only. No new authenticated bookmaker response or issue time.

The [November first-sheet export](https://docs.google.com/spreadsheets/d/1NuuKXsfCao6cbL1b9KbKbD94J8CKqBa4pjjJruqGsis/edit) used an extra column labeled Away Est Round. The away-win estimate was AD in this version and AC in the later workbook. Checking the headers prevented a mistaken match. The November AC values equal the displayed estimated spread less the signed away puck line for all 13 games. These are differences in goals. Blank exports do not establish that no calculation occurred elsewhere.

The two ratings, estimated spread and OFF_Total agree with the later workbook at the displayed tenth on all 13 games, covering 52 values. The archived sheet stores OFF_Total directly. No dated distribution or line-specific Over probability follows from it. Date2, Time, slopes, market-implied win percentages and away-win percentage difference were blank in the November projection. The 2022 CSV export does not establish the formulas used at that time.

## How the later archive calculated its win estimates

The October 5, 2026 workbook payload and the accompanying rebuild script map the original away probability to column AC in the archived NHL_DB_Gamble91.xlsx. It contains a fraction between zero and one. Rechecked 38 archived rows for 19 physical games, preserving duplicate identities. Archived V and W correspond to the two moneyline implied probabilities before removing margin. AC is a separate lookup. AD is AC less V.

- The original X and Y team ratings use team-name lookups on NHL_Model. The October games use column AJ labeled 2022 EOY. The November games use column AL dated November 20, 2022. Those team cells are literals. Their labels do not independently date when the data became available.
- The estimated spread Z is the home rating plus 0.2 less the away rating, rounded to one decimal. AB stores the same decimal value on all 38 rows, with no formula connecting it to Z. AC uses that stored AB value to look up the away estimate in columns G and H of NHL Gambling Win Probability.
- The checked probability path has no direct references to score fields or later game rows. The workbook does not document the timing or training source of the table coefficients and stored inputs. This limits any leakage claim. The normalized source records explicitly label feature timing unverified.

### Two lookups landed one row earlier

The original approximate lookup takes the largest stored key no greater than the input. For two games the key that displays as the desired tenth is slightly larger than the stored input. Matching the actual keys reproduces every cached probability. The table comparison below is a precision diagnostic only.

| Game | Input | Stored key at displayed tenth | Selected / displayed row | Archived away estimate | Difference from displayed row |
|---|---:|---:|---:|---:|---:|
| Washington at New Jersey, Oct 24 | −0.8 | −0.79999999999999993 | 44 / 45 | 58.951% | +0.979 pp |
| Carolina at Boston, Nov 25 | 1.8 | 1.8000000000000005 | 70 / 71 | 33.497% | +0.979 pp |

The other 17 games matched the displayed row. No archived value was changed. These are the later workbook's estimates. No link to the October 6 segment research, current Day-0 champion or V15 release is established by these cells. No accuracy tests, market-relative calibration, confidence intervals, clustering or multiple-testing adjustment apply to this deterministic verification. No scores were graded. Next [check the scope and model dependencies of this lookup across the 301 original records](2026-12-29-nhl-workbook-lookup-protocol.md).

## Current watch and decision

[At 3:41:41 p.m. Central](2026-12-29-nhl-prospective-watch.md) all 11 December 29 games remained pregame. The first scheduled starts are 6 p.m. Central. The 11 Day-0/V15 pairs remain sealed, 16 across two dates. SQLite SHA-256 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20. The 2,043-object registry inventory and 3,901 payloads still identify only the known older generator. The targeted Drive search surfaced the already checked November 23 workbook. No authenticated October 7 dispatcher, complete boundary rules, precedence, missing-input behavior or qualifying forecast receipts emerged. Keep v0.1 replay and dependent discovery blocked. Day-0 remains champion. No tier, probability, sizing, settlement or application changes.

## Reproduction and limitations

Use the [verifier](../reproduction/nhl-2026-12-04/workbook_forecast_evidence.py) with the original workbook bundle, restricted source projections and the [19-game evidence](../reproduction/nhl-2026-12-04/schema_market_slate_versions.csv). From the reproduction directory run

```powershell
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python market_coverage_registry.py C:/Github/Sports-Betting/data/gambling.sqlite
python market_coverage.py
python -m unittest test_workbook_forecast_evidence test_schema_market_support test_workbook_market_origins -q
python workbook_forecast_evidence.py --save
```

The first request stopped on missing revision metadata. Direct retries for 24673 returned 404. Provider listings exposed 17 and then 18 revisions, neither including 24673. Do not substitute another revision. The first November extraction used a different header order than the archive. A header validation stopped the intermediate reader. Re-read 27193 with the verified version headers. Keep only the 13 mapped rows on November 25 and columns C, K through AE, AM and AN. The private projection in Gambling/outputs/NHL_WORKBOOK_FORECAST_20261229T2144Z/27193.json includes the source file ID, modification time, version, header, row count and original row numbers. The forecast verification applies to displayed values at their reported precision.

| Evidence | SHA-256 |
|---|---|
| Original XLSX | 4a3373161a80740f350b020ad3bf970b63025d9fa4e7e05452a94da161696159 |
| October 5 payload | d636be8a99598493515b1a760ceef6d1628061828ed575dd4bcafc3f3a8e721b |
| Rebuild script | 761bd9e1a345672f79edd2f150dc1aeca5b06b8c7ffcf633e29f0005ee337b3b |
| Restricted 27193 projection | a66a90e7842c5aa6aec671d9fde4913484581837bbdf36f42378dcd6769aec9b |
| Game ledger | 6a47d4fd5e6cd322112822c6c1a0c38237e71f2f6eed2a98d4a6b609a7727ea5 |
| Slate summary | 741bba60aa23954b67cd2c250a55105030ea6e4a1da9ccba8af89551869164a9 |

Two runs reproduced both output hashes. All 25 focused tests, seven market coverage checks, four pre-2023 tests and eleven run-pin tests passed.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 780 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 3:49:51 p.m. Central.
