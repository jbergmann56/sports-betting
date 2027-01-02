# Historical quote coverage by calendar week

At PR #80 base f17838c, inventory the physical games and league-date calendar weeks behind the 1,218 selected quote sides. The calculation uses no outcomes, forecasts, model releases or holdout scores. Count a game once across all six sides. A week begins Monday using league date, not UTC capture date. The inverse sum of squared week shares measures how concentrated the game counts are: it is the number of equally sized weeks with the same concentration, not an estimate of statistical independence.

```python
from collections import Counter, defaultdict
from datetime import date, timedelta
import csv, hashlib, io, subprocess
blob = subprocess.check_output(["git","show","ba5470f:docs/research/reproduction/nhl-2026-12-04/wayback_v4_selected_sides.csv"])
assert hashlib.sha256(blob).hexdigest()=="869357110a9a74c41eac9fb730637ef9a9842af88e5182dce8addef4629e7399"
games = {}
counts = Counter()
for row in csv.DictReader(io.StringIO(blob.decode())):
    gid = row["game_id"]
    entry = row["season"], date.fromisoformat(row["league_date"])
    assert games.setdefault(gid, entry) == entry
    counts[gid] += 1
assert len(games)==203 and set(counts.values())=={6}
weeks = defaultdict(Counter)
days = defaultdict(set)
for season, day in games.values():
    monday = day-timedelta(days=day.weekday())
    for label in (season,"All"):
        weeks[label][monday] += 1
        days[label].add(day)
for season, block in sorted(weeks.items()):
    n = sum(block.values())
    maximum = max(block.values())
    print(season,n,len(days[season]),len(block),maximum,
          sorted(str(k) for k in block if block[k]==maximum),
          round(100*maximum/n,2),round(n*n/sum(x*x for x in block.values()),2))
```

| Season | Games | Dates | Weeks | Largest week | Share | Equally weighted week equivalent |
|---|---:|---:|---:|---|---:|---:|
| 2022–23 | 21 | 9 | 7 | 5 games, Feb 27 2023 | 23.81% | 6.04 |
| 2023–24 | 90 | 18 | 11 | 21 games, Jan 15 2024 | 23.33% | 6.67 |
| 2024–25 | 92 | 18 | 9 | 24 games, Dec 9 2024 | 26.09% | 5.36 |
| Combined | 203 | 45 | 27 | 24 games, Dec 9 2024 | 11.82% | 14.37 |

A single calendar week supplies almost one quarter or more of each season's observed games. In 2024–25 removing the largest week would remove 24 of 92 games. Any later season-forward comparison must report this concentration and retain game and calendar-block dependence. These are exact counts for the selected archive only; there is no sampling interval or inference about profitability. No change to splits, thresholds, authorization, tiers or release probabilities. Original v0.1 rules and dated freeze identity remain outstanding. Verified by executing the reproduction block and python -m unittest discover -s scripts/research -p "test_nhl*.py" -q (30 passed).
