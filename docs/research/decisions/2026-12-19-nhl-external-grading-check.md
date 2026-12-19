# December 19 external forecast grading check

17:54 UTC scheduled run. PR #80 head 12d5c8661edc844d51e94488046bdea213ad7edd. Following the pre-start enrollment, verify the outcome and missing-data handling prior to the first official final. Use the original displayed MomentumNHL and PuckCast ML forecasts on nine games and total-goal projections on eight paired games plus one MomentumNHL-only game. Publisher binary versions remain unverified. Read the two enrolled CSVs from the pinned commit. Their Git blobs are 9464056bc52e8bb6ae8248fcc163aa1013fd809c (ML) and 4352b9ee7ca1bc0220b0e02bdd146d4282e590c3 (goals).

The [official NHL score response](https://api-web.nhle.com/v1/score/2026-12-19) at 17:54:56 UTC had SHA-256 da6b271770bf289d6f326e784352ae14154bc464b70917734c5144a89073d5ce. Private snapshot in Gambling outputs/NHL_MOMENTUM_20261219_1552/score_1754_check.json. All nine identities and start times matched. One game was live, one pregame, seven future. Zero grades. Completed status, normal schedule, and final goals are required. The archived NYI–VGK final reproduced an away win and five goals. Using that same object marked live or postponed produced a pending result. A separate synthetic nine-final replay exercised 18 ML scores, 17 numeric goal errors and the expected missing PuckCast projection on STL–WSH. Synthetic outcomes were discarded.

Neutral ML baseline is .25 Brier and .693147 natural-log loss. No outcome estimate or interval exists yet for this cohort. Each physical game receives one home ML score per publisher. Pair goal errors only when both projections exist. One calendar date, no between-week inference, fitting or multiple comparisons. Source snapshots and forecasts precede game outcomes. Existing authorities stand. Next apply the same grading procedure to verified official finals and aggregate per the enrollment rules.

## Reproduction

From the repository root pass the saved official score response as the first argument to the snippet. All 30 scoped tests passed with `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q`. Previously documented wider-suite exceptions remain open.

```python
import csv, io, json, math, subprocess, sys
from pathlib import Path
folder = "docs/research/reproduction/nhl-2026-12-04"
commit = "12d5c8661edc844d51e94488046bdea213ad7edd"
def ledger(name):
    content = subprocess.check_output(["git","show",f"{commit}:{folder}/{name}"])
    rows = list(csv.DictReader(io.StringIO(content.decode())))
    by_id = {int(r["game_id"]): r for r in rows}
    assert len(rows) == len(by_id) == 9
    return by_id
def outcome(game):
    if game.get("gameScheduleState") != "OK" or game["gameState"] not in ("OFF","FINAL"):
        return None
    away, home = (game[side]["score"] for side in ("awayTeam","homeTeam"))
    assert type(away) is int and type(home) is int and min(away,home)>=0 and away!=home
    return int(home>away),away+home
def ml_loss(p,y):
    return (p-y)**2,-math.log(p if y else 1-p)
archive = json.loads(Path(folder,"2026020566-official-final.json").read_bytes())
assert outcome(archive) == (0,5)
assert outcome(dict(archive,gameState="LIVE")) is None
assert outcome(dict(archive,gameScheduleState="PPD")) is None
assert ml_loss(.5,0) == (.25,math.log(2))
ml = ledger("momentum_dec19_pregame_ml.csv")
goals = ledger("dec19_pregame_projected_goals.csv")
assert ml.keys() == goals.keys()
games = json.loads(Path(sys.argv[1]).read_bytes())["games"]
official = {g["id"]:g for g in games}
assert len(official)==len(games)
for gid,r in ml.items():
    g = official.get(gid)
    if not g:
        print(gid,"missing"); continue
    fields = ("away","home","start_utc")
    identity = tuple(r[k] for k in fields)
    assert identity == tuple(goals[gid][k] for k in fields)
    if identity != (g["awayTeam"]["abbrev"],g["homeTeam"]["abbrev"],g["startTimeUTC"]) or g["gameDate"]!="2026-12-19":
        print(gid,"identity changed"); continue
    result = outcome(g)
    if result is None:
        print(gid,g["gameState"],g.get("gameScheduleState")); continue
    y,total = result
    for provider in ("momentum","puckcast"):
        row = goals[gid]
        pair = (row[provider+"_away"],row[provider+"_home"])
        assert bool(pair[0])==bool(pair[1])
        error = sum(map(float,pair))-total if pair[0] else None
        print(gid,provider,*ml_loss(float(r[provider+"_p_home"]),y),error,abs(error) if error is not None else None)
```
