# Game-day publisher comparison over two completed prospective slates

December 21 at 04:54 UTC, PR #80 base ad43ffd. Did either external publisher lead on both dates? Compare binary home-win forecasts and paired point projections for combined goals on December 19 and 20. All predictions were archived before the first start of their respective slates. Use only original game-day snapshots. Official December 19 and 20 scores are pinned at 8d6c276 and 608c2e8. The following replay reads the complete set of ledger versions at 608c2e8, prints their SHA-256 values, checks game identity, and recomputes losses. Exact publisher model binaries remain unknown.

```python
import csv, hashlib, io, math, subprocess
from statistics import mean
def read(name):
    blob = subprocess.check_output(["git","show","608c2e8:docs/research/reproduction/nhl-2026-12-04/"+name+".csv"])
    print(name,hashlib.sha256(blob).hexdigest())
    return list(csv.DictReader(io.StringIO(blob.decode())))
scores=[]
for day,tag in [(19,"pregame"),(20,"gameday")]:
    p,m,t=[read(n) for n in (f"puckcast_dec{day}_{tag}_ml",f"momentum_dec{day}_{tag}_ml",f"dec{day}_pregame_projected_goals")]
    finals=read("dec19_final_publisher_scores" if day==19 else "dec20_official_finals")
    if day==19: finals=[r for r in finals if r["publisher"]=="momentum"]
    key=lambda r:(r["game_id"],r["away"],r["home"])
    pm,mm,tm=[{key(r):r for r in rows} for rows in (p,m,t)]
    assert len(p)==len(m)==len(t)==len(finals)==len({key(r) for r in finals})==9
    assert pm.keys()==mm.keys()==tm.keys()=={key(r) for r in finals}
    for r in finals:
        a,b,g=pm[key(r)],mm[key(r)],tm[key(r)]
        assert a["start_utc"]==b["start_utc"]==g["start_utc"]
        h,v=int(r["home_goals"]),int(r["away_goals"])
        assert h!=v
        for model,prob in (("puckcast",float(a["p_home"])),("momentum",float(b["momentum_p_home"]))):
            err=None
            if all(g[n+"_"+s] for n in ("puckcast","momentum") for s in ("away","home")):
                err=abs(float(g[model+"_home"])+float(g[model+"_away"])-h-v)
            scores.append((day,model,(prob-(h>v))**2,-math.log(prob if h>v else 1-prob),err))
for date in (19,20,None):
    for model in ("puckcast","momentum"):
        sub=[r for r in scores if r[1]==model and date in (None,r[0])]
        totals=[r[4] for r in sub if r[4] is not None]
        print(date,model,len(sub),mean(r[2] for r in sub),mean(r[3] for r in sub),len(totals),mean(totals))
```

| Date | Games ML / paired goals | PuckCast Brier / log loss | MomentumNHL Brier / log loss | PuckCast / MomentumNHL goal MAE |
|---|---:|---:|---:|---:|
| Dec 19 | 9 / 8 | .234814 / .661336 | .220570 / .633199 | 1.87500 / 1.67125 |
| Dec 20 | 9 / 8 | .197144 / .583491 | .203838 / .596466 | 1.55000 / 1.28125 |
| Both | 18 / 16 | .215979 / .622414 | .212204 / .614832 | 1.71250 / 1.47625 |

The neutral ML baseline is .25 Brier and .693147 log loss on each date. The paired ML ranking reverses across the two dates: omitting either whole date yields MomentumNHL minus PuckCast Brier from −.014244 to +.006693. The corresponding log-loss range is −.028137 to +.012975. MomentumNHL's paired goal MAE was lower on both dates, with whole-date omission differences −.26875 to −.20375 goals. Each physical game counts once per model; one missing paired projection on each date is excluded only from goal scoring. Two adjacent dates in one calendar week provide no dependable calendar-block confidence interval. Forecasts were prospectively frozen; this pooled comparison is descriptive, without fitting, threshold selection or multiplicity inference. Preserve existing authority. Next retain the first explicit game-day December 21 forecasts before the 19:00 UTC start and compare with the five frozen early forecasts. Executed the reproduction block; all 30 scoped tests passed with python -m unittest discover -s scripts/research -p "test_nhl*.py" -q.
