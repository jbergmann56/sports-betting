# Seven-day versus expanding season scoring average

December 21, 10:00 UTC. PR #80 base 45b0be3. Does restricting the league scoring average to the latest seven calendar days improve next-date total-goal MAE over retaining all earlier games in the same season? The preceding analysis found improvement relative to a one-slate benchmark. Use the identical 2020–21 and 2021–22 development cohorts, warm-up and official league dates. Both forecasts are total goals per game and reset at each season boundary. No team features, probabilities or odds enter the comparison.

## Reproduction

Pass NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip as the sole argument. The source member is a reconciled final-score archive; actual per-game result posting times are unavailable. Both forecasts assume earlier dates' results were available.

```python
import hashlib,json,random,sys,zipfile
from collections import defaultdict
from datetime import date,timedelta
from statistics import mean,quantiles
with zipfile.ZipFile(sys.argv[1]) as archive:
    raw=archive.read("data/workbook_payload.json")
assert hashlib.sha256(raw).hexdigest()=="d636be8a99598493515b1a760ceef6d1628061828ed575dd4bcafc3f3a8e721b"
games=json.loads(raw)["games"]
for season,expected in [(2021,819),(2022,1274)]:
    days=defaultdict(list)
    ids=set()
    for r in games:
        if r["season_end"]==season and r["game_type"]=="R":
            assert r["game_id"] not in ids and r["total_goals"]==r["home_goals"]+r["away_goals"]
            ids.add(r["game_id"])
            days[date.fromisoformat(r["date"])].append(r["total_goals"])
    dates=sorted(days)
    blocks=defaultdict(list)
    for i,d in enumerate(dates):
        if (d-dates[0]).days<7:continue
        recent=[v for t in dates[:i] if (d-t).days<=7 for v in days[t]]
        if not recent:continue
        seven=mean(recent)
        expanding=mean(v for t in dates[:i] for v in days[t])
        block=blocks[d-timedelta(days=d.weekday())]
        block.extend((abs(y-seven),abs(y-expanding)) for y in days[d])
    rows=[r for block in blocks.values() for r in block]
    assert len(rows)==expected
    sums=[(sum(a-b for a,b in block),len(block)) for block in blocks.values()]
    rng=random.Random(20261221)
    draws=[]
    for _ in range(10000):
        sample=rng.choices(sums,k=len(sums))
        draws.append(sum(v for v,n in sample)/sum(n for v,n in sample))
    q=quantiles(draws,n=40,method="inclusive")
    print(season,len(rows),len(blocks),mean(a for a,b in rows),mean(b for a,b in rows),
          mean(a-b for a,b in rows),q[0],q[-1])
```

| Season | Games | Calendar weeks | Seven-day MAE | Expanding MAE | Seven-day minus expanding, nominal 95% interval |
|---|---:|---:|---:|---:|---:|
| 2020–21 | 819 | 18 | 1.8361 | 1.8217 | +.0144 [−.0043, +.0335] |
| 2021–22 | 1,274 | 28 | 1.8994 | 1.8748 | +.0246 [−.0054, +.0643] |

The expanding mean had slightly lower error in both seasons. Both paired week-block intervals include zero. Earlier results showed seven days improved substantially on one slate; these results give no evidence that discarding older within-season observations further improves this benchmark. The comparison was motivated by earlier results on these same dates. The later season is a chronological repeat, not an untouched holdout. One exploratory contrast, no multiplicity adjustment, no release selection. Serial dependence across neighboring weeks may remain. Next compare a frozen previous-season league mean with the expanding mean early in the season, preserving the previous-season cutoff. No change to the December 21 prospective protocol, production probabilities or sizing.

The PuckCast current page retrieved at 10:00:46.407253 UTC still showed December 20 (SHA-256 a43dc764e731b1c516cc240b064d334cfb54aab101f8e8a22809e15bf0ad38b9). The NHL December 21 schedule was retrieved at 10:00:46.673101 UTC (6daf98cc216ca5a3240ccc6906bb4bd39729746bbeade1060cebda75170dfefd). Private capture folder NHL_DEC21_CHECK_1000 retains sources and timestamps. No new game-day PuckCast forecast qualified. Verified both matched denominators and executed python -m unittest discover -s scripts/research -p "test_nhl*.py" -q (30 passed).
