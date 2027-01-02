# Pregame totals timing check graded against the official final

December 19, 05:47 UTC scheduled run. Open PR #80 at base 9be230e753a12c3c07e478bdd1436002642677c1. After the prior retrospective integer-line comparison, this run grades the single separately enrolled 6.0 contract. GitHub repository activity 55444588791 records the push of commit 386edc3c3e9473e7e303417d9913062730730fc3 at 02:24:58 UTC, 35 minutes 2 seconds before scheduled start. The archived [forecast declaration](2026-12-19-nhl-prospective-totals-cohort.md) has Git blob 3f1de3e3eb5d2862726b975660eaa9f2f3dfbf8b and contains all three vectors and native forecast hashes. The [receipt fields](../reproduction/nhl-2026-12-04/2026020566-github-timing.json) establish their availability at that time. The original bookmaker quote capture time remains unverified.

The [official NHL gamecenter](https://api-web.nhle.com/v1/gamecenter/2026020566/landing) still showed CRIT during initial checks. The [retained official response](../reproduction/nhl-2026-12-04/2026020566-official-final.json) at 05:49:08 UTC showed FINAL, NYI 3 at VGK 2. Its SHA-256 is 1091e6831ac2919d719e2ef237b2055275c851b2dbbffc7d37484fe8c2329c30. Five total goals grade Under 6.0.

| Model | P(Under) | Natural-log loss | Three-outcome Brier |
|---|---:|---:|---:|
| NHL-OU-DAY0-V1-2026-10-25 | .408846 | .894417 | .593770 |
| NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22 (V15) | .414404 | .880913 | .549595 |
| Week 8 Structural (Legacy SegmentChampion) | .363920 | 1.010820 | .650916 |

V15 had the lowest loss on this single paired physical game. There is one calendar block, so a block interval and a release comparison across weeks are unavailable. No fitting, multiple-testing inference, cash result or sizing decision. This observation is outside the eight-week 6.5 protocol by date and line. Retain registered authority. Next enroll eligible timestamped 6.5 forecasts starting December 21.

## Reproduction

From the repository root, run the following with Python. The source vectors are read directly from the pre-start commit. The existing NHL research suite passed all 30 tests. Previously recorded broader-suite exceptions remain open.

```python
from pathlib import Path
import json, math, subprocess
frozen = subprocess.check_output(["git", "show", "386edc3c3e9473e7e303417d9913062730730fc3:docs/research/decisions/2026-12-19-nhl-prospective-totals-cohort.md"], encoding="utf-8")
game = json.loads(Path("docs/research/reproduction/nhl-2026-12-04/2026020566-official-final.json").read_bytes())
assert game["id"] == 2026020566 and game["gameState"] in ("OFF","FINAL")
assert (game["awayTeam"]["abbrev"], game["homeTeam"]["abbrev"]) == ("NYI","VGK")
assert game["startTimeUTC"] == "2026-12-19T03:00:00Z"
goals = game["awayTeam"]["score"] + game["homeTeam"]["score"]
outcome = 0 if goals > 6 else 1 if goals < 6 else 2
rows = [line.strip("|").split("|") for line in frozen.splitlines() if line.startswith(("| Day-0", "| V15", "| Week 8"))]
assert len(rows) == 3
for model, over, under, push, digest in rows:
    p = [float(x) for x in (over,under,push)]
    assert abs(sum(p)-1) < 1e-10
    print(model.strip(), round(-math.log(p[outcome]),6),
          round(sum((q-(i==outcome))**2 for i,q in enumerate(p)),6))
```
