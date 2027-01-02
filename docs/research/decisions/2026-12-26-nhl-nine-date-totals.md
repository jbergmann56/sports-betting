# Nine consecutive dates of retrospective ordered totals scores

PR #80 base dce784a2232b5cf912da198960390aa4c9762518. The [four-date baseline](2026-12-20-nhl-ordered-totals-score.md) and [five intervening dates](2026-12-26-nhl-v11-retrospective-totals.md) now cover 65 distinct games on December 11–19. Using the same normalized ranked probability score, Day-0 OU V1 averaged .246835 and V15 Conditional Count V6 averaged .243849. V15 minus Day-0 is −.002986 per game and −.002028 when every league date receives equal weight. Lower scores are better.

| Consecutive three-date period | Games | Mean difference per game |
|---|---:|---:|
| Dec 11–13 | 21 | −.010939 |
| Dec 14–16 | 20 | +.000067 |
| Dec 17–19 | 24 | +.001429 |

The first three dates account for the pooled advantage. Omitting any one date gives a mean difference between −.005792 and −.000745. Resampling nine whole dates with replacement, retaining paired game scores, gives a descriptive 95% range of −.008516 to +.004636 (20,000 draws). One-date omissions and resampling answer different sensitivity questions. Adjacent dates may share conditions, and these are development data. The three time periods describe chronology and were not separate validation tests. No promotion or inference about betting returns follows.

The original three JSON fixtures at commit 66d9f2d, releases and cutoffs are identified in the four-date report. The five-date report pins the NHL final response and model CSV identities. The two sets have disjoint dates; the prospective window begins December 21 and contributes zero games here. Forecast delivery times remain unverified. Next use the registered prospective population to assess persistence. The missing original v0.1 rules continue to gate segment replay. All 34 scoped NHL research tests passed.

## Reproduction

Run from the repository root.
~~~python
from collections import defaultdict
import csv, json, random, subprocess
from pathlib import Path
from statistics import mean, quantiles

def archived(stem):
    path = 'docs/research/results/' + stem + '.json'
    return json.loads(subprocess.check_output(['git', 'show', '66d9f2d:' + path]))

early = archived('2026-12-19-nhl-plan-a-market-calibration')['observations']
later = archived('2026-12-19-nhl-plan-a-expansion')['added_observations']
last = archived('2026-12-20-nhl-plan-a-80')['appended']
games = defaultdict(dict)
contracts = {}
names = ['Day-0 Champion', 'V15 Conditional Count']
def add(date, game, model, line, p, over, under):
    if model not in names:
        return
    key = (date, game)
    assert contracts.setdefault(key, (line, over, under)) == (line, over, under)
    assert model not in games[key] and abs(sum(p)-1)<1e-9 and min(p)>=0
    games[key][model] = ((p[0]-over)**2 + (p[2]-under)**2)/2

for r in early + later:
    if r['market'] == 'OU':
        goals = r['away_goals'] + r['home_goals']
        add(r['date'], r['game'], r['model'], r['line'], [r['p_win'],r['p_push'],r['p_loss']], goals>r['line'], goals<r['line'])
for name,r in last.items():
    if name.startswith('OU '):
        add('2026-12-19','SJS @ VAN',name[3:],r['line'],r['p'],r['outcome']==0,r['outcome']==2)
assert len(games)==30 and all(set(x)==set(names) for x in games.values())
early_dates={day for day,game in games}
path=Path('docs/research/results/2026-12-26-nhl-v11-retrospective-totals.csv')
for r in csv.DictReader(path.open()):
    key=(r['league_date'],r['game_id'])
    assert key[0] not in early_dates and key not in games
    games[key]=dict(zip(names,map(float,[r['day0_rps'],r['v15_rps']])))
blocks=defaultdict(list)
for (date,_),v in games.items():
    blocks[date].append(v[names[1]]-v[names[0]])
assert len(games)==65 and len(blocks)==9
dates=sorted(blocks)
def weighted(days):
    return sum(sum(blocks[d]) for d in days)/sum(len(blocks[d]) for d in days)
rng=random.Random(20261226)
draws=[weighted(rng.choices(dates,k=9)) for _ in range(20000)]
q=quantiles(draws,n=40,method='inclusive')
loo=[weighted([d for d in dates if d!=drop]) for drop in dates]
print('means',*[mean(r[m] for r in games.values()) for m in names])
print('game/date weights',weighted(dates),mean(mean(blocks[d]) for d in dates))
print('date interval, omission range',q[0],q[-1],min(loo),max(loo))
print('3 contiguous periods',[(ds,weighted(ds)) for ds in [dates[:3],dates[3:6],dates[6:]]])
~~~
