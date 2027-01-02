# Which team results existed when each archived board was captured?

PR #80 base de9bbf34f38a9288c7ffd529f1b4c4004b47e131. For 232 distinct price editions, trace the immediately preceding scheduled regular-season or playoff game for each club within the same season. Compare the archive capture with the official previous game start and end. The [464-row clock ledger](../reproduction/nhl-2026-12-04/all_editions_previous_game_clock.csv) records both teams separately. This matters because a feature vector prepared on the target game date can incorporate play that had yet to occur at an earlier price capture.

| At the price capture | Board editions |
|---|---:|
| Both teams had a previous in-season game and both had finished | 196 |
| One or both had no in-season predecessor; every existing predecessor had finished | 24 |
| At least one predecessor had yet to start or finish | 12 |

Before sourcing missing ends, 15 editions had an unresolved clock. Fetched [21 distinct NHL Game Summary reports](../reproduction/nhl-2026-12-04/supplement_previous_game_end_times.csv), retaining each full HTML response, source URL, UTC retrieval time and SHA-256. All 15 resolved as finished on both sides. On the twelve early editions, a replay using game-day features must roll the affected team history back to the quote time or explicitly leave that forecast unscored. For the 24 season-start editions apply only the release's documented prior-season initialization. Completion establishes a lower bound on data availability; the original feature publication time, release and forecast issuance still require separate evidence.

Reproduce by sorting historical_market_recovery_index.csv on UTC start and recording the prior official ID by (season, team). Take unique game_id, capture_utc, response_sha256 from historical_market_reference_all_editions.csv. Join previous IDs to all four earlier end-time ledgers and the supplement. For each supplement source use the printed report date and zone, choose the 12-hour start closest to the official schedule (within one hour), and require a plausible elapsed duration before converting the end minute to UTC. Cached HTML is in Gambling/outputs/NHL_PREVIOUS_END_20261222T065804Z. Count an end as complete only after its entire minute has elapsed. All 464 team-side classifications resolved without opening target outcomes. No calibration, tier or promotion was inferred. All 34 scoped NHL research tests passed with unittest discovery in scripts/research (test_nhl*.py).

December 22 native pairs remain pending for eleven games after the accessible Drive filename check. The complete dated v0.1 rules remain outstanding. Next check exact release feature snapshots against these edition-specific cutoffs.
