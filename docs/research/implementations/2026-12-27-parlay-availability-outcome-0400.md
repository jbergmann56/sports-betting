# Parlay research — 2026-12-27 04:00 CT
Night beginning 2026-12-26. Opening plan 0c7690de9f67c59561e34995a943a52b9f7f0e84 unchanged. Entry PR #95 draft open at 980be547d45a84ed61e18d9a1449706b0a1b82c7 (78 commits, 80 files); #31 closed unmerged. Both entry PR workflows successful. Read exact previous checkpoint. Direct git ls-remote retried; DNS resolution failed. No full 248-test replay.

## E1: availability boundary
Hypothesis: cryptographic recovery of R13 source documents could distinguish original availability from retrospective reconstruction. Recovered exact R13 source receipts and archived SP+ workbook (2,490,443 bytes), verifying source receipts and workbook against R13 manifest and workbook against SP+ receipt. SP+ receipt and workbook are two additional verified manifest members (13/30 cumulative, not full archive verification). Four ESPN source receipts observed 101.41016–101.41041 hours after declared 2026-12-15 22:18:26 UTC cutoff, SP+ observed 101.41099 hours later, all before P7 seal 2026-12-20 04:48:29 UTC. SP+ receipt explicitly UNVERIFIED, 41 source rows; R13 receipt reports 27 matched games. No evidence that workbook or revised feature values existed at cutoff. Searches of Drive (NCAAFB Phase 7/reference/2026-12-15/forward review), R13 date folder and Library (R13 archive/reference and historical feature manifests) did not resolve pinned historical reference/archive bytes. Parent run receipt identifies their hashes but no independently timestamped availability receipt was recovered. R13 parent model input dates, masking and original odds audited earlier; do not count them twice.

## E2: independent fallback, public outcome cross-check (not archive-certified)
Directly inspected Phase 7 review folder: latest visible review 2026-12-26 06:54 UTC, observed scoreboard 06:31 UTC. No later raw capture in that review folder. Read original lock, forward, review, grades and games; verified hash chain and unchanged 60 original graded rows. Preserved the one IDENTITY_OR_START_CHANGED exclusion. All five December 26 CT games were pending in archived review, frozen before their scheduled starts, exact matchup and scheduled times corroborated by NCAA and ESPN published schedule. Final scores agree on Bowl Season and CBS. Public sources do not independently return ESPN event-ID revision/raw HTTP bytes; label these five provisional public-outcome cross-checks, not additional certified settlements. No refit, no price changes.
Sources:
- https://bowlseason.com/sports/bowl/schedule/ (official bowl results)
- https://www.cbssports.com/college-football/news/college-football-bowl-schedule-scores-games-dates-location-kickoff-times-tv-channels-2026/ (independent corroboration)
- https://www.ncaa.com/news/football/article/2026-12-21/2026-27-college-football-bowl-game-schedule-scores-tv-channels-times and https://plus.espn.com/cfb (schedule).
Fixture consists of public final scores in away/home order, mapped to sealed roster; UCF = Central Florida. No private rows or locators published.
New 5 games, 30 selections; each market 5 wins/5 losses/0 pushes; provisional pooled 15 games/90 selections (18 pending, 1 excluded), across five CT calendar days. Certified archive replay remains 10 games/60 selections. Models P6 Joint Analog baseline and P7 Joint Tilt challenger; feature cutoff Dec15, quote Dec20 03:41:49 UTC, seal Dec20 04:48:29 UTC; archived price executability not established. Half-scaled multiclass Brier and categorical log loss, lower better.

| Cohort | Market | P6 Brier | P7 Brier | Delta | P6 log loss | P7 log loss |
|---|---|---:|---:|---:|---:|---:|
| New public 5 | ML | .217743 | .215451 | -.002292 | .627155 | .622200 |
| New public 5 | Spread | .260715 | .258628 | -.002088 | .736699 | .733449 |
| New public 5 | Total | .329621 | .326176 | -.003445 | .872809 | .862758 |
| Pooled provisional 15 | ML | .232949 | .232783 | -.000166 | .659071 | .659153 |
| Pooled provisional 15 | Spread | .310575 | .313010 | +.002435 | .858053 | .866275 |
| Pooled provisional 15 | Total | .260027 | .263113 | +.003085 | .724928 | .730478 |

Prior 10-game Brier deltas +.000896,+.004696,+.006350. New day favors P7 in all markets, but pooled spread/total still worse; ML mixed across scoring metrics. Small clustered sample, no inference or promotion. Distinguish from empirical parlay joint calibration; no combined receipts, no actual P&L. 11/11 local grouped assertions passed, including repeated hash/identity checks. Public Dec27 Bovada specials and booster listings excluded, singles not combined, rules https://www.bovada.lv/help/sports-faq/parlay-betting confirm push/no-action reduction; zero new qualifying standard offers.

## Reproducible audit
Run with original private local source files under directory passed as argv[1]. Executed stdlib audit logic (aggregate output only):
```python
import csv,json,hashlib,datetime as dt,math,collections,sys
from pathlib import Path
p=Path(sys.argv[1]); J=lambda n:json.loads((p/n).read_bytes()); H=lambda n:hashlib.sha256((p/n).read_bytes()).hexdigest(); R=lambda n:list(csv.DictReader((p/n).open(encoding='utf-8-sig',newline=''))); T=lambda s:dt.datetime.fromisoformat(s.replace('Z','+00:00'))
checks=[]
def check(n,c):
    assert c,n
    checks.append(n); print('PASS',n)
r=J('run_receipt.json'); src=J('sources.json'); sp=J('spplus_source.json'); lock=J('lock.json'); review=J('review.json'); forward=R('forward.csv'); old=R('grades.csv'); games=R('games.csv'); cutoff=T(r['feature_cutoff']); seal=T(lock['sealed'])
check('receipt files match parent manifest',all(H(n)==r['files'][n] for n in ('sources.json','spplus_source.json','published_spplus.xlsx')))
check('SP+ workbook digest also matches independent source receipt',H('published_spplus.xlsx')==sp['sha256'])
check('four ESPN receipt times after cutoff and before seal',len(src)==4 and all(cutoff<T(x['observed'])<seal for x in src.values()))
check('SP+ unverified and receipt after cutoff',sp['status']=='UNVERIFIED' and cutoff<T(sp['observed'])<seal)
print('hours after cutoff ESPN:',[(n,(T(x['observed'])-cutoff).total_seconds()/3600) for n,x in src.items()]);print('SP+ hours after cutoff',(T(sp['observed'])-cutoff).total_seconds()/3600,'source rows',sp['rows'],'R13 matched games',r['spplus_games'])
check('seal and prior review hash chain',H('lock.json')==review['lock'] and H('forward.csv')==lock['hashes']['forward.csv'] and all(H(n)==h for n,h in review['hashes'].items()))
check('prior game inventory',collections.Counter(x['state'] for x in games)=={'FINAL':10,'PENDING':23,'IDENTITY_OR_START_CHANGED':1})
byid={g['espn_id']:g for g in games}; byquote={x['quote_id']:x for x in forward}
check('old 60 grades exactly preserve frozen rows',len(old)==60 and len({x['quote_id'] for x in old})==60 and all(all(x[k]==byquote[x['quote_id']][k] for k in byquote[x['quote_id']]) for x in old))
fixture=[('401874417','Virginia @ Northwestern','2026-12-26T17:00:00+00:00',14,20),('401874418','James Madison @ Pittsburgh','2026-12-26T19:00:00+00:00',31,17),('401874419','Illinois @ North Carolina','2026-12-26T20:30:00+00:00',35,14),('401874420','Marshall @ Central Michigan','2026-12-26T22:30:00+00:00',41,24),('401874422','Minnesota @ Central Florida','2026-12-27T00:30:00+00:00',3,24)]
f={i:(m,t,a,h) for i,m,t,a,h in fixture}; new=[x for x in forward if x['espn_id'] in f]
check('all five newly scored events previously pending',len(f)==5 and all(byid[i]['state']=='PENDING' for i in f))
check('frozen fixture identities and times',len(new)==30 and all((x['matchup'],x['start_utc'])==f[x['espn_id']][:2] and seal<T(x['start_utc']) for x in new))
check('new versus prior and exclusion disjoint',not {x['espn_id'] for x in new}&{x['espn_id'] for x in old} and not any(byid[x['espn_id']]['state']=='IDENTITY_OR_START_CHANGED' for x in new))
def settle(x,a,h):
    m=x['market']; s=x['side']; delta=a-h if s=='Away' else h-a
    if m=='Spread':delta+=float(x['line'])
    elif m=='Total':delta=(a+h-float(x['line']))*(1 if s=='Over' else -1)
    elif m!='Moneyline':raise ValueError(m)
    return 'WIN' if delta>0 else 'LOSS' if delta<0 else 'PUSH'
new=[dict(x,result=settle(x,*f[x['espn_id']][2:])) for x in new]
check('complete new market grids and complementary settlements',all(len([x for x in new if x['espn_id']==i and x['market']==m])==2 and sorted(x['result'] for x in new if x['espn_id']==i and x['market']==m) in (['LOSS','WIN'],['PUSH','PUSH']) for i in f for m in ('Moneyline','Spread','Total')))
def metrics(rows):
    for m in ('Moneyline','Spread','Total'):
        rr=[x for x in rows if x['market']==m]; vals=[]
        for prefix in ('raw','cal'):
            probs=[[float(x[prefix+'_p_'+s]) for s in ('win','push','loss')] for x in rr]; outcomes=[('WIN','PUSH','LOSS').index(x['result']) for x in rr]; bs=sum(sum((p[j]-(y==j))**2 for j in range(3))/2 for p,y in zip(probs,outcomes))/len(rr); ll=-sum(math.log(max(p[y],1e-15)) for p,y in zip(probs,outcomes))/len(rr); vals.append((bs,ll))
        print(m,'n',len(rr),'outcomes',dict(collections.Counter(x['result'] for x in rr)),'raw/cal',vals,'delta',tuple(b-a for a,b in zip(*vals)))
print('prior archived');metrics(old);print('new public cross-check only');metrics(new);print('pooled provisional');metrics(old+new)
print('checks',len(checks))
```

## Checkpoint
E1 partial, E2 partial, E3 empirical pending, E4 blocked, E5 partial. Formal 7/16: V1,V2,V3,V4.1,V4.2a,c,d complete; V4.2b,V4.3,V4.5–8 partial; V4.4,V4.9 blocked; V4.10 pending. 74 passing audit group executions tonight, not distinct regression additions. Prior 941/939/498, 122/61, 204/34, historical 3834/1278, retrospective 370/62, NBA 8, confirmed raw singles 204, 60 archive regrades remain unchanged; 30 additional public cross-checks tracked separately. Zero new fully qualified parlay observations, genuine combined offers or actual cash P&L. Next: locate raw post-Dec26 ESPN capture and receipts, reconcile 30 provisional grades and strict identity/start; recover pinned historical reference archive/availability proof if available; if blocked, consolidate regression checks without claiming full checkout. No production paths, champions, sizing, wagers, model promotion, private source locations or account records changed/published.
