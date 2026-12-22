# Utah at Vancouver fourth official settlement

At 05:19:46 UTC December 22 the [official scoreboard](https://api-web.nhle.com/v1/score/2026-12-21?check=20261222T051945Z) marked Utah 1, Vancouver 5 FINAL in regulation. Utah lost the moneyline and failed to cover -1.5. Six goals settled Under 6.5. Four of five frozen pairs now have official settlements. Carolina–Vegas was live and stays ungraded. The registered totals contrast remains sealed until the fixed endpoint.

| Model | Away event | P | Binary Brier | Log loss |
|---|---|---:|---:|---:|
| Day-0 V1 | Utah win | .689134 | .474906 | 1.168393 |
| Week 8 Structural | Utah win | .753103 | .567164 | 1.398783 |
| PuckCast game-day | Utah win | .677600 | .459142 | 1.131962 |
| MomentumNHL | Utah win | .671000 | .450241 | 1.111698 |
| Neutral reference | Utah win | .500000 | .250000 | .693147 |
| Day-0 V1 | Utah -1.5 cover | .476376 | .226934 | .646982 |
| Week 8 Structural | Utah -1.5 cover | .507073 | .257123 | .707393 |

All four moneyline forecasts favored Utah. Day-0 had lower loss than Week 8 on both markets. One newly settled physical game offers no reliable clustered interval or promotion evidence. The [verified start](2026-12-22-nhl-utah-vancouver-start.md) was 02:12 UTC; both native releases were frozen at the 16:04 UTC December 21 capture with history through December 20. Publisher binaries remain unverified. The archived editions, official game ID and UTC start were used for the paired joins. No prices or cash outcomes used.

Base 995bc512402fba5ec09cf865892febac706c03f6. Private raw file Gambling/outputs/NHL_WEST_20261222T051945Z/score.json. Run below with that file as argument. Replay verified its digest, settlement, original lines and publisher joins. All 34 NHL tests passed with python -m unittest discover -s scripts/research -p "test_nhl*.py" -q. Next reconcile Carolina–Vegas and produce the full-slate ML/PL comparison.

```python
import csv, hashlib, json, math, sys
from pathlib import Path
root=Path("docs/research")
raw=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest()=="ea2c6e589be51111823db898f00cc9fef581bfd596508822e67de856e60f96eb"
g,=[g for g in json.loads(raw)["games"] if g["id"]==2026020588]
assert (g["gameState"],g["gameOutcome"]["lastPeriodType"],g["awayTeam"]["abbrev"],g["homeTeam"]["abbrev"],g["awayTeam"]["score"],g["homeTeam"]["score"])==("FINAL","REG","UTA","VAN",1,5)
def score(name,p):
    print(name,round(p,6),round(p*p,6),round(-math.log1p(-p),6))
ledger=json.loads((root/"results/2026-12-21-nhl-native-first-pairs.json").read_bytes())
for r in ledger["rows"]:
    if r["id"]!=str(g["id"]): continue
    assert r["match"]=="UTA @ VAN" and r["scheduled_utc"]==g["startTimeUTC"]
    if r["market"]=="OU":
        assert r["line"]==6.5
        continue
    assert (r["market"],r["selection"],r["line"]) in [("PL","UTA -1.5",-1.5),("ML","UTA",None)]
    score(r["model"]+" "+r["market"],r["win_push_loss"][0])
for name in ("puckcast_dec21_gameday_ml","momentum_dec21_pregame"):
    rows=csv.DictReader((root/"reproduction/nhl-2026-12-04"/(name+".csv")).open())
    r,=[r for r in rows if r["game_id"]==str(g["id"])]
    assert (r["away"],r["home"],r["start_utc"])==("UTA","VAN",g["startTimeUTC"])
    score(name,float(r["p_away"]))
```
