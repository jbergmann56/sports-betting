# December 19 paired external moneyline forecasts

Scheduled run at 15:52 UTC, PR #80 base 29ffcc8e3dbc293bf14d27c72c6f8fbe42c0996b. The previous run enrolled all nine PuckCast moneyline pairs. This run enrolls the displayed MomentumNHL pregame probabilities for those same nine physical games. The [paired ledger](../reproduction/nhl-2026-12-04/momentum_dec19_pregame_ml.csv) fixes the comparison before any scheduled start.

The [MomentumNHL game cards](https://www.renenunez.dev/nhl/games) gave both teams’ probabilities to one decimal percentage point and marked daily decisions pending. The page reported an update December 18 at noon EST. Capture time establishes the observation that will be graded. Label it the displayed pregame forecast; exact binary identity and pure-versus-market blend are unverified. The [publisher’s documentation](https://github.com/renenunezg/momentumnhl) distinguishes pure and anchored predictions. Keep this series separately identified from the November pure-model archive.

All nine favorites agreed. Mean absolute difference in home win probability was 3.08 percentage points. The largest difference was Dallas at Winnipeg (6.52 points). Zero games excluded. Private Gambling outputs directory NHL_MOMENTUM_20261219_1552 contains full responses and separate timestamp records. Publisher retrieval 15:52:46.801266 UTC, SHA-256 6ee5875f89e9d4a62c1814c4166878cfd36af5f5ca785f1f0a6233c2433f3bf3. [Official NHL schedule](https://api-web.nhle.com/v1/score/2026-12-19) retrieval 15:52:47.135901 UTC, SHA-256 b97d7975cce4d4a9d544a9a587a8466274fa31ac89c256adef9cac7bc10eb746. Earliest start 17:00 UTC. Opponent pairing, game ID, start time, game status and complementary probabilities reconciled to the enrolled PuckCast ledger and the official schedule.

Grade the original snapshots after official finals, even if publisher values change. Use one home Brier and natural-log loss per physical game, paired publisher differences and neutral baselines .25 and .693147. One calendar block supplies no week-level interval. No outcomes yet, no fitting, multiplicity testing, EV analysis or tier decisions. A Day-0 comparison still needs separately timestamped matching predictions. Confirm remote push receipt before grading.

## Reproduction

From the repository root, pass the private capture directory and a new output CSV path. All 30 scoped tests passed with `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q`. Previously recorded wider-suite exceptions remain open.

```python
import csv, hashlib, json, re, sys
from datetime import datetime
from pathlib import Path
from bs4 import BeautifulSoup
root = Path(sys.argv[1])
meta = json.loads((root/"captures.json").read_text())
def read(name):
    b = (root/name).read_bytes()
    assert hashlib.sha256(b).hexdigest()==meta[name]["sha256"]
    return b
page = " ".join(BeautifulSoup(read("momentum.html"),"html.parser").stripped_strings)
assert "Dec 19, 2026" in page and "Decisions for today have not been published yet" in page
pattern = r"Pregame win probability ([A-Z]{3}) ([0-9.]+)% ([A-Z]{3}) ([0-9.]+)%"
pairs = re.findall(pattern,page)
official = json.loads(read("score.json"))
schedule = {(g["awayTeam"]["abbrev"],g["homeTeam"]["abbrev"]):g for g in official["games"]}
with open("docs/research/reproduction/nhl-2026-12-04/puckcast_dec19_pregame_ml.csv") as f:
    enrolled = {r["game_id"]:r for r in csv.DictReader(f)}
assert len(pairs)==len(schedule)==len(enrolled)==9
result = []
for away,ap,home,hp in pairs:
    g = schedule[away,home]
    assert g["gameDate"]=="2026-12-19" and g["gameState"] in ("FUT","PRE")
    assert all(datetime.fromisoformat(v["retrieved_utc"])<datetime.fromisoformat(g["startTimeUTC"]) for v in meta.values())
    ref = enrolled[str(g["id"])]
    assert (away,home,g["startTimeUTC"])==(ref["away"],ref["home"],ref["start_utc"])
    a,h = float(ap)/100,float(hp)/100
    assert 0<a<1 and 0<h<1 and abs(a+h-1)<1e-9
    result.append((g["id"],away,home,g["startTimeUTC"],round(a,3),round(h,3),float(ref["p_home"])))
assert len({r[0] for r in result})==9
with open(sys.argv[2],"x",newline="") as f:
    w=csv.writer(f,lineterminator="\n")
    w.writerow(["game_id","away","home","start_utc","momentum_p_away","momentum_p_home","puckcast_p_home"])
    w.writerows(sorted(result))
print("favorite agreements",sum((r[-1]>.5)==(r[-2]>.5) for r in result),
      "mean absolute gap",sum(abs(r[-1]-r[-2]) for r in result)/len(result))
```
