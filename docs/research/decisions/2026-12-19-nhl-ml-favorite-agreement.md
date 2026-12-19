# Did Week 8 change the moneyline favorite?

Scheduled run at 02:39 UTC on December 19, 2026. The open PR #80 head and input code were at 6bd51b5384159c30697afa435f935620a106c05d. This run attributes the previously reported paired Brier difference to games where the models agreed or disagreed on the favorite.

| December window | Games | Same favorite | Correct for each | Week 8 minus Day-0 mean Brier |
|---|---:|---:|---:|---:|
| 3–5 | 28 | 28 | 23 | −0.011025 |
| 15–16 | 15 | 15 | 6 | +0.008837 |
| Combined | 43 | 43 | 29 | −0.004096 |

Both models picked the same favorite on every game. The pooled difference therefore comes entirely from the probabilities assigned to those picks. The earlier week favored Week 8 and the later week favored Day-0. Leaving out one calendar week gives a sensitivity range of −0.011025 to +0.008837. Two blocks are insufficient for a dependable week-clustered confidence interval.

One home probability and one NHL final per unique physical game. The favorite cutoff was 0.5 with zero ties. Both windows had already been examined. This descriptive attribution uses no fitted parameters, searches, multiple-testing claims or untouched holdout. No price, profitability or sizing inference follows. Pregame completion times remain unverified. Retain existing probability authority. The next independent check requires new prospectively recorded, timestamped paired forecasts and official finals.

## Reproduction

The [verified paired driver](../reproduction/nhl-2026-12-04/week8_december_paired_ml.py) pins the five delivery manifest hashes and checks all native inputs. Week 8 Structural is the delivered Legacy SegmentChampion package 88002c603be3a74feb3b0f3e3d5b1fa891a0a45b7c369ee72a8ddb347c19f3e0. The baseline is NHL-ML-DAY0-V1-2026-10-25. The December 18 NHL results ledger through December 17 has SHA-256 e8b78ac5d1c762f8ed2b0319031d69c322ae7e152f59ca3bb369acd06307e1eb. From the repository root, pass the private Gambling outputs directory as the first argument to this Python snippet. It reuses all source, identity and temporal checks.

```python
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy, sys
driver = Path("docs/research/reproduction/nhl-2026-12-04/week8_december_paired_ml.py")
sys.path.insert(0, str(driver.parent))
with redirect_stdout(StringIO()):
    games = runpy.run_path(str(driver))["scores"]
for label, rows in (("early", games[:28]), ("later", games[28:]), ("all", games)):
    for agree in (True, False):
        group = [(y,w,d) for _,_,y,w,d in rows if ((w > .5) == (d > .5)) == agree]
        assert all(w != .5 and d != .5 for y,w,d in group)
        loss = sum((w-y)**2 - (d-y)**2 for y,w,d in group)
        print(label, agree, len(group), sum((w>.5)==y for y,w,d in group),
              sum((d>.5)==y for y,w,d in group), round(loss,6), round(loss/len(rows),6))
```

The snippet reproduced all three rows. The scoped test command was `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q` (30 passed). The earlier wider-suite exceptions remain open.
