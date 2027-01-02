# Replay manifest for historical complete NHL slates

The [manifest](../reproduction/nhl-2026-12-04/historical_complete_slate_manifest.csv) pins the exact six main-market side records per game for 27 complete historical league dates (149 games, 894 sides). This makes the previously identified complete-date subset directly reproducible from the retained original price ledger. The manifest digest covers every field of each selected record, including quote IDs, prices, original URL, capture time and raw bookmaker response hash. Each game on each included date has all three paired markets before that date's earliest scheduled start. These are archived observations. On a date with multiple responses the quotes were observed separately.

This is a subset of the 203 known games across 45 represented dates and the 678-date target. The [full-date audit](2026-12-19-nhl-v4-slate-coverage.md) documents the missing coverage. The two known alternative earlier snapshots on a partial date add no complete date. No forecast, outcome, promotion or tier entered selection. Missing v0.1 dispatch rules and dated freeze evidence still prevent frozen replay and subsequent discovery. No statistical interval applies to a deterministic inventory.

## Reproduction

Run from the repository root. The inputs are pinned to PR #80 base 7ec23ccf6687e6dbb5dfe47e15eb070470872bc9. The generator checks all six sides, all game identities, provenance fields and pre-slate capture cutoffs. Six supporting v4 tests passed with python -m unittest discover -s scripts/research -p "test_nhl_v4_slate_coverage.py" -v.

```python
import csv, hashlib, io, json, subprocess
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

base = "7ec23ccf6687e6dbb5dfe47e15eb070470872bc9"
folder = Path("docs/research/reproduction/nhl-2026-12-04")
def rows(name):
    raw = subprocess.check_output(["git", "show", f"{base}:{folder.as_posix()}/{name}"])
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))

schedule = defaultdict(dict)
for r in rows("historical_market_recovery_index.csv"):
    schedule[r["season_label"], r["date"]][r["game_id"]] = r
quotes = defaultdict(list)
for r in rows("wayback_v4_selected_sides.csv"):
    quotes[r["game_id"]].append(r)
manifest = []
for (season, day), games in sorted(schedule.items()):
    if not all(g in quotes for g in games):
        continue
    cutoff = min(datetime.fromisoformat(g["start_time_utc"].replace("Z","+00:00")) for g in games.values())
    records = []
    for gid, g in sorted(games.items()):
        sides = quotes[gid]
        assert len(sides)==6 and {(r["market"],r["side"]) for r in sides}=={("Moneyline","H"),("Moneyline","A"),("Puck Line","H"),("Puck Line","A"),("Total","O"),("Total","U")}
        for r in sides:
            assert (r["away_abbr"],r["home_abbr"],r["league_date"],r["season"])==(g["away_abbr"],g["home_abbr"],day,season)
            assert datetime.strptime(r["capture_utc"],"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)<cutoff
            assert all(r[k] for k in ("original_url","response_sha256","book_event_id","market_id","outcome_id","price_id","american"))
        records.extend(sorted(sides,key=lambda r:(r["market"],r["side"])))
    digest = hashlib.sha256(json.dumps(records,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    manifest.append([season,day,cutoff.isoformat(),len(games),len(records),len({r["response_sha256"] for r in records}),digest])
assert len(manifest)==27
with (folder/"historical_complete_slate_manifest.csv").open("w",newline="",encoding="utf-8") as out:
    writer=csv.writer(out,lineterminator="\n")
    writer.writerow(["season","league_date","first_scheduled_utc","games","sides","response_hashes","canonical_side_records_sha256"])
    writer.writerows(manifest)
print(len(manifest),sum(r[3] for r in manifest),sum(r[4] for r in manifest))

```
