# How much of the V2/V3 puck-line comparison could use retained prices?

December 29, 2026 from 2:52:42 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 9c9068e877c4d698a0a3482330b0c42e0645b042. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**At least 108 and at most 124 of 192 distinct selected games would have lacked retained puck-line pairs, conditional on the archived counts.** The reports are arithmetically possible. Their individual selections, prices and forecast issuance are unverified. Across all 4,198 fixtures, only two games with a retained puck-line pair have verified pregame Bovada boards. Neither matches the signed line and both prices. This evidence cannot validate the historical returns or support a promotion.

## What is directly verified?

Followed the [predeclared audit](2026-12-29-nhl-pl-cohort-protocol.md), SHA-256 9252f5f4656dfb461cc8659786af0d2fc49160d8f8c9be0f91fd98f952eed80b. Revisited [Gambling cleanup and NHL Model](2026-12-29-nhl-original-training-sources.md). Rechecked both [frozen master files](2026-12-29-nhl-live-identity-results.md) and every paired PL board against original response bytes, ordered teams, official start, earlier capture cutoff, event, market, outcome and price identifiers. Each raw response has a separate [source receipt](../reproduction/nhl-2026-12-04/summer_coupons_sources.csv). All 6,551 analysis-week labels agree across the two masters.

| Season ending | Original role | Official games | Retained PL | ML only | Neither | Games with Bovada PL | Captures |
|---|---|---:|---:|---:|---:|---:|---:|
| 2023 | Development | 1,400 | 300 | 1,099 | 1 | 21 | 21 |
| 2024 | Development | 1,400 | 0 | 1,398 | 2 | 93 | 97 |
| 2025 | Inspected holdout | 1,398 | 12 | 1,386 | 0 | 104 | 154 |

The [coverage table](../reproduction/nhl-2026-12-04/pl_selection_coverage.csv) counts calendar weeks from Monday and deduplicates by game. The [272 observations](../reproduction/nhl-2026-12-04/pl_selection_editions.csv) cover 218 games in 41 responses. Of these games, 215 have ML only in the master, one has neither and two have PL pairs. The last two are from one response on October 21, 2022 at 01:05:30 UTC, SHA-256 8955fb484175e654ecae0ae4e6d1b41cc2c6870728ace9e844684d71009cd9f8.

- Winnipeg at Vegas, game 2022020070, Bovada 10957123. The workbook and Bovada agree on Winnipeg +1.5. Workbook away/home prices were −145/+125 and the book showed −135/+115.
- Tampa Bay at Florida, game 2022020071, Bovada 10881313. The workbook lists Tampa Bay +1.5 and the book lists −1.5. This is a different contract. Both workbook capture times are unknown.

## What can be inferred only under the original claims?

Assume one selection per model per game from the same 4,195 eligible fixtures, with weeks 1–7 as stored. Assume the [original chat](https://chatgpt.com/c/6ada20ea-b618-83ea-8368-8467abee1f54) used “observed” to mean the later master's retained PL pair and used an estimate on ML-only rows. A retained pair does not establish bookmaker identity. No game-level membership was assigned.

| End year | Early PL / ML only | V2 / V3 selections claimed | V2 possible retained | V3 possible retained | Early games with Bovada |
|---|---:|---:|---:|---:|---:|
| 2023 | 295 / 43 | 49 / 56 | 6–49 | 13–56 | 3 |
| 2024 | 0 / 326 | 40 / 40 | 0 | 0 | 0 |
| 2025 | 12 / 302 | 21 / 22 | 0–12 | 0–12 | 39 |
| **Total** | **307 / 671** | **110 / 118** | **6–61** | **13–68** | **42** |

These first ranges use season counts alone. For example, 2023 has only 43 early ML-only alternatives. At least six of V2's 49 and 13 of V3's 56 would need retained pairs. The 42 Bovada overlaps span four Monday weeks, with 87 observations, and are a ceiling for potential game matches. No selection membership or shared quote timestamp follows.

The [joint bounds](../reproduction/nhl-2026-12-04/pl_selection_bounds.csv) additionally assume the reported 44 retained V2 selections, 50 retained V3 selections, 35 agreements split 21/10/4 and one shared game with opposing sides. The calculation allows that conflict in any season, counts shared physical games once and requires both source groups to have room for the combined selections. It enumerates feasible source counts, without outcomes or probabilities.

- The shared 36 games can contain 10–26 retained pairs. Subtracting this overlap from 44 + 50 yields 68–84 distinct retained games, leaving 108–124 ML-only games out of 192. Those are logical bounds, not confidence intervals.
- The 2023 subset must contribute 32–44 retained games for V2 and 38–50 for V3. All 40 selections per model in 2024 require estimated prices under these assumptions. The union in the 2025 holdout must include at least 26 ML-only games.
- Replacing the recorded cutoff with 49 days from the first scheduled game removed 21 retained games in 2023. It changed none of the combined bounds. No source weeks were overwritten.

## Recovery and authority

The [content scan](../reproduction/nhl-2026-12-04/pl_source_scan.py) used the sealed [local inventory](2026-12-29-nhl-schedule-id-results.md) and registered market and model inputs. [Scope](../reproduction/nhl-2026-12-04/pl_source_scan_scope.csv) includes 48,566 checked payloads after per-source file deduplication, 374 excluded members, two oversize cases and three archive failures. The [259 leads](../reproduction/nhl-2026-12-04/pl_source_scan_hits.csv) comprise 212 broad column matches, 46 line-count candidates and one router mention. No candidate at 110, 118 or 4,195 lines passed the generic header screen. The 192-row file was NCAABB scores. The 6,545-row file was an NHL ML population. The router string appeared in registry_recovery_audit.py, SHA-256 e7ed617550ac13fe541c134e6ddf7d82bb49716b759d311230d727181f958eec, in an integration archive. It lists search terms. Line counts are a screening device and can miss formatted exports. Targeted Drive and two new local file checks also yielded no original ledger or v0.1 dispatch.

SQLite 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20 records NHL_PL_DAY0_V1_20261025 as scoring champion and NHL_PL_V1 as challenger, both effective October 26, 05:00 UTC, recorded November 11. Both lack wagering authorization. Reverified Day-0 code ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579 and authority e1190a673ef54a42b1145c83add783ff30bc56bf6f6179c7068b27e795808424. The earlier October 22 chat description cannot replace these records. No changes to models, sizing, application or original decisions.

No outcomes, calibration tests, clustering inference, multiple testing, tiers, profit or stake evaluation in this provenance check. Keep [pregame pairs](2026-12-29-nhl-prospective-watch.md) sealed. No verified October 7 rules, endpoint and missing-value behavior, dispatch order or matched pre-quote issuance. Leave v0.1 and discovery blocked. Next [check V1 training and signed contracts](2026-12-29-nhl-pl-v1-protocol.md).

## Verification

From the reproduction directory with the archived sources and the existing private inventory. [Bounds implementation](../reproduction/nhl-2026-12-04/pl_selection_bounds.py) and [tests](../reproduction/nhl-2026-12-04/test_pl_selection_bounds.py).

```powershell
python market_coverage_registry.py C:/Github/Sports-Betting/data/gambling.sqlite
python market_coverage.py
python -m unittest test_pl_selection_bounds test_pl_cohort_lineage test_early_quotes test_market_coverage -q
python pl_selection_bounds.py --save
python pl_source_scan.py --save
```

All 32 focused tests passed, including independent exhaustive enumeration on up to five labelled games. Repeated runs reproduced the five output hashes including bounds 19785254d12b2b710abd8171b2f443053f271abb212f3ca29b8bcc62f3c44bee and content hits 079a9c42bd368788aef5c3365fa75f606a899ece2db5129868f5c874771c6649. Four pre-2023 checks and 11 run-pin checks passed.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 726 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 3:01 p.m. Central.
