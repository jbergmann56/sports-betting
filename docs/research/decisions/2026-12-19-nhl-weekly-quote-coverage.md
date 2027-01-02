# Historical quote coverage by calendar block and season phase

Base 343528b6eee5c962b4709dd8711bff9a2d8035c2 on PR #80. How much season-forward coverage would the selected Bovada boards supply if the original v0.1 rules were recovered? Count one physical game across all six sides. Group by season, the NHL game-type field in the game ID (02 regular season, 03 playoffs), and ISO week of the league slate date. Keep schedule weeks with zero observations. The two earlier captures found in the first-start audit cover existing games and do not increase these counts.

| Season / phase | Selected / scheduled games | Represented / scheduled weeks | Games in three most represented weeks |
|---|---:|---:|---:|
| 2022–23 regular | 20 / 1,312 | 6 / 28 | 12 |
| 2022–23 playoffs | 1 / 88 | 1 / 9 | 1 |
| 2023–24 regular | 83 / 1,312 | 8 / 28 | 51 |
| 2023–24 playoffs | 7 / 88 | 3 / 11 | 7 |
| 2024–25 regular | 87 / 1,312 | 7 / 28 | 61 |
| 2024–25 playoffs | 5 / 86 | 2 / 10 | 5 |

For the intended 2024–25 evaluation, three calendar weeks contain 61 of the 87 selected regular-season games (70.1%). A calendar-week resample can quantify variability among the seven observed weeks only. It cannot establish performance in the 21 missing weeks. For 2023–24, the analogous fraction is 51 of 83 (61.4%). Treat occupied weeks as the upper bound on available time blocks before additional forecast/segment eligibility filtering. Phase-specific counts are not independent where phases share a calendar week.

Run the [driver](../reproduction/nhl-2026-12-04/wayback_weekly_coverage.py) to reproduce the [full block ledger](../reproduction/nhl-2026-12-04/wayback_weekly_coverage.csv). Sources are the schedule recovery index and v4 selection in the same reproduction directory at the stated base. The ledger accounts for all 4,198 schedule rows and 203 selected games. All 28 NHL research tests passed. The study inspected no game results, EV, model predictions or holdout profitability. No tier or promotion decision follows. Frozen v0.1 identity remains the prerequisite for the unchanged replay. Wider-suite exceptions remain previously documented.
