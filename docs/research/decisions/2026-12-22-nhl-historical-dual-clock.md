# Historical bookmaker and league scheduled-start reconciliation

PR #80 base 1ffee99ea41be6f223fbd86646c5934fc4232cc3. After fetching origin, the new Plan A branch delta through 58920c4 added a December 21 individual-game plan. The Grand Salami delta through b918fea added later aggregate-slate recovery and cutoff work. Neither delta delivers the dated frozen v0.1 rule payload or a complete historical quote/model cohort. The [registry recovery audit](2026-12-21-nhl-registry-recheck-workbook-payload.md) remains unresolved. The unchanged replay must precede dependent discovery.

Compare the preserved Bovada event start in milliseconds since epoch with the league UTC schedule for each physical game. Check quote capture against the earlier of both clocks. Use the same 203-game selected cohort as the [capture horizon audit](2026-12-22-nhl-historical-price-horizons.md). Both start fields describe scheduled times.

| Season | Games | Same scheduled time | Book later | Book earlier | Captured before both |
|---|---:|---:|---:|---:|---:|
| 2022–23 | 21 | 13 | 8 | 0 | 21 |
| 2023–24 | 90 | 29 | 60 | 1 | 90 |
| 2024–25 | 92 | 8 | 83 | 1 | 92 |
| Total | 203 | 50 | 151 | 2 | 203 |

The book listed 121 games eight minutes later than the league. For two games it listed an earlier time, by 22 and 52 minutes respectively. All 203 captures preceded both schedules, including those two. Preserve both timestamps for historical matching. This clock check does not establish actual puck drop, forecast availability, closing-price status or missing-slate coverage. No model, outcome, fit, holdout score or statistical test enters the audit. Segment tiers and production authority remain frozen.

## Reproduction

Run the following from the repository root. All game consistency checks passed and python -m unittest discover -s scripts/research -p "test_nhl*.py" -q passed all 32 scoped tests.

```python
import csv, hashlib, io, subprocess
from collections import Counter
from datetime import datetime, timezone
raw=subprocess.check_output(["git","show","ba5470f:docs/research/reproduction/nhl-2026-12-04/wayback_v4_selected_sides.csv"])
assert hashlib.sha256(raw).hexdigest()=="869357110a9a74c41eac9fb730637ef9a9842af88e5182dce8addef4629e7399"
games={}
for r in csv.DictReader(io.StringIO(raw.decode())):
    book=datetime.fromtimestamp(int(r["book_start_ms"])/1000,timezone.utc)
    league=datetime.fromisoformat(r["league_start_utc"].replace("Z","+00:00"))
    capture=datetime.strptime(r["capture_utc"],"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
    record=(r["season"],(book-league).total_seconds(),capture<min(book,league))
    assert games.setdefault(r["game_id"],record)==record
assert len(games)==203
for season in sorted({r[0] for r in games.values()}):
    data=[r for r in games.values() if r[0]==season]
    print(season,Counter(r[1] for r in data),sum(r[2] for r in data))
```
