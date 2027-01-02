# Where recent scoring benchmarks gained and lost absolute accuracy

December 21, 18:11 UTC. PR #80 base 1e39500. Decompose the previously reported seven-day versus season-to-date league goal comparison by realized total, using the same 2,093 development games and date-exclusive forecasts. Group totals below six, exactly six and above six. These groups are determined after play and serve only to attribute historical errors. No market prices, segment nomination or production scorer entered the analysis.

```python
from collections import defaultdict
from datetime import date
from statistics import mean
from pathlib import Path
import hashlib,json,sys,zipfile
with zipfile.ZipFile(sys.argv[1]) as z:
    raw=z.read("data/workbook_payload.json")
assert hashlib.sha256(raw).hexdigest()=="d636be8a99598493515b1a760ceef6d1628061828ed575dd4bcafc3f3a8e721b"
games=json.loads(raw)["games"]
for season,expected in [(2021,819),(2022,1274)]:
    days=defaultdict(list)
    for r in games:
        if r["season_end"]==season and r["game_type"]=="R":
            days[date.fromisoformat(r["date"])].append(r["total_goals"])
    dates=sorted(days)
    groups=defaultdict(list)
    for i,d in enumerate(dates):
        if (d-dates[0]).days<7: continue
        hist=[v for t in dates[:i] if (d-t).days<=7 for v in days[t]]
        if not hist: continue
        recent=mean(hist)
        expanding=mean(v for t in dates[:i] for v in days[t])
        for y in days[d]:
            groups[(y>6)-(y<6)].append((abs(recent-y),abs(expanding-y)))
    assert sum(map(len,groups.values()))==expected
    for label,rows in sorted(groups.items()):
        print(season,label,len(rows),mean(a for a,b in rows),mean(b for a,b in rows),
              sum(a-b for a,b in rows)/expected)
```

| Season | Final total | Games | Seven-day MAE | Season-to-date MAE | Contribution to overall MAE difference (seven-day minus season-to-date) |
|---|---:|---:|---:|---:|---:|
| 2020–21 | 0–5 | 396 | 1.8654 | 1.9322 | −.03231 |
| 2020–21 | 6 | 103 | .2648 | .1155 | +.01877 |
| 2020–21 | 7+ | 320 | 2.3056 | 2.2341 | +.02793 |
| 2021–22 | 0–5 | 537 | 2.1686 | 1.9489 | +.09261 |
| 2021–22 | 6 | 133 | .4102 | .1342 | +.02881 |
| 2021–22 | 7+ | 604 | 1.9880 | 2.1923 | −.09683 |

The three contributions sum to +.01439 and +.02460 goals per game, reproducing the earlier overall result. Direction reversed across seasons for both tails. In games ending on six, the season-to-date estimate had lower absolute error in both seasons. This does not identify which games will land on six or estimate push probabilities. The [parent comparison](2026-12-21-nhl-expanding-season-benchmark.md) gives paired calendar-week intervals for the overall differences; both include zero. No uncertainty claim for these post-outcome subsets or multiple-testing inference. Same warm-up and source availability assumptions as the parent comparison. Models and authority unchanged.

December 21 native forecast intake: checked the private Gambling and repository roots for NHL scoring/receipt filenames and searched connected Drive for NHL filenames containing 2026-12-21, 20261221 or Dec21. No matching run export was returned. Five publisher pairs remain frozen and the native study has zero eligible pairs at this check. First scheduled game 19:00 UTC; later games retain their individual pregame cutoffs. Next preserve any qualifying native pair or record the missing evidence game by game. Ran the report block against NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip and python -m unittest discover -s scripts/research -p "test_nhl*.py" -q (30 passed).
