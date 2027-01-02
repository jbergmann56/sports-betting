# Same-game moneyline and puck-line probability check

December 19, 23:02 UTC. PR #80 base 3e79967340e2d3ed89a3edfa171c4e2d979a2ec9. The December 19 official score check at 23:02:26 UTC reproduced both earlier finals; Utah–Edmonton was live. Snapshot SHA-256 23e04c342a68757a770b080b894df3d78e93de9a346921a582d4de3a20770008. No additional publisher grade. This run independently checks consistency of earlier archived Day-0 and Week 8 ML and PL forecasts.

A team covering −1.5 must win outright. Its probability of winning outright minus its probability of covering −1.5 therefore equals its implied probability of winning by exactly one. The same event can be computed from the home side when it receives +1.5 by subtracting its moneyline probability from its cover probability. Compare the implied difference against the two observed nested indicators on the same physical game.

| Fixed December window | Games | −1.5 team won by exactly one | Mean implied Week 8 | Mean implied Day-0 |
|---|---:|---:|---:|---:|
| 3–5 | 28 | 5 | .238802 | .229214 |
| 15–16 | 15 | 2 | .230099 | .219500 |
| Combined | 43 | 7 | .235766 | .225825 |

All 43 pairs per model obeyed the required probability ordering. Minimum implied mass was .158437 for Week 8 and .194062 for Day-0. Both pooled means exceeded the observed 7/43 (.162791). Leaving out one calendar week gave implied-minus-observed gaps of +.0602 to +.0968 for Week 8 and +.0506 to +.0862 for Day-0. Two calendar blocks provide insufficient independent replication for a week-level interval. This is a necessary consistency check for joint modeling. Full cross-market dependence, probability uncertainty and portfolio sizing remain unvalidated. No new holdout, subgroup selection, multiplicity inference, or change of authority. Next evaluate the same prespecified one-goal event on independent paired forecasts.

## Reproduction

Use the [paired verifier](../reproduction/nhl-2026-12-04/week8_december_paired_ml.py) with the private Gambling outputs directory. Its five pinned manifests, native package SHA-256 88002c603be3a74feb3b0f3e3d5b1fa891a0a45b7c369ee72a8ddb347c19f3e0 and NHL results ledger through December 17 (SHA-256 e8b78ac5d1c762f8ed2b0319031d69c322ae7e152f59ca3bb369acd06307e1eb) establish the archived Week 8 Legacy SegmentChampion and NHL-ML/PL-DAY0-V1-2026-10-25 comparisons. For a zero-push puck line the negative log probability of the observed binary outcome recovers its probability. Exact pregame completion remains unverified. The snippet reproduces all 43 pairs. All 30 scoped tests passed with `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q`. Previously recorded wider-suite exceptions remain open.

```python
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from statistics import mean
import math,runpy,sys
driver=Path("docs/research/reproduction/nhl-2026-12-04/week8_december_paired_ml.py")
sys.path.insert(0,str(driver.parent))
with redirect_stdout(StringIO()):
    audit=runpy.run_path(str(driver))
ml={r[1]:r for r in audit["scores"]}
lines={}
for folder in ("NHL-Dec03-04/final03","NHL-Dec03-04/final04","NHL-Dec05/Snapshot-20261205-1009/final05",
               "NHL_BETSHEET_2026-12-15_to_16/scored-15","NHL_BETSHEET_2026-12-15_to_16/scored-16"):
    for r in audit["rows"](audit["root"]/folder/"native/run/scored/week8_all.csv"):
        if r["model"]=="Legacy SegmentChampion (research)" and r["family"]=="PL" and r["selection"]==r["matchup"].split(" @ ")[1]:
            assert r["event_id"] not in lines
            lines[r["event_id"]]=float(r["handicap"])
values=[]
for day,gid,market,outcome,wb,wl,db,dl in audit["contract_scores"]:
    if market!="PL": continue
    _,_,won,wm,dm=ml[gid]
    assert lines[gid] in (-1.5,1.5) and outcome in (0,1)
    sign=1 if lines[gid]>0 else -1
    margins=[]
    for prob,loss in ((wm,wl),(dm,dl)):
        cover=math.exp(-loss) if outcome==0 else 1-math.exp(-loss)
        margins.append(sign*(cover-prob))
    realized=sign*(int(outcome==0)-int(won))
    assert realized in (0,1)
    values.append((day,realized,*margins))
assert len(values)==len(lines)==43
for g in ([r for r in values if r[0]<"2026-12-10"],[r for r in values if r[0]>"2026-12-10"],values):
    print(len(g),sum(r[1] for r in g),[(round(min(r[i] for r in g),6),round(mean(r[i] for r in g),6),sum(r[i]<-1e-10 for r in g)) for i in (2,3)])
```
