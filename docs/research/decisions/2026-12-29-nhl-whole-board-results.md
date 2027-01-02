# Does the archived price choice change the NHL totals comparison?

December 29, 2026 · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting at 494de2966dd031f83cbbe43ab077e32e2fad3fbd · main a49a4a255f3df1a775e8b55cc466081980d8decd · From 15:32 UTC

**The count model and market switch places depending on capture time.** Changing the complete response on just three of 21 dates moved the reference model from 0.001035 better than the market to 0.000293 worse in mean log loss. The prior-season correction trailed the market under every choice. All nine games with alternatives belong to a single linked group. Retain Day-0, current authorizations and the original latest-complete comparison. No betsheet, tier, Kelly or cash P&L change.

## Can matched prices date a workbook forecast?

Revisited [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and the archived NHL Model](2026-12-29-nhl-original-training-sources.md). The closest Gambling title to NHL Data Clean remains Cleanup NHL Dataset Modeling. The 2024–25 games were in the originally designated holdout. The outcome evidence has already been examined. Preserve [historical worksheet terms](2026-12-29-nhl-four-workbook-delivery-leads.md) separately from archived Bovada observations and separately from any forecast receipt.

- Chicago at Utah, row 2599. Total 6 at −122/+102 matched on August 30, September 7, October 2 and October 7, 2024. Event 13912670 and both price IDs 17532984758 and 17532984757 were identical in all four responses. This does not demonstrate continuous availability.
- NY Rangers at Pittsburgh, row 2601. On October 7 at 18:11:30 UTC the total was 6 at −115/−105. It changed to −117/−103 on October 9 at 13:40:22 and returned to −115/−105 at 18:11:16. Event 14015155 was unchanged. Over price ID 17729771671 became 17999590208 and then 18004614331. The matching endpoints correspond to different price records.

**Neither row identifies a unique forecast time.** No workbook terms, quote IDs or forecasts were filled by inference. [Source ledger with capture, retrieval, URL, body hash, event and both side IDs](../reproduction/nhl-2026-12-04/edition_market_pairs.csv).

## Observed market movement

The [movement protocol](2026-12-29-nhl-whole-board-protocol.md) preceded the capture comparison. Rebuilt the [previous complete-date study](2026-12-29-nhl-complete-lines-results.md) from 39 raw bookmaker responses and 305 official game start reports. Retained 36 earlier game observations across ten earlier complete date and response combinations. Both boards must pass the team history, league input and start-time checks on every game. Excluded two observations on January 17, 2024 for an earlier board with unavailable prior results. Both boards failed on October 10 and 11 for another 13 observations. The 21 remaining observations are repeated measurements of nine physical games on October 4, 8 and 9, 2024.

[108 earlier versus latest comparisons including exclusions](../reproduction/nhl-2026-12-04/whole_board_comparisons.csv) · [27 game and market histories](../reproduction/nhl-2026-12-04/whole_board_games.csv) · [Summary](../reproduction/nhl-2026-12-04/whole_board_summary.csv)

Each row below starts with nine games, one equal weight per game. Compare first and last eligible complete responses. Normalize implied probabilities across both sides on identical lines only. Changes are final minus first in percentage points. Price changes count either side. ID changes count a change in either price ID, independently of visible terms.

| Market | Line changed | Price changed on same line | Same terms | ID changed | Comparable | Mean signed | Mean absolute | Largest absolute |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Home ML | 0 | 9 | 0 | 9 | 9 | −0.53 | 1.78 | 4.69 |
| Home PL | 1 | 7 | 1 | 9 | 8 | −0.59 | 1.42 | 3.34 |
| Over | 3 | 3 | 3 | 8 | 6 | −0.18 | 0.54 | 1.09 |

Pittsburgh moved from −103 to +120 on ML, the largest shift at 4.69 points. Colorado at Vegas changed the home puck line from −1.5 to +1.5. Boston at Florida and the Rangers at Pittsburgh returned to their original OU prices after intervening moves. One ML, one PL and three OU ranges were wider than the endpoint differences on comparable lines. St. Louis at Seattle and Boston at Florida had different event IDs across captures. Preserve their distinct receipts.

## Repricing the same historical cohort

The [sensitivity protocol](2026-12-29-nhl-capture-range-protocol.md) was fixed after observing market movement and before scoring alternatives. Used NHL-COUNT-TIE-OFFSET-v1 as reference and NHL-COUNT-MEAN-RATIO-v1 as the corrected version. The expanding forecasts and 1,400-game prior-season adjustments were reproduced with the original June 14, 2023 02:56 UTC and June 25, 2024 02:54 UTC cutoffs. Every alternative followed its training cutoff and preceded scheduled, reported and bookmaker starts. This is a historical reconstruction. No evidence establishes an original forecast receipt at these times.

[21 alternative totals](../reproduction/nhl-2026-12-04/capture_range_alternatives.csv) · [36 capture combinations](../reproduction/nhl-2026-12-04/capture_range_scenarios.csv) · [117 unaffected games](../reproduction/nhl-2026-12-04/capture_range_fixed.csv)

Each date uses one complete response across all games. There are 3 × 4 × 3 choices. Nine combinations have capture times out of order across slate dates. The remaining 27 yield the same bounds. Winnipeg at Edmonton finished with six goals, an Under at 6.5 and a push at 6. St. Louis at Seattle stayed Under and Calgary at Vancouver stayed Over through line changes. Pushes enter three-way scores and are excluded from binary scores. Lower loss is better.

| Choice | Games | Decisions | Pushes | Market | Offset | Ratio |
|---|---:|---:|---:|---:|---:|---:|
| Latest complete, original | 126 | 121 | 5 | .698349 | .698341 | .703180 |
| Earliest complete | 126 | 122 | 4 | .696899 | .695864 | .700404 |
| Excluding all nine variable games | 117 | 114 | 3 | .698243 | .698605 | .703345 |

| Log loss difference | Minimum | Maximum | Below zero out of 36 | Below zero out of 27 in time order |
|---|---:|---:|---:|---:|
| Offset minus market | −.001035 | +.000293 | 30 | 21 |
| Offset minus market, dates equal | −.001792 | +.001166 | 18 | 12 |
| Offset minus market, price changes alone | −.000185 | +.000464 | 10 | 7 |
| Ratio minus market | +.003505 | +.005132 | 0 | 0 |
| Ratio minus offset, three-way | +.004365 | +.004622 | 0 | 0 |

The price-only diagnostic holds original terms on changed lines. It cannot represent one complete response. Small price moves alone can reverse the ranking. Each scenario contains 16 or 17 Monday-week groups after joining weeks with a shared response. All varying games are linked across the full set of captures. The counts are neither probabilities nor independent trials. No new tests, confidence intervals, multiplicity claims or timing selection. The original four Holm-adjusted tests remain the comparison of record. No prospective outcomes accessed.

## Checks and sources

From docs/research/reproduction/nhl-2026-12-04 with the archived Gambling inputs, run [python whole_board.py](../reproduction/nhl-2026-12-04/whole_board.py) then [python capture_range.py](../reproduction/nhl-2026-12-04/capture_range.py). The first sensitivity run stopped before writing any scores because the reloaded lead time was text. Converting that field to integer seconds restored byte equality with the original 126 forecasts. [Focused tests](../reproduction/nhl-2026-12-04/test_whole_board.py) cover price normalization, changed contracts, reversals, group linkage, duplicate and partial dates, and push handling.

| File | SHA-256 |
|---|---|
| Market comparison design | ce4763a26760db8961d5c6cbf09f42e783a6cf89d55b52b1e672b58fd0209270 |
| Sensitivity design | 0d0ed19eb151fd06e0791d4e0afedefb96ec64aa3f3912d850d75259d0aca3f3 |
| Original pairs | f1311d2bee79bd347adbb10b89ed54f4723b8795e8994f88734f7973d6ef4bd0 |
| Original forecasts | 5fc9f6423d79683fe1200e9e7f0aa90bb6019af8ccdeed6a977ade8ec1acc2dd |
| Comparisons | 812a0c9707977cefaed2097423f9b86e38538f34540fb3d14845e22c216b6b49 |
| Game histories | 3ab899b3b151548b256f8a6024380d83194fc2b71f056b7cd5ab5a4ac19e7910 |
| Summary | 07293e4709a2a711d36ab99ca9e12e2ecce7d717edba4bd7a904ba5c1d8be9cf |
| Alternative totals | 5f0cb8debe8e87204039ecac5f46bd0c3d93ef860d67ebd966ac0c1b0ef11fe1 |
| Scenarios | 223fc9254ad84da56207dcf410e2910bac826fb3f7ee5051bdc4046a42c5bdd2 |
| Unaffected games | aa38c2e11e5a5e74c6c9b12bf3e5a249929f8cd10cac316b54023ba7e7ff4204 |

## Original registry and saved page audit

[Six dated messages identify nine distinct v0.1 names](2026-12-29-nhl-version-mentions.md). The October 6 NHL_OU_OVER_W8PLUS hypothesis is separate from the October 7 consensus. The full dated registry payload, range endpoints, missing-input behavior, dispatch order and historical forecast issuance remain unresolved. Replay and dependent discovery stay blocked.

Ran [python whole_board_assets.py](../reproduction/nhl-2026-12-04/whole_board_assets.py) on the mounted Analytics/Gambling/Data archive. The nested bovada-lines/Daily_Lines directories contain 4,697 Bovada companion files across 129 folders and 1,510 unrelated Hockey Reference companion files across 11 folders. [Folder comparisons](../reproduction/nhl-2026-12-04/whole_board_folders.csv) verified all 4,660 companions from the prior matched-page inventory plus 37 in the November 4, 2022 folder without a matching page. Verified all 362 saved-resource fingerprints against this population. Two separate May 2022 folders in bovada_scrape/Bovada_Pages contributed another 64 files, matching the separate inventory.

[Collection counts and digests](../reproduction/nhl-2026-12-04/whole_board_collections.csv) show 576 distinct Bovada bodies in the nested collection and 32 in the separate pair. Across the two collections 634 and eight files respectively contained at least one screened string. Zero parsed JSON objects or arrays and zero matches for the targeted numeric identifier, American price, populated display group or capture-time patterns. A keyword alone is insufficient. No recovered response or additional eligible price. This screen cannot exclude other encodings or content outside these directories.

The initial scan read each file as bytes. The repeated comparison used the private per-file digest and marker cache in Gambling/outputs/NHL_COMPANION_SCREEN_20261229T1535Z for Daily_Lines and reread the separate May pages. To repeat from original bytes, direct CACHE to a fresh folder before invoking scan and audit. The public ledgers include aggregate fingerprints only. Folder ledger SHA-256 b5a973432bd6aa87c84c7fb9753b03167210ec3321b3cd0de44fe9bcab0700bc and collection ledger f3858731d2f4945c740da42eb527470b4984831e32edb0a70ac7ef8f022a55a1.

All six market and scenario outputs reproduced byte for byte. Both companion summaries reproduced. The focused command python -m unittest test_whole_board -q passed 14 tests. [Pregame checks](2026-12-29-nhl-prospective-watch.md) found all 11 pairs intact. Next, [check V13 margin calibration at the four observed handicap thresholds](2026-12-29-nhl-gs-handicap-protocol.md).

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 451 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 9:52 a.m. Central.
