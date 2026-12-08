"""Reconcile a shared ESPN capture with existing NCAAFB schedule IDs.
Hashes validate bytes, not independently authenticated observation time.
Unknown events remain outside the schedule; no inferred crosswalks.
"""
import json,hashlib
from pathlib import Path
import pandas as pd
from refresh_features import extend_schedule
from sports_platform.ingestion.espn_capture import normalize
from sports_platform.contracts import utc

def reconcile(schedule,capture,cutoff,out):
    capture=Path(capture);out=Path(out)
    raw=(capture/'raw.json').read_bytes();meta=json.loads((capture/'receipt.json').read_text())
    if hashlib.sha256(raw).hexdigest()!=meta['source_sha256']:raise ValueError('Capture checksum mismatch')
    rows,audit=normalize(raw,'NCAAFB',meta['observed_at'],cutoff)
    if rows!=json.loads((capture/'finals.json').read_text()):raise ValueError('Normalized finals mismatch')
    s=pd.read_csv(schedule,dtype={'game_id':str});idx=s.set_index('game_id',verify_integrity=True)
    matched=[];unknown=[]
    for r in rows:
        eid=r['event_id']
        if eid not in idx.index:unknown.append(eid);continue
        x=idx.loc[eid]
        for side in ('away','home'):
            if pd.isna(x[side+'_id']) or int(x[side+'_id'])!=int(r[side+'_id']):raise ValueError('Team ID conflict: '+eid)
        if utc(x.start_date)!=utc(r['start_utc']):raise ValueError('Kickoff conflict: '+eid)
        matched.append({**r,'away':x.away_team,'home':x.home_team})
    receipt=out/'provider_finals.json'
    with receipt.open('x') as f:json.dump(matched,f,indent=2)
    audit.update(unknown_ids=unknown,matched_finals=len(matched),local_review_ids=[i for i in idx.index if i.startswith('LOCAL_REVIEW:')],scope='Checksum-verified provider-declared finals; observation time not independently authenticated')
    audit['merge']=extend_schedule(schedule,receipt,out/'schedule_updated.csv',cutoff)
    return audit
