# First December 21 native enrollment cutoff

December 21 at 19:09 UTC, PR #80 base 4b7507b. Apply the [registered prospective totals rules](2026-12-20-nhl-prospective-ordered-totals.md) to the first scheduled game. All five official IDs, ordered opponents and UTC starts match the [frozen population](../reproduction/nhl-2026-12-04/dec21_native_totals_schedule.csv). The [official scoreboard](https://api-web.nhle.com/v1/score/2026-12-21?refresh=1909) retrieved at 19:09:24.219526 UTC reported Washington at Toronto LIVE, period 1 with 19:03 remaining. This confirms play had begun without assuming the scheduled start was the actual puck drop. The remaining four games were FUT. All had schedule state OK.

| Official ID | Matchup | Scheduled start UTC | Native Day-0/V15 disposition at check |
|---|---|---|---|
| 2026020585 | WSH at TOR | Dec 21 19:00 | UNSCORED — no qualifying pregame pair located before play |
| 2026020586 | STL at FLA | Dec 22 00:00 | Pending pregame evidence |
| 2026020587 | CBJ at PHI | Dec 22 00:00 | Pending pregame evidence |
| 2026020588 | UTA at VAN | Dec 22 02:00 | Pending pregame evidence |
| 2026020589 | CAR at VGK | Dec 22 03:00 | Pending pregame evidence |

No corresponding NHL native export or receipt appeared in the dated filename search of either local root or in the connected Drive name query. A new Washington–Toronto forecast can no longer qualify. If a previously preserved immutable pair surfaces, verify its independent timestamp against actual puck drop and all original eligibility requirements before considering it. This records missing evidence as of the check. No score or outcome was used. Five external forecast pairs remain separately enrolled. Native pairs verified: zero. Final games: zero. No proper scores, dates for uncertainty estimation, comparisons or model decisions arise.

Source retained privately in Gambling/outputs/NHL_DEC21_STATUS_1909/score.json, SHA-256 04de46d807aa86ff3aa22159d85aad82a7f67c2f3df508bd5bc5fb4e1caf1790. Verify the source digest, compare the set of score response IDs to the pinned ledger, then compare away/home abbreviations and startTimeUTC by ID. Read gameState, gameScheduleState, periodDescriptor.number and clock.timeRemaining for the first-game cutoff. All 30 scoped tests passed using python -m unittest discover -s scripts/research -p "test_nhl*.py" -q. Next check the four later pregame opportunities and grade publisher forecasts only against official finals.
