# Shared Bovada captures and historical NHL validation boundaries

December 29, 2026. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 37f7dd3293d385af9482ee170e08db4ea83b0e26. **Five responses span two game weeks. No linked group crosses seasons.** An analysis that treats weeks as independent can therefore separate games that share acquisition conditions. Preserve those links before making further market comparisons.

## Identity and coverage

Followed the [historical source map](2026-12-29-nhl-original-training-sources.md) and extended the [capture-date audit](2026-12-22-nhl-historical-capture-date-coverage.md) to [all retained editions](2026-12-29-nhl-edition-market-provenance.md). Reverified 39 original response hashes and request, retrieval and capture times, the [two-sided market ledger](../reproduction/nhl-2026-12-04/edition_market_pairs.csv) SHA-256 c01d044e0fd7a91fc0f2ea065faea65f1b85bf35bd840b3ddb80929848b227fb, both team identities, game-specific and complete-slate cutoffs, bookmaker deadlines and the [24-hour timing check](2026-12-29-nhl-edition-24h-workbook.md). Original exclusions remain, including the postponed Chicago–Buffalo listing. The comparison uses no forecast scores or betting returns.

For each bookmaker ID require one consistent parent identity. Event IDs map to physical games, market IDs to events and markets, selection IDs to markets and sides, and price IDs to selections, lines and American prices. Two physical games have replacement event identifiers across editions. The archive has 218 physical games, 220 event IDs, 660 market IDs, 1,320 selection IDs and 1,468 price IDs across 1,584 observed sides. All checks passed. Of the price IDs, 1,362 appear once, 98 twice, six three times and two four times. Repeated IDs keep their individual receipts. Neither observation count nor unique prices equal independent game count.

| Season | Games | Two-sided markets, all / selected | Responses | UTC acquisition dates | Game weeks / linked groups |
|---|---:|---:|---:|---:|---:|
| 2022–23 selection | 21 | 63 / 63 | 7 | 7 | 7 / 6 |
| 2023–24 forward | 93 | 291 / 279 | 14 | 13 | 11 / 10 |
| 2024–25 inspected test | 104 | 438 / 312 | 18 | 15 | 9 / 8 |

Start with each game's Monday week. Join weeks sharing a physical game, response digest or UTC capture date, including indirect connections through earlier captures. Never pool the different prices. The three connected pairs start February 27 and March 6, 2023, March 4 and 11, 2024, and September 30 and October 7, 2024. The last includes three early responses spanning weeks. This is a conservative choice based on acquisition history. The final 2024–25 structural selection alone has no cross-week response. Keeping the original acquisition links for future sensitivity to dependence reduces the test sample's 9/8/7 ML/PL/OU weeks to 8/8/6 groups. This does not alter any previous estimates. Group counts do not establish independence.

## Calibration timing

The [seasonal methods](2026-12-29-nhl-anchor-season-protocol.md) retain the original model's team and league screens. For the extra intercept inputs, recompute the latest scheduled start of every game in the preceding season and the eligible current-season prefix, including playoffs. Require more than 24 hours between that start and the archived capture, otherwise require an end receipt before proceeding. The screen uses scheduled starts and makes no claim about exact result publication.

All 326 selected post-selection markets passed. The smallest gap was 236,318 seconds (65 hours 38 minutes 38 seconds), for game 2024030411, with the latest calibration input 2024030315 scheduled May 29, 2025 at 00:00 UTC. The quote was captured May 31 at 17:38:38 UTC. The previous season alone determined the update on 15 ML, seven PL and seven OU observations in early 2024–25. The structural cohort still contains 174 games and has **zero verified pre-quote forecast issuances**. Registry replay and dependent segment discovery stay blocked.

## Reproduction

From docs/research/reproduction/nhl-2026-12-04 run [the receipt audit](../reproduction/nhl-2026-12-04/edition_blocks.py) and [training timestamp audit](../reproduction/nhl-2026-12-04/anchor_quote_clock.py). Both regenerated identical hashes. A preliminary inventory used the wrong name for the opposite side field and stopped. The verified code reads both side identifiers. The first negative test used a nonnumeric game ID and failed while parsing the season. Replaced it with a different real ID from the same season to test identity rejection directly. All [four tests](../reproduction/nhl-2026-12-04/test_edition_blocks.py) passed, including independent connected groups and training clocks.

```powershell
python edition_blocks.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python anchor_quote_clock.py
python -m unittest test_edition_blocks -v
```

| Output | SHA-256 |
|---|---|
| [Receipts](../reproduction/nhl-2026-12-04/edition_blocks_receipts.csv) | 950094f7bea951f62347f3d0ac6e14dfb4d32624f488cb65bd3a1aa6285ad550 |
| [Linked calendar weeks](../reproduction/nhl-2026-12-04/edition_blocks_blocks.csv) | 0857ac786cd811ff28b19088aa2885134c9ae1bca716f873015db8b41863cf51 |
| [Coverage](../reproduction/nhl-2026-12-04/edition_blocks_summary.csv) | 0a8c04b5c1175c04c69cc0780464cd9f6de038d3e4d23b09d4c4b46dcbda9ef0 |
| [Price ID reuse](../reproduction/nhl-2026-12-04/edition_blocks_reuse.csv) | f9aef13c7226a71b344201dd0375eeccdd64b69a848003d50bfbe5994c4d02ec |
| [Calibration input times](../reproduction/nhl-2026-12-04/anchor_quote_clock.csv) | 1bf487a5f28667941b57c42d213ccc1642e2ae3c983f1fb219c4a60d7646eedf |

Next [compare the fixed forecasts with market](2026-12-29-nhl-anchor-market-protocol.md). No promotion, price replacement or operational change.
