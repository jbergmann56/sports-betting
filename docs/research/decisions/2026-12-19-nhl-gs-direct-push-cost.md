# Push eligibility and its log-loss cost on direct Grand Salami totals

December 19, 08:48 UTC. PR #80 base 888e51d05cb0ca2c538858acccca1b8bb3dbb431. The previous run examined integer sums of constituent lines. All ten direct totals in the matched board ledger were half-goal contracts, including the two playoff dates. Consequently zero of these ten boards can test push calibration at a directly quoted integer total. The distinct numeric result below quantifies the cost of the previously documented V14 support error on the eight regular-season boards.

For either possible outcome, let q be V14's push probability. The archived log loss exceeds the loss obtained by conditioning the same Over/Under odds on a possible outcome by exactly −ln(1−q). This is a diagnostic identity. It requires no result, fitted parameter, directional assumption or new release. The archived no-vig market, market-sum Poisson, split and parity comparators all have zero support penalty here. Other sources of forecast error remain unevaluated by this calculation.

| Season ending | Regular dates | Mean V14 P(push) | Mean extra natural-log loss per slate |
|---|---:|---:|---:|
| 2024 | 4 | .029966 | .030444 |
| 2025 | 4 | .035153 | .035800 |
| Combined | 8 | .032559 | .033122 |

The descriptive 95% interval for the mean penalty was [.028980, .036993], resampling occupied ISO weeks within season (eight weeks, 10,000 draws, seed 20261218). The identity holds exactly for each input vector apart from CSV rounding. The interval measures variation across these sparse boards. The archived forecasts use 489 earlier regular dates through April 14, 2023 or 672 through April 18, 2024. One paired observation per aggregate event and date; both playoff events are outside the replay. This previously examined cohort supplies no untouched holdout or multiple-testing inference. Retain all releases and current authority. The next push-calibration check requires a directly quoted integer aggregate total, its dated pregame forecast and confirmed constituent outcomes.

## Reproduction

Run from the repository root. SHA-256 values after LF normalization are 9ce82abf2e4f06c9f7f147532531542c4b7caec51f00eb92869d19a3fddf0126 for the matched direct lines and 507ef9e128b735900d7801c59fa0ce4b30b141de9bcd880d3ca68ed367a7a31b for the forecast panel. The scoped suite passed 30 tests with `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q`. Previously documented wider-suite exceptions remain open.

```python
import csv, hashlib, math, sys
from pathlib import Path
from collections import defaultdict
from datetime import date
from statistics import mean
sys.path.insert(0, "docs/research/reproduction/nhl-2026-12-04")
from gs_provenance_performance import paired_interval
root = Path(sys.path[0])
def read(name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    print(name, hashlib.sha256(raw).hexdigest())
    return list(csv.DictReader(raw.decode().splitlines()))
boards = read("grand_salami_archived_total_line_comparison.csv")
assert len(boards) == 10 and all(float(b["direct_total"]) % 1 == .5 for b in boards)
regular = {b["aggregate_event_id"]: b for b in boards if b["phase"] == "R"}
panels = defaultdict(dict)
for r in read("gs_direct_forecast_comparison.csv"):
    b = regular[r["event_id"]]
    assert r["date"] == b["slate_date"] and float(r["direct"]) == float(b["direct_total"])
    assert r["model"] not in panels[r["event_id"]]
    panels[r["event_id"]][r["model"]] = r
assert set(panels) == set(regular) and len(panels) == 8
groups = defaultdict(list)
for panel in panels.values():
    assert set(panel) == {"V14_reference","market_no_vig","market_sum_Poisson","split","parity"}
    assert all(float(r["p_push"]) == 0 for m,r in panel.items() if m != "V14_reference")
    r = panel["V14_reference"]
    d = date.fromisoformat(r["date"])
    year = d.year + int(d.month >= 7)
    assert r["last_training_date"] < f"{year-1}-07-01"
    q = float(r["p_push"])
    assert abs(float(r["p_under"])+float(r["p_over"])+q-1)<2e-9
    for key in (str(year),"all"):
        groups[key].append(dict(season=year, week=d.isocalendar()[:2],delta=-math.log1p(-q),q=q))
for key, g in sorted(groups.items()):
    print(key,len(g),mean(r["q"] for r in g),mean(r["delta"] for r in g),paired_interval(g))
```
