# Price-specific forecast evidence across 218 recovered NHL games

Of 654 game-market comparisons, the pinned forecast package contains 28 price-specific rows. Ten match the selected bookmaker line and both American prices. All ten are totals. The other 626 game-market keys have no price-specific row in this package.

| Track | Available | Same contract and both prices | Same contract, price discrepancy | Different line |
|---|---:|---:|---:|---:|
| Home moneyline | 2 | 0 | 2 | 0 |
| Home puck line | 2 | 0 | 1 | 1 |
| Over | 24 | 10 | 11 | 3 |

All 28 rows identify Workbook as their source and capture_time_unknown as their snapshot. The ten exact totals therefore supply no independently timed forecast receipt. Joining the exact matches to the two team-history clocks by game, capture time and raw response hash, six had at least one preceding game that had yet to start at capture. The other four (workbook rows 2599, 2601, 2613 and 2614) meet the clock rule subject to season initialization: each had at least one team with no prior game in the season. These four rows are the narrowest leads for original workbook delivery evidence. The quote archive timestamps apply to the bookmaker responses only.

Base d00c0ac. Run the [audit](../reproduction/nhl-2026-12-04/partial_date_price_tracks.py) with the pinned NHL segment package path and --all-available. It combines the three disjoint structural ledgers, checks the 654 unique keys, preserves their selected quote editions, and verifies package and prediction member hashes. The [28-row ledger](../reproduction/nhl-2026-12-04/all_available_price_tracks.csv) records the bookmaker and forecast terms, source row, snapshot label, market ID and receipt hash. Moneyline has no handicap; LINE_ONLY in that track denotes the same moneyline side but a price discrepancy. Default-mode output still reproduced the prior 56-row audit. All 34 scoped research tests passed. No outcomes, returns or tiers entered this comparison. Historical v0.1 replay and discovery remain blocked.
