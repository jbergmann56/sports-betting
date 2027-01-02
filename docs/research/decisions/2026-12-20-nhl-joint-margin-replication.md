# Replication of joint moneyline and puck-line margin scoring

21:41 UTC, December 20. PR #80 base e90f595. The official December 20 scoreboard still had two completed games, two pregame and five future. Test whether the earlier 43-game margin score comparison repeats on four disjoint dates, December 11–13 and 19. These 30 outcomes were previously examined for other metrics. Use the frozen away ML and PL forecasts for exactly the same physical game, one vector per model. See the [input ledger and cutoff record](2026-12-20-nhl-ml-pl-paired-improvements.md) and [earlier 43-game method](2026-12-20-nhl-three-margin-scores.md). Prespecified historical model identities are Day-0 NHL-ML/PL-DAY0-V1-2026-10-25 and Week 8 Legacy SegmentChampion (research). Predictions, including original lines and finals, come from three Git-pinned JSON files at 66d9f2d. The driver prints their SHA-256 digests. Date-exclusive features; pregame issue times lack independent certification.

For the team laying 1.5 goals, group final margins into loss, win by one and win by two or more. Derive probabilities by nesting win and cover. Compare joint summed Brier and natural log loss, paired by game, without refitting. Score the later December 19 block separately. Reproduce from the repository root:

```python
from collections import defaultdict
from itertools import product
from math import log
from statistics import mean, quantiles
from scripts.research.nhl_totals_ordinal_replay import read

early = read("2026-12-19-nhl-plan-a-market-calibration")
later = read("2026-12-19-nhl-plan-a-expansion")
last = read("2026-12-20-nhl-plan-a-80")
games = defaultdict(dict)
def add(d,g,m,model,line,p,win):
    cells = games[d,g,model]
    assert m not in cells
    cells[m] = (line,p,win)
for r in early["observations"] + later["added_observations"]:
    if r["market"] in ("ML","PL"):
        margin = r["away_goals"]-r["home_goals"]+(r["line"] or 0)
        assert margin and r["p_push"] == 0
        add(r["date"],r["game"],r["market"],r["model"],r["line"],r["p_win"],margin>0)
for name,r in last["appended"].items():
    m,model = name.split(" ",1)
    if m in ("ML","PL"):
        assert r["outcome"] in (0,2) and r["p"][1]==0
        add("2026-12-19","SJS @ VAN",m,model,r["line"],r["p"][0],r["outcome"]==0)
pairs = defaultdict(dict)
for (d,g,model),cells in games.items():
    _,win,won = cells["ML"]
    line,cover,covered = cells["PL"]
    assert abs(line)==1.5
    if line>0:
        win,cover,won,covered = 1-win,1-cover,not won,not covered
    probs = (1-win,win-cover,cover)
    assert min(probs)>0 and abs(sum(probs)-1)<1e-12 and (not covered or won)
    y = 2 if covered else int(won)
    pairs[d,g][model] = (line,y,sum((p-(i==y))**2 for i,p in enumerate(probs)),-log(probs[y]))
assert len(pairs)==30
for k in (2,3):
    blocks = defaultdict(list)
    for (d,g),models in pairs.items():
        w,a = models["Week 8 Structural"],models["Day-0 Champion"]
        assert w[:2]==a[:2]
        blocks[d].append(w[k]-a[k])
    samples = [mean(x for d in draw for x in blocks[d]) for draw in product(blocks,repeat=4)]
    q = quantiles(samples,n=40,method="inclusive")
    print([mean(v[m][k] for v in pairs.values()) for m in ("Week 8 Structural","Day-0 Champion")],
          {d:round(mean(v),6) for d,v in sorted(blocks.items())},q[0],q[-1])
```

All 60 forecast vectors were coherent. Week 8 averaged .620818 Brier and 1.036323 log loss versus .623632 and 1.039360 for Day-0. Week 8 minus Day-0 differences were −.002815 (descriptive 95% interval −.009544 to +.012963) and −.003037 (−.015101 to +.023586). Resample all four calendar dates as whole blocks, keeping each game's two models paired and game weights equal. On December 19 alone the differences were −.003148 and −.006365. On December 13 both reversed (+.025047 and +.045168). Week 8 led on both pooled metrics in the original 43-game comparison as well, with larger differences of −.011400 and −.017492. The panels span different but interleaved dates.

The two descriptive metrics support no multiplicity-adjusted selection or promotion. Neither date-block interval excludes zero. Future jointly timestamped forecasts are needed to test the direction prospectively. Production and sizing authority remain unchanged. Executed the Python block above and ran python -m unittest discover -s scripts/research -p "test_nhl*.py" -q: 30 tests passed.
