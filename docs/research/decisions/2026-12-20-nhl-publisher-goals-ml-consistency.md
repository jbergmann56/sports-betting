# Do the pregame goal projections reproduce the displayed moneylines?

Scheduled run 04:11 UTC, December 20. Open PR #80 base f7e3e04cf5ad59a9e31d9949a0d7cab040ea312c. The official December 19 feed still had eight finals and one live game. The December 20 PuckCast page remained explicitly preliminary. This run adds a forecast-only diagnostic on the original December 19 snapshots.

Treat each displayed team goal projection as an independent Poisson mean and split regulation ties equally. Calculate the implied home win probability and compare it with the publisher’s displayed ML probability on the same game. To test sensitivity to rounding, vary each goal mean by half its displayed unit, maximizing home probability at the higher home mean and lower away mean, and minimizing it at the opposite endpoints. Allow half the last reported probability unit in the comparison. This is a benchmark assumption about unrounded values; the exact publisher binaries and rounding rules are unverified.

| Publisher | Games | Same favorite | Mean absolute probability gap | Largest gap | Within rounding range |
|---|---:|---:|---:|---:|---:|
| MomentumNHL | 9 | 9 | 0.0512 percentage points | 0.0833 points, UTA at EDM | 9/9 |
| PuckCast | 8 | 8 | 6.2941 percentage points | 11.3925 points, CGY at FLA | 3/8 |

MomentumNHL’s displayed numbers are compatible with this mapping on the full slate. The same mapping misses PuckCast’s displayed probability beyond the rounding range in five games. Preserve the original ML values and goal projections as distinct forecast targets. This does not establish either publisher’s exact generative method. PuckCast omitted STL–WSH projected goals. One observation per physical game on one pre-start slate, no outcomes, fitted parameters, multiple-testing inference or week-level interval. This comparison measures numerical compatibility; realized accuracy remains under the previously fixed grading protocol. No release change. Next grade the remaining official final and collect the explicitly game-day December 20 snapshot before 13:00 UTC.

## Reproduction

The snippet reads pre-start commit 12d5c8661edc844d51e94488046bdea213ad7edd, with ML blob 9464056bc52e8bb6ae8248fcc163aa1013fd809c and goal blob 4352b9ee7ca1bc0220b0e02bdd146d4282e590c3. Source timestamps and SHA-256 hashes are in the [enrollment report](2026-12-19-nhl-external-goal-projections.md). The snippet reproduced both rows. All 30 scoped tests passed with `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q`. Previously recorded wider-suite exceptions remain open.

```python
import csv, io, subprocess
from statistics import mean
from scipy.stats import skellam
commit="12d5c8661edc844d51e94488046bdea213ad7edd"
folder="docs/research/reproduction/nhl-2026-12-04/"
def read(name):
    content=subprocess.check_output(["git","show",commit+":"+folder+name])
    rows=list(csv.DictReader(io.StringIO(content.decode())))
    assert len(rows)==len({r["game_id"] for r in rows})==9
    return {r["game_id"]:r for r in rows}
ml=read("momentum_dec19_pregame_ml.csv")
goals=read("dec19_pregame_projected_goals.csv")
assert ml.keys()==goals.keys()
for provider,precision in (("momentum",.01),("puckcast",.1)):
    metrics=[]
    for gid,r in goals.items():
        assert all(r[k]==ml[gid][k] for k in ("away","home","start_utc"))
        if not r[provider+"_away"]:
            assert not r[provider+"_home"]
            continue
        a,h=(float(r[provider+"_"+k]) for k in ("away","home"))
        def implied(home,away):
            return skellam.sf(0,home,away)+.5*skellam.pmf(0,home,away)
        p=float(ml[gid][provider+"_p_home"])
        q=implied(h,a)
        half=precision/2
        low,high=implied(h-half,a+half),implied(h+half,a-half)
        prob_half=.0005 if provider=="momentum" else .00005
        overlap=low<=p+prob_half and high>=p-prob_half
        metrics.append((abs(q-p),overlap,(q>.5)==(p>.5),gid))
    print(provider,len(metrics),mean(x[0] for x in metrics),sum(x[1] for x in metrics),sum(x[2] for x in metrics),max(metrics))
```
