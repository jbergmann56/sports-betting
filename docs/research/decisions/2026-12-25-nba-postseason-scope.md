# NBA postseason · same approach as NFL

December 25, 2026 CT · **Decided by Berg** (chat, 23:40 CT: "same approach as nfl for playoffs").

## Decision

- **Champion:** the regular-season R4 release (`NBA_R4_V27_20261030`) stays champion. R3 stays challenger and V3 stays research. There is no NBA postseason model; none is in the repo or on any branch.
- **Scope:** play-in and playoff games are outside the frozen releases' scope, as NFL playoffs are outside NFL's (`game_type` REG only).
- **Schedule:** scheduled sheets stop on the regular season's last day (`scripts/betsheet_schedule.json`, NBA end 2027-04-11).
- **Hand-run sheets:** `daily NBA` (and `morning NBA`) also refuse a date after that day, with the date problem `POSTSEASON_OUT_OF_SCOPE`. This guard is needed because, unlike NFL, the NBA frozen scorers have no season-type filter: their history includes playoff games, so a playoff board would otherwise score as though it were in scope.
- **Changing this:** scoring the postseason would need a ChatGPT-researched and separately approved release. It is not a schedule decision.

## Implementation

`gambling/pipeline/nba_run.run_nba_board` reads the season end from the setting file and skips later dates before scoring. Sealed-run reproduction calls the per-date pipeline directly and is unaffected. Tests: `tests.test_nba_run.PostseasonOutOfScope`.

No frozen model, tier, threshold, registry role, release permission or sizing rule changed.
