# Structural forecast contracts on 50 partial-date games

The latest available complete three-market edition strictly before each game was compared with its archived structural forecast target. Of 150 game-market comparisons, 94 matched the side and line. Of those, 93 also passed the established two-team history timing check.

| Structural target | Games checked | Contract matches | Matches passing both team clocks |
|---|---:|---:|---:|
| Home moneyline | 50 | 50 | 49 |
| Home puck line | 50 | 25 | 25 |
| Over | 50 | 19 | 19 |

Base e28d797. The [replay program](../reproduction/nhl-2026-12-04/partial_date_forecast_contracts.py) verifies the ZIP and forecast member against the [pinned package hashes](../results/2026-12-22-nhl-segment-archive-identity.json). Its sole argument is the original NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip. It reconciles date, teams, official game ID, unique game/track forecast, target line and probability bounds. The [150-row ledger](../reproduction/nhl-2026-12-04/partial_date_forecast_contracts.csv) includes the mismatches, market IDs, raw response hashes and team clock dispositions. A clock passes for AFTER_END_MINUTE or NO_PRIOR_IN_SEASON, the latter subject to season initialization validation. The deadlines are per game, so these games cannot extend the complete-date slate count. Two replays produced identical rows. All 34 scoped NHL research tests passed.

No original issuance receipt was recovered for these forecasts. The package establishes retrospective target identity only. None of these 93 matches enters the frozen replay, segment discovery, or prospective holdout. The dated v0.1 definitions and dispatch order remain outstanding. Next check whether the price-specific tracks supply original source and time evidence for the structural line mismatches.
