# Game-level recovery targets for partial historical NHL slates

Base 451840bae00708f0b7ae2aed960144778c65783a. Join the official schedule, selected six-side Bovada boards, verified earlier alternatives and date-level coverage. The [target list](../reproduction/nhl-2026-12-04/partial_slate_recovery_targets.csv) includes the exact league game ID, opponents and latest permissible boundary for each outstanding game. A capture must strictly precede that boundary to qualify for the whole-slate cohort. The list covers only the 18 partially represented dates; dates with zero observations are a separate recovery problem.

There are 121 outstanding game boards. Of these, 89 lack a selected six-side board and 32 have an observed pregame board that misses the slate-wide cutoff. Two previously verified earlier alternatives already count as covered. Five dates each need two boards, the smallest remaining gap: October 21 2022, December 8 2023, January 5 2024, May 16 2024 and April 14 2025. For example, Detroit at Chicago and Seattle at Colorado both require capture before October 21 2022 at 23:30 UTC. The [27 complete dates](2026-12-22-nhl-complete-slate-manifest.md) remain intact. The target list contains no inferred prices. No outcomes, model scores or holdout results entered the calculation. The frozen registry identity remains outstanding.

Reproduce from the repository root. All 18 date denominators and before-first-start counts reconciled, and all 121 target IDs were unique. Six supporting tests passed with python -m unittest discover -s scripts/research -p "test_nhl_v4_slate_coverage.py" -q.

```python
import csv, hashlib, io, subprocess
from collections import Counter, defaultdict
from pathlib import Path
from datetime import datetime, timezone

base = "451840bae00708f0b7ae2aed960144778c65783a"
folder = Path("docs/research/reproduction/nhl-2026-12-04")
def read(name):
    data = subprocess.check_output(["git","show",base+":"+(folder/name).as_posix()])
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
schedule = defaultdict(list)
for row in read("historical_market_recovery_index.csv"):
    schedule[row["date"]].append(row)
selected = {}
for row in read("wayback_v4_selected_sides.csv"):
    key = row["game_id"]
    assert selected.setdefault(key,row["capture_utc"]) == row["capture_utc"]
alternates = {r["game_id"]:r["alternate_capture_utc"] for r in read("wayback_first_start_alternates.csv")}
coverage = {r["league_date"]:r for r in read("wayback_v4_slate_coverage.csv")}
targets = []
for date, games in sorted(schedule.items()):
    total = len(games)
    known = sum(g["game_id"] in selected for g in games)
    if known == 0 or known == total:
        continue
    cutoff = min(g["start_time_utc"] for g in games)
    limit = datetime.fromisoformat(cutoff.replace("Z","+00:00")).strftime("%Y%m%d%H%M%S")
    missing = []
    for g in games:
        gid = g["game_id"]
        captures = [v[gid] for v in (selected,alternates) if gid in v]
        if not captures or min(captures) >= limit:
            reason = "NO_SELECTED_BOARD" if not captures else "EARLIER_CAPTURE_REQUIRED"
            missing.append([date,cutoff,gid,g["away_abbr"],g["home_abbr"],g["start_time_utc"],reason])
    assert total == int(coverage[date]["scheduled_games"])
    assert total-len(missing) == int(coverage[date]["selected_before_first_start"])+sum(g["game_id"] in alternates for g in games)
    targets.extend([[len(missing)]+r for r in missing])
targets.sort(key=lambda r:(r[0],r[1],r[3]))
with (folder/"partial_slate_recovery_targets.csv").open("w",newline="",encoding="utf-8") as f:
    writer = csv.writer(f,lineterminator="\n")
    writer.writerow(["missing_on_date","league_date","capture_required_before_utc","game_id","away","home","game_start_utc","reason"])
    writer.writerows(targets)
assert len({r[3] for r in targets})==len(targets)
print(len(targets),len({r[1] for r in targets}),Counter(r[-1] for r in targets))
print([r[:2] for r in targets if r[0]==2][::2])
```
