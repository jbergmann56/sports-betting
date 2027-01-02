# December 20 moneyline comparison on the eight common games

December 21 at 12:05 UTC, PR #80 base db1fd7a. Join the new native model cohort at d559a59 to the previously graded external forecasts at 608c2e8. The native export was preserved at 13:55:25 UTC before the earliest included start at 18:00 UTC; that timestamp and the private export hash are supplied by the native cohort record. The Day-0 and Week 8 runs used results through December 19. Both publisher responses were saved at 08:16 UTC. Ottawa–Chicago was absent from the native export and is excluded throughout. Exact publisher model binaries are unknown. Compare frozen forecasts for the same eight physical games on the binary home-win event.

```python
import csv, hashlib, io, json, math, statistics, subprocess
from collections import defaultdict
from datetime import datetime
def blob(ref,path):
    raw=subprocess.check_output(["git","show",ref+":"+path])
    print(path,hashlib.sha256(raw).hexdigest())
    return raw
native=json.loads(blob("d559a59","docs/research/results/2026-12-21-nhl-plan-a-dec20.json"))
def ledger(name):
    data=blob("608c2e8","docs/research/reproduction/nhl-2026-12-04/"+name+".csv")
    rows=list(csv.DictReader(io.StringIO(data.decode())))
    result={r["game_id"]:r for r in rows}
    assert len(result)==len(rows)==9
    return result
pc=ledger("puckcast_dec20_gameday_ml")
mo=ledger("momentum_dec20_gameday_ml")
final=ledger("dec20_official_finals")
pred=defaultdict(dict)
for r in native["rows"]:
    if r["market"]!="ML":continue
    g="202602"+r["game_number"]
    f=final[g]
    assert r["game"]==f["away"]+" @ "+f["home"]
    assert (r["away_goals"],r["home_goals"])==(int(f["away_goals"]),int(f["home_goals"]))
    assert datetime.fromisoformat(native["source"]["preserved_utc"])<datetime.fromisoformat(f["start_utc"])
    win,push,loss=r["probabilities_win_push_loss"]
    assert push==0 and abs(win+loss-1)<1e-12 and r["model"] not in pred[g]
    assert r["release"]==native["releases"]["ML "+r["model"]]
    pred[g][r["model"]]=loss
assert len(pred)==8 and set(final)-set(pred)=={"2026020577"}
scores=defaultdict(list)
for g,p in pred.items():
    f=final[g]
    assert p.keys()=={"Day-0 Champion","Week 8 Structural"}
    for source in (pc,mo):
        assert all(source[g][k]==f[k] for k in ("home","away","start_utc"))
    p.update(PuckCast=float(pc[g]["p_home"]),MomentumNHL=float(mo[g]["momentum_p_home"]),Neutral=.5)
    y=int(f["home_goals"])>int(f["away_goals"])
    for name,prob in p.items():
        scores[name].append(((prob-y)**2,-math.log(prob if y else 1-prob)))
for name,s in scores.items():
    print(name,*(statistics.mean(v) for v in zip(*s)))
for name in ("Day-0 Champion","Week 8 Structural"):
    assert abs(2*statistics.mean(v[0] for v in scores[name])-native["current_scores"]["ML "+name]["brier_3way"])<1e-12
```

| Forecast | Mean binary Brier | Mean log loss |
|---|---:|---:|
| PuckCast game-day | .203432 | .596026 |
| Week 8 Structural (Legacy SegmentChampion research) | .208639 | .606899 |
| Day-0 (NHL-ML-DAY0-V1-2026-10-25) | .209435 | .607447 |
| MomentumNHL game-day | .214952 | .619274 |
| Neutral | .250000 | .693147 |

PuckCast's Brier was .006003 lower than Day-0 and Week 8's was .000796 lower. All forecasts preceded their games, but their capture times differed by about five hours and forty minutes. This is an exploratory comparison on one calendar block after outcomes were known. A date-clustered uncertainty interval and multiplicity-adjusted ranking are unavailable. The binary native Brier scores reproduced half the source's three-state Brier exactly within rounding. No fair price, EV, sizing or promotion decision follows. Next combine only identity-verified native and publisher games on additional dates and keep date-level differences visible.

Publication check: PuckCast at 12:05:19 UTC still showed December 20 (SHA-256 a43dc764e731b1c516cc240b064d334cfb54aab101f8e8a22809e15bf0ad38b9). Five December 21 early PuckCast and five MomentumNHL forecasts remain enrolled before the 19:00 UTC deadline. Executed the report's replay and passed all 30 scoped tests with python -m unittest discover -s scripts/research -p "test_nhl*.py" -q.
