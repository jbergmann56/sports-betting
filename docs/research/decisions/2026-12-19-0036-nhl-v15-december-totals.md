# Paired V15 and Day-0 totals, December 15–16

December 19, 2026 at 00:36 UTC, PR #80 base 8b5eec62a7608f54002ab849a7c790f89cc8f9bf. Does V15 Conditional Count improve on Day-0 totals on the later board used in the preceding puck-line run? The separate V15 output supplied all 15 forecasts. Use NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22 against NHL-OU-DAY0-V1-2026-10-25. No forecasts were substituted.

| Slate | Over/under/push | Brier V15 / Day-0 | Natural-log loss V15 / Day-0 |
|---|---|---|---|
| Dec 15 | 5/6/0 | .512909 / .508402 | .780538 / .756249 |
| Dec 16 | 3/1/0 | .488196 / .458099 | .702998 / .655956 |
| Both | 8/7/0 | .506319 / .494988 | .759861 / .729504 |

Both metrics score the full over/under/push forecast. Brier sums squared errors across the three outcomes. Lower is better. Omitting each whole date in turn gives paired V15 minus Day-0 Brier differences of +.004507 and +.030097. The same-date comparisons share a calendar week, precluding a reliable week-cluster interval.

With zero pushes, full log loss decomposes into loss for the realized direction conditional on no push and loss for the probability of avoiding a push. The directional component averaged .680012 for V15 and .681899 for Day-0. The full loss instead favored Day-0 by .030357. V15 assigned 7.34% mean push probability across the board versus 4.50% for Day-0. This small sample explains the score difference but cannot establish that V15 systematically overpredicts pushes.

The [reproduction script](../reproduction/nhl-2026-12-04/v15_dec15_16_paired.py) takes the private Gambling outputs directory. It verifies the two delivery manifests and December 18 final-score ledger against full hashes, verifies each score file against its manifest, and requires unique games with identical date, ordered teams, game ID and total line. Both final ledgers for the two slates are represented in the single results snapshot through December 17. Each game cites the dated NHL score endpoint. Inputs are the original scored-15 and scored-16 directories before refresh16. V15 file SHA-256 values are 87be89c3d11d4f13466be454c5031fd9b012650ca9812ceb0d8660bbdf5d9b70 and bc8019823e06e883bdcfeb46df0176cd6a10dd52ec901d3017efabb081a10a64 respectively. The remaining hashes and receipt timing appear in the [paired board provenance](2026-12-18-2331-nhl-day0-pl-second-week.md).

Both runs started December 15 at 22:26 UTC. Completion times and quote observation times are unverified, and V15 rows carry archived parity-unverified status. No fitting, candidate search, multiplicity test, market-price evaluation or fresh holdout occurred. One Over vector per physical game avoids counting mirrored predictions twice. All 30 forecast vectors passed probability checks, and all 22 NHL research tests passed. Broader-suite exceptions previously reported remain open. Retain current authorities. Next evaluate push calibration separately on verified integer-line games across additional weeks, with half-goal lines audited separately for structural zero push probability.
