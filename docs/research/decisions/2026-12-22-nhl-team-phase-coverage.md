# Team and postseason coverage for historical NHL market validation

At PR #80 base 321a2fb525081b22667b8001be064ec19b2b9519, compare all scheduled regular-season and playoff games in the recovery index with the 218 games with archived prices and the 135 on complete dates that pass the team-history timing check. Count each physical game once. The last column counts distinct clubs appearing in an exact structural contract match for each market.

| Season | Phase | Scheduled games | Games with prices | Games on passing complete dates | Clubs with exact ML / PL / OU |
|---|---|---:|---:|---:|---|
| 2022–23 | Regular | 1,312 | 20 | 3 | 6 / 6 / 2 |
| 2022–23 | Playoffs | 88 | 1 | 1 | 2 / 2 / 0 |
| 2023–24 | Regular | 1,312 | 86 | 53 | 32 / 32 / 26 |
| 2023–24 | Playoffs | 88 | 7 | 5 | 8 / 4 / 0 |
| 2024–25 | Regular | 1,312 | 99 | 68 | 32 / 32 / 22 |
| 2024–25 | Playoffs | 86 | 5 | 5 | 8 / 3 / 2 |

All 32 regular-season clubs appear in each of the last two seasons' ML and PL comparisons. For exact totals, six clubs are absent in 2023–24 and ten in 2024–25. Playoff totals have zero represented clubs in the first two seasons and only two in the last. The panel therefore cannot validate a season-forward playoff totals tier across these seasons. Coverage alone cannot establish the direction of selection bias.

Reproduce the [team appearance ledger](../reproduction/nhl-2026-12-04/historical_team_phase_coverage.csv) by grouping historical_market_recovery_index.csv by season and the two-digit game type at positions 5–6 of the official ID (02 regular, 03 playoff). For each club count games in the index, in all_editions_previous_game_clock.csv, and in complete_slate_structural_contracts.csv using distinct IDs. Verify the 135-game set is a subset of the 218-game set and each cohort's club appearances sum to twice its physical-game count. For the final table column, filter the structural contract ledger on MATCH and count the union of away and home teams separately per track. Forecast issuance remains unverified. This audit used no outcomes or holdout scores.

Next prioritize independently timestamped historical forecast deliveries and quotes for missing seasons, playoff dates and totals lines. The dated v0.1 release is still required for unchanged replay. The December 22 Drive filename check returned only the two previously examined folders. Verification passed 34 research and 10 registry audit tests with unittest discovery.
