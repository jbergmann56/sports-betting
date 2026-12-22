"""Active producer/input lineage. Static inspection and membership checks only."""
import argparse,csv,hashlib,json,ast
from pathlib import Path
from collections import Counter
from datetime import datetime
def require(x,msg):
    if not x:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def readcsv(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def dt(s):return datetime.fromisoformat(s.replace('Z','+00:00'))
def fingerprint(rows,fields):return sha(json.dumps([[r[k] for k in fields] for r in rows],separators=(',',':'),ensure_ascii=True).encode())
def cohort(rows,schedules,active):
    require(len(rows)==len({r['id'] for r in rows}),'Duplicate cohort ID')
    byid={r['id']:r for r in rows};counts={};masked=0;week_matches=0;prior_rows=0
    for year,schedule in schedules.items():
        require(len(schedule)==len({r['game_id'] for r in schedule}),'Duplicate schedule ID')
        target=[r for r in schedule if int(r['week'])==16];prior=[r for r in schedule if int(r['week'])<16]
        sample=[r for r in rows if r['year']==year]
        require({r['game_id'] for r in target}=={r['id'] for r in sample},'Cohort schedule membership')
        require(all(r['completed']=='True' and r['actual_phase'] in ['regular','championship'] for r in prior),'Prior state')
        require(all(r['completed']=='False' and r['actual_phase']=='postseason' and not r['away_points'] and not r['home_points'] for r in target),'Unmasked target')
        cutoff=dt(sample[0]['cutoff']);require(all(dt(r['cutoff'])==cutoff for r in sample),'Cutoff differs')
        require(all(dt(r['start_date'])<cutoff for r in prior) and all(dt(r['start_date'])>cutoff for r in target),'Prior/target timing')
        counts[year]=len(target);masked+=len(target);prior_rows+=len(prior)
        for r in target:
            require(dt(r['start_date'])==dt(byid[r['game_id']]['start']),'Target start')
            if r['game_id'] in active:
                for side,key in [('away','a'),('home','h')]:
                    weeks=sorted({int(g['week']) for g in prior if 4<=int(g['week'])<=15 and r[key] in [g['a'],g['h']]})[-4:]
                    require('/'.join(map(str,weeks))==active[r['game_id']][side+'_weeks'],'Played-week identity')
                    week_matches+=1
    return {'year_counts':counts,'masked_targets':masked,'prior_schedule_rows':prior_rows,'active_team_week_matches':week_matches,
      'ordered_identity_sha256_derived':fingerprint(rows,['year','id']),
      'ordered_r1_input_tuple_sha256_derived':fingerprint(rows,['year','id','start','cutoff','srs','slope','z','pfpa','total','margin'])}
def audit():
    raw=Path('active_originals/receipt.json').read_bytes()
    require(sha(raw)=='9965e0480e0686632fc46a49f397ba96372d6c58c06bea2f7dc610139bf4ab17','Active receipt pin')
    r=json.loads(raw);p=Path('producer_originals');parents={}
    for name,key in [('history_receipt.json','history'),('input_receipt.json','source'),('r1_parameters.json','r1_sha256')]:
        b=(p/name).read_bytes();require(sha(b)==r[key],'Parent receipt/parameter pin');parents[name]=sha(b)
    history=json.loads((p/'history_receipt.json').read_bytes());params=json.loads((p/'r1_parameters.json').read_bytes());sources={}
    for name,pin in [('ncaafb_postseason.py',r['code']),('bowl_candidates.py',r['source_code']['bowl_candidates.py'])]:
        b=(Path('producer_sources')/name).read_bytes();ast.parse(b);crlf=b.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')
        require(pin in [sha(b),sha(crlf)],'Producer source pin')
        sources[name]={'retrieved_sha256':sha(b),'crlf_representation_sha256':sha(crlf),'expected_sha256':pin,'raw_bytes_match':sha(b)==pin}
    root=Path('historical_inputs');names=['training.csv','holdout.csv']+[f'schedule_{y}.csv' for y in params['years']+[2023,2024,2025]]
    for name in names:require(sha((root/name).read_bytes())==history['files'][name],'Input pin '+name)
    training=readcsv(root/'training.csv');holdout=readcsv(root/'holdout.csv');active_rows=readcsv(Path('active_originals/historical.csv'));active={r['id']:r for r in active_rows}
    require(len(active)==len(active_rows)==len(holdout),'Active population')
    require(set(active)=={r['id'] for r in holdout},'Active holdout IDs')
    require(not({r['id'] for r in training}&set(active)),'Train/test overlap')
    fields=['srs','slope','z','pfpa','total','margin']
    require(all(float(a[k])==float(active[a['id']][k]) for a in holdout for k in fields),'R1 serialized input drift')
    train=cohort(training,{str(y):readcsv(root/f'schedule_{y}.csv') for y in params['years']},{})
    test=cohort(holdout,{str(y):readcsv(root/f'schedule_{y}.csv') for y in [2023,2024,2025]},active)
    return {'analysis':'N21-2e active producer and original input lineage','parent_pins':parents,'source_pins':sources,
      'input_files_bound_to_parent':len(names),'training':train,'holdout':test,'r1_holdout_input_cells_matching':len(holdout)*len(fields),
      'r1_parameters_equal_active_r1':json.loads(Path('active_originals/parameters.json').read_bytes())['models']['r1']=={k:params[k] for k in ['margin','win']},
      'historical_source_finished_metadata':history['finished'],'input_feature_cutoff':r['feature_cutoff'],
      'new_outcome_games':0,'prospective_admissions':0,'models_fit':0,
      'limits':['Fingerprint digests are derived audit records, not original runtime tuple receipts.',
      'Active training features are reconstructed in memory by the original producer; no archived active training-feature ledger was found.',
      'Historical sources were retrieved after the seasons. Stored cutoffs and target masking do not certify historical pregame possession.',
      'Static model source inspection only; no imported source module, fitting, probability replay or performance analysis.']}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args()
    with open(a.output,'x') as f:json.dump(audit(),f,indent=2,sort_keys=True);f.write('\n')
