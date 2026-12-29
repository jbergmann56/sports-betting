# Which historical NHL markets can be tied to a forecast?

December 29, 2026 · Started 11:44:47 a.m. Central · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at fea17c59e17e90b8336869ad5f3d6fdc5a12996b · main a49a4a255f3df1a775e8b55cc466081980d8decd

**Zero of 12,594 game and market combinations have a verified issue time for the archived forecast paired to a qualifying Bovada quote.** Four selected totals cleared every earlier check. Allowing other editions raised that to 12 games. All 12 fall in the week beginning October 7, 2024, in the previously inspected test season. This is one calendar block. Keep Day-0 as champion and preserve original authorizations, release files, probabilities, daily sheets and sizing.

## First reason each comparison stops

Followed the [predeclared audit](2026-12-29-nhl-market-coverage-protocol.md), SHA-256 4b38ec2ec97556caa26f224cf1966daca6813924e589f79fbc18b54a9dbebcbc. Each row below covers 4,198 games. Columns are mutually exclusive, evaluated left to right. The final column is still blocked. A missing issue time does not prove the forecast never existed.

| Market and scope | No paired quote | Inputs unconfirmed | No price forecast | Line differs | Prices differ | Issue time unverified |
|---|---:|---:|---:|---:|---:|---:|
| Moneyline, selected or any | 3,980 | 43 | 173 | 0 | 2 | 0 |
| Puck line, selected or any | 3,980 | 43 | 173 | 1 | 1 | 0 |
| Totals, selected | 3,980 | 43 | 158 | 3 | 10 | 4 |
| Totals, any | 3,980 | 43 | 158 | 0 | 5 | 12 |

Across the selected boards 11,940 of 12,594 lack paired quotes. Another 129 fail historical input checks, 504 lack an original price forecast, four have incompatible lines, 13 have incompatible prices and four lack only issuance evidence at this stage. Eligibility for the v0.1 registry would separately require the missing frozen rules. No game in the unpriced population was classified as a pass.

[All physical games by market](../reproduction/nhl-2026-12-04/market_coverage_games.csv) · [Edition and side IDs](../reproduction/nhl-2026-12-04/market_coverage_editions.csv) · [Season and market totals](../reproduction/nhl-2026-12-04/market_coverage_summary.csv) · [Monday blocks](../reproduction/nhl-2026-12-04/market_coverage_weeks.csv)

## What the original training data cover

Reopened [the Gambling sources and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Verified the 6,551-game master and the original 13,604 historical segment forecast rows. Of the 4,198 games in this comparison, 363 were in the original workbook and 3,835 were reconstructed. Of the 218 with verified quotes, 194 were reconstructed. Retain the historical training design. The 2022–23 season was used to select schemas. The 2023–24 forward comparison was part of development. The 2024–25 test has already been inspected. Each archived forecast was fitted and calibrated through the preceding season only. The later direct ML repair is a separate edition.

| Season | Games | Games with quotes | Original price forecasts ML / PL / OU | With a paired quote ML / PL / OU |
|---|---:|---:|---:|---:|
| 2022–23 | 1,400 | 21 | 301 / 300 / 301 | 2 / 2 / 2 |
| 2023–24 | 1,400 | 93 | 0 / 0 / 0 | 0 / 0 / 0 |
| 2024–25 | 1,398 | 104 | 37 / 12 / 59 | 0 / 0 / 22 |

Only 28 of 1,010 original price forecasts intersect a paired quote. This figure applies to the segment archive. It does not describe later Day-0 or V15 coverage. For the separate structural forecasts (home ML, home −1.5, Over 6.5), 175 / 104 / 64 selected games cleared the timing and line checks, across 23 / 20 / 17 weeks. Allowing all editions raised those counts to 175 / 106 / 65. None has a verified forecast receipt. Original exact totals prices before the input screen occurred on 10 selected or 20 distinct games across all editions. Requiring the inputs reduces those counts to four and 12. The earlier [24-hour sensitivity](2026-12-29-nhl-early-quotes.md) further reduces them to one and two.

The October 7 V3 direct master has ML pairs for 4,195 games here. Of the 218 with verified Bovada quotes, 217 have a V3 pair from another bookmaker. **Ten match both prices numerically** (seven BetMGM, two DraftKings, one bet365). This is a cross-source identity check. The [earlier V3 audit](2026-12-20-nhl-historical-v3-ml-price-overlap.md) used 203 games. No substitution, attribution to Bovada or new training data.

## Counting and timing controls

Reverified all 272 snapshots in 41 retained responses, 816 paired markets, 1,632 sides, 27 covered weeks of 112. Only the original 218 selections enter the primary counts. All editions use the same schedule, complete-date cutoff and [historical input check](2026-12-29-nhl-early-quotes.md). Each alternate is evaluated in isolation. Report the furthest point reached on any single observation for sensitivity. A different observation can fail an earlier check. Do not add those overlaps to first failures.

The games table uses p_first for price-dependent forecasts and s_first for structural forecasts. The overlapping flags indicate at least one observed failure, or for no_track the absence of a forecast on the full schedule. Only compare prices for eligibility after line agreement. Blank comparison fields mean unavailable or inapplicable. Check editions for raw side equality and the source tables for actual terms. Join on game, capture UTC, response digest, book event and market to [earlier quotes](../reproduction/nhl-2026-12-04/edition_market_pairs.csv) or [newer inventory](../reproduction/nhl-2026-12-04/early_quotes_markets.csv). A single retained response may cover multiple games or weeks. The [linked receipt groups](../reproduction/nhl-2026-12-04/early_quotes_blocks.csv) remain relevant for future inference. No new outcomes, tests of skill, uncertainty intervals, multiple comparisons, tier assignments, cash results or model fits in this inventory. The [earlier seasons](2026-12-29-nhl-early-quotes.md) including 54 excluded sides are outside all counts.

## Registry and live checks

The read-only SQLite snapshot (SHA-256 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20) contains 708 NHL quote records, all with capture year 2026. The [expanded registry search](../reproduction/nhl-2026-12-04/market_coverage_registry.csv) checked all 2,043 model-internal and public market objects by SHA-256 and size. It searched 3,901 payloads including contents of 165 ZIP containers and one gzip. Only one of nine literal signatures matched. It names the [older six-track generator](2026-12-29-nhl-champion-registry-lineage.md) in models/segment_nhl.py, SHA-256 daff0ce38266d27d0567b1f452c1cda53743c6739acc18e4bf21470206e28657. Literal search cannot exclude other names or encodings. No executable v0.1 dispatch order, missing-value rules or original interval definitions recovered. Leave replay and dependent discovery blocked.

At [11:45:54 a.m. Central](2026-12-29-nhl-prospective-watch.md) all 11 December 29 games remained pregame. Rechecked the 44 inputs for NHL_V11_BETSHEET_AUTHORITY_20261128 and the pinned Day-0 OU V1/V15 Conditional Count V6 pairs. No changes. First starts at 6 p.m. Central. Continue checks through January 17. Next [test whether archive coverage changes the historical Day-0 comparison](2026-12-29-nhl-day0-coverage-protocol.md).

## Reproduction

From [the reproduction directory](../reproduction/nhl-2026-12-04/market_coverage.py), use the original local packages and the matching database snapshot. The forecast file digest is d79c2470637b94667948698c4dabd824ee230636d16ea4121b34d651aadcf902. Source package hashes are cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96 and 508bde322897706e25da16e6ccc4f13c4c863caa06382a3cee9e6be10ac65bd2. Two runs reproduced the same five output hashes. The database inventory check fails on new objects to preserve this snapshot.

```powershell
python early_quotes.py
python early_quotes_linkage.py
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python market_coverage_registry.py C:/Github/Sports-Betting/data/gambling.sqlite
python market_coverage.py
python -m unittest test_market_coverage -q
```

Seven focused tests passed. From root, `python -m unittest discover -s tests -p "*pre2023*.py" -q` passed four tests and `python -m unittest discover -s tests -p "test_nhl_run_pins.py" -q` passed eleven.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 536 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 11:53 a.m. Central.
