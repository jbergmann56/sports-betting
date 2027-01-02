# Reconstructed moneyline, puck-line and totals prices on 30 complete league dates

PR #80 base 6a74bd4178d44dda74397fa25a5f6a51c4eb082d. The [price ledger](../reproduction/nhl-2026-12-04/historical_complete_slate_market_pairs_v2.csv) supplies one verified two-sided price per physical game and main market, covering every scheduled game on each included date. Use the latest verified full six-side edition strictly before the earliest league start on that date. Multiple games can have different capture times. This is the latest *available archived* snapshot at the cutoff; closing-price status and simultaneous execution are unverified. No outcomes or forecasts entered selection.

| Season | Complete dates | Scheduled games | Two-sided markets |
|---|---:|---:|---:|
| 2022–23 | 2 | 4 | 12 |
| 2023–24 | 12 | 73 | 219 |
| 2024–25 | 16 | 91 | 273 |
| Total | 30 | 168 | 504 |

The ledger includes all dates in the original [27-date manifest](2026-12-22-nhl-complete-slate-manifest.md), plus January 10, 2024, November 14, 2024 and April 14, 2025. These are existing recoveries consolidated into a usable file. Coverage stays at 30 of 678 league dates. Fifty other games in the broader 218-game inventory are outside this complete-date subset. The 504 rows carry 1,008 side observations with prices and lines, individual outcome and price IDs, market and event IDs, archive timestamp, original URL and raw response hash. The all-edition source remains available for other horizon definitions.

Reproduction from repository root: group historical_market_reference_all_editions.csv by game_id, capture_utc, original_url, response_sha256 and book_event_id, requiring the three distinct markets per edition. Group historical_market_recovery_index.csv by league date; for every scheduled game require an edition strictly before the date's minimum official start. Select the unique latest eligible edition per game and retain only dates with complete membership. Sort by date, game ID and market. Join both outcome IDs by raw response hash, book event, market and side price ID from the four ledger groups in the [combined raw verifier](2026-12-22-nhl-combined-quote-raw-replay.md). All 38 raw bodies and 1,392 source side observations replayed. Two independent runs produced the same output SHA-256 9d2ed95fbef204bf00c4bb0ef6690cc721f1a1c8a10cb514330cd998462a981f. All 34 scoped NHL research tests passed via unittest discovery in scripts/research (test_nhl*.py).

No new tier or authority finding. The original dated v0.1 dispatch and independently preserved contract-matched forecasts remain required before unchanged registry replay and subsequent discovery. December 22 dated Drive check returned no native export. All eleven Day-0/V15 pairs remain pending.
