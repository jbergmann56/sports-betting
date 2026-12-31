"""Source-only crosswalk; no forecast scoring or automatic admissions."""
import csv,hashlib,json
from pathlib import Path
from datetime import datetime

def unique(items,key):
    result={}
    for r in items:
        k=str(r[key])
        if k in result:raise ValueError('duplicate identity')
        result[k]=r
    return result

def audit(forward,body,review,observed):
    roster={}
    for r in forward:
        k=r['espn_id']
        v={x:r[x] for x in ['espn_id','matchup','start_utc','away_id','home_id']}
        if k in roster and roster[k]!=v:raise ValueError('inconsistent frozen identity')
        roster[k]=v
    events=unique(body['events'],'id'); rr=unique(review,'espn_id');rows=[]
    for k,r in roster.items():
        e=events.get(k);v=dict(r,review_state=rr.get(k,{}).get('state','NOT_LISTED'))
        if e is None:v['state']='MISSING_SOURCE';rows.append(v);continue
        c=e['competitions'][0];sides={x['homeAway']:x for x in c['competitors']}
        same=str(sides['away']['team']['id'])==r['away_id'] and str(sides['home']['team']['id'])==r['home_id']
        same_start=datetime.fromisoformat(c['date'].replace('Z','+00:00'))==datetime.fromisoformat(r['start_utc'])
        final=c['status']['type']['completed'];v.update(source_start=c['date'],participants_match=same,start_match=same_start)
        if not same or not same_start:v['state']='QUARANTINED_IDENTITY_OR_START'
        elif not final:v['state']='PENDING'
        else:
            if datetime.fromisoformat(observed)<=datetime.fromisoformat(c['date'].replace('Z','+00:00')):raise ValueError('premature final')
            a,h=[int(sides[x]['score']) for x in ['away','home']]
            if min(a,h)<0:raise ValueError('invalid score')
            v.update(state='SOURCE_FINAL_REQUIRES_CONTRACT_VALIDATION',away_score=a,home_score=h)
        rows.append(v)
    from collections import Counter
    return dict(frozen_games=len(roster),contracts=len(forward),review_games=len(rr),review_outside_roster=sorted(set(rr)-set(roster)),not_in_review=sorted(set(roster)-set(rr)),source_events=len(events),states=dict(Counter(r['state'] for r in rows)),rows=rows,admissions=0,performance_scored=0)

def main():
    p=Path('r23raw');expected={'lock.json':'c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b','forward.csv':'4b8bf279c2e85e02ceea1aa51446713b9fbc862c5d50c75f98c8eafdd9b8b9c9'}
    hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in p.iterdir()}
    for name,h in expected.items():
        if hashes[name]!=h:raise ValueError('frozen hash mismatch')
    receipt=json.loads((p/'run_receipt.json').read_text());sources=json.loads((p/'sources.json').read_text())
    for name in ['sources.json','espn_bowls.json']:
        if receipt['files'][name]!=hashes[name]:raise ValueError('receipt hash mismatch')
    if sources['espn_bowls.json']['sha256']!=hashes['espn_bowls.json']:raise ValueError('source hash mismatch')
    review=json.loads(Path('docs/research/ncaafb/evidence/20261230_new_review/review.json').read_text())
    pin=review['sources'][-1]
    assert pin['sha256']==hashes['espn_bowls.json'] and pin['receipt']==hashes['run_receipt.json']
    with (p/'forward.csv').open(encoding='utf-8-sig') as f:forward=list(csv.DictReader(f))
    with Path('docs/research/ncaafb/evidence/20261230_new_review/games.csv').open(encoding='utf-8-sig') as f:games=list(csv.DictReader(f))
    r=audit(forward,json.loads((p/'espn_bowls.json').read_text()),games,sources['espn_bowls.json']['observed'])
    r.update(hashes=hashes,observed=sources['espn_bowls.json']['observed'],receipt_projection={k:receipt[k] for k in ['scope','production','feature_basis','first_quote_utc','last_quote_utc','scheduled_games','model_rows','feature_cutoff','observed']})
    Path('docs/research/ncaafb/evidence/dec28_crosswalk_20261230_2300.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(r,indent=2))

if __name__=='__main__':main()
