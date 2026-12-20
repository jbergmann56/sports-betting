"""Allowlisted archive screen; no accounts, live retrieval, scorer or settlements."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np
from dec15_feature_parity import indexed
import pandas as pd

RECEIPT_SHA='4573a271ad460d7cae3596f8cd8730bacb7632f9ab026fc03c158f658db2f0b2'
ALLOWED=['features.csv','cohort.csv','board_input.json','postseason.json','sources.json']

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def clock(s): return datetime.fromisoformat(s.replace('Z','+00:00'))

def screen(folder, baseline):
    p=Path(folder)
    if sha(p/'run_receipt.json')!=RECEIPT_SHA:raise ValueError('Receipt hash mismatch')
    r=json.loads((p/'run_receipt.json').read_text())
    for name in ALLOWED:
        if sha(p/name)!=r['files'][name]:raise ValueError('Packet file hash mismatch: '+name)
    e=indexed(pd.read_csv(baseline));a=indexed(pd.read_csv(p/'features.csv'))
    if not e.index.equals(a.index) or not e[['week','a','h']].equals(a[['week','a','h']]):
        raise ValueError('Feature identity population differs')
    drift={}
    for c in ['slope_diff','pfpa','z']:
        x=e[c].to_numpy(float);y=a[c].to_numpy(float)
        if not np.isfinite(x).all() or not np.isfinite(y).all():raise ValueError('Nonfinite input')
        d=y-x
        drift[c]={'rows_changed_above_1e_10':int((np.abs(d)>1e-10).sum()),
                  'max_absolute_change':float(np.max(np.abs(d))),
                  'mean_signed_change':float(np.mean(d))}
    with (p/'cohort.csv').open(encoding='utf-8-sig') as f:cohort=list(csv.DictReader(f))
    if len({c['reference_id'] for c in cohort})!=len(cohort):raise ValueError('Duplicate cohort ID')
    board=json.loads((p/'board_input.json').read_text())
    if len({str(b['reference_id']) for b in board})!=len(board):raise ValueError('Duplicate board ID')
    sources=json.loads((p/'sources.json').read_text())
    late=sum(clock(s['observed'])>clock(r['feature_cutoff']) for s in sources.values())
    return {'analysis':'N19-3 preliminary Dec19 archive screen',
        'run':'20261219T130003Z_c48912d6','capture':r['capture'],
        'manifest':{'run_receipt.json':sha(p/'run_receipt.json'),**{n:sha(p/n) for n in ALLOWED}},
        'baseline_features_sha256':sha(Path(baseline)),
        'verified_files':6,'cohort_rows':len(cohort),'board_rows':len(board),
        'cohort_statuses':dict(Counter(c['matchup_status'] for c in cohort)),
        'postseason_source_entries':len(json.loads((p/'postseason.json').read_text())),
        'feature_rows':len(a),'feature_changes_against_dec15':drift,
        'feature_cutoff':r['feature_cutoff'],'source_observed':r['observed'],
        'quote_as_of':r['first_quote_utc'],'selection_utc':r['selection_utc'],
        'score_utc':r['score_utc'],'source_receipts_after_feature_cutoff':late,
        'source_receipts':len(sources),'raw_source_bytes_verified_this_screen':False,
        'declared_scope':r['scope'],'declared_feature_basis':r['feature_basis'],
        'declared_model_rows_unverified':r['model_rows'],
        'forecast_rows_or_native_quote_bytes_audited_this_screen':False,
        'prospective_admissions':0,'new_performance_games':0,
        'next_task':'Recover original model_input.csv, four raw source responses, all.csv/frozen_output.json and linked native capture; reconcile changed feature values and exact forecast/quote/start chronology without fitting or outcomes.',
        'limitations':['Six-file receipt/coverage screen only; saved model rows and native quotes await audit.',
            'Source observations follow declared feature cutoff; archive creation and scheduled starts do not authenticate earlier input possession.',
            'Feature differences are descriptive source/implementation drift; cause remains unverified.']}

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--folder',required=True);a.add_argument('--baseline',required=True);a.add_argument('--output',required=True);v=a.parse_args()
    with open(v.output,'x') as f:json.dump(screen(v.folder,Path(v.baseline)),f,indent=2,sort_keys=True);f.write('\n')
