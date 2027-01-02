# Prior-season scoring in the opening four weeks

December 21, 11:05 UTC run. Open PR #80 base 2af5b09. Compare three simple league-level total-goal forecasts during the first 28 calendar days of 2021–22: the previous regular season's mean, the current season's expanding mean, and their equal-weight average. Choose a fixed 50/50 blend as a diagnostic, with no weight search. Keep the later 2022–25 segment research seasons outside this evaluation. Use all eligible games, one forecast per game; omit opening day because the current-season mean is undefined. End the window after 28 calendar days regardless of outcomes. Evaluate MAE and mean signed error. Summarize uncertainty in paired MAE relative to the current-season mean by dropping each successive seven-day block in turn.

```python
from collections import defaultdict
from datetime import date
from statistics import mean
from pathlib import Path
import hashlib,json,sys,zipfile
with zipfile.ZipFile(sys.argv[1]) as z:
    b=z.read("data/workbook_payload.json")
assert hashlib.sha256(b).hexdigest()=="d636be8a99598493515b1a760ceef6d1628061828ed575dd4bcafc3f3a8e721b"
days={2021:defaultdict(list),2022:defaultdict(list)}
seen=set()
for r in json.loads(b)["games"]:
    if r["season_end"] in days and r["game_type"]=="R":
        assert r["game_id"] not in seen and r["total_goals"]==r["home_goals"]+r["away_goals"]
        seen.add(r["game_id"])
        days[r["season_end"]][date.fromisoformat(r["date"])].append(r["total_goals"])
history=[y for slate in days[2021].values() for y in slate]
dates=sorted(days[2022])
assert max(days[2021])<dates[0] and len(history)==868
prior=mean(history)
previous=[]
rows=[]
for d in dates:
    age=(d-dates[0]).days
    if age>=28:break
    if previous:
        current=mean(previous)
        for y in days[2022][d]:
            rows.append((age//7,current-y,prior-y,(current+prior)/2-y))
    previous.extend(days[2022][d])
print(prior,dates[0],len(days[2022][dates[0]]),len(rows))
for i in (1,2,3):
    print(i,mean(abs(r[i]) for r in rows),mean(r[i] for r in rows))
    print([round(mean(abs(r[i])-abs(r[1]) for r in rows if r[0]!=w),6) for w in range(4)])
print([sum(r[0]==w for r in rows) for w in range(4)])
```

| Forecast | MAE (goals/game) | Signed error | Paired MAE change vs current | Leave-one-week-out change range |
|---|---:|---:|---:|---:|
| Current season through previous league date | 1.82663 | +.17627 | — | — |
| Prior season fixed at 5.87097 | 1.72986 | −.04523 | −.09677 | [−.13089, −.02751] |
| Equal-weight blend | 1.77183 | +.06552 | −.05480 | [−.07415, −.01908] |

The source is NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip. Prior-season training used 868 games; the next season opened October 12, 2021. Excluding two opening-night games leaves 179 paired forecasts through November 8 (36, 51, 45 and 47 across the four blocks). Earlier league-date results are assumed available at forecast time; historical publication clocks are unverified. Both alternatives improved MAE under each week omission. This sensitivity range is not a confidence interval. One season transition and two exploratory comparisons cannot establish a general weight. No multiplicity-adjusted selection, release change or effect on the frozen prospective benchmark.

The PuckCast current page at 11:05:40.769400 UTC still displayed December 20 (a43dc764e731b1c516cc240b064d334cfb54aab101f8e8a22809e15bf0ad38b9); the December 21 official schedule followed at 11:05:41.114260 UTC (7951de40a806ba755819be14272f951f1d2937c22d39a1e6bff863cf9294b212). Keep five early PuckCast and five MomentumNHL forecasts. The newly fetched Plan A branch d559a59 adds a December 20 native cohort; next verify its forecast timing, versions and overlap for an independent market-specific model comparison. Replayed the report block and passed all 30 scoped tests using python -m unittest discover -s scripts/research -p "test_nhl*.py" -q.
