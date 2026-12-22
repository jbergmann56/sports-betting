# Playoff totals across every recovered quote edition

PR #80 base e83a3f7dcae31485d488a52db799b988b347b845. Expand the [complete-date comparison](2026-12-22-nhl-team-phase-coverage.md) to every archived playoff totals edition in all three seasons. There are 13 editions for 13 distinct games. Twelve prices describe different totals from the structural Over 6.5 target. The archive supplies no OU_price prediction for any of the 13 games.

| Season | Games with quotes | Line 5.5 | Line 6 | Line 6.5 |
|---|---:|---:|---:|---:|
| 2022–23 | 1 | 1 | 0 | 0 |
| 2023–24 | 7 | 4 | 3 | 0 |
| 2024–25 | 5 | 2 | 2 | 1 |

Only Edmonton at Vegas on May 8, 2025 (official ID 2024030242) matches. Its Bovada response was captured May 7 at 12:49:52 UTC. Both clubs' previous game ended in the 04:16 UTC minute that morning. A targeted search of accessible mail around the game using both team names and forecast/projection/prediction/betsheet terms returned zero messages. The Drive NHL filename check for 20250508 and 2025-05-08 returned zero files. Forecast issuance at the price remains unverified. Adding partial slates therefore adds no comparable playoff totals forecasts to the complete-date cohort. These targeted searches cover only the checked names and sources.

Reproduce by filtering historical_market_reference_all_editions.csv to Total and official ID game type 03. Match by game ID to historical_market_recovery_index.csv and the [hash-pinned prediction CSV](../results/2026-12-22-nhl-segment-archive-identity.json). Require one OU_outcome row per game, matching league date, and both archived sides at the same line. Count all OU_price rows for these IDs and compare the OU_outcome threshold with the quoted Over threshold. Join the one exact match to both team clocks by capture and game ID. No game outcome entered the calculation.

At 07:16 UTC the December 22 filename check returned only the two previously reviewed folders. The frozen v0.1 replay and dependent discovery still require the original dated dispatch rules. All 34 scoped NHL research tests passed with python -m unittest discover -s scripts/research -p 'test_nhl*.py' -q.
