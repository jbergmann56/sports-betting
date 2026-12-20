# Coverage of aggregate home-minus-away margin intervals

December 20, 15:30 UTC. Open PR #80 base a483d8d8ff1aa8e800ea8ca53c9498e3b96ebf58. The previous run assessed mean squared aggregate error. This run tests coverage of the central 90% interval under the same season-forward integer-lattice margin forecasts. Compute the integer 5th and 95th percentiles, include both endpoints, and score each interval against its own exact discrete probability mass. Discreteness yields expected coverage above 90%. One observation per slate, counted once across constituent games.

| Season ending | Structural SRS hits / dates | Expected coverage | Observed minus expected (percentage points) |
|---|---:|---:|---:|
| 2022 | 166 / 189 | 91.61% | −3.78 |
| 2023 | 167 / 178 | 91.56% | +2.26 |
| 2024 | 168 / 183 | 91.52% | +0.28 |
| 2025 | 167 / 178 | 91.50% | +2.32 |
| All | 668 / 728 | 91.55% | +0.21 |

Structural SRS covered 91.76%, with a descriptive 95% interval of −1.53 to +1.90 percentage points for observed minus expected coverage. The pooled-intercept baseline covered 675/728 (92.72%) versus 91.72% expected, gap +1.00 points [−0.79,+2.66]. Structural intervals spanned 21.23 goals on average (upper minus lower), versus 22.13 for pooled. In season-end 2022 alone the SRS gap interval was [−7.51,−0.24] points. Season-level intervals are exploratory, conditional on the fitted forecasts and unadjusted for repeated comparisons. Pooled coverage cannot establish correct individual tails or cross-game independence. These four seasons have been examined before. Retain challenger status. Validate interval width and coverage on new slate dates before considering any adjustment.

Run the snippet from the repository root with the private original V13/V14 CSV directory. It imports the input and hash verification from the [prior variance study](2026-12-20-nhl-gs-margin-residual-dependence.md) pinned at a483d8d. Each test season uses only earlier-season fits. Resample the 113 occupied ISO weeks within season with paired slate membership, 10,000 draws, seed 20261218. The [official December 20 score feed](https://api-web.nhle.com/v1/score/2026-12-20) at 15:30:38 UTC had one live game and eight future games. Captured response SHA-256 4db04e60841d7e3fb29997059b7afd4073aeec495a4f7169ea9fccf91093daa6 in Gambling outputs/NHL_DEC20_GAMEDAY_0816/score_1530_check.json. Zero prospective grades. Grade the original external forecasts after official finals. All 30 scoped tests passed; previously recorded wider-suite exceptions remain open.

```python
from pathlib import Path
import subprocess, math
from statistics import NormalDist
doc=subprocess.check_output(["git","show","a483d8d:docs/research/decisions/2026-12-20-nhl-gs-margin-residual-dependence.md"]).decode()
exec(doc.split(chr(96)*3+"python\n")[1].split("for structural in (False,True):")[0])
z=NormalDist().inv_cdf(.95)
for structural in (False,True):
    records=[]
    for year in model.YEARS:
        a,b,v=model.fit([r for r in games if r["year"]<year],structural)
        for (season,day),slate in slates.items():
            if season!=year:continue
            mu=sum(a+b*r["srs"] for r in slate)
            sd=math.sqrt(v*len(slate))
            lo=math.floor(mu-z*sd+.5)
            hi=math.floor(mu+z*sd+.5)
            mass=model.normal_cdf(hi+.5,mu,sd)-model.normal_cdf(lo-.5,mu,sd)
            margin=sum(r["margin"] for r in slate)
            hit=int(lo<=margin<=hi)
            records.append(dict(season=year,week=date.fromisoformat(day).isocalendar()[:2],hit=hit,mass=mass,delta=hit-mass,width=hi-lo))
    for label in (*model.YEARS,"all"):
        g=[r for r in records if label=="all" or label==r["season"]]
        print(structural,label,len(g),sum(r["hit"] for r in g),*[round(mean(r[k] for r in g),5) for k in ("mass","delta","width")],paired_interval(g).round(5))
```
