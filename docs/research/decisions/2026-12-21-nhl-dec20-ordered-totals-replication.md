# Ordered totals score on the eight December 20 native forecasts

December 21, 16:08 UTC; PR #80 base 56e8f22. Did the V15 advantage on four earlier dates recur on December 20 under the same ordered totals score? Apply the normalized ranked probability score from [the original analysis](2026-12-20-nhl-ordered-totals-score.md) to the eight independently preserved native games. This date is disjoint from the earlier 30 games. Its outcomes were previously analyzed with other metrics, and it precedes the registered December 21 prospective study. Treat it as a retrospective replication.

## Reproduction

Run the code block in the [December 20 push and direction report](2026-12-21-nhl-dec20-push-direction.md) at 502db35, then append this block. The earlier code verifies both input digests, ordered teams, lines, timestamp and releases from the cohort record. The export was preserved at 13:55 UTC before its earliest represented start at 18:00 UTC.

```python
ordered=defaultdict(dict)
for r in native["rows"]:
    if r["market"]!="OU":continue
    g="202602"+r["game_number"]
    f=finals[g]
    margin=int(f["home_goals"])+int(f["away_goals"])-lines[g]
    over,_,under=r["probabilities_win_push_loss"]
    ordered[g][r["model"]]=((over-(margin>0))**2+(under-(margin<0))**2)/2
base="Day-0 Champion"
for model in next(iter(ordered.values())):
    vals=[s[model] for s in ordered.values()]
    diff=[s[model]-s[base] for s in ordered.values()]
    print(model,len(vals),statistics.mean(vals),statistics.mean(diff),sum(x<0 for x in diff),
          min(statistics.mean(diff[:i]+diff[i+1:]) for i in range(8)),
          max(statistics.mean(diff[:i]+diff[i+1:]) for i in range(8)))
```

| Frozen forecast | Mean ordered score | Difference vs Day-0 | Lower error than Day-0 |
|---|---:|---:|---:|
| Day-0 OU V1 (2026-10-25) | .247723 | — | — |
| Week 8 Legacy SegmentChampion (research) | .249665 | +.001942 | 4/8 |
| V15 Conditional Count V6 (2026-10-22) | .245790 | −.001933 | 5/8 |

The December 20 V15 advantage is smaller than the earlier 30-game difference of −.009694. Removing one physical game at a time gives a V15 minus Day-0 range of −.013814 to +.007998. This is sensitivity to individual games, not a calendar-block confidence interval. One date, no pushes, two exploratory comparisons and no multiplicity-adjusted selection. The overall log-loss comparison favored Day-0, showing that model ordering also depends on the scoring rule. Keep the December 21 prospective protocol and production authorization intact.

At the run cutoff an NHL/date filename search in both the private Gambling and primary repository folders yielded no December 21 native scoring export, feature file or run receipt. The five scheduled games still await native pair verification; both external publishers already cover the full slate. Next verify pregame identity, release, timestamp, history and matching line when a native export arrives. Executed both report blocks and python -m unittest discover -s scripts/research -p "test_nhl*.py" -q (30 passed).
