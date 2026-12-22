# Goal projection errors on the first three December 21 finals

At 04:42 UTC December 22, Utah–Vancouver was CRIT and Carolina–Vegas LIVE. Three official finals were available, unchanged since the last check. All five native Day-0 OU V1/V15 V6 pairs have verified pregame timing. Extend the [first-game comparison](2026-12-21-nhl-first-final-publisher-goals.md) with two paired publisher projections per final and the registered 58/9 benchmark.

| Game | Actual goals | PuckCast | MomentumNHL | Benchmark |
|---|---:|---:|---:|---:|
| WSH at TOR | 3 | 6.50 | 6.65 | 6.444 |
| STL at FLA | 12 | 5.70 | 6.42 | 6.444 |
| CBJ at PHI | 7 | 5.40 | 5.62 | 6.444 |
| Mean absolute error | | 3.800 | 3.537 | 3.185 |
| Mean signed error (forecast minus actual) | | -1.467 | -1.103 | -0.889 |

The benchmark was closest on each final. St. Louis at Florida produced the largest error for every source. One date and completion-order inclusion do not support a between-date interval or model selection. No fitting, multiple testing or promotion. Pregame publisher editions and times are documented in the linked enrollment records; exact publisher binaries are unavailable. The fixed-window native totals analysis remains deferred.

Base 256a5b4. [Official scoreboard](https://api-web.nhle.com/v1/score/2026-12-21?refresh=0442) captured 04:42:14 UTC under Gambling/outputs/NHL_DEC22_STATUS_0442/score.json. Reproduce with the saved scoreboard path as argument. The code checks its digest and prints both archived forecast hashes. All joins passed. All 32 NHL research tests passed with python -m unittest discover -s scripts/research -p "test_nhl*.py" -q. Next check the two western finals and complete the five-game comparison.

```python
from pathlib import Path
import csv, hashlib, json, statistics, sys
root = Path("docs/research/reproduction/nhl-2026-12-04")
board = Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(board).hexdigest() == "c687d858b64a25eaa91336976472c428e765e21b5593a107bacf3bbae06fe5e2"
games = {str(g["id"]):g for g in json.loads(board)["games"] if g["gameState"] in ("OFF","FINAL")}
assert set(games) == {"2026020585","2026020586","2026020587"}
for name,ac,hc in [("puckcast_dec21_gameday_goals","puckcast_away","puckcast_home"),("momentum_dec21_pregame","away_expected_goals","home_expected_goals")]:
    f = root / (name+".csv")
    rows = {r["game_id"]:r for r in csv.DictReader(f.open())}
    errors, ref = [], []
    for gid,g in sorted(games.items()):
        r = rows[gid]
        assert (r["away"],r["home"],r["start_utc"]) == (g["awayTeam"]["abbrev"],g["homeTeam"]["abbrev"],g["startTimeUTC"])
        actual = g["awayTeam"]["score"] + g["homeTeam"]["score"]
        errors.append(float(r[ac])+float(r[hc])-actual)
        ref.append(58/9-actual)
    print(name,hashlib.sha256(f.read_bytes()).hexdigest(),errors,statistics.mean(errors),statistics.mean(map(abs,errors)))
print("benchmark",statistics.mean(ref),statistics.mean(map(abs,ref)))
```
