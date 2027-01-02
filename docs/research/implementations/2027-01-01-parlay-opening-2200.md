# January 1 opening validation — 2027-01-01 22:00 CT
Night starting 2027-01-01. Entry beb4d8cee8bb52abe0b3ace6df7e6a8c0a59d89a; plan committed first 6dd0efc12c0b653c92b1cb9a9e98e382090833c4. PR31 closed unmerged; PR95 open draft, entry 136 commits/138 files. E2 advanced; E5 blocked. No production changes.

## Sources and admissions
New Dec31 08:05 CT P7 review and corresponding W8 review now visible in daily archive (42 children vs 41) and P7 root (45 vs 43). New P7 review has 19 provider observations vs 18 previously, latest Dec30 23:14:24 CT; still 22 final, 1 identity/start exception, 11 pending at source time. Retrieved original lock, forward, review, grades, games (319685 bytes total). Verified 4 SHA256 links (lock against review, forward against lock, games and grades against review), 204 unique forecast keys, 132/132 unchanged fields and independently reproduced labels. No new disjoint cohort found in inspected roots. Original features 2026-12-15 22:18:26Z, quote 2026-12-20 03:41:49Z, seal 2026-12-20 04:48:29Z. P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1 vs P7 NCAAFB_P7_JOINT_TILT_20261219_V1. No refit. January 1 final scores corroborated by https://collegefootballplayoff.com/sports/2027/1/1/QF-cotton-recap and https://collegefootballplayoff.com/sports/football/schedule/2026-27 and https://www.ncaa.com/news/football/article/2027-01-01/college-football-playoff-bracket-schedule-scores-rankings . Iowa 21 Notre Dame 34; BYU 15 Georgia 31. Match original pending cohort identities by teams and event date, no sealed later ESPN response, both provisional only. Actual kickoffs differ from advertised scheduled time; do not substitute actual kickoff for schedule identity. Texas-Wake Forest moved Jan1 to Jan2 according to NCAA and CFP; retain pending with schedule exception flag until source reconciliation, no retrospective rewrite. 22 strict, 6 provisional, 1 prior exception, 5 pending; 29/34 overall evidence vs 27/34, 28 evaluated vs 26, 168 sides vs 156. 12 new sides: 6 win/6 loss, no push. No new independent cohort. Source integrity does not establish point-in-time availability.
## New metrics
Half categorical Brier, log loss, equally weighted complementary sides, same frozen thresholds. Two new games P6/P7: ML .072243008/.065938917, log .293485125/.273998796; spread .320287923/.327934779, log .855326650/.872233237; total .228198096/.230088718, log .647380210/.652497153. Combined 28 P6/P7: ML .204475404/.202760272, log .594314755/.589968680; spread .305172952/.307123908, log .881277037/.886337842; total .233545779/.234327247, log .670365552/.672021258. Reproduced prior 26 scores to rounding. No new bootstrap; prior intervals for 26 not applicable to 28. Small selective overlapping cohort, correlated sides; no statistical superiority, no promotion.
## Offer provenance/E5
Primary https://www.bovada.lv/sports/specials/parlay-booster shows Jan1 college football/NBA/cross sport and Jan2 NFL/CFB promotions; static https://static.bovada.lv/sports/specials/parlay-booster and dated https://www.bovada.lv/sports/specials/parlay-booster/friday-january-1st-202701012300 show three matching soccer promotions with earlier reference prices. Not synchronized standard executable quotes; no observed standard offers admitted. No economic validation/cash P&L. Direct git ls-remote exit128 DNS resolution; consolidated execution remains 41/260, 27 self-tests not certified in consolidated run, prior 30 fingerprints. Closing commit ordinary CI 2/2 success. E1 unchanged 16/160 (144 remaining), E3 no independent joint observations, 7/16 formal.
## Reproducible executed analysis core
Use original files in local directory, public score fixtures only. Equivalent to executed Python:
```python
import csv,json,hashlib,math
from pathlib import Path
load=lambda n:list(csv.DictReader(open(n,encoding='utf-8-sig')))
h=lambda n:hashlib.sha256(Path(n).read_bytes()).hexdigest()
l=json.load(open('lock.json'));r=json.load(open('review.json'))
assert h('lock.json')==r['lock'] and h('forward.csv')==l['hashes']['forward.csv']
assert all(h(n)==v for n,v in r['hashes'].items())
f=load('forward.csv');g=load('grades.csv');inv=load('games.csv')
k=lambda x:(x['espn_id'],x['market'],x['side'])
lookup={k(x):x for x in f}
assert len(lookup)==204 and len(g)==132 and all(all(x[c]==lookup[k(x)][c] for c in lookup[k(x)]) for x in g)
old={'401874429':(18,22),'401874396':(0,30),'401874430':(24,35),'401874431':(28,31)}
new={'401874320':(21,34),'401874342':(15,31)}
assert all(x['state']=='PENDING' for x in inv if x['espn_id'] in old|new)
def grade(x,a,b):
    m=a-b;s=x['side']
    z=(m if s=='Away' else -m) if x['market'] in ('Moneyline','Spread') else (a+b-float(x['line']))*(1 if s=='Over' else -1)
    if x['market']=='Spread':z+=float(x['line'])
    return 'WIN' if z>0 else 'LOSS' if z<0 else 'PUSH'
for x in g:
    a=(int(x['total'])+int(x['margin']))//2
    assert grade(x,a,int(x['total'])-a)==x['result']
def expand(scores):
    return [dict(x,result=grade(x,*scores[x['espn_id']])) for x in f if x['espn_id'] in scores]
a=expand(old);b=expand(new)
assert len(a)==24 and len(b)==12
for rows in (b,g+a,g+a+b):
    for market in ('Moneyline','Spread','Total'):
        q=[x for x in rows if x['market']==market]
        for m in ('raw','cal'):
            ps=[[float(x[m+'_p_'+s]) for s in ('win','loss','push')] for x in q]
            assert all(abs(sum(p)-1)<1e-10 for p in ps)
            ys=[('WIN','LOSS','PUSH').index(x['result']) for x in q]
            print(market,m,len(q)//2,sum(sum((p[j]-(j==y))**2 for j in range(3))/2 for p,y in zip(ps,ys))/len(q),-sum(math.log(max(p[y],1e-15)) for p,y in zip(ps,ys))/len(q))
```
## Next
E2 seek later sealed source and disjoint cohort, verify rescheduled Rose Bowl identity. E5 pinned executable workspace or fallback E1 next unverified pair batch. No repeat of the 28-game evaluation unless evidence changes. E3/E4 remain blocked on independent frozen joint probabilities and authentic synchronized prices respectively. No account data, private locators, secrets, wagers or promotion.
