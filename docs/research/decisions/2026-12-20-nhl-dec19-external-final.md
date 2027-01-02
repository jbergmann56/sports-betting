# Completed December 19 prospective external comparison

December 20, 06:14 UTC scheduled run. Open PR #80 base 127cdeba1d45efb6b74a08d701f7cd4622a86c1c. San Jose beat Vancouver 2–1, closing the nine-game slate. Score the original displayed MomentumNHL and PuckCast forecasts collected before the first start. Exact binary versions remain unverified. Both publishers favored the same team in all nine games; five favorites won. Their probability scores therefore distinguish the probabilities assigned to the same picks.

| Provider | ML games | Mean Brier | Mean natural-log loss | Paired totals | Mean absolute goal error | Mean signed goal error |
|---|---:|---:|---:|---:|---:|---:|
| MomentumNHL | 9 | .220570 | .633199 | 8 | 1.671250 | −.046250 |
| PuckCast | 9 | .234814 | .661336 | 8 | 1.875000 | −.350000 |
| Neutral ML | 9 | .250000 | .693147 | | | |

MomentumNHL had lower loss on each reported comparison. PuckCast minus MomentumNHL differences were +.014244 Brier, +.028137 log loss and +.203750 goals MAE. Omitting each paired physical game once gave ranges [+.006621,+.021205], [+.012298,+.042773] and [+.084286,+.267143], respectively. These sensitivity ranges are descriptive. All observations came from one date, so independent week-level uncertainty is unavailable. No search, multiplicity test, tier allocation, P&L or promotion. No eligible Day-0 forecast entered this matched cohort.

STL–WSH lacked a PuckCast score projection. Both publishers’ paired totals exclude it. MomentumNHL alone had nine forecasts with MAE 1.527778 and signed error −.083333. The [18-row final ledger](../reproduction/nhl-2026-12-04/dec19_final_publisher_scores.csv) includes every official final, both moneyline grades and explicit empty cells for the unavailable goals projection.

## Reproduction

Use the [pinned grader and sample checks](2026-12-20-nhl-external-paired-denominators.md) at 6c1bc81. Private snapshot NHL_MOMENTUM_20261219_1552/score_dec20_0614_check.json in Gambling outputs; [NHL response](https://api-web.nhle.com/v1/score/2026-12-19) at 06:15:03 UTC, SHA-256 a9a11d5aca4162e3120871f2a1ef7b3d1f2548f8c3d4323841c0a99fc9a2658b. Pregame ML and goals blobs are 9464056bc52e8bb6ae8248fcc163aa1013fd809c and 4352b9ee7ca1bc0220b0e02bdd146d4282e590c3. GitHub receipts preceded the 17:00 UTC start; see the [timestamp verification](2026-12-19-nhl-external-first-final.md). Average within each enrolled sample, then omit one paired game at a time for sensitivity. All 512 membership checks and 30 scoped research tests passed. Previously documented wider-suite exceptions remain open.

Next capture the explicitly game-day December 20 PuckCast slate before the first 13:00 UTC start for the separate day-ahead comparison. The dated page was still preliminary and the current page still showed December 19 at this check.
