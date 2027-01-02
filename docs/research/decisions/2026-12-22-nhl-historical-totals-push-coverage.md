# Which historical NHL totals prices identify a binary benchmark?

At 00:43 UTC December 22, classify the 203 distinct totals contracts in the [audited historical two-sided Bovada sample](2026-12-20-nhl-historical-paired-price-readiness.md) by push eligibility. Use one verified over/under pair per physical game. A half-goal line cannot push. On an integer line, proportional removal of the overround yields only a benchmark for the two decisive outcomes. Compare it to model Over/(Over+Under) when the denominator is positive. A full three-outcome benchmark requires separate evidence for push probability.

| Season | 5.5 | 6 | 6.5 | 7 | Half-goal | Integer |
|---|---:|---:|---:|---:|---:|---:|
| 2022–23 | 2 | 7 | 10 | 2 | 12 | 9 |
| 2023–24 | 14 | 32 | 39 | 5 | 53 | 37 |
| 2024–25 | 26 | 38 | 28 | 0 | 54 | 38 |
| All | 42 | 77 | 77 | 7 | 119 | 84 |

Of 203 totals, 84 (41.4%) can push and 119 (58.6%) admit a binary market benchmark directly after de-vigging. These are exact counts within selected archived slates. They do not estimate league-wide coverage. No missing quote, price, push probability or model forecast was inferred. No outcome or predictive metric was used; no fitted split, uncertainty interval or multiple testing applies. Actual model calibration still needs matched pregame forecasts, settlement contracts and chronological validation. Historical registry replay and dependent segment discovery remain blocked.

## Reproduction

Base 7fbe049. Pinned digest and same-capture checks are in the executable block below. All 203 joins passed and python -m unittest discover -s scripts/research -p "test_nhl*.py" -q passed 32 tests.

```python
import csv, hashlib, io, subprocess
from collections import Counter
raw = subprocess.check_output(["git","show","ba5470f:docs/research/reproduction/nhl-2026-12-04/wayback_v4_selected_sides.csv"])
assert hashlib.sha256(raw).hexdigest() == "869357110a9a74c41eac9fb730637ef9a9842af88e5182dce8addef4629e7399"
pairs = {}
for r in csv.DictReader(io.StringIO(raw.decode())):
    if r["market"] == "Total":
        k = (r["season"],r["game_id"])
        group = pairs.setdefault(k,{})
        assert r["side"] not in group
        group[r["side"]] = r
counts = Counter()
for (season,game), sides in pairs.items():
    o,u = sides["O"], sides["U"]
    assert set(sides)=={"O","U"} and o["outcome_id"]!=u["outcome_id"]
    assert all(o[k]==u[k] for k in ("book_event_id","market_id","capture_utc","original_url","response_sha256","handicap"))
    line = float(o["handicap"])
    assert line>0 and (2*line).is_integer()
    counts[season,line]+=1
assert len(pairs)==203
print(sorted(counts.items()))
```

The [official scoreboard](https://api-web.nhle.com/v1/score/2026-12-21?refresh=0043) was retrieved at 00:43:15 UTC. Private capture Gambling/outputs/NHL_DEC22_STATUS_0043/score.json SHA-256 44722b59ca17c89e45542a096a93f934f2af9cd585eb697a6d6746710b8dd6ac. Washington–Toronto remained OFF, both eastern evening games LIVE, and both western games FUT. Five Day-0 OU V1/V15 V6 pairs remain archived, three starts verified and one settlement. Next reconcile western puck drops and eastern finals. Keep the fixed-window totals study on its registered reporting schedule.
