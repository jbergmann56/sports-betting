# November 17 benchmark package recovery and outcome replay

December 22 at 05:50 UTC, PR base 44cedd1. Recovered both named November 17/18 NHL_FOUR_MODEL_BENCHMARK ZIPs in Downloads using the exact filenames from the [source conversation](https://chatgpt.com/c/6adfd6ea-a168-83ea-97ca-49b504cbeaa4). The [replay receipt](../results/2026-12-22-nhl-nov17-recovered-replay.json) records SHA-256 for each ZIP, each ledger, the score file and the [official NHL scoreboard](https://api-web.nhle.com/v1/score/2026-11-17?check=20261222T054957Z). Private raw scoreboard: Gambling/outputs/NHL_NOV17_REPLAY_20261222T054957Z/score.json.

All 11 ordered matchups and archived final scores matched official finals. The first package has 44 unique game/model records with empty outcome fields; compare by game and model to the graded update. Maximum absolute difference in lines and probabilities was 5.56e-17 or less, consistent with decimal serialization. Compute binary home-win Brier and natural log loss and three-outcome totals log loss from the first ledger, independently of the archived grades. Every replayed loss agreed within 1e-10. Eleven game-weighted observations per available model/market. No November 17 MomentumNHL rows.

| Forecast label | ML Brier | ML log loss | Totals log loss |
|---|---:|---:|---:|
| Day-0 Champion | .25187 | .69635 | .70764 |
| V15 Challenger | | | .77079 |
| PuckCast v2.0 live | .24809 | .68905 | |
| Market reference | .24824 | .68913 | |

The source message linking the first ZIP (69fc8e07-4f19-4825-9e9e-373f4e0aa847) completed at 03:29:26 UTC November 18. All 11 scheduled starts were earlier, latest 03:00 UTC. The chat link alone cannot authenticate pregame creation. Earlier publication may be independently traceable for particular inputs. Treat the 11 games as archival outcome replay only. The prices were labeled unverified market references. One date provides no calendar-cluster uncertainty interval; no confirmatory comparison, multiplicity test, cash performance or change in probability authority. The 2022–25 registry replay remains gated.

Reproduction script below. Initial local scoreboard read failed using the Windows default text encoding. Reading JSON bytes corrected it. Exact float equality initially failed; quantify the maximum difference and independently check all scores as shown. Next examine earlier source-message and publisher timestamps against each game's actual start, with exact forecast-value matching.
```python
import csv,io,zipfile,json,hashlib,math
from pathlib import Path
from collections import defaultdict
from statistics import mean
sha=lambda b:hashlib.sha256(b).hexdigest()
p=Path("C:/Users/jberg/Documents/ChatGPT/Gambling/outputs/NHL_NOV17_REPLAY_20261222T054957Z/score.json")
games={g["awayTeam"]["abbrev"]+"@"+g["homeTeam"]["abbrev"]:g for g in json.loads(p.read_bytes())["games"]}
out=dict(scoreboard_sha256=sha(p.read_bytes()),archives={},metrics=[])
def read(date,file):
 zpath=next((Path.home()/"Downloads").glob("NHL_FOUR_MODEL_BENCHMARK*"+date+".zip"))
 with zipfile.ZipFile(zpath) as z:
  n,=[n for n in z.namelist() if n.endswith("/"+file)]
  b=z.read(n)
 out["archives"].setdefault(zpath.name,{"sha256":sha(zpath.read_bytes()),"members":{}})["members"][n]=sha(b)
 return [r for r in csv.DictReader(io.StringIO(b.decode("utf-8-sig"))) if r["date"]=="2026-11-17"]
def key(r):return r["game"],r["model"]
old=read("11-17","model_prediction_ledger.csv")
new={key(r):r for r in read("11-18","graded_model_prediction_ledger.csv")}
finals=read("11-18","nov17_verified_final_scores.csv")
assert len(games)==len(finals)==len({r["game"] for r in finals})==11
for r in finals:
 g=games[r["game"]]
 assert g["gameState"] in ("OFF","FINAL") and (g["awayTeam"]["score"],g["homeTeam"]["score"])==(int(r["away_goals"]),int(r["home_goals"]))
assert len(new)==len(old)==len(set(map(key,old)))==44
metrics=defaultdict(list); delta=0
for r in old:
 g=games[r["game"]]; later=new[key(r)]; a,b=g["awayTeam"]["score"],g["homeTeam"]["score"]
 assert not r["actual_home_win"] and not r["actual_total_goals"]
 for k in ("p_home","p_under","p_over","p_push","market_total_line"):
  assert bool(r[k])==bool(later[k])
  if r[k]: delta=max(delta,abs(float(r[k])-float(later[k])))
 scores={}
 if r["p_home"]:
  p_home=float(r["p_home"]); y=int(b>a)
  scores.update(ml_brier=(p_home-y)**2,ml_logloss=-math.log(p_home if y else 1-p_home))
 if r["p_over"]:
  line=float(r["market_total_line"])
  k="p_over" if a+b>line else "p_under" if a+b<line else "p_push"
  scores["total_logloss"]=-math.log(float(r[k]))
 for k,v in scores.items():
  assert abs(v-float(later[k]))<1e-10
  metrics[r["model"],k].append(v)
out["max_input_difference"]=delta
assert delta<1e-12
out["metrics"]=[dict(model=m,metric=k,n=len(v),mean=mean(v)) for (m,k),v in metrics.items()]
out["forward_package_link_utc"]="2026-11-18T03:29:26.031Z"
out["starts"]={k:dict(id=v["id"],start=v["startTimeUTC"]) for k,v in games.items()}
print(out["metrics"]);print(out["starts"]);print(delta)
```
Verification: python -m unittest discover -s scripts/research -p "test_nhl*.py" -q passed all 34 tests.
