# Parlay research — 2026-12-27 02:00 CT
Night 2026-12-26–27; E1/E2. Opening plan 0c7690de9f67c59561e34995a943a52b9f7f0e84; entry bd0f654ae884db6ee78f1b0d0c81f6cb0c5d9f96. PR #95 open draft, 76 commits/78 paths on entry; #31 closed unmerged. Entry research path guard and repository contracts succeeded.
Hypothesis: the P7 frozen baseline can be traced without rescoring through the exact P6 model, receipt and selected parent R13 inputs. Recovered P6 verified folder and original run folder by direct retrieval. P6 model (132430 bytes) and receipt (6140 bytes) match both P7 lock anchors. All six P6 output hashes match. Parent R13 receipt (4733 bytes) matches P6 pointer; same capture and normalized quote hash. 11/30 parent manifest members independently matched: all.csv, features.csv, model_input.csv, sources.json, board_input.json, event_audit.json, postseason.json, espn_13.json, espn_14.json, espn_15.json, espn_bowls.json. Four ESPN receipt digest/observation checks pass. This is selective recovery, not full verification of all 30 members or archive ZIP; do not transfer account or presentation exports to public repository.
P6 release NCAAFB_JOINT_ANALOG_P6_20261219_V1, P7 NCAAFB_P7_JOINT_TILT_20261219_V1. P6 support has 2851 entries. Parent R13 ledger 350 signals/5 model versions/210 distinct quote IDs, same 210 as P6 research file. 204 scored, 6 suspended; P7 forward selects exactly those 204. All 14 selected contract/provenance fields and all 612 baseline probability values match exactly. No new independent forecast rows. Model input 823 rows: 765 completed regular, 10 championship, 48 masked postseason targets. All completed starts precede declared Dec15 22:18:26 UTC cutoff; all targets have blank scores. Does not prove original outcome or feature availability at that cutoff: source assembly observed Dec20 03:43:03 UTC, P6 scored 04:25:56, P7 sealed 04:48:29, all before scheduled starts Dec21–Jan2. Source reconstruction is retrospective relative to feature cutoff.
Identity diagnostic: direct book event-to-feature ID join gives 33/34 games. Using archived board reference mapping yields 34/34 feature and fixture matches and all 34 opponent sets match ESPN; all 34 book and ESPN starts match and are pregame. One legacy fixture start differs by exactly one hour (20:00 vs 21:00 UTC Jan1); initial strict all-source time equality assertion failed. The pinned P6 report implementation uses board reference mapping and current archived ESPN start, not legacy fixture start, for eligibility. Isolate this discrepancy; do not claim strict legacy-time concordance or change frozen rows. No model fitting, joint calibration, economic assessment or cash observations. Public Dec27 Bovada booster, specials and singles screened; no eligible genuine standard combined receipt; rules reference https://www.bovada.lv/help/sports-faq/parlay-betting.
## Executed audit (private local source files; no private data embedded)
```python
import csv, json, hashlib, collections, datetime as dt
from pathlib import Path
p=Path('.')
sha=lambda n: hashlib.sha256((p/n).read_bytes()).hexdigest()
js=lambda n: json.loads((p/n).read_bytes())
read=lambda n: list(csv.DictReader((p/n).open(encoding='utf-8-sig')))
T=lambda s: dt.datetime.fromisoformat(s.replace('Z','+00:00'))
lock=js('lock.json'); p6=js('receipt.json'); r13=js('run_receipt.json')
f=read('forward.csv'); r=read('research.csv'); a=read('all.csv'); mi=read('model_input.csv'); ft=read('features.csv'); src=js('sources.json')
checks=[]
def check(name, passed):
    assert passed, name
    checks.append(name)
    print(name, 'PASS')
check('P6 model and receipt anchored by P7 lock',sha('model.json')==lock['phase6_sha256']==p6['model_sha256'] and sha('receipt.json')==lock['phase6_receipt'])
check('all P6 output hashes',len(p6['outputs'])==6 and all(sha(n)==h for n,h in p6['outputs'].items()))
check('parent receipt and capture chain',sha('run_receipt.json')==p6['parent_receipt'] and p6['capture']==r13['capture'] and p6['quote_hash']==r13['quotes_sha256'])
names=['all.csv','features.csv','model_input.csv','sources.json','board_input.json','event_audit.json','postseason.json','espn_13.json','espn_14.json','espn_15.json','espn_bowls.json']
check('selected R13 member hashes',all(sha(n)==r13['files'][n] for n in names))
check('ESPN source digest and clocks',len(src)==4 and all(sha(n)==v['sha256']==r13['files'][n] and T(v['observed'])<=T(r13['observed']) for n,v in src.items()))
check('forward hash',sha('forward.csv')==lock['hashes']['forward.csv'])
check('P6 row and block inventory',len(r)==210 and len({x['quote_id'] for x in r})==210 and collections.Counter(x['status'] for x in r)=={'SCORED_EV':204,'BLOCKED':6} and all(x['reason']=='SUSPENDED' for x in r if x['status']=='BLOCKED'))
check('exact scored quote set',len(f)==204 and len({x['quote_id'] for x in f})==204 and {x['quote_id'] for x in f}=={x['quote_id'] for x in r if x['status']=='SCORED_EV'})
d={x['quote_id']:x for x in r}; fields='event_id espn_id market_id outcome_id market side line odds quote_as_of_utc received_utc score_utc feature_cutoff raw_sha256 model_version'.split()
check('P6 to P7 exact contract and timestamp fields',all(x[k]==d[x['quote_id']][k] for x in f for k in fields))
check('P6 to P7 exact probability values',all(float(x['raw_p_'+k])==float(d[x['quote_id']]['p_'+k]) for x in f for k in ('win','loss','push')))
check('R13 signal reconciliation',len(a)==r13['model_rows']==350 and len({x['model_version'] for x in a})==5 and {x['quote_id'] for x in a}==set(d))
completed=[x for x in mi if x['completed']=='True']; target=[x for x in mi if x['completed']=='False']; cutoff=T(r13['feature_cutoff'])
check('completed regular/championship start before cutoff',len(completed)==775 and all(x['actual_phase'] in ('regular','championship') and x['away_points'] and x['home_points'] and T(x['start_date'])<cutoff for x in completed))
check('all target outcomes masked',len(target)==48 and all(x['actual_phase']=='postseason' and not x['away_points'] and not x['home_points'] for x in target))
ref={(x['tip'],x['away']+' @ '+x['home']):x['reference_id'] for x in js('board_input.json')}; fixtures={x['game_id']:x for x in target}; feature_ids={x['game_id'] for x in ft}; post={x['espn_id']:x for x in js('postseason.json')}; games={x['event_id']:x for x in f}
check('all sealed games resolve via board reference',len(games)==34 and all(ref[x['tip'],x['matchup']] in fixtures and ref[x['tip'],x['matchup']] in feature_ids for x in games.values()))
check('mapped opponents and live board versus ESPN schedule concordance',all({fixtures[ref[x['tip'],x['matchup']]][k] for k in ('a','h')}=={post[x['espn_id']][k] for k in ('away','home')} and T(x['start_utc'])==T(post[x['espn_id']]['start']) and post[x['espn_id']]['state']=='pre' for x in games.values()))
drift=[(x['event_id'],ref[x['tip'],x['matchup']],(T(x['start_utc'])-T(fixtures[ref[x['tip'],x['matchup']]]['start_date'])).total_seconds()) for x in games.values() if T(x['start_utc'])!=T(fixtures[ref[x['tip'],x['matchup']]]['start_date'])]
print('strict legacy fixture time concordance',len(games)-len(drift),'/',len(games),'exceptions',drift)
check('legacy schedule discrepancy explicitly isolated',len(drift)==1 and drift[0][2]==3600)
check('chronology of source assembly and scoring',all(cutoff<T(r13['observed'])<T(r13['score_utc'])<T(x['score_utc'])<T(lock['sealed'])<T(x['start_utc']) for x in f))
print('checks',len(checks),'P6 outputs',len(p6['outputs']),'R13 selected',len(names),'of',len(r13['files']),'source receipts',len(src),'completed',len(completed),'masked',len(target),'direct game IDs',len(set(games)&feature_ids),'reference matches',len(games),'support',len(js('model.json')['support']))
```
## Checkpoint
17 final audit groups pass; one earlier strict time equality fails (real legacy schedule discrepancy; not dismissed). Some repeated hash checks, 54 successful group executions tonight, not distinct new regressions. 248 legacy inventory unchanged, no full regression replay. E1/E2 advanced; E3/E4 pending/blocked; E5 partial. Formal 7/16 unchanged: V1,V2,V3,V4.1,V4.2a,c,d complete; V4.2b,V4.3,V4.5–8 partial; V4.4,V4.9 blocked; V4.10 pending. Historical 941/939/498, separate 122/61, sealed 204/34, historical season 3834/1278, retrospective 370/62, external NBA 8, confirmed raw singles 204 and regraded 60 unchanged. No qualified new parlay cohorts, genuine combined offers, or actual cash observations. Next: cross-inventory quote deduplication; recover pinned feature input manifest/history if available; update forward outcomes from later independently archived source. Remaining independent feature availability at cutoff, authentic combined price receipts, full repository checkout and execution unverified. No champion/production/sizing/authorization modifications.
