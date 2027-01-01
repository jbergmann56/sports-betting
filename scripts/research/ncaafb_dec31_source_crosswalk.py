"""Source-chain and frozen-ID audit only; no probability scoring/admission."""
import csv,hashlib,json
from collections import Counter
from datetime import datetime
from pathlib import Path

P=Path('n31_review_recovery')
def digest(b):return hashlib.sha256(b).hexdigest()
def require(v,m):
    if not v:raise ValueError(m)
def clock(s):return datetime.fromisoformat(s.replace('Z','+00:00'))
def audit(review_bytes,game_bytes,grade_bytes,receipt_bytes,source_bytes,body_bytes,forward,prior):
    reviews=[json.loads(b) for b in review_bytes];rec=json.loads(receipt_bytes);src=json.loads(source_bytes);body=json.loads(body_bytes)
    require(digest(receipt_bytes)=='064038c079364cc8b3018659515fe9ab0a170bea6c236b183b1899279e6a1214','receipt pin')
    require(digest(source_bytes)==rec['files']['sources.json'],'source manifest hash')
    require(digest(body_bytes)==rec['files']['espn_bowls.json']==src['espn_bowls.json']['sha256'],'source body hash')
    for r in reviews:
        require(r['version']=='NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220' and r['production']=='NO','review identity')
        require(r['study']=='9965e0480e0686632fc46a49f397ba96372d6c58c06bea2f7dc610139bf4ab17','study pin')
        require(digest(game_bytes)==r['files']['games.csv'] and digest(grade_bytes)==r['files']['grades.csv'],'review child hash')
        s=r['sources'][-1];require(s['receipt']==digest(receipt_bytes) and s['sha256']==digest(body_bytes),'review source binding')
        require(s['observed']==src['espn_bowls.json']['observed']==rec['observed'],'observation clock')
        require(clock(s['observed'])<clock(rec['score_utc'])<clock(r['checked']),'source/review chronology')
    games=list(csv.DictReader(game_bytes.decode('utf-8-sig').splitlines()));grades=list(csv.DictReader(grade_bytes.decode('utf-8-sig').splitlines()))
    require(len({r['espn_id'] for r in games})==len(games)==31,'review game duplicate/count')
    require(len({r['espn_id'] for r in grades})==len(grades)==22,'review grade duplicate/count')
    frozen={r['espn_id']:r for r in forward};require(len(frozen)==34,'frozen count')
    require(all(all(r[k]==frozen[r['espn_id']][k] for k in ['away_id','home_id','start_utc']) for r in forward),'participant mismatch in frozen rows')
    require({r['espn_id'] for r in games}<=set(frozen),'extra review ID')
    events=body['events'];require(len({e['id'] for e in events})==len(events),'duplicate source event');ev={e['id']:e for e in events}
    old={r['espn_id'] for r in prior['dispositions'] if r['state']=='FINAL'};require(len(old)==15,'prior count')
    states=[];candidates=[];start_conflicts=[];participant_matches=0
    for eid,f in frozen.items():
        require(eid in ev,'missing source event');e=ev[eid];cs=e['competitions'];require(len(cs)==1,'competition ambiguity')
        c={x['homeAway']:x for x in cs[0]['competitors']};require(set(c)=={'home','away'},'invalid sides')
        require(all(str(c[k]['team']['id'])==f[k+'_id'] for k in c),'participant mismatch');participant_matches+=1
        if clock(e['date'])!=clock(f['start_utc']):
            start_conflicts.append(dict(espn_id=eid,matchup=f['matchup'],frozen_start=f['start_utc'],source_start=e['date']));states.append('QUARANTINED');continue
        st=e['status']['type'];final=st['completed'] and st['state']=='post' and st['name'] in ['STATUS_FINAL','STATUS_FINAL_OVERTIME']
        states.append('FINAL' if final else 'PENDING')
        if final and eid not in old:
            ss=[str(c[k]['score']) for k in ['away','home']];require(all(x.isdigit() for x in ss),'invalid final score')
            candidates.append(dict(espn_id=eid,matchup=f['matchup'],away=int(ss[0]),home=int(ss[1]),start_utc=f['start_utc']))
    old_rows={r['espn_id']:r for r in prior['dispositions'] if r['state']=='FINAL'}
    for eid,r in old_rows.items():
        c={x['homeAway']:x for x in ev[eid]['competitions'][0]['competitors']}
        require(all(int(c[k]['score'])==int(r[k]) for k in ['away','home']),'prior score conflict')
    for row in grades:
        c={x['homeAway']:x for x in ev[row['espn_id']]['competitions'][0]['competitors']}
        require(float(row['margin'])==int(c['away']['score'])-int(c['home']['score']),'grade margin conflict')
    counted=Counter(r['state'] for r in games);require(dict(counted)==reviews[0]['states']==reviews[1]['states'],'review state counts')
    require({r['espn_id'] for r in grades}=={r['espn_id'] for r in games if r['state']=='FINAL'},'grade set')
    return dict(review_count=2,unique_child_evidence_sets=1,review_games=len(games),review_grades=len(grades),review_states=dict(counted),
      frozen_games=34,participant_matches=participant_matches,source_coverage=dict(Counter(states)),source_event_count=len(events),
      omitted_review_ids=sorted(set(frozen)-{r['espn_id'] for r in games}),start_conflicts=start_conflicts,
      prior_admitted_games=15,prior_final_scores_unchanged=15,grade_margins_verified=22,new_candidate_count=len(candidates),new_candidates=sorted(candidates,key=lambda x:x['espn_id']),
      observed=src['espn_bowls.json']['observed'],source_url=src['espn_bowls.json']['url'],source_chain_verified=True,
      admissions_this_run=0,probabilities_scored=0,authority_changed=False)

def load_inputs():
    forward_b=Path('r23raw/forward.csv').read_bytes()
    require(digest(forward_b)=='4b8bf279c2e85e02ceea1aa51446713b9fbc862c5d50c75f98c8eafdd9b8b9c9','frozen forward hash')
    forward=list(csv.DictReader(forward_b.decode('utf-8-sig').splitlines()))
    prior=json.loads(Path('docs/research/ncaafb/evidence/five_final_increment_20261231_0000.json').read_text())
    for name in ['games.csv','grades.csv']:require((P/'0'/name).read_bytes()==(P/'1'/name).read_bytes(),'review copies differ')
    return ([ (P/str(i)/'review.json').read_bytes() for i in [0,1]],(P/'0/games.csv').read_bytes(),(P/'0/grades.csv').read_bytes(),
      (P/'run_receipt.json').read_bytes(),(P/'sources.json').read_bytes(),(P/'espn_bowls.json').read_bytes(),forward,prior)

if __name__=='__main__':
    result=audit(*load_inputs())
    result['original_hashes']={str(f.relative_to(P)):{'bytes':f.stat().st_size,'sha256':digest(f.read_bytes())} for f in sorted(P.rglob('*')) if f.is_file()}
    Path('docs/research/ncaafb/evidence/dec31_source_crosswalk_20261231_2300.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
