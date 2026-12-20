# Historical two-sided price readiness for market-relative calibration

Resumed goal run on December 20. Open PR #80 base 56d6ab821dbd43db2277f07961c30b7e66984e8b. Fetching all remote branches revealed new NHL work. The Plan A branch at 66d9f2d records a later 80-game evaluation panel and totals attribution. The active-plan link at c4dd3c1 and Grand Salami cohort audit at 05a41c8 also concern later studies. None of the inspected changes supplied the original v0.1 rules and dated freeze identity. The earlier registry export-failure evidence (8aa072c) still governs. An unchanged replay and dependent discovery remain pending.

Verify the two-sided market-probability calculation directly from the archived selected side ledger. Pair only within identical season, game, market, book event and market IDs, capture UTC, original URL and raw response hash. Require complementary sides, distinct outcomes and matching contractual lines. Convert both prices to implied probabilities, measure the amount by which their sum exceeds one (overround), and normalize by that sum. This validates arithmetic and pairing for 203 games and 609 complete same-capture markets. No new price was imputed.

| Season | Games | Median ML overround | Median PL overround | Median totals overround |
|---|---:|---:|---:|---:|
| 2022–23 | 21 | 3.968% | 3.958% | 4.545% |
| 2023–24 | 90 | 3.958% | 3.895% | 4.545% |
| 2024–25 | 92 | 4.066% | 4.048% | 4.656% |

All pairs had positive overround (range 3.374%–5.000%) and normalized shares summing to one within 1e-12. For a pushable line the two normalized shares compare decisive outcomes only; a full forecast also needs a push component. The ledger is selected per game and is partial. Its separate first-start alternatives and the 20 earlier games were outside scope. No forecasts, outcomes, feature weights or holdout results were opened by the price audit. No statistical interval or tier test applies. Market-relative model validation still requires eligible same-contract timestamped forecasts and a documented chronological split. No production decision follows. Next use newly identified artifacts only if their lineage ties them to the frozen target.

## Reproduction

Read the versioned CSV from Git as below. SHA-256 869357110a9a74c41eac9fb730637ef9a9842af88e5182dce8addef4629e7399. The original [raw-body verification](2026-12-19-nhl-v4-raw-body-parity.md) established parity against 33 retained bookmaker responses. All 30 scoped research tests passed; previously documented broader-suite exceptions remain open.

```python
import csv, hashlib, io, subprocess
from collections import defaultdict
from statistics import median
blob = subprocess.check_output(["git","show","ba5470f:docs/research/reproduction/nhl-2026-12-04/wayback_v4_selected_sides.csv"])
print("source", hashlib.sha256(blob).hexdigest())
pairs = defaultdict(list)
for r in csv.DictReader(io.StringIO(blob.decode())):
    key = tuple(r[k] for k in ("season","game_id","market","book_event_id","market_id","capture_utc","original_url","response_sha256"))
    pairs[key].append(r)
def implied(s):
    n = 100 if s=="EVEN" else int(s)
    assert abs(n)>=100
    return 100/(100+n) if n>0 else -n/(100-n)
stats = defaultdict(list)
for key, sides in pairs.items():
    season,gid,market = key[:3]
    assert len(sides)==2 and len({r["outcome_id"] for r in sides})==2
    assert {r["side"] for r in sides}==({"O","U"} if market=="Total" else {"H","A"})
    a,b=sides
    if market=="Moneyline": assert a["handicap"]==b["handicap"]==""
    elif market=="Total": assert float(a["handicap"])==float(b["handicap"])
    else: assert market=="Puck Line" and float(a["handicap"])==-float(b["handicap"])
    p,q=(implied(r["american"]) for r in sides)
    total=p+q
    assert 0<p/total<1 and abs(p/total+q/total-1)<1e-12
    stats[season,market].append(100*(total-1))
assert len(pairs)==609
for k,v in sorted(stats.items()):print(*k,len(v),*(round(x,3) for x in (min(v),median(v),max(v))),sum(x<=0 for x in v))
```
