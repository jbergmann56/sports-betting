# How prior-slate size affects recent scoring benchmarks

December 21 at 09:02 UTC, PR #80 base 7ca6008. Follow up the [seven-day goal benchmark](2026-12-21-nhl-seven-day-goal-benchmark.md) by separating forecasts following a small slate (one to three games) from those following at least four games. This is an exploratory split after seeing the overall result. Use the same two development seasons, forecasts, exclusions and outcomes. Never split by the number of games on the evaluation date. Positive differences mean lower absolute error for the seven-day average.

```python
from pathlib import Path
from collections import defaultdict
from statistics import mean, quantiles
from datetime import date,timedelta
import json,zipfile,sys,hashlib,random
with zipfile.ZipFile(sys.argv[1]) as z:
    b=z.read("data/workbook_payload.json")
assert hashlib.sha256(b).hexdigest()=="d636be8a99598493515b1a760ceef6d1628061828ed575dd4bcafc3f3a8e721b"
games=json.loads(b)["games"]
for season in (2021,2022):
    days=defaultdict(list)
    for r in games:
        if r["season_end"]==season and r["game_type"]=="R":
            days[date.fromisoformat(r["date"])].append(r["total_goals"])
    dates=sorted(days)
    groups=defaultdict(lambda:defaultdict(list))
    for i,d in enumerate(dates):
        if (d-dates[0]).days<7:continue
        hist=[v for t in dates[:i] if (d-t).days<=7 for v in days[t]]
        if not hist:continue
        prev=days[dates[i-1]]
        short,long=mean(prev),mean(hist)
        block=groups[len(prev)<=3][d-timedelta(days=d.weekday())]
        block.extend(abs(short-y)-abs(long-y) for y in days[d])
    for small,blocks in sorted(groups.items()):
        sums=[(sum(v),len(v)) for v in blocks.values()]
        rng=random.Random(20261221)
        draws=[]
        for _ in range(10000):
            sample=rng.choices(sums,k=len(sums))
            draws.append(sum(v for v,n in sample)/sum(n for v,n in sample))
        q=quantiles(draws,n=40,method="inclusive")
        print(season,small,sum(n for v,n in sums),len(blocks),sum(v for v,n in sums),
              mean(x for block in blocks.values() for x in block),q[0],q[-1])
```

| Season | Prior slate | Evaluation games | Represented weeks | MAE reduction, goals per game (nominal 95% interval) |
|---|---|---:|---:|---:|
| 2020–21 | 1–3 | 122 | 8 | .568 [.241, .863] |
| 2020–21 | 4+ | 697 | 17 | .089 [.037, .146] |
| 2021–22 | 1–3 | 281 | 17 | .237 [.147, .374] |
| 2021–22 | 4+ | 993 | 28 | .062 [.020, .106] |

Games following small slates supplied 52.6% and 52.0% of the total absolute-error reduction respectively, despite representing 14.9% and 22.1% of eligible games. Pooling more history also helped after larger slates. These two descriptive within-season contrasts do not establish a causal slate-size effect or a production threshold. The nominal intervals resample represented calendar weeks within each group, preserving game weights; they do not test the difference between groups. No multiplicity adjustment, new holdout, quote-relative scoring, or production change. Next compare with a same-season expanding mean to distinguish the value of more observations from the value of recency itself.

The [current PuckCast page](https://puckcast.ai/predictions) and a cache-busted request both still named December 20. The original page at 09:02:13.514947 UTC had SHA-256 a43dc764e731b1c516cc240b064d334cfb54aab101f8e8a22809e15bf0ad38b9. December 21 NHL schedule response at 09:02:13.848771 UTC: dbc1da547614a0fa8719c87021f0ef5381e9489c2f7b1917379b915d6ff130c0. Retain the five early PuckCast and five pregame MomentumNHL forecasts. Game-day PuckCast enrollment remains pending before 19:00 UTC. Executed the report block against NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip and ran python -m unittest discover -s scripts/research -p "test_nhl*.py" -q: 30 passed.
