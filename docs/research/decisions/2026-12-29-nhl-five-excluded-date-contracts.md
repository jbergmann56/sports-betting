# Structural forecast coverage across all 218 recovered games

The five price-complete dates excluded by the whole-slate team-history check contain 33 games. Using the same archived editions selected before each slate’s first start, 72 of 99 structural forecasts matched the quoted side and line. Of those, 46 also met the individual game’s two-team history timing check. None of the five dates passes the whole-slate rule.

| Target | Games | Line and side match | Also passes both history clocks |
|---|---:|---:|---:|
| Home moneyline | 33 | 33 | 22 |
| Home puck line | 33 | 24 | 14 |
| Over | 33 | 15 | 10 |

Combined with the prior [25 whole-slate dates](2026-12-22-nhl-structural-contract-coverage.md) and [50 partial-date games](2026-12-29-nhl-partial-date-forecast-contracts.md), this completes the structural contract inventory for the recovered prices. The three ledgers have 654 distinct game/market keys across 218 games. Of these, 436 matched the structural target and 409 also met the team-clock rule (270 + 46 + 93). For the partial-date games the selected edition is the latest before each game’s start; for complete dates the edition was selected before the first game on the slate. Season-opening cases still depend on validated initialization. These counts measure retrospective data coverage. They establish neither actual forecast issuance nor profitability.

Base 3ca5424. Run partial_date_forecast_contracts.py with the pinned segment ZIP as its first argument and --excluded-complete-dates. This verifies the package and prediction member, selects the exact editions already in the complete-date ledger, and writes the [99-row ledger](../reproduction/nhl-2026-12-04/excluded_complete_date_contracts.csv). Default-mode output still reproduced the original 150 rows. An independent disjoint-key check reconciled the three ledgers. All 34 scoped NHL research tests passed. The v0.1 replay and discovery remain blocked on the dated registry, dispatch order and contemporaneous issuance evidence.
