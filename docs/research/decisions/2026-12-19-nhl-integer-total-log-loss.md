# Integer totals and the cost of push probabilities

December 19, 04:41 UTC. Open PR #80 base fe108775613eddc24572b41b2019ac8091c66cd8. The previous run examined moneyline sensitivity. This run asks which parts of the three-way totals log loss account for the difference on integer lines.

| December dates | Games (Over/Under/push) | Mean predicted push | Push-event log loss | Direction contribution |
|---|---|---|---|---|
| 3–5 | 14 (5/7/2) | .168725 / .109063 | .411659 / .415531 | .613613 / .605286 |
| 15–16 | 7 (2/5/0) | .168004 / .096477 | .183932 / .102011 | .734881 / .704919 |
| Pooled | 21 (7/12/2) | .168485 / .104868 | .335750 / .311024 | .654036 / .638497 |

Entries show Week 8 Structural followed by Day-0. For each physical game, score push versus non-push using natural-log loss. On a non-push add the conditional Over/Under log loss, and on a push add zero. The two means sum to the three-way log loss per enrolled game. Day-0 led by .040265 pooled, comprising .024726 for predicting pushes and .015539 for direction. Only two games pushed (9.52%). Omitting an entire calendar week gave an integer-line loss difference of approximately +.004455 to +.111883 (Week 8 minus Day-0). The push component alone changed sign. Two blocks give insufficient evidence for a reliable week-clustered confidence interval.

Both windows were previously examined. The restriction to the 21 integer lines excludes 22 half-goal lines with structural zero push probability. No model fitting, hypothesis selection for promotion, significance test or multiplicity claim. No independent holdout, market-relative comparison or verified cash results. Retain Day-0 authority. Next test push probabilities on prospectively timestamped integer lines across additional weeks, recording pushes even when conditional-direction scoring is undefined.

## Reproduction

Start in the repository root and pass the private Gambling outputs directory as the first argument. The [paired driver](../reproduction/nhl-2026-12-04/week8_december_paired_ml.py) verifies five manifest hashes, 15 native/delivered files, six sides per game, and the NHL outcomes through December 17 (ledger SHA-256 e8b78ac5d1c762f8ed2b0319031d69c322ae7e152f59ca3bb369acd06307e1eb). Week 8 native package SHA-256 88002c603be3a74feb3b0f3e3d5b1fa891a0a45b7c369ee72a8ddb347c19f3e0. Baseline NHL-OU-DAY0-V1-2026-10-25. Exact forecast completion times remain unverified.

```python
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from math import log
from statistics import mean
import runpy, sys
driver = Path("docs/research/reproduction/nhl-2026-12-04/week8_december_paired_ml.py")
sys.path.insert(0, str(driver.parent))
with redirect_stdout(StringIO()):
    audit = runpy.run_path(str(driver))
records = []
for date, event, market, outcome, _, wlog, _, dlog in audit["contract_scores"]:
    if market != "OU":
        continue
    folders = {"03":"NHL-Dec03-04/final03","04":"NHL-Dec03-04/final04",
               "05":"NHL-Dec05/Snapshot-20261205-1009/final05",
               "15":"NHL_BETSHEET_2026-12-15_to_16/scored-15",
               "16":"NHL_BETSHEET_2026-12-15_to_16/scored-16"}
    path = audit["root"]/folders[date[-2:]]/"native/run/scored"
    [w] = [r for r in audit["rows"](path/"week8_all.csv") if
           (r["model"],r["event_id"],r["family"],r["selection"]) ==
           ("Legacy SegmentChampion (research)",event,"OU","Over")]
    [d] = [r for r in audit["rows"](path/"day0_all.csv") if
           (r["model"],r["game_id"],r["selection"]) == ("NHL-OU-DAY0-V1-2026-10-25",event,"Over")]
    if not float(w["handicap"]).is_integer():
        continue
    q, r = float(w["probability_push"]), float(d["model_p_push"])
    a, b = (-log(p if outcome == 2 else 1-p) for p in (q,r))
    records.append((date,outcome,q,r,a,b,wlog-a,dlog-b))
for group in ([r for r in records if r[0]<"2026-12-10"],
              [r for r in records if r[0]>"2026-12-10"], records):
    print(len(group),[sum(r[1]==i for r in group) for i in range(3)],
          [round(mean(r[i] for r in group),6) for i in range(2,8)])
```

The snippet reproduced all three windows. The scoped test command was `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q` (30 passed). Previously documented wider-suite exceptions remain open.
