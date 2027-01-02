# Historical Bovada capture time relative to scheduled NHL start

At 01:13 UTC December 22, measure the range of forecast horizons that a market-relative historical comparison would need to match. Recompute the interval between each archived UTC capture and the league's scheduled start. The ledger gives scheduled time; actual puck drop was outside this audit. Validate the recorded interval on every selected row and count each game once across its six ML/PL/OU sides.

| Season | Games | Median minutes before schedule | Within 60 min | More than 6 hours |
|---|---:|---:|---:|---:|
| 2022–23 | 21 | 856.30 | 4 | 14 |
| 2023–24 | 90 | 147.90 | 27 | 29 |
| 2024–25 | 92 | 269.15 | 7 | 43 |
| All | 203 | 183.53 | 38 | 86 |

The shortest interval was 38 seconds; the longest was 4 days, 6 hours, 21 minutes and 22 seconds. Capture timing varies substantially by season in this partial sample. A price available at archive time can benchmark a forecast already issued by that time. Executable EV at a later forecast time would require independent evidence that the same price was then available. The current records alone do not identify closing prices. The counts and medians describe the archived population; no inferential interval, fitted parameter, multiplicity test or model score applies. Frozen historical segment replay still requires the missing registry and eligible model records.

## Reproduction

Base 52f0cfe. Follow the [paired price provenance](2026-12-20-nhl-historical-paired-price-readiness.md) and run from the repository root. All timestamp and game-identity assertions passed. All 32 NHL research tests passed using python -m unittest discover -s scripts/research -p "test_nhl*.py" -q.

```python
import csv, hashlib, io, subprocess
from datetime import datetime, timezone
from statistics import median
raw = subprocess.check_output(["git","show","ba5470f:docs/research/reproduction/nhl-2026-12-04/wayback_v4_selected_sides.csv"])
assert hashlib.sha256(raw).hexdigest()=="869357110a9a74c41eac9fb730637ef9a9842af88e5182dce8addef4629e7399"
games = {}
for row in csv.DictReader(io.StringIO(raw.decode())):
    start = datetime.fromisoformat(row["league_start_utc"].replace("Z","+00:00"))
    capture = datetime.strptime(row["capture_utc"],"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
    seconds = (start-capture).total_seconds()
    assert seconds == int(row["seconds_before_league_start"]) and seconds > 0
    record = (row["season"],capture,seconds)
    assert games.setdefault(row["game_id"],record)==record
assert len(games)==203
for season in ["2022-23","2023-24","2024-25","all"]:
    t = [v[2]/60 for v in games.values() if season=="all" or v[0]==season]
    print(season,len(t),min(t),median(t),max(t),sum(x<=60 for x in t),sum(x>360 for x in t))
```

[Official December 21 NHL scoreboard](https://api-web.nhle.com/v1/score/2026-12-21?refresh=0113) captured December 22 at 01:13:14 UTC; private snapshot Gambling/outputs/NHL_DEC22_STATUS_0113/score.json SHA-256 c09ec9d0d9678e7c9d09fdf0abedcc7a274634183bf3c83fac3ead909cf86ead. Five frozen Day-0 OU V1/V15 V6 pairs, three actual starts verified, one settled. The two eastern evening games remain live and both western games are future. Next check the western starts and eastern finals.
