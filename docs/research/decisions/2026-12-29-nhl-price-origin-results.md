# Fifteen training prices and twenty historical test prices matched pregame Bovada terms

December 29, 2026 from 4:27:17 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 892545f1779836f1c280b2dd9270686f772b9a79. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**Only 30 of 94 historical price groups contain even one training game with independently observed matching terms. The maximum is four.** The original 50-game minimum measures historical sample size. No group has 50 independently matched prices. A matching timestamped price verifies that Bovada displayed those terms. It cannot date the workbook entry, establish where the model got the price or prove the forecast was issued before the game.

## Four seasons with original bookmaker evidence

Executed the [origin protocol](2026-12-29-nhl-price-origin-protocol.md) after rereading the [Gambling cleanup and model progress conversations and archived NHL Model](2026-12-29-nhl-original-training-sources.md). NHL Data Clean remains an unconfirmed title. Matched the October 5 workbook and closing archive choices to the October 6 training base and the recorded selections. Preserved the development, schema selection, forward and previously inspected historical test roles.

| Season and role | Games with captures | Calendar weeks | Distinct game-market pairs | Complete original terms on those pairs | Exact at selected capture | Exact at any capture | Exact with both prior games finished at some capture |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2020–21 development | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2021–22 development | 20 | 4 | 60 | 59 | 15 | 15 | 15 |
| 2022–23 selection | 21 | 7 | 63 | 6 | 0 | 0 | 0 |
| 2023–24 forward | 93 | 11 | 279 | 0 | 0 | 0 | 0 |
| 2024–25 historical test | 104 | 9 | 312 | 22 | 10 | 20 | 12 |
| **Total** | **238** | **31** | **714** | **87** | **25** | **35** | **27** |

The [852 captured pairs](../reproduction/nhl-2026-12-04/price_origin_ledger.csv) come from 43 archived responses, 284 three-market boards, 240 bookmaker event IDs and 238 physical games across 53 dates. All retained observations mapped to the original physical game ID and ordered teams. Board and price IDs can change between captures. The table counts a game once per market. Only complete main-market pairs with the same handicap or total and both signed prices from one capture can match. We used the away handicap convention for PL and Over then Under for totals.

- Of 714 distinct captured contracts, 627 lack complete original terms. On a capture basis, 729 lack an original source, one is incomplete, 13 have a different line, 60 have different prices on the same line and 49 match. The 49 matches collapse to 35 contracts on 29 games in five weeks. All 35 are workbook records. No price was substituted.
- All 15 development matches occurred on nine games. Two other early PL games had incomplete workbook prices. Their original master used a separate closing pair, which differed from the captured pair in both cases. Seattle at Vegas on November 9, 2021 still lacks a valid original Under. The complete captured total is separate evidence.
- All 20 test matches are totals in the week beginning October 7, 2024. Ten match only in another edition. Of the ten selected matches, four clear the prior-game timing check. Eight additional games clear that check only at a different matching capture. This reproduces [the four versus twelve timing result](2026-12-29-nhl-market-coverage.md). No forecast issue time was established.
- The [contract table](../reproduction/nhl-2026-12-04/price_origin_contracts.csv) separately retains 85 matches on 29 games from [dated first-sheet projections](2026-12-29-nhl-schema-market-results.md). All are in 2022–23, with 27 ML, 29 PL and 29 OU pairs. Two totals pushes were outside the original training counts. There is no game-market overlap with the Bovada captures. The [weekly and seasonal ledger](../reproduction/nhl-2026-12-04/price_origin_calendar.csv) includes all 6,551 scheduled games in each market, even weeks with no captures.

## How much of the original support depends on each source?

Keep the recorded 2024–25 choices fixed. Omit each training source separately. A drop below 50 measures dependence on that source. The test observations used here are the original 108 price records across 59 games. No replacement choices were inferred.

| Market | Workbook | Unspecified closing book | Training games with captures | Matching terms | Previously supported groups | Below 50 without workbook | Below 50 without closing archive | Test records exposed without workbook |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ML | 2,063 | 581 | 22 | 4 | 21 | 10 | 0 | 6/37 |
| PL | 1,980 | 661 | 22 | 6 | 21 | 9 | 1 | 3/12 |
| OU | 1,570 | 0 | 21 | 5 | 12 | 12 | 0 | 59/59 |

[Source removals](../reproduction/nhl-2026-12-04/price_origin_summary.csv) give the same threshold crossings after the [previous union exclusion](2026-12-29-nhl-price-support-results.md). Without workbook prices 31 of 54 qualifying groups lose support, affecting [68 records on 59 distinct games](../reproduction/nhl-2026-12-04/price_origin_exposure.csv). All qualifying totals groups become empty because the closing source did not supply paired totals. Without closing prices one PL group drops from 60 to 48, the late regular-season home underdog group with forecast gap from −0.5 inclusive to 0.5 exclusive. It was unused in this test. Zero fixed test choices drop below 50 on removing closing prices.

The [94 groups](../reproduction/nhl-2026-12-04/price_origin_groups.csv) overlap by design. A game contributes once at each depth. Only 25 of 108 test records used a group containing any matching training terms. The [98 early home favorites at −250 or shorter](../reproduction/nhl-2026-12-04/price_origin_favorites.csv) comprise 42 workbook and 12 closing observations in 2020–21, 16 and one in 2021–22, 27 and zero in 2022–23 and none in 2023–24. None of those 98 has an independent Bovada capture or pregame workbook confirmation in this evidence set. No historical test is a fresh holdout.

## Evidence boundaries and next step

The [four earlier receipts](../reproduction/nhl-2026-12-04/early_boards_receipts.csv) retain the original URL, Wayback capture, archival request, raw digest and separate recheck request, receipt and digest. Original receipt times are unknown for these four initial downloads. The saved headers and decoded responses matched on recheck. The May 17, 2022 response had a different wire digest because one copy was compressed. [Later receipt references](../reproduction/nhl-2026-12-04/edition_market_pairs.csv) retain both timestamps and URLs. The timing check on earlier games uses both clubs’ previous game end bounds. No retrospective forecast or bookmaker substitution. No validation of actual wager P&L.

The [registry scan](../reproduction/nhl-2026-12-04/market_coverage_registry.csv) covered 2,043 objects and 3,901 payloads. Only the earlier generator matched. Targeted Drive search returned the known November 23 workbook. The current history listing exposed 14 existing versions, 27095–27485. The v0.1 endpoints, missing-input rules, precedence, dispatcher and verified issuance remain unresolved. Leave replay and dependent discovery blocked. No changes to Day-0, authorizations, application or sizing. Next [check sensitivity to the market margin adjustment](2026-12-29-nhl-anchor-margin-protocol.md) on fixed comparable historical forecasts.

[Pregame check](2026-12-29-nhl-prospective-watch.md) at 4:27:32 p.m. Central confirmed all 11 December 29 pairs before the first 6 p.m. starts. Sealed outcomes. SQLite SHA-256 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20.

## Reproduction

Follow the [source and calendar checks](2026-12-29-nhl-price-support-results.md). The four registry, five workbook, five source and three calendar reports matched their earlier digests. Reproduced 60 earlier observations, all 792 later observations and the seven historical schema reports from original inputs. The [origin verifier](../reproduction/nhl-2026-12-04/price_origin.py) validates those pinned ledgers. Run from its directory with the original private archives.

```powershell
python early_boards.py
python edition_market_provenance.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python schema_market_support.py
python -m unittest test_price_origin test_price_group_support test_price_calendar_blocks test_edition_market_provenance -q
python price_origin.py
```

All 35 focused tests, seven market coverage tests, four pre-2023 tests and eleven run-pin tests passed. Two final runs including the write-once save agreed. Independent checks reproduced all 35 exact contract matches and reconciled weekly to seasonal totals. Protocol SHA-256 a3fb7d47482ca1f2ee8fc563abaa19940d45038b82d26babf4033cad8abc94ba.

| Output | SHA-256 |
|---|---|
| Captures | 0b751b5a6031c56886ed063b97435b0f1196de11a1f2a1de1dd5434968b0d0de |
| Contracts | 56f27c2cbfd5583b603869b536ace892bd96a16196dfe8a7dbd62c5488f433df |
| Calendar | 39346d74234fe64390f820eecff9424f53465decc5de6b9f7840fc9935c2757f |
| Groups | 86c072bd0a662315483f079332b6e1cd17dc9b72e6a5b3d6db7d657961034e5d |
| Source counts | f21363bc600bcecd66c871565c780595d02e77af6ed801c93bf60d79c95ec05a |
| Early home favorites | c2998993a1ed02223d3074c6dec3465c03668bb0bfac662e9f38c53edf82e07a |
| Test exposure | db8348a8695cc97d5f7b7a27c913e7e61b14624d7cd181376ae4ba5555486375 |

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 846 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. All twelve source scenarios matched a separate aggregation of group counts and records. Verification completed at 4:35:11 p.m. Central.
