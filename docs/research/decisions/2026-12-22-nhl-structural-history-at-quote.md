# Can the archived structural forecasts be paired with the historical prices?

Base commit 5511799534f358036a0e0534ca2b517278a41830. Compared the recorded history-through dates in the hash-verified [prediction package](../results/2026-12-22-nhl-segment-archive-identity.json) with the [previous-game clock for each quote](../reproduction/nhl-2026-12-04/all_editions_previous_game_clock.csv). All 218 physical games matched on official game ID, date and both team abbreviations. Across 232 quote editions, every team-side history date matched the preceding in-season game date or was empty when there was no such game.

| Previous game at quote capture | Team sides |
|---|---:|
| Finished | 403 |
| No prior game in season, history date empty | 47 |
| Scheduled later | 10 |
| Already started, still short of recorded end minute | 4 |

The 14 affected sides span 12 editions. Using the archived forecast at those prices would let a later game enter the recorded history. Exclude those pairings from as-of calibration. The other 220 editions clear this specific timing check. Forecast issuance and feature availability at the quote still require separate evidence.

To reproduce, verify both SHA-256 pins for the package and prediction CSV. Group prediction rows by official game ID, requiring exactly one distinct pair of away and home history-through dates per game. For every row of the clock ledger select the corresponding team history date. Compare it to the date of previous_game_id in historical_market_recovery_index.csv, treating an absent predecessor as an empty date. Group exact matches by the timing column. All 464 matched. No target scores were used in this comparison.

The December 21 four-game forecast check is complete. A fresh accessible Drive filename search for 20261222 and 2026-12-22 returned two timestamp folders and no named forecast export. The December 22 eleven-game cohort remains pending. The original dated v0.1 segment definition is still missing. No frozen replay, discovery or promotion was performed. Next recover forecast issuance evidence at the eligible quote times. Validation passed 34 scoped NHL research tests and 10 NHL registry audit tests.
