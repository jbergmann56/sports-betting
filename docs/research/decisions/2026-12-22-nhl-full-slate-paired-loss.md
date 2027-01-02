# Complete December 21 paired moneyline and puck-line comparison

At 20261222T054241Z the [official NHL scoreboard](https://api-web.nhle.com/v1/score/2026-12-21?check=20261222T054241Z) had five final games. Carolina 1, Vegas 4 (REG). Frozen total 6.5 settles Under. Preserve settlement for the registered fixed-window totals comparison. All five totals pairs met the pregame timing check. Raw private file Gambling/outputs/NHL_FINAL_20261222T054241Z/score.json SHA-256 c29c2563b7f4b2cdb5a54b85a9230a69d5c7210fa18149e968d5f3728b04cc3b. Base a327fd593b178f412336d33016fc71ed14e1d76e.

| Market | Forecast | Mean binary Brier | Mean log loss |
|---|---|---:|---:|
| ML | Day-0 Champion | 0.33987 | 0.88123 |
| ML | MomentumNHL | 0.30484 | 0.80662 |
| ML | PuckCast | 0.33482 | 0.86850 |
| ML | Week 8 Structural | 0.36991 | 0.95250 |
| PL | Day-0 Champion | 0.20505 | 0.59983 |
| PL | Week 8 Structural | 0.22213 | 0.63562 |

The [30-row score fixture](../results/2026-12-22-nhl-full-slate-paired-loss.csv) scores one frozen away event per model, market and physical game. Formula and editions follow the [four-final audit](2026-12-22-nhl-four-final-paired-loss.md). All 24 interim observations reproduced. No excluded games. A neutral 0.5 reference gives Brier 0.25 and natural log loss 0.69315. These five games share one calendar date. No independent date-cluster interval, multiple-testing claim, market-relative inference or promotion. Publishers' exact binaries remain unidentified. NHL-ML/PL-DAY0-V1-2026-10-25 and research Week 8 use history through Dec 20; native export hash 90c858de79148190e878cc695bb3679001449281733b08b6a19c960da17c7ad6. Next seek the first eligible pregame pair for each of the 11 December 22 scheduled games. The frozen v0.1 registry and matched historical forecast evidence remain outstanding.

Reproduce from the repository root with the saved scoreboard as the first argument to the following Python script. An optional second argument writes the full-slate CSV to a new file. Verification passed 34 scoped NHL research tests and 10 NHL registry audit tests with unittest discovery in scripts/research (test_nhl*.py) and tests (test_nhl*registry*audit.py).

```python
import csv
import hashlib
import json
import math
import sys
from pathlib import Path
from statistics import mean

root = Path("docs/research")
archive = root / "reproduction/nhl-2026-12-04"
def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))

snapshot = Path(sys.argv[1])
board = json.loads(snapshot.read_bytes())
games = {str(g["id"]): g for g in board["games"]}
schedule = read_csv(archive / "dec21_native_totals_schedule.csv")
assert len(games) == len(board["games"]) == len(schedule) == 5
for s in schedule:
    g = games[s["game_id"]]
    assert (g["awayTeam"]["abbrev"], g["homeTeam"]["abbrev"], g["startTimeUTC"]) == (s["away"], s["home"], s["scheduled_start_utc"])
rows = []
def score(game_id, market, name, line, p):
    g = games[game_id]
    if g["gameState"] not in ("OFF", "FINAL"):
        return
    margin = g["awayTeam"]["score"] - g["homeTeam"]["score"] + line
    assert margin != 0 and 0 < p < 1
    y = int(margin > 0)
    rows.append((game_id, market, name, line, p, y, (p-y)**2, -math.log(p if y else 1-p)))

for r in json.loads((root/"results/2026-12-21-nhl-native-first-pairs.json").read_bytes())["rows"]:
    if r["market"] in ("ML","PL"):
        g = games[r["id"]]
        assert r["match"] == g["awayTeam"]["abbrev"]+" @ "+g["homeTeam"]["abbrev"]
        assert r["scheduled_utc"] == g["startTimeUTC"] and r["selection"].split()[0] == g["awayTeam"]["abbrev"]
        score(r["id"], r["market"], r["model"], r["line"] or 0, r["win_push_loss"][0])
for name, filename in (("PuckCast", "puckcast_dec21_gameday_ml"), ("MomentumNHL", "momentum_dec21_pregame")):
    for r in read_csv(archive/(filename+".csv")):
        g = games[r["game_id"]]
        assert (r["away"], r["home"], r["start_utc"]) == (g["awayTeam"]["abbrev"], g["homeTeam"]["abbrev"], g["startTimeUTC"])
        score(r["game_id"], "ML", name, 0, float(r["p_away"]))
indexed = {r[:3]: r for r in rows}
assert len(rows) == len(indexed)
prior = read_csv(root/"results/2026-12-22-nhl-four-final-paired-loss.csv")
for r in prior:
    current = indexed[r["game_id"], r["market"], r["forecast"]]
    assert all(math.isclose(x, float(r[k]), rel_tol=1e-14) for x,k in zip(current[3:], ("away_handicap","p_away_event","observed","brier","log_loss")))
print("Raw SHA-256", hashlib.sha256(snapshot.read_bytes()).hexdigest(), "paired rows", len(rows))
for market, name in sorted({r[1:3] for r in rows}):
    group = [r for r in rows if r[1:3] == (market,name)]
    print(market,name,len(group),round(mean(r[-2] for r in group),5),round(mean(r[-1] for r in group),5))
if len(sys.argv) == 3:
    assert len(rows) == 30
    with Path(sys.argv[2]).open("x", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(prior[0])
        w.writerows(sorted(rows))
```
