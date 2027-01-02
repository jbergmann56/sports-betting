# First December 20 prospective grade: Ottawa at Chicago

Scheduled run 16:28 UTC. Open PR #80 base 4dec2889ced1f836eb76a6784ece1f8923cd8e65. The preceding check found Ottawa–Chicago live. The [official NHL response](https://api-web.nhle.com/v1/score/2026-12-20) now shows Ottawa 5, Chicago 2, with normal schedule status and game state FINAL. This is the first of nine games. Eight remained future at the cutoff.

| Moneyline forecast | P(Ottawa) | Binary Brier | Natural-log loss |
|---|---:|---:|---:|
| PuckCast day-ahead | .6482 | .123763 | .433556 |
| PuckCast game-day | .6168 | .146842 | .483210 |
| MomentumNHL game-day | .6610 | .114921 | .414001 |
| Neutral | .5000 | .250000 | .693147 |

PuckCast lowered Ottawa's win probability by 3.14 percentage points. For this game the revision increased Brier loss by .023079 and log loss by .049654. At seven official goals, the pre-start MomentumNHL total of 6.03 missed low by .97, PuckCast's 4.70 missed low by 2.30, and the prior-slate benchmark of 57/9 missed low by .666667. These are paired scores for one physical game. Single game and calendar block, no between-week interval, fitting or multiplicity inference. Keep registered probability and sizing authority. Continue grading only official finals and report all nine ML games, eight paired total-goal games and separate all-available MomentumNHL totals after completion. Exact publisher binary identities remain unverified.

## Reproduction

Use the private Gambling outputs/NHL_DEC20_GAMEDAY_0816/score_1628_check.json response from 16:28:38 UTC, SHA-256 8361ebb1b0ef2ad712675063913128c21b93898ed18b7e21a9356629e5e6dac4. Day-ahead enrollment was December 19; both game-day publishers were captured at 08:16 UTC on December 20 before the 13:00 UTC first start. The [goal enrollment](2026-12-20-nhl-dec20-external-goal-enrollment.md) and [horizon enrollment](2026-12-20-nhl-pregame-horizon-pair.md) record original hashes and cutoffs. The code reads the frozen commit versions directly. All 30 scoped research tests passed. Previously recorded wider-suite exceptions remain open.

```python
import csv,io,json,math,subprocess,sys
from pathlib import Path
folder="docs/research/reproduction/nhl-2026-12-04/"
def ledger(commit,name):
    data=subprocess.check_output(["git","show",commit+":"+folder+name])
    rows=list(csv.DictReader(io.StringIO(data.decode())))
    result={r["game_id"]:r for r in rows}
    assert len(result)==len(rows)==9
    return result
early=ledger("0341546","puckcast_dec20_preliminary_ml.csv")
daily=ledger("5aa57a6","puckcast_dec20_gameday_ml.csv")
paired=ledger("5aa57a6","momentum_dec20_gameday_ml.csv")
totals=ledger("6a830d2","dec20_pregame_projected_goals.csv")
response=json.loads(Path(sys.argv[1]).read_bytes())
assert len(response["games"])==9 and {str(g["id"]) for g in response["games"]}==early.keys()==daily.keys()==paired.keys()==totals.keys()
for g in response["games"]:
    gid=str(g["id"])
    assert g["gameDate"]=="2026-12-20"
    if g["gameState"] not in ("OFF","FINAL") or g["gameScheduleState"]!="OK":continue
    for panel in (early,daily,paired,totals):
        r=panel[gid]
        assert (r["away"],r["home"],r["start_utc"])==(g["awayTeam"]["abbrev"],g["homeTeam"]["abbrev"],g["startTimeUTC"])
    a,h=g["awayTeam"]["score"],g["homeTeam"]["score"]
    assert type(a) is int and type(h) is int and a!=h
    y=int(h>a)
    for name,p in (("day-ahead",float(early[gid]["p_home"])),("game-day",float(daily[gid]["p_home"])),("Momentum",float(paired[gid]["momentum_p_home"])),("neutral",.5)):
        print(gid,name,round((p-y)**2,6),round(-math.log(p if y else 1-p),6))
    r=totals[gid]
    for name in ("momentum","puckcast"):
        if r[name+"_home"] and r[name+"_away"]:
            forecast=float(r[name+"_home"])+float(r[name+"_away"])
            print(name,forecast,round(forecast-(h+a),6))
    print("baseline",57/9,round(57/9-(h+a),6))
```
