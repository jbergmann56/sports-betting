# December 19 pregame PuckCast moneyline cohort

Scheduled run 14:55 UTC; PR #80 base 37a177ba6792b92c008b7af3c4936cb3c93cdd94. Following the retrospective Grand Salami analysis, enroll a complete new external forecast slate before its first start. The [ledger](../reproduction/nhl-2026-12-04/puckcast_dec19_pregame_ml.csv) contains all nine physical games on the official slate, zero exclusions. Each pair of probabilities is the numeric home/away moneyline vector embedded in the publisher’s current predictions page. Exact model binary version was unavailable. The publisher probabilities for favorites range from 54.06% to 66.30%. No December 19 native Day-0 delivery manifest was located in the checked Gambling outputs. The external baseline can be scored independently.

At 14:56:29 UTC retain separate full responses from the [publisher](https://puckcast.ai/predictions) and [official schedule](https://api-web.nhle.com/v1/score/2026-12-19). Private Gambling outputs subdirectory NHL_PUCKCAST_20261219_1455 includes captures.json with per-response retrieval timestamps, URLs and hashes. SHA-256 for puckcast.html is 1a1da808846914b78a2094ebf8f6a324deba6ee842fdc056ff3f4291470a46a4; score.json is c514a7648241456d8c8b8f514d9349c64af7bf540482b0dbbdcc8853b9623c22. Verify identical official IDs, ordered teams, starts, pregame states and complementary probabilities. Earliest scheduled start is 17:00 UTC. Only ML forecasts were enrolled.

Grade all nine once official finals are available using one home binary Brier and natural-log loss per game. Use the fixed 0.5 baseline (Brier .25, log loss .693147). Keep documented postponements and unresolved games pending. Only compare to Day-0 where a frozen pre-start forecast matches the game. Record the GitHub push receipt against scheduled starts before grading. Outcomes are pending; realized metrics are unavailable. Single calendar date, no between-week interval, no fitted parameters or subgroup tests. This enrollment confers no release, segment or sizing authorization.

## Reproduction

Pass the capture directory and a new output CSV path to the following snippet. The extractor reproduced nine verified pairs. The scoped test command `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q` passed all 30 tests. Previously recorded wider-suite exceptions remain open.

```python
import csv, hashlib, json, sys
from datetime import datetime, timezone
from pathlib import Path
root = Path(sys.argv[1])
out = Path(sys.argv[2])
meta = json.loads((root/"captures.json").read_text())
def body(name):
    b = (root/name).read_bytes()
    assert hashlib.sha256(b).hexdigest()==meta[name]["sha256"]
    return b
page = body("puckcast.html").decode().replace(chr(92)+chr(34),chr(34))
games,_ = json.JSONDecoder().raw_decode(page.split('"todaysPredictions":',1)[1])
official = json.loads(body("score.json"))
schedule = {str(g["id"]):g for g in official["games"] if g["gameDate"]=="2026-12-19"}
assert len(schedule)==len(games)==9 and set(schedule)=={r["id"] for r in games}
with out.open("x",newline="",encoding="utf-8") as f:
    writer=csv.writer(f,lineterminator="\n")
    writer.writerow(["game_id","away","home","start_utc","p_away","p_home"])
    for r in sorted(games,key=lambda x:x["id"]):
        g=schedule[r["id"]]
        assert g["gameState"] in ("FUT","PRE") and r["gameDate"]==g["gameDate"]
        assert all(g[k]["abbrev"]==r[k]["abbrev"] for k in ("awayTeam","homeTeam"))
        start=datetime.fromisoformat(g["startTimeUTC"])
        assert start==datetime.fromisoformat(r["startTimeUtc"])
        assert all(datetime.fromisoformat(v["retrieved_utc"])<start for v in meta.values())
        a,h=r["awayWinProb"],r["homeWinProb"]
        assert 0<a<1 and 0<h<1 and abs(a+h-1)<1e-7
        writer.writerow([r["id"],g["awayTeam"]["abbrev"],g["homeTeam"]["abbrev"],g["startTimeUTC"],a,h])
```
