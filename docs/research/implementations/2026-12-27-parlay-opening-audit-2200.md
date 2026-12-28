# Parlay research — 2026-12-27 22:00 CT checkpoint
Night starting December 27. Opening plan 236761adfec71a5216bdaa4d6e786e06d4e894f9 recorded before source audit. Entry ff44bf1925100b03faa8c9c95b2f60ef5002db20, PR95 draft open, PR31 closed unmerged. Previous closing CI 2/2 passed. Direct git ls-remote exit 128 DNS failure; no complete 248 replay. No production changes.

## E1/E2 new evidence
Drive recent modification query returned one current NCAAFB workbook, not a source receipt; Dec15 named manifest/feature/receipt query zero. Direct Phase7 directory retrieval instead found newly visible December 26 review, availability and adjudication folders (one older review folder returned 404). Original review at 20:41:49 UTC references 15 observations through 13:30:04 UTC, strict states 10 final, 1 disputed, 23 pending, 60 sides. Recovered availability scoreboard 19:27:01 UTC with exact receipt SHA256 match, 47 events; it predates completion of the five previously provisional games (four Dec26 UTC events in progress or scheduled, fifth starts Dec27 UTC). No certification of those five. Public Bowl Season schedule today shows no Dec27 bowl between Dec26 and Dec28. New raw source confirms the separately adjudicated Independence Bowl case: ESPN event/competition 401874411, venue 3766, away/home IDs 9/264, 23–41, final listed start 01:40 UTC Dec23 vs frozen 01:30; actual snap time unknown. Supplement permits only this case, not general timestamp tolerance. Preserve strict exclusion, track supplemental 11 games/66 sides separately, and five public crosschecks as provisional (16 distinct games in combined sensitivity only, not certified). Do not pool overlapping W8 forecasts. Recovered original lock and forward, supplement CSV and JSON; all hashes verified relative to recorded manifests, 66/66 rows exactly match original forecast fields, six extra labels independently reproduced, 3 wins/3 losses/0 pushes. No new forecasts. Historical feature availability and price executability remain unresolved (Dec15 16:18 CT cutoff; source capture 101.41h later; Dec19 21:41:49 quote, 22:48:29 seal). Standard offers 0: Dec27 Bovada promotional boosters excluded, seller-declared previous prices not authenticated; rules https://www.bovada.lv/help/sports-faq/parlay-betting and https://static.bovada.lv/sports/specials/parlay-booster reference only. No cash P&L.

## E3 adjacent marginal sensitivity (not joint calibration)
Half-scaled multiclass Brier; raw=P6, cal=P7, lower better. 2 sides per game, 10 strict vs 11 supplemental games; single exception does not establish model improvement.
|Market|Strict P6|Strict P7|Supplement P6|Supplement P7|Supplement delta|Supplement logloss delta|
|---|---:|---:|---:|---:|---:|---:|
|ML|.24055210|.24144857|.23186970|.23200580|+.00013610|+.00091756|
|Spread|.33550525|.34020110|.34006116|.34417752|+.00411635|+.01236407|
|Total|.22523058|.23158105|.22412358|.23265187|+.00852830|+.01765917|
No promotion, no direct parlay inference. Small overlapping sample; no confidence interval estimated. E4 remains blocked by absent genuine combined offers and eligible cohorts.

## E5 executed private replay
12 grouped checks passed. Full-cohort calendar assertion now executed on original 34 games: 9 shifted dates, 14 UTC blocks, 11 CT blocks. Not a new permanent synthetic regression count. Exact overlap matrix replay still pending. Reproduce locally with authorized original files only, no source bytes in repo:
```python
import csv,json,hashlib,math
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
p=Path('.') # directory with original files
def load(n):return json.loads((p/n).read_text())
def sha(n):return hashlib.sha256((p/n).read_bytes()).hexdigest()
def rows(n):return list(csv.DictReader((p/n).open(encoding='utf-8-sig')))
l,r,s,v=map(load,['lock.json','review.json','source.json','verified.json'])
f=rows('forward.csv'); g=rows('phase7_supplement.csv')
ix={x['quote_id']:x for x in f}; case='401874411'
sub=[x for x in g if x['espn_id']==case]
event=next(x for x in load('scoreboard.json')['events'] if x['id']==case)
c=event['competitions'][0]
scores={x['homeAway']:(x['team']['id'],int(x['score'])) for x in c['competitors']}
starts={x['espn_id']:datetime.fromisoformat(x['start_utc']) for x in f}
ct=ZoneInfo('America/Chicago')
assert sha('lock.json')==r['lock']
assert sha('forward.csv')==l['hashes']['forward.csv']
assert sha('scoreboard.json')==s['sha256']
assert all(sha(n)==v[n] for n in ['phase7_supplement.csv','supplement.json'])
assert len(f)==len(ix)==204 and len(starts)==34
assert r['states']=={'FINAL':10,'IDENTITY_OR_START_CHANGED':1,'PENDING':23} and r['settled_sides']==60
assert len(g)==66 and len({x['quote_id'] for x in g})==66 and all(all(x[k]==ix[x['quote_id']][k] for k in ix[x['quote_id']]) for x in g)
assert len(sub)==6 and len({x['espn_id'] for x in g})==11
assert event['status']['type']['completed'] and c['id']==case and c['venue']['id']=='3766' and scores['away'][0]==sub[0]['away_id'] and scores['home'][0]==sub[0]['home_id']
assert (datetime.fromisoformat(event['date'].replace('Z','+00:00'))-starts[case]).total_seconds()==600 and datetime.fromisoformat(l['sealed'])<starts[case]
a,h=scores['away'][1],scores['home'][1]
def result(x):
    m=x['market']; side=x['side']; line=float(x['line'] or 0)
    value=(a-h if side=='Away' else h-a)+(line if m=='Spread' else 0) if m!='Total' else (a+h-line if side=='Over' else line-a-h)
    return 'WIN' if value>0 else 'LOSS' if value<0 else 'PUSH'
assert all(result(x)==x['result'] for x in sub)
assert sum(t.date()!=t.astimezone(ct).date() for t in starts.values())==9 and len({t.date() for t in starts.values()})==14 and len({t.astimezone(ct).date() for t in starts.values()})==11
for market in ['Moneyline','Spread','Total']:
    for name,z in [('strict',[x for x in g if x['espn_id']!=case]),('supplement',g)]:
        z=[x for x in z if x['market']==market]
        for pref in ['raw','cal']:
            b=sum(sum((float(x[pref+'_p_'+k])-(x['result']==k.upper()))**2 for k in ['win','loss','push'])/2 for x in z)/len(z)
            ll=sum(-math.log(max(float(x[pref+'_p_'+x['result'].lower()]),1e-15)) for x in z)/len(z)
            print(market,name,pref,len(z),b,ll)
```

## Status and next
7/16 unchanged (V1–3,V4.1,V4.2a,c,d complete; V4.2b,V4.3,V4.5–8 partial; V4.4,V4.9 blocked; V4.10 pending). E1/E2 partial advanced, E5 calendar gap replayed, E3 empirical pending, E4 blocked. 95 candidate games unchanged, 204 raw-source-confirmed singles unchanged, 60 strict settlements, 6 supplemental-only, 30 provisional; zero eligible parlay observations and genuine combined offers. Next: direct-folder recovery of later scoreboard receipts and independently timestamped feature manifest; assert exact overlap matrix on authorized originals, then connector-pinned research runner replay if possible. Maintain separate adjudication states. No source bytes, account data, wagers, model promotion or sizing changes.
