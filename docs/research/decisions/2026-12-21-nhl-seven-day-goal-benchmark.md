# Prior-slate versus seven-day goal scoring benchmarks

December 21, 06:52 UTC. PR #80 base 9ed10f9. Test whether using only the most recent league date improves a simple forecast of total goals per game over pooling the preceding seven calendar days. Restrict this retrospective diagnostic to regular seasons ending 2021 and 2022, outside the target seasons for frozen segment validation. Reset histories at season boundaries, use identical evaluation games, and require seven elapsed calendar days from the first slate. Use the arithmetic mean per game; all games on a date share the same forecast. No tuning.

```python
from pathlib import Path
from collections import defaultdict
from datetime import date,timedelta
from statistics import mean, quantiles
import zipfile,hashlib,json,random,sys
with zipfile.ZipFile(sys.argv[1]) as z:
    blob=z.read("data/workbook_payload.json")
assert hashlib.sha256(blob).hexdigest()=="d636be8a99598493515b1a760ceef6d1628061828ed575dd4bcafc3f3a8e721b"
games=json.loads(blob)["games"]
for season in (2021,2022):
    days=defaultdict(list)
    ids=set()
    for r in games:
        if r["season_end"]!=season or r["game_type"]!="R":continue
        assert r["game_id"] not in ids and r["total_goals"]==r["home_goals"]+r["away_goals"]
        ids.add(r["game_id"])
        days[date.fromisoformat(r["date"])].append(r["total_goals"])
    blocks=defaultdict(list)
    dates=sorted(days)
    for i,d in enumerate(dates):
        if (d-dates[0]).days<7:continue
        hist=[v for t in dates[:i] if 1<=(d-t).days<=7 for v in days[t]]
        if not hist:continue
        short,long=mean(days[dates[i-1]]),mean(hist)
        for v in days[d]:
            blocks[d-timedelta(days=d.weekday())].append((abs(short-v),abs(long-v)))
    rows=[r for block in blocks.values() for r in block]
    sums=[(sum(a-b for a,b in block),len(block)) for block in blocks.values()]
    rng=random.Random(20261221)
    draws=[]
    for _ in range(10000):
        sample=rng.choices(sums,k=len(sums))
        draws.append(sum(s for s,n in sample)/sum(n for s,n in sample))
    q=quantiles(draws,n=40,method="inclusive")
    print(season,len(ids),len(rows),len(blocks),mean(a for a,b in rows),mean(b for a,b in rows),
          mean(a-b for a,b in rows),q[0],q[-1])
```

| Season | Eligible / archived regular games | Weeks | Prior-slate MAE | Seven-day MAE | Prior-slate minus seven-day, nominal 95% week interval |
|---|---:|---:|---:|---:|---:|
| 2020–21 | 819 / 868 | 18 | 1.9968 | 1.8361 | +.1607 [.0786, .2550] |
| 2021–22 | 1,274 / 1,312 | 28 | 1.9998 | 1.8994 | +.1003 [.0570, .1467] |

Both seasons favor the seven-day benchmark. Use the second season as a later-period comparison with the same definition. Each game contributes once and all games from a calendar week are resampled together. Adjacent weeks may still be dependent. This is a single exploratory contrast reported by season, without multiplicity-adjusted selection or an untouched test. The archive supplies reconciled final scores, not contemporaneous result-posting times. Date-exclusive scoring assumes earlier league-date results were available. No bookmaker fields, model probabilities, returns or sizing entered the calculation. This finding concerns a league-level point forecast and gives no validated recency setting for Day-0 or V15. Keep the already frozen December 21 comparison intact. Next test whether the difference is driven by particularly small prior slates, on these development seasons.

Publication check: the current PuckCast and MomentumNHL pages at 06:52 UTC still displayed December 20. Separate source timestamps and hashes are in private Gambling/outputs/NHL_DEC21_CHECK_0652_RETRY/captures.json. No December 21 game-day forecast qualified. Executed the report block with NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip; all 30 scoped tests passed with python -m unittest discover -s scripts/research -p "test_nhl*.py" -q.
