# November 17 forecast timing and precision

Base ccce4ce5367e9833fbbe66ff28421da39e14f437 on PR #80. The [migration thread](https://chatgpt.com/c/6adfd6ea-a168-83ea-97ca-49b504cbeaa4) provides two distinct observations of the November 17 slate.

| Observation | UTC completion | Relation to official starts |
|---|---|---|
| Original betsheet turn bbb21434-5ff0-4077-92b6-e0fc339e38d7 | Nov 17 14:03:25.552 | Before all 11 scheduled starts |
| First four-model package link, message 69fc8e07-4f19-4825-9e9e-373f4e0aa847 | Nov 18 03:29:26.031 | After all 11 scheduled starts |
| Graded update, turn 233322ed-3207-43ed-84b6-e48d194e4e30 | Nov 18 13:00:56.950 | After the first package link |

Matched every nov17_forward_comparison.csv game to the official November 17 NHL score response by ordered team pair. The earliest start was November 18 at 00:00 UTC and the latest was 03:00 UTC. The NHL response SHA-256 was 2667e20749ff7e4eab4b89a1efd5069226a6585ee706337670de95c10e4602c4. All 22 Day-0 and PuckCast home probabilities matched the original ledger to within 1e-12. The prior [paired ML verifier](../reproduction/nhl-2026-12-04/november_external_paired_ml.py) also checks them against the graded update. Neither a date-only manifest nor a missing final in the original ledger establishes pregame availability of that package. The recorded link time establishes when it appeared in this thread, not its earliest possible creation time.

Transcribed all 13 native probabilities visible in the original pregame table into a [contract and display fixture](../reproduction/nhl-2026-12-04/nov17_pregame_display.csv). The verifier matches the November 17 game, model, side and totals line, or complements the home ML probability for an away selection. All ten V15 totals, one Day-0 total and two Day-0 moneylines match the archived ledger at the displayed precision of 0.01 percentage point. This supplies pregame evidence for the printed values only. The table was filtered on positive estimated EV, spans ten unique games, and contains no PuckCast probabilities. It cannot establish pregame paired coverage or full-precision availability. The unverified reference odds did not enter this audit.

All 24 NHL research tests passed and the extended verifier reproduced 13 matches. The earlier paired results remain retrospective. No new holdout, profitability estimate, model tier, sizing or release decision follows. Next seek the contemporaneous external forecast snapshot itself for a pregame paired comparison. Frozen v0.1 segment identity remains outstanding.
