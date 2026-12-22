# Fifth verified start and St. Louis at Florida final

At 04:12 UTC Dec 22 the [official Vegas report](https://www.nhl.com/scores/htmlreports/20262027/GS020589.HTM) identifies Carolina at Vegas, game 0589, start 7:08 pm PST Dec 21. The [scoreboard](https://api-web.nhle.com/v1/score/2026-12-21?refresh=0412) gives venue offset -08:00, hence 03:08 UTC Dec 22. The [frozen pair](../results/2026-12-21-nhl-native-first-pairs.json) for total 6.5 was archived at 16:04:29 UTC Dec 21, over 11 hours earlier. Day-0 OU V1 and V15 Conditional Count V6 forecasts for all five games now have verified pregame timing. Utah–Vancouver and Carolina–Vegas were both live. Three official finals are available.

St. Louis won 7–5 at Florida in regulation. St. Louis +1.5 covered and 12 goals settled Over 6.5. Record the settlement for the registered fixed-window totals analysis. For the one newly final physical game, score the winning away event as follows.

| Forecast | Market | P | Binary Brier | Log loss |
|---|---|---:|---:|---:|
| Day-0 V1 | ML | .347817 | .425343 | 1.056080 |
| Week 8 Structural | ML | .326485 | .453622 | 1.119370 |
| PuckCast game-day | ML | .396100 | .364695 | .926089 |
| MomentumNHL | ML | .483000 | .267289 | .727739 |
| Neutral reference | ML | .500000 | .250000 | .693147 |
| Day-0 V1 | PL | .584596 | .172560 | .536834 |
| Week 8 Structural | PL | .579259 | .177023 | .546006 |

One game gives no clustered interval or reliable ranking. No threshold search, fitting or promotion. Native forecasts use only history through Dec 20; native export SHA-256 90c858de79148190e878cc695bb3679001449281733b08b6a19c960da17c7ad6. Publisher capture precedes puck drop; their binary versions are unknown. Historical segment discovery remains gated. Next reconcile the two western finals and complete the full-slate ML/PL and publisher comparison.

Base 56f26a9. Private raw files in Gambling/outputs/NHL_DEC22_STATUS_0412: score.json at 04:12:45.982 UTC SHA-256 81c4f3b783059d3eed6c2745d05764a9571f3761df1fa5c435af344c534284a6 and 0589.htm at 04:12:46.549 UTC SHA-256 43b4563ae50b22a772cf8fb915403fe73099b69a2a4f7cfbfa222c55a9605589. Run from repository root with the frozen scoreboard as argument.

```python
import csv, hashlib, json, math, sys
from pathlib import Path
root = Path("docs/research")
board = json.loads(Path(sys.argv[1]).read_bytes())
games = {str(g["id"]):g for g in board["games"]}
g = games["2026020586"]
assert (g["gameState"],g["awayTeam"]["abbrev"],g["homeTeam"]["abbrev"],g["awayTeam"]["score"],g["homeTeam"]["score"],g["gameOutcome"]["lastPeriodType"])==("OFF","STL","FLA",7,5,"REG")
ledger=json.loads((root/"results/2026-12-21-nhl-native-first-pairs.json").read_bytes())
def score(name,p):
    print(name,round(p,6),round((1-p)**2,6),round(-math.log(p),6))
for r in ledger["rows"]:
    if r["id"]!=str(g["id"]):continue
    assert r["match"]=="STL @ FLA" and r["scheduled_utc"]==g["startTimeUTC"]
    if r["market"]=="OU":
        assert r["line"]==6.5
        continue
    assert (r["market"],r["selection"],r["line"]) in [("ML","STL",None),("PL","STL +1.5",1.5)]
    score(r["market"]+" "+r["model"],r["win_push_loss"][0])
for name in ["puckcast_dec21_gameday_ml","momentum_dec21_pregame"]:
    f=root/"reproduction/nhl-2026-12-04"/(name+".csv")
    r,=[r for r in csv.DictReader(f.open()) if r["game_id"]==str(g["id"])]
    assert (r["away"],r["home"],r["start_utc"])==("STL","FLA",g["startTimeUTC"])
    score(name,float(r["p_away"]))
    print(hashlib.sha256(f.read_bytes()).hexdigest())
```
Verification: the paired replay completed and python -m unittest discover -s scripts/research -p "test_nhl*.py" -q passed 32 tests.
