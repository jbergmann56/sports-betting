# Historical NHL quote coverage by UTC capture date

At 01:43 UTC December 22, test how often games in the selected Bovada ledger share an archive capture date. This complements the [league-week coverage audit](2026-12-21-nhl-historical-week-coverage.md). Group the six sides for each physical game once, then tabulate by UTC capture date and retained response digest. No forecasts, outcomes or holdout scores enter this calculation.

| Season | Games | Capture dates | Distinct response digests | Games on three busiest capture dates |
|---|---:|---:|---:|---:|
| 2022–23 | 21 | 7 | 7 | 11 |
| 2023–24 | 90 | 12 | 13 | 40 |
| 2024–25 | 92 | 12 | 13 | 48 |
| All | 203 | 31 | 33 | 48 |

Three UTC capture dates account for 48/203 games (23.6%); ties at the third rank leave this count unchanged. The largest single response contributes 19 games. Twelve of the 31 capture dates span more than one league game date. Consequently, holding out a league date alone can leave records from the same acquisition date on both sides of a split. For future calibration, audit overlap of response digests and capture dates at temporal boundaries. The counts describe shared acquisition conditions. They cannot establish that all 31 dates are statistically independent. No fitted split, confidence interval, multiple-testing decision or production change follows. The original segment registry and matched eligible forecasts remain prerequisites for the dependent analysis.

## Reproduction

Base c295e28. The input digest and physical-game consistency checks are included below. All 203 game joins passed and all 32 NHL tests passed with python -m unittest discover -s scripts/research -p "test_nhl*.py" -q.

```python
from collections import Counter
import csv, hashlib, io, subprocess
raw = subprocess.check_output(["git","show","ba5470f:docs/research/reproduction/nhl-2026-12-04/wayback_v4_selected_sides.csv"])
assert hashlib.sha256(raw).hexdigest()=="869357110a9a74c41eac9fb730637ef9a9842af88e5182dce8addef4629e7399"
games = {}
for r in csv.DictReader(io.StringIO(raw.decode())):
    record=(r["season"],r["capture_utc"][:8],r["response_sha256"],r["league_date"])
    assert games.setdefault(r["game_id"],record)==record
assert len(games)==203
for season in ["2022-23","2023-24","2024-25","all"]:
    g=[v for v in games.values() if season=="all" or v[0]==season]
    days=Counter(v[1] for v in g)
    responses=Counter(v[2] for v in g)
    top=days.most_common(3)
    print(season,len(g),len(days),len(responses),top,sum(n for _,n in top),max(responses.values()))
    if season=="all":print("multi-league-date captures",sum(len({v[3] for v in g if v[1]==d})>1 for d in days))
```

The [official scoreboard](https://api-web.nhle.com/v1/score/2026-12-21?refresh=0143) retrieved at 01:43:13 UTC had Utah–Vancouver PRE, Carolina–Vegas FUT, St. Louis–Florida and Columbus–Philadelphia LIVE, Washington–Toronto OFF. All five Day-0 OU V1/V15 V6 pairs were already archived; three actual starts verified and one final. Private raw capture Gambling/outputs/NHL_DEC22_STATUS_0143/score.json, SHA-256 bad43694a16472b690126546e3d915387b5413e659a7946ee37da725a052e6a9. Next reconcile the Utah–Vancouver start against the preserved pair.
