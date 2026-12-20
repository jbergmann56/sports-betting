# Outright winner and conditional margin log loss

Scheduled December 20, 22:41 UTC. PR #80 base 8a66922. Decompose the preceding three-outcome log loss into predicting whether the team at −1.5 wins and, conditional on that team winning, whether it covers. Use all 30 matched physical games on December 11–13 and 19 for the full score. For the conditional margin score alone include every outright win by the team laying the handicap. A losing team contributes zero margin loss to the full score. This is a descriptive likelihood factorization. No model fitting or outcome-based segment search.

## Reproduction

Run the Python block in the [preceding margin study](2026-12-20-nhl-joint-margin-replication.md) at commit 8a66922, then append the following code in the same interpreter. The earlier block pins all three input ledgers at 66d9f2d, prints their SHA-256 values, verifies the joint probabilities, and retains the model-specific recorded lines. Earlier dates and December 19 were previously graded. Date-exclusive histories are documented, while exact issue times remain uncertified.

```python
components = defaultdict(dict)
for (d,g,model),cells in games.items():
    _,win,won = cells["ML"]
    line,cover,covered = cells["PL"]
    if line > 0:
        win,cover,won,covered = 1-win,1-cover,not won,not covered
    outright = -log(win if won else 1-win)
    conditional = -log(cover/win if covered else 1-cover/win) if won else 0
    assert abs(outright+conditional-pairs[d,g][model][3]) < 1e-12
    components[d,g][model] = (outright,conditional,won,covered)
day,week = "Day-0 Champion","Week 8 Structural"
for model in (day,week):
    rows = [v[model] for v in components.values()]
    wins = [r for r in rows if r[2]]
    print(model,len(wins),sum(r[3] for r in wins),mean(r[0] for r in rows),
          mean(r[1] for r in wins), mean(r[1] for r in rows))
blocks = defaultdict(list)
for (d,g),v in components.items():
    w,a = v[week],v[day]
    assert w[2:] == a[2:]
    blocks[d].append((w[0]-a[0],w[1]-a[1],w[2]))
for metric in (0,1):
    def delta(dates):
        values = [r[metric] for d in dates for r in blocks[d] if metric==0 or r[2]]
        return mean(values)
    draws = [delta(draw) for draw in product(blocks,repeat=4)]
    ci = quantiles(draws,n=40,method="inclusive")
    print(metric,delta(blocks),delta(["2026-12-19"]),ci[0],ci[-1])
```

## Results

The team laying 1.5 won 18 of 30 games, covering in 11 and winning by one in seven. Day-0 (NHL-ML/PL-DAY0-V1-2026-10-25) versus Week 8 (Legacy SegmentChampion research) mean outright log loss was .631409 versus .629907. Conditional margin loss across the 18 wins was .679919 versus .677360. On a per-game basis, the joint Week 8 improvement of .003037 separates into .001502 on outright outcomes and .001535 on margins (18/30 × .002558). The ranking on December 19 had opposite component signs: Week 8 minus Day-0 was +.018928 outright and −.045528 conditional.

Enumerating 256 paired calendar-date resamples (game weights within each component) gives descriptive 95% delta intervals of [−.017151,+.018524] outright and [−.041441,+.037559] conditional. Both include zero. This single descriptive decomposition has no multiplicity-adjusted selection or independent validation. The finding supports tracking both components on newly timestamped games, with no change to production probabilities, tiers or sizing. The new prospective totals window begins December 21 and remains separate. Both report code blocks ran successfully, verified exact recomposition for all 60 model/game pairs, and all 30 scoped tests passed using python -m unittest discover -s scripts/research -p "test_nhl*.py" -q.
