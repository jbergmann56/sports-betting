# Columbus at Philadelphia overtime settlement and forecast scores

The [official scoreboard](https://api-web.nhle.com/v1/score/2026-12-21?refresh=0243) at 02:43:15 UTC December 22 recorded Columbus 4, Philadelphia 3, FINAL in overtime. Columbus won the full-game moneyline and covered +1.5. Seven goals settled Over 6. The overtime winner prevented a push on the full-game contract. This is the second official settlement of five preserved prospective totals pairs. Record the settlement; the registered Day-0 OU V1 versus V15 V6 scoring comparison remains due after January 17.

| Forecast | Event scored | P | Binary Brier | Log loss |
|---|---|---:|---:|---:|
| Day-0 V1 | Columbus win | .499081 | .250920 | .694987 |
| Week 8 Structural | Columbus win | .483320 | .266959 | .727077 |
| PuckCast game-day | Columbus win | .448400 | .304263 | .802070 |
| MomentumNHL | Columbus win | .464000 | .287296 | .767871 |
| Neutral reference | Columbus win | .500000 | .250000 | .693147 |
| Day-0 V1 | Columbus +1.5 cover | .711090 | .083469 | .340957 |
| Week 8 Structural | Columbus +1.5 cover | .705752 | .086582 | .348491 |

One newly final physical game. Day-0 had lower Brier than Week 8 for both markets; the neutral ML reference narrowly beat Day-0. No reliable sampling interval, multiplicity-adjusted ranking or release decision from this game. Native forecasts were archived at 16:04:29 UTC December 21, with feature cutoff December 21 exclusive and [verified actual start](2026-12-22-nhl-eastern-starts.md) at 00:08 UTC December 22. Native source digest 90c858de79148190e878cc695bb3679001449281733b08b6a19c960da17c7ad6. Both publishers were preserved pregame; binary versions unavailable. No prices or placed wagers enter the comparison.

Washington–Toronto OFF, St. Louis–Florida CRIT (unfinished), Utah–Vancouver LIVE and Carolina–Vegas PRE with both forecasts already archived. Four starts verified. Next check the St. Louis–Florida official final and Carolina–Vegas actual start. Private scoreboard Gambling/outputs/NHL_DEC22_STATUS_0243/score.json SHA-256 1811f8b475c1e311996ea3f01d3d27ff05d66f6fa339286b79f986e6569b9dba.

## Reproduction

Base a3d6147. Pass the saved scoreboard path to the following block from the repository root. It checks the original line, settlement, event identity and publisher joins. Both publisher ledger digests are emitted. The replay passed and all 32 tests passed with python -m unittest discover -s scripts/research -p "test_nhl*.py" -q.

```python
import csv, hashlib, json, math, sys
from pathlib import Path
root = Path("docs/research")
g, = [v for v in json.loads(Path(sys.argv[1]).read_bytes())["games"] if v["id"]==2026020587]
assert g["gameState"] in ("FINAL","OFF") and g["gameOutcome"]["lastPeriodType"]=="OT"
assert (g["awayTeam"]["abbrev"],g["homeTeam"]["abbrev"],g["awayTeam"]["score"],g["homeTeam"]["score"])==("CBJ","PHI",4,3)
ledger=root/"results/2026-12-21-nhl-native-first-pairs.json"
def score(name,p):
    print(name,round(p,6),round((1-p)**2,6),round(-math.log(p),6))
for r in json.loads(ledger.read_bytes())["rows"]:
    if r["id"]!=str(g["id"]): continue
    assert r["match"]=="CBJ @ PHI" and r["scheduled_utc"]==g["startTimeUTC"]
    if r["market"]=="OU":
        assert r["line"]==6
        continue
    assert (r["market"],r["selection"],r["line"]) in [("ML","CBJ",None),("PL","CBJ +1.5",1.5)]
    score(r["market"]+" "+r["model"],r["win_push_loss"][0])
for name in ["puckcast_dec21_gameday_ml","momentum_dec21_pregame"]:
    f=root/"reproduction/nhl-2026-12-04"/(name+".csv")
    r,=[r for r in csv.DictReader(f.open()) if r["game_id"]==str(g["id"])]
    assert (r["away"],r["home"],r["start_utc"])==("CBJ","PHI",g["startTimeUTC"])
    score(name,float(r["p_away"]))
    print(hashlib.sha256(f.read_bytes()).hexdigest())
```
