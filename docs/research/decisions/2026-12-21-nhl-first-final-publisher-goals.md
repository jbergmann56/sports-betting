# First December 21 final against external goal projections

At 23:13 UTC evaluate the [predeclared publisher goal comparison](2026-12-21-nhl-gameday-puckcast-enrollment.md) on its first eligible final. The official score was Washington 3, Toronto 0 in regulation. Join pregame point projections by game ID, ordered teams and start; sum the two team estimates. Signed error is predicted minus actual goals. Each physical game contributes once.

| Forecast | Projected total | Signed error | Absolute error minus baseline |
|---|---:|---:|---:|
| PuckCast game-day | 6.50 | +3.50 | +0.056 |
| MomentumNHL pregame | 6.65 | +3.65 | +0.206 |
| Registered benchmark (58/9) | 6.444 | +3.444 | 0 |

Both publishers overpredicted the total. PuckCast's absolute error was 0.15 goal smaller than MomentumNHL's. The benchmark was closest on this game. One game on one date supplies no estimate of between-date uncertainty or stable ranking. No statistical selection, refitting or promotion. These are goal point forecasts. The Day-0/V15 totals probability comparison follows its own fixed-window protocol.

[MomentumNHL enrollment](2026-12-21-nhl-momentum-pregame-enrollment.md) was at the 08:00 UTC check and PuckCast game-day was captured at 15:08 UTC, before the 19:08 actual start. Publisher binary versions are unknown. Ledger SHA-256 values are 6afab66aa4b81833f451e90e3406ebe3ca066b9e0949fe47bb2c79aac40d2563 and 577f63cd060af6d6a9c26ffca6179a096cd0a2343c9f2ed08c4d44f4231982be for PuckCast and MomentumNHL respectively. [Official scoreboard](https://api-web.nhle.com/v1/score/2026-12-21?refresh=2313) captured at 23:13:17 UTC under Gambling/outputs/NHL_DEC21_STATUS_2313/score.json, SHA-256 dd836050fb104ce85a5c3c3630d5d69fdfda105001e6f3a63facd358024e8bad. The four later games were FUT, all with native pairs preserved. No unfinished game was graded. Next reconcile actual starts for games 0586 and 0587 and expand the paired goal comparison as finals arrive.

Base 41d1b2b. Run from the repository root with the saved scoreboard path as the argument. Replay checked all five event identities in both ledgers. All 32 tests passed using python -m unittest discover -s scripts/research -p "test_nhl*.py" -q.

```python
from pathlib import Path
import csv, hashlib, json, sys
board = json.loads(Path(sys.argv[1]).read_bytes())
games = {str(g["id"]): g for g in board["games"]}
finals = {k for k,g in games.items() if g["gameState"] in ("OFF","FINAL")}
assert finals == {"2026020585"}
root = Path("docs/research/reproduction/nhl-2026-12-04")
for filename, away, home in [
    ("puckcast_dec21_gameday_goals", "puckcast_away", "puckcast_home"),
    ("momentum_dec21_pregame", "away_expected_goals", "home_expected_goals")]:
    path = root / (filename + ".csv")
    rows = list(csv.DictReader(path.open()))
    assert len(rows) == len(games) == 5 and {r["game_id"] for r in rows} == games.keys()
    for r in rows:
        g = games[r["game_id"]]
        assert (r["away"],r["home"],r["start_utc"]) == (g["awayTeam"]["abbrev"],g["homeTeam"]["abbrev"],g["startTimeUTC"])
        if r["game_id"] in finals:
            actual = g["awayTeam"]["score"] + g["homeTeam"]["score"]
            assert actual == 3 and g["gameOutcome"]["lastPeriodType"] == "REG"
            estimate = float(r[away]) + float(r[home])
            print(filename, hashlib.sha256(path.read_bytes()).hexdigest(), estimate, estimate-actual, abs(estimate-actual)-abs(58/9-actual))
```
