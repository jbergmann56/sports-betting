# Parlay research — 2026-12-27 01:00 CT
Night 2026-12-26–27. E1/E2, adjacent forward-cohort outcome audit. Opening plan 0c7690de9f67c59561e34995a943a52b9f7f0e84. Entry 242d75dfd1b0a1fc36f9448b724524b8350eff5b, PR #95 draft open, 75 commits/77 paths, #31 closed. Entry CI research path guard and repository contracts both passed.
Hypothesis: the sealed forecast's public-feed singles can be traced to raw source, and the frozen review's results reproduced without re-scoring. Direct folder recovery located 15 files in the original quote capture, including raw HTTP body and metadata, and 39 entries in adjacent December 26 run (not all inspected). Recovered primary raw body 95219 bytes, metadata 1403 bytes, quotes.csv 51162 bytes (216 rows), manifest 1254 bytes, and ESPN bowl response 812973 bytes (47 events). Original archive metadata places quote body/metadata at Dec20 03:43:08 UTC and normalized quotes at 03:43:11, before the Dec20 04:48:29 UTC lock. Body SHA256 fdb762999f0b0e90fc48cc69a7794bbe20f7ecfab4f5fe6f59d506f38edee469 exactly matches all 204 forward pointers. Server Date 03:43:07 minus Age 78 seconds gives 03:41:49 UTC. All 204 contracts (34 games; 68 per market) match raw event, market, outcome, price IDs, line, American odds, side, start and open pregame status; also match normalized quote archive. EVEN normalized to +100 after initial parser failure. Quotes are cached public observations, not guaranteed executable when final forecasts froze 66m39s later. Feature cutoff Dec15 22:18:26 UTC; original feature receipts still unverified. Phase 6 NCAAFB_JOINT_ANALOG_P6_20261219_V1 vs Phase 7 NCAAFB_P7_JOINT_TILT_20261219_V1.
ESPN raw snapshot SHA256 453ada717c85425caa1c7f73355bf8973ff7c946bf547d5800640b6758262660 matches review observation Dec26 06:31:40 UTC. Recovered grades.csv and games.csv match review hashes, review lock matches original. 60 graded rows exactly equal all original frozen forecast fields. Reconstructed 34 eligibility states from ESPN event IDs, team IDs, start and completion: 10 finals, 23 pending, 1 changed start excluded. Independently recomputed 60 settlements: 30 win, 30 loss, zero pushes. No fresh finals admitted; this is replay of Dec26 archive, not live status. Scores half multiclass Brier and categorical log loss; 10 games per market, two complementary rows each, four CT calendar days. All three previously reported point estimates independently reproduced, plus new leave-one-CT-day-out sensitivity (descriptive, not confidence intervals):
| Market | raw Brier | cal Brier | difference | raw log | cal log | leave-day-out delta range |
|---|---:|---:|---:|---:|---:|---|
| ML | .24055210 | .24144857 | +.00089647 | .67502825 | .67762918 | -.00344286 to +.00256321 |
| Spread | .33550525 | .34020110 | +.00469584 | .91873047 | .93268730 | +.00091914 to +.00616006 |
| Total | .22523058 | .23158105 | +.00635046 | .65098766 | .66433719 | -.00021533 to +.01391667 |
No robust generalization; small clustered sample, no cross-game joint forecast tested, no cash P&L. Current public Dec27 Bovada boosters/specials and singles only; no standard combined receipts. Rules reference https://www.bovada.lv/help/sports-faq/parlay-betting ; public screening https://www.bovada.lv/sports/specials/parlay-booster . No private files, links, or account data published.
## Reproduce audit (private local inputs)
The following is the executed audit logic, with local directory set to current directory for portability.
```python
import csv,json,hashlib,math,datetime as dt,collections,statistics
from pathlib import Path
p=Path('.')
read=lambda n:list(csv.DictReader((p/n).open(encoding='utf-8-sig')))
js=lambda n:json.loads((p/n).read_bytes())
sha=lambda n:hashlib.sha256((p/n).read_bytes()).hexdigest()
T=lambda s:dt.datetime.fromisoformat(s.replace('Z','+00:00'))
f=read('forward.csv'); g=read('grades.csv'); games=read('games.csv'); q=read('quotes.csv'); lock=js('lock.json'); rev=js('review.json'); meta=js('0001_NCAAFB_coupon_prematch.meta.json'); body='0001_NCAAFB_coupon_prematch.body.bin'; esp='espn_bowls.json'; checks=[]
def check(n,x):
 assert x,n
 checks.append(n)
 print(n,'PASS')
check('quote body hash/length',sha(body)==meta['body_sha256'] and (p/body).stat().st_size==meta['body_bytes'])
check('quote time reconstruction',T(meta['server_date_utc'])-dt.timedelta(seconds=meta['cdn_age_seconds'])==T(meta['snapshot_as_of_utc'])<=T(meta['received_utc']))
check('sealed source pointer',all(r['raw_sha256']==sha(body) and r['source_attempt_id']==meta['attempt_id'] and T(r['quote_as_of_utc'])==T(meta['snapshot_as_of_utc']) and T(r['received_utc'])==T(meta['received_utc']) for r in f))
raw={}
for b in js(body):
 for e in b['events']:
  for d in e['displayGroups']:
   for m in d['markets']:
    for o in m['outcomes']:
     if 'price' in o:raw[(e['id'],m['id'],o['id'],o['price']['id'])]=(e,m,o)
key=lambda r:(r['event_id'],r['market_id'],r['outcome_id'],r['quote_id'])
check('raw identity matches',len(f)==204 and len({key(r) for r in f})==204 and all(key(r) in raw for r in f))
for r in f:
 e,m,o=raw[key(r)]; price=o['price']; assert float(100 if price['american']=='EVEN' else price['american'])==float(r['odds']);assert (not r['line'] and 'handicap' not in price) or float(price['handicap'])==float(r['line']); assert e['live'] is False and m['status']==o['status']=='O';assert dt.datetime.fromtimestamp(e['startTime']/1000,dt.timezone.utc)==T(r['start_utc']); assert m['description']==r['market'] or (m['description']=='Point Spread' and r['market']=='Spread'); assert o['type']=={'Away':'A','Home':'H','Over':'O','Under':'U'}[r['side']]
check('raw line/price/status/start/side',True)
qm={(r['event_id'],r['market_id'],r['outcome_id'],r['price_id']):r for r in q}
check('normalized quote concordance',all(key(r) in qm and float(qm[key(r)]['odds_american'])==float(r['odds']) and qm[key(r)]['quote_status']=='OFFERED_PREGAME' and qm[key(r)]['source_attempt_id']==r['source_attempt_id'] and (qm[key(r)]['line']==r['line'] or (qm[key(r)]['line'] and r['line'] and float(qm[key(r)]['line'])==float(r['line']))) for r in f))
check('review hash chain',sha('lock.json')==rev['lock'] and sha('forward.csv')==lock['hashes']['forward.csv'] and all(sha(n)==h for n,h in rev['hashes'].items()))
check('ESPN source hash',sha(esp)==rev['observations'][-1]['sha256'])
ff={r['quote_id']:r for r in f};check('exact frozen grade rows',len(g)==60 and len({r['quote_id'] for r in g})==60 and all(all(r[k]==v for k,v in ff[r['quote_id']].items()) for r in g))
events={e['id']:e for e in js(esp)['events']}; states={r['espn_id']:r['state'] for r in games};actual={}
for r in f:
 e=events[r['espn_id']];c=e['competitions'][0];teams={t['homeAway']:t for t in c['competitors']}; same= T(e['date'])==T(r['start_utc']) and teams['away']['id']==r['away_id'] and teams['home']['id']==r['home_id']; status='IDENTITY_OR_START_CHANGED' if not same else 'FINAL' if c['status']['type']['completed'] else 'PENDING';actual[r['espn_id']]=status
check('all 34 game eligibility states',actual==states and collections.Counter(actual.values())==rev['states'])
check('graded game set',set(r['espn_id'] for r in g)=={k for k,v in actual.items() if v=='FINAL'} and set(collections.Counter(r['espn_id'] for r in g).values())=={6})
for r in g:
 c=events[r['espn_id']]['competitions'][0];t={x['homeAway']:int(x['score']) for x in c['competitors']};m=t['away']-t['home'];total=t['away']+t['home']; side=r['side'];value=(m if side=='Away' else -m) if r['market']=='Moneyline' else (m if side=='Away' else -m)+float(r['line']) if r['market']=='Spread' else (total-float(r['line']))*(1 if side=='Over' else -1); result='WIN' if value>0 else 'LOSS' if value<0 else 'PUSH';assert result==r['result'] and m==int(r['margin']) and total==int(r['total'])
check('independent final-score settlement',True)
def score(r,v,log):
 a=[float(r[v+'_p_'+k.lower()]) for k in ['WIN','PUSH','LOSS']]; y=[int(r['result']==k) for k in ['WIN','PUSH','LOSS']];return -math.log(max(sum(x*z for x,z in zip(a,y)),1e-15)) if log else sum((x-z)**2 for x,z in zip(a,y))/2
for m in rev['markets']:
 rows=[r for r in g if r['market']==m['market']];a=[statistics.mean(score(r,v,l) for r in rows) for v in ('raw','cal') for l in (False,True)];assert all(abs(x-m[k])<1e-12 for x,k in zip(a,['raw','raw_log','cal','cal_log']));days=collections.defaultdict(list)
 for r in rows:days[T(r['start_utc']).astimezone(dt.timezone(dt.timedelta(hours=-6))).date()].append(score(r,'cal',False)-score(r,'raw',False))
 ds=[statistics.mean(x for d,y in days.items() if d!=omit for x in y) for omit in days]; print(m['market'],a,'days',len(days),'leave-day-out',min(ds),max(ds))
check('paired proper-score reproduction',True)
print('checks',len(checks),'games',collections.Counter(actual.values()),'results',collections.Counter(r['result'] for r in g))
```
## Checkpoint
13 audit groups passed, including overlap with previously verified lock hashes (recheck only); 24 prior checks and 13 current audit groups, not asserted to be 37 distinct regression tests; not integrated into legacy 248. E1/E2 advanced; E3/E4 empirical pending/blocked; E5 partial. Formal 7/16 unchanged: V1,V2,V3,V4.1,V4.2a,c,d complete; V4.2b,V4.3,V4.5–8 partial; V4.4,V4.9 blocked; V4.10 pending. Historical 941/939/498, separate 122/61, sealed 204/34, season 3834/1278, retrospective 370/62, external NBA 8 unchanged; 204 raw-confirmed singles and 60 independently regraded sides are subsets, not additions. Zero admitted new parlay cohorts, genuine combined offers or actual cash observations. Next: original Phase6 receipt and R13 feature/input digests; reconcile overlapping quote IDs, then update the sealed cohort from a separately archived later scoreboard. Full checkout not retried. No champions, production scoring, sizing or wagering changes.
