# How much can the seven unresolved games change the publisher comparison?

December 19, 21:54 UTC. Open PR #80 at 066cefe72712116095162352945f9e95d1c0c038. The [official feed](https://api-web.nhle.com/v1/score/2026-12-19) at 21:54:20 UTC still showed two finals, one live and six future games (response SHA-256 3bdbc7e56a54b1ac6513ba63072d4565f6eed707ad9c3d9c4ae36e4318398e3f). Following the first two grades, this audit quantifies the exact range of the final nine-game paired differences. It conditions only on the two official finals already archived at 20:58:23 UTC. The live game's partial score is excluded.

| Mean loss difference, PuckCast minus MomentumNHL | Observed two games | Possible final nine-game range |
|---|---:|---:|
| Binary Brier | −.007400 | [−.026956, +.029933] |
| Natural-log loss | −.016187 | [−.055576, +.061544] |

Use the two displayed publisher snapshots recorded before first start. All nine favorites agreed. Hold the two final winners fixed and enumerate both possible winners for each of the seven other physical games. Evaluate one home probability per publisher per game on each complete slate. Both rankings can reverse. In four of the 128 completions the Brier and log-loss rankings differ. These counts attach no likelihood to any completion. Bounds assume all nine original matchups finish under the enrolled contract. A postponement or identity change must be handled by the original grading protocol.

This is a deterministic sensitivity check on one calendar date, with no fitting, resampling, multiplicity test or week-level confidence interval. Exact publisher binary versions are unavailable. The neutral forecast remains .25 Brier and .693147 log loss for any outcome. The next official final will update realized scores. Keep the existing research cohorts and authorities.

## Reproduction

Pass the private Gambling outputs snapshot NHL_MOMENTUM_20261219_1552/score_2058_check.json to the snippet from the research checkout. The code uses the frozen Git blob and pins the outcome snapshot hash. All 30 scoped tests passed with `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q`. Previously documented wider-suite exceptions remain open.

```python
import csv, hashlib, io, itertools, json, math, subprocess, sys
from pathlib import Path
from statistics import mean
blob = "9464056bc52e8bb6ae8248fcc163aa1013fd809c"
ledger = subprocess.check_output(["git","cat-file","blob",blob]).decode()
rows = list(csv.DictReader(io.StringIO(ledger)))
raw = Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest()=="de763fa5ac16553f21296baf250a35a26be18e616e0d2b22f9cd971c822663b5"
games = {str(g["id"]):g for g in json.loads(raw)["games"]}
choices = []
for r in rows:
    g = games[r["game_id"]]
    assert (g["awayTeam"]["abbrev"],g["homeTeam"]["abbrev"],g["startTimeUTC"])==(r["away"],r["home"],r["start_utc"])
    if g["gameState"] in ("OFF","FINAL") and g["gameScheduleState"]=="OK":
        choices.append([int(g["homeTeam"]["score"]>g["awayTeam"]["score"])])
    else:
        choices.append([0,1])
def differences(r,y):
    a,b = float(r["puckcast_p_home"]),float(r["momentum_p_home"])
    return ((a-y)**2-(b-y)**2, math.log((b if y else 1-b)/(a if y else 1-a)))
values = []
for outcomes in itertools.product(*choices):
    pairs=[differences(r,y) for r,y in zip(rows,outcomes)]
    values.append(tuple(map(mean,zip(*pairs))))
assert len(rows)==9 and len(values)==128
for metric in zip(*values):
    print(min(metric),max(metric))
print("different rankings",sum(x*y<0 for x,y in values))
```
