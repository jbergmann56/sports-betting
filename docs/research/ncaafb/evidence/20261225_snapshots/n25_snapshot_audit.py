"""Cross-snapshot consistency only. No probability scoring or source repair."""
import csv
from datetime import datetime
import hashlib
import io
import json
from pathlib import Path
import zipfile

def check(v,msg):
    if not v: raise ValueError(msg)

def sha(b):return hashlib.sha256(b).hexdigest()

def clock(s):
    t=datetime.fromisoformat(s.replace('Z','+00:00'))
    check(t.tzinfo is not None,'naive time')
    return t

def audit(package, prefixes, baseline_path):
    baseline_bytes=Path(baseline_path).read_bytes()
    check(sha(baseline_bytes)=='358fab9c7995cc1c471b9402a493d2139e138e05f0678ec94fb35baa76825cf6','baseline result hash')
    baseline=json.loads(baseline_bytes)
    with zipfile.ZipFile(package) as z:
        lock=z.read('data/p7/lock.json');forward=z.read('data/p7/forward.csv')
    check(sha(lock)=='c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b','lock anchor')
    lock=json.loads(lock)
    check(sha(forward)==lock['hashes']['forward.csv'],'forward anchor')
    f=list(csv.DictReader(io.StringIO(forward.decode('utf-8-sig'))))
    roster={r['espn_id']:r for r in f}
    check(len(f)==204 and len(roster)==34,'roster')
    snapshots=[]
    for prefix in prefixes:
        paths=[Path(prefix+'_'+s+'.json') for s in ('receipt','sources','scoreboard')]
        blobs=[p.read_bytes() for p in paths]; receipt,sources,body=map(json.loads,blobs)
        check(sha(blobs[1])==receipt['files']['sources.json'],'sources hash')
        s=sources['espn_bowls.json'];check(sha(blobs[2])==s['sha256']==receipt['files']['espn_bowls.json'],'body hash')
        observed=clock(s['observed']);check(observed==clock(receipt['observed']) and observed<=clock(receipt['score_utc']),'observation order')
        ev=body['events'];check(len(ev)==len({e['id'] for e in ev}),'duplicate event')
        byid={e['id']:e for e in ev};rows=[]
        for eid,r in roster.items():
            check(eid in byid,'missing roster event')
            e=byid[eid];cs=e['competitions'];check(len(cs)==1,'competition count')
            c=cs[0];check(clock(e['date'])==clock(c['date']),'competition start conflict')
            teams={t['homeAway']:t for t in c['competitors']}
            check(len(c['competitors'])==2 and set(teams)=={'away','home'},'team sides')
            check(all(str(teams[k]['team']['id'])==r[k+'_id'] for k in ('away','home')),'participant conflict')
            status=e['status']['type'];final=status['completed'] or status['state']=='post'
            row={'espn_id':eid,'start_utc':e['date'],'original_start_utc':r['start_utc'],'start_matches':clock(e['date'])==clock(r['start_utc']),'state':'FINAL' if final else 'PENDING'}
            if final:
                check(status['completed'] and status['state']=='post' and status['name'] in ('STATUS_FINAL','STATUS_FINAL_OVERTIME'),'ambiguous final')
                check(observed>max(clock(e['date']),clock(r['start_utc']),clock(lock['sealed'])),'premature final')
                pts=[teams[k]['score'] for k in ('away','home')];check(all(str(x).isdigit() for x in pts),'invalid points')
                row['away'],row['home']=map(int,pts);check(row['away']!=row['home'],'tied final')
            else:check(status['state'] in ('pre','in'),'unsupported state')
            rows.append(row)
        snapshots.append({'observed':s['observed'],'source_url':s['url'],'hashes':dict(zip(('receipt','sources','scoreboard'),map(sha,blobs))),'source_events':len(ev),'rows':rows})
    snapshots.sort(key=lambda s:clock(s['observed']))
    times=[clock(s['observed']) for s in snapshots];check(len(times)==len(set(times)),'duplicate observation time')
    seen={};repeats=0;regressions=0;changes=[]
    for s in snapshots:
        s['roster_finals']=sum(r['state']=='FINAL' for r in s['rows'])
        s['roster_pending']=34-s['roster_finals']
        for r in s['rows']:
            eid=r['espn_id']
            if eid in seen:
                check(r['state']=='FINAL','final regressed')
                check((r['away'],r['home'])==seen[eid],'final score conflict')
                repeats+=1
            if r['state']=='FINAL':seen[eid]=(r['away'],r['home'])
    for eid in roster:
        entries=[(s['observed'],next(r for r in s['rows'] if r['espn_id']==eid)) for s in snapshots]
        changed=[(t,r) for t,r in entries if not r['start_matches']]
        if changed:
            first=changed[0];prior=[(t,r) for t,r in entries if clock(t)<clock(first[0]) and r['start_matches']]
            last=prior[-1] if prior else None
            changes.append({'espn_id':eid,'original_start_utc':roster[eid]['start_utc'],'first_changed_observed':first[0],'first_changed_start_utc':first[1]['start_utc'],'first_changed_state':first[1]['state'],'last_original_observed':last[0] if last else None,'last_original_state':last[1]['state'] if last else None,'change_window_seconds':(clock(first[0])-clock(last[0])).total_seconds() if last else None,'independent_pregame_change_receipt_found':False,'disposition':'QUARANTINE_RETAINED'})
    eligible=[d for d in baseline['dispositions'] if d['state']=='FINAL']
    eligible_observations=0
    for d in eligible:
        check(seen.get(d['espn_id'])==(d['away'],d['home']),'baseline final conflict')
        eligible_observations+=sum(any(r['espn_id']==d['espn_id'] and r['state']=='FINAL' for r in s['rows']) for s in snapshots)
    return {'night':'2026-12-25','task':'N25-2b','baseline_sha256':sha(baseline_bytes),'snapshot_count':len(snapshots),'roster_games':34,'game_snapshot_records':34*len(snapshots),'unique_final_games_including_quarantine':len(seen),'final_observations_including_quarantine':sum(s['roster_finals'] for s in snapshots),'duplicate_final_observations':repeats,'baseline_admitted_games':len(eligible),'baseline_admitted_final_observations':eligible_observations,'new_admitted_games':0,'final_score_conflicts':0,'final_state_regressions':regressions,'start_changes':changes,'snapshots':snapshots,'performance_recomputed':False,'limits':['Agreement is among saved ESPN observations, not independent provider corroboration.','Observed clocks are not precise game end times or schedule-change times.','Change window spans kickoff; independent pregame change not certified.','No model fitting, probability filling, authority change, cash/ROI or new prospective certification.']}

if __name__=='__main__':
    import sys
    print(json.dumps(audit(sys.argv[1],sys.argv[3:],sys.argv[2]),indent=2,sort_keys=True))
