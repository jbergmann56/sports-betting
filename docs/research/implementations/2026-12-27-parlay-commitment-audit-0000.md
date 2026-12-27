# Parlay research — 2026-12-27 00:00 CT
Night 2026-12-26–27; E1/E2, adjacent retrospective validation. Opening plan 0c7690de9f67c59561e34995a943a52b9f7f0e84; entry 08c03a1c804ba24727d5d4242b798692d87c055d, PR #95 open draft, 74 commits/76 files; #31 closed unmerged. Entry CI research path guard and repository contracts both passed.
Direct private Phase 7 commitment folder retrieval and raw downloads recovered all seven remaining lock members: bowls.csv 33340 bytes, calibration.json 1239, evaluation.json 14988, excluded_board.csv 4585, excluded_november.csv 33584, november.csv 221693, season_tests.csv 839177. All seven local SHA256 match lock; forward.csv verified last slot, not rerun. 8/8 manifest members verified across two slots, plus lock verified previously. No private locator/rows published. Source: NCAAFB P7 decision dd6a9b423d7f824dbeef861bf25457bd3dd7574e, previous checkpoint. 
New local audit 16/16 assertions, including seven hashes. November 322 rows/54 games, 2026-11-12 00:30 UTC to Nov15 04:00 UTC, quote Nov11 18:56:55 UTC, receipt 19:01:22 UTC. Bowls 48 rows/8 games Dec15 22:30 UTC–Dec19 20:30 UTC, quote Dec15 22:18:26 UTC receipt 22:23:21 UTC. Both explicitly RETROSPECTIVE and non-production; disjoint quote IDs, 370 sides/62 games within these two files only; overlap earlier inventory not resolved. Exclusions: 60 start mismatch rows, 2 not offered, 6 suspended board rows; keep excluded. Season tests 3834 market rows/1278 events, 443/448/387 games 2024/25/26 respectively; one ML/spread/total row per event. Recorded training years strictly earlier than targets (2023; 2023–24; 2023–25); underlying training bytes not checked. Season pooled scores recomputed from stored scores, not independently refitted. Historical board scores recomputed from original W/P/L probabilities and outcomes using half multiclass Brier and categorical log loss.
| market | season raw Brier | cal Brier | cal minus raw | raw log | cal log |
|---|---:|---:|---:|---:|---:|---:|
| ML | .19908375 | .19917659 | +.00009284 | .58043114 | .58092492 |
| Spread | .19111631 | .19118243 | +.00006612 | .64425027 | .64413244 |
| Total | .21741796 | .21663657 | -.00078139 | .69100850 | .68907285 |
All 3 reported pooled Brier intervals straddle zero, not independently bootstrapped. November total .28276135 -> .27069067, bowls total .17899583 -> .18672974; opposite directions. November ML .21011053 -> .21069487, spread .26324095 -> .26320947; bowls ML .16129570 -> .15894006, spread .26616658 -> .26952421. Adjacent Phase6/P7 retrospective marginal performance, not V3 joint calibration, independent pregame evidence, or actual cash P&L. No new admitted cohorts, no model changes. Public December 27 search https://www.bovada.lv/sports/specials/parlay-booster and https://www.bovada.lv/sports returned promotional prices or singles only; https://www.bovada.lv/help/sports-faq/parlay-betting rules reference only. No authentic standard offers.
## Reproduce (private local inputs only)
```python
import csv, json, hashlib, collections, math
from pathlib import Path
p=Path('.')
lock=json.loads((p/'lock.json').read_text()); ev=json.loads((p/'evaluation.json').read_text()); cal=json.loads((p/'calibration.json').read_text())
read=lambda n:list(csv.DictReader((p/(n+'.csv')).open(encoding='utf-8-sig')))
passed=[]
def check(name,ok):
 assert ok,name
 passed.append(name)
 print(name,'PASS')
for n,h in lock['hashes'].items():
 if n!='forward.csv':check('hash '+n,hashlib.sha256((p/n).read_bytes()).hexdigest()==h)
s=read('season_tests'); check('season grid',len(s)==3834 and len(set(r['event'] for r in s))==1278 and all(v==1 for v in collections.Counter((r['event'],r['market']) for r in s).values()) and all(v==3 for v in collections.Counter(r['event'] for r in s).values()))
check('calibration chronological labels',all(int(y)==v['target_year'] and max(v['train_years'])<int(y) and v['production']=='NO' for y,v in cal.items()))
check('pooled score reconciliation',all(abs(sum(float(r[k]) for r in s if r['market']==m['market'])/m['n']-m[k])<1e-12 for m in ev['pooled'] for k in ['raw','cal','raw_log','cal_log']))
for n,expected,events in [('november',322,54),('bowls',48,8)]:
 rows=read(n);check(n+' retrospective scope',len(rows)==expected and len(set(r['event_id'] for r in rows))==events and all(r['basis']=='RETROSPECTIVE' and r['production']=='NO' for r in rows))
 def score(r,v,log):
  a=[float(r[v+'_p_'+k]) for k in ('win','push','loss')]; b=[int(r['result']==k) for k in ('WIN','PUSH','LOSS')];return -math.log(max(sum(x*y for x,y in zip(a,b)),1e-15)) if log else sum((x-y)**2 for x,y in zip(a,b))/2
 check(n+' row score reproduction',all(abs(sum(score(r,v,log) for r in rows if r['market']==m['market'])/sum(r['market']==m['market'] for r in rows)-m[v+('_log' if log else '')])<1e-12 for m in ev[n] for v in ('raw','cal') for log in (False,True)))
check('exclusion reasons',collections.Counter(r['reason'] for r in read('excluded_november'))=={'START_MISMATCH':60,'NOT_OFFERED':2} and collections.Counter(r['reason'] for r in read('excluded_board'))=={'SUSPENDED':6})
check('retrospective distinct quote sets',not(set(r['quote_id'] for r in read('november'))&set(r['quote_id'] for r in read('bowls'))))
print('checks',len(passed))
```
## Checkpoint
16 new checks, 24 distinct tonight; not integrated into prior 248 inventory. Formal 7/16 unchanged: V1,V2,V3,V4.1,V4.2a,c,d complete; V4.2b,V4.3,V4.5–8 partial; V4.4,V4.9 blocked; V4.10 pending. E1/E2 advanced, E3/E4 empirical blocked, E5 partial. Historical 941/939/498, separate 122/61 unchanged; 204/34 sealed candidate unchanged; 8 external NBA games candidate unchanged. No fully admitted new observations, no combined offers, no cash observations. Next: direct folder recovery of underlying quote/feature receipts and reconcile cohort overlap, or audit prospective settlement from adjacent review without treating reconstructed results as authenticated. Complete checkout not attempted this slot; previous DNS blocker unresolved. No production/scoring/champion/sizing/wager changes.
