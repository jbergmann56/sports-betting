# Historical daily-slate completeness of the selected v4 boards

Base 386edc3c3e9473e7e303417d9913062730730fc3. The v4 ledger contains one provenance-verified board per selected game. This audit asks which entire league dates can be reconstructed from that selection and whether every chosen capture preceded the first scheduled start.

| Season | Scheduled dates | Dates with any capture | Full dates | Full dates in one response | Selected games / scheduled | Selected before first start |
|---|---:|---:|---:|---:|---:|---:|
| 2022–23 | 222 | 9 | 2 | 2 | 21 / 1,400 | 14 |
| 2023–24 | 232 | 18 | 11 | 11 | 90 / 1,400 | 75 |
| 2024–25 | 224 | 18 | 14 | 13 | 92 / 1,398 | 80 |
| Total | 678 | 45 | 27 | 26 | 203 / 4,198 | 169 |

All 27 complete dates have every selected game captured before the first scheduled start. One of those dates uses multiple selected responses. The other 18 represented dates are partial. Across all represented dates, 34 games have quotes before their own start but after or at the earliest scheduled start on the date. Per-game pregame eligibility and slate-wide availability therefore have different counts. This table measures game coverage for the six selected main-market sides per game. It does not establish simultaneous execution or continuous availability of prices.

Group by schedule season and league date, including dates with zero coverage. Join the selected records one-to-one by game ID, verify season and compare UTC capture against both cutoffs. Count distinct capture timestamp, original URL and response hash tuples per date. No prices, feature values, segment outcomes or holdout performance entered the audit. The original v0.1 rules and their freeze identity remain outstanding. Use the 27 dates for source-coverage planning only.

Run the [coverage driver](../reproduction/nhl-2026-12-04/wayback_v4_slate_coverage.py) to reproduce the [678-row ledger](../reproduction/nhl-2026-12-04/wayback_v4_slate_coverage.csv). The inputs are the checked-in historical_market_recovery_index.csv and wayback_pregame_boards_v4_selection.csv at the stated base. All 26 NHL research tests passed, including full ledger reproduction and a two-game overnight fixture with different per-game and first-start eligibility. Broader-suite exceptions are recorded separately.
