# December 19 pregame total-goal projections

Scheduled run at 16:54 UTC, PR #80 base 4ca5cd18586a9742b91f648fe1dc15a8f58dd72b. The preceding runs enrolled publisher moneylines. This run enrolls a separate point-forecast comparison using the same original pregame responses. The official game states at check-in were one PRE and eight FUT. A filename search in the Gambling workspace and primary checkout did not locate a December 19 native Day-0 delivery. No Day-0 comparison is scored.

Use the away and home projected scores explicitly displayed by PuckCast and the away and home expected goals displayed by MomentumNHL. The [ledger](../reproduction/nhl-2026-12-04/dec19_pregame_projected_goals.csv) covers nine physical games. All nine have MomentumNHL estimates and eight have both. The PuckCast St. Louis at Washington card lacked projected scores. The two publisher totals differed by an average 0.35875 goals on the eight matched games. Exact publisher binary versions and any adjustments to projected scores for OT or shootouts are unverified. These values describe the displayed projections.

Grade one sum per game against official final goals, including the official shootout score adjustment. Primary paired metric is mean absolute total-goal error across the eight matched games. Report mean signed error (prediction minus actual) for calibration and all nine MomentumNHL errors separately. Keep unresolved or postponed games explicit. No predicted distributions or OU probabilities are inferred. This single calendar date supplies no week-level interval. No fitting, subgroup selection or multiple-testing inference. The outcomes and all accuracy metrics are pending. The current probability authorities stand.

The [PuckCast source](https://puckcast.ai/predictions) was retrieved at 14:56:29 UTC and the [MomentumNHL source](https://www.renenunez.dev/nhl/games) at 15:52:46 UTC. Both precede the first start at 17:00 UTC. Verify the GitHub receipt for these extracted values before grading. The next step is to grade both publisher cohorts against official finals.

## Reproduction

From the repository root pass the private Gambling outputs directory and a new output CSV path. The snippet verifies the two original SHA-256 values, then joins the goal fields to the independently reconciled official game identities. The scoped test command `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q` passed all 30 tests. Previously recorded wider-suite exceptions remain open.

```python
import csv,hashlib,re,sys
from pathlib import Path
from bs4 import BeautifulSoup
def page(path,digest):
    raw=path.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==digest
    return " ".join(BeautifulSoup(raw,"html.parser").stripped_strings)
root=Path(sys.argv[1])
pc=page(root/"NHL_PUCKCAST_20261219_1455/puckcast.html","1a1da808846914b78a2094ebf8f6a324deba6ee842fdc056ff3f4291470a46a4")
mo=page(root/"NHL_MOMENTUM_20261219_1552/momentum.html","6ee5875f89e9d4a62c1814c4166878cfd36af5f5ca785f1f0a6233c2433f3bf3")
def keyed(rows):
    result={(a,h):(float(x),float(y)) for a,h,x,y in rows}
    assert len(result)==len(rows)
    return result
p=keyed([(a,h,x,y) for a,x,y,h in re.findall(r"Proj\. score ([A-Z]{3}) ([\d.]+) [^\d\s]+ ([\d.]+) ([A-Z]{3})",pc)])
m=keyed([(a,h,x,y) for x,y,a,h in re.findall(r"Expected goals ([\d.]+) [^\d\s]+ ([\d.]+) Pregame win probability ([A-Z]{3}) [\d.]+% ([A-Z]{3})",mo)])
base=Path("docs/research/reproduction/nhl-2026-12-04")
games=list(csv.DictReader((base/"momentum_dec19_pregame_ml.csv").open()))
assert set(m)=={(r["away"],r["home"]) for r in games} and set(p)<=set(m)
with Path(sys.argv[2]).open("x",newline="") as f:
    w=csv.writer(f,lineterminator="\n")
    w.writerow(["game_id","away","home","start_utc","momentum_away","momentum_home","puckcast_away","puckcast_home"])
    for r in games:
        k=(r["away"],r["home"])
        w.writerow([r["game_id"],*k,r["start_utc"],*m[k],*p.get(k,("",""))])
print(len(m),len(p),set(m)-set(p))
print(sum(abs(sum(m[k])-sum(p[k])) for k in p)/len(p))
```
