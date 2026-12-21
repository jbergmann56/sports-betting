# December 20 totals: push and direction components

December 21, 14:04 UTC. PR #80 base 67b904e. Explain why V15 scored better on direction conditional on a decisive outcome and worse on overall totals log loss than Day-0 in the new native cohort. Assess all eight games from the independently preserved December 20 export, frozen at 13:55 UTC before the first included start at 18:00 UTC. Ottawa–Chicago is absent. No prices enter the comparison. Verify ordered matchups, preservation time and totals against the confirmed final scores.

```python
import csv,hashlib,io,json,math,statistics,subprocess
from collections import defaultdict
from datetime import datetime
def blob(spec):
    return subprocess.check_output(["git","show",spec])
raw=blob("d559a59:docs/research/results/2026-12-21-nhl-plan-a-dec20.json")
assert hashlib.sha256(raw).hexdigest()=="e1891bb191b0b98efd0f436d1c586a571e53d1bb4b86b7b4524eda7d34d170e9"
native=json.loads(raw)
raw=blob("608c2e8:docs/research/reproduction/nhl-2026-12-04/dec20_official_finals.csv")
assert hashlib.sha256(raw).hexdigest()=="961d5f890d944c5d4a2c63fce221d9dcb5f69ebc780b6cdaf59035bf3687959c"
finals={f["game_id"]:f for f in csv.DictReader(io.StringIO(raw.decode()))}
scores=defaultdict(dict)
lines={}
for r in native["rows"]:
    if r["market"]!="OU":continue
    g="202602"+r["game_number"]
    f=finals[g]
    assert r["game"]==f["away"]+" @ "+f["home"]
    assert datetime.fromisoformat(native["source"]["preserved_utc"])<datetime.fromisoformat(f["start_utc"])
    line=float(r["line"])
    assert lines.setdefault(g,line)==line
    margin=int(f["away_goals"])+int(f["home_goals"])-line
    over,push,under=r["probabilities_win_push_loss"]
    assert margin!=0 and min(over,push,under)>=0 and abs(over+push+under-1)<1e-12
    assert line.is_integer() or push==0
    p=over if margin>0 else under
    unconditional=-math.log(p)
    decisive=-math.log1p(-push)
    direction=-math.log(p/(1-push))
    assert abs(unconditional-decisive-direction)<1e-12
    assert r["model"] not in scores[g]
    scores[g][r["model"]]=(push,decisive,direction,unconditional)
assert len(scores)==8 and all(len(s)==3 for s in scores.values())
print("lines",sorted(lines.values()))
for model in next(iter(scores.values())):
    rows=[s[model] for s in scores.values()]
    print(model,sum(r[0] for r in rows),[statistics.mean(v) for v in list(zip(*rows))[1:]])
```

| Frozen forecast | Expected pushes (sum of probabilities) | Push-status log loss | Direction log loss given decision | Overall log loss |
|---|---:|---:|---:|---:|
| Day-0 OU V1, 2026-10-25 | .32719 | .04331 | .68793 | .73124 |
| Week 8 Legacy SegmentChampion (research) | .50855 | .06966 | .69066 | .76032 |
| V15 Conditional Count V6, 2026-10-22 | .47966 | .06533 | .68145 | .74679 |

Only the three 6.0 lines could push. None did. Relative to Day-0, V15's direction component improved by .00648 but its push-status loss increased by .02203; overall loss increased by .01555. Week 8's corresponding changes were +.00273 and +.02635, for +.02908 overall. All eight games contributed once per model. The decomposition was chosen after seeing the aggregate scores. Three eligible lines on one date cannot distinguish miscalibration from ordinary variation. No between-date interval or multiplicity-adjusted selection. Next compare the push component across additional independently preserved dates with integer lines. No production, sizing or tier change.

At 14:04:47 UTC PuckCast's page still named December 20 (SHA-256 a43dc764e731b1c516cc240b064d334cfb54aab101f8e8a22809e15bf0ad38b9). The newly observed December 21 official schedule response had SHA-256 46c370a54975455977bb235d17818f75763d7145aa7406f2c840ebb78d975863. No December 21 native score export was found in the NHL/date filename check of the Gambling folder. Five early PuckCast and five MomentumNHL forecasts remain available. Ran the reproduction code and python -m unittest discover -s scripts/research -p "test_nhl*.py" -q (30 passed).
