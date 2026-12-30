"""Retrospective original-input candidates for every archived late forecast."""
import csv,hashlib,json,math,sys
from collections import Counter,defaultdict
from pathlib import Path
from scripts.research.ncaafb_slope_lineage import read_rows,match_cell,finite

def account(forecasts,source):
    unique={}
    for i,r in enumerate(forecasts):
        k=tuple(sorted(r.items()))
        if k not in unique:unique[k]=(i,r)
    records=[];byyear=defaultdict(Counter)
    for i,r in unique.values():
        try:
            p=finite(r['prob'])
            if not 0<=p<=1 or r['side'] not in ['Away','Home']:raise ValueError('invalid p/side')
            if r['game_key'].split('|')[0]!=r['test_year']:raise ValueError('year identity mismatch')
            ident=[r['test_year'],r['game_key'],r['side'],*[finite(r[k]) for k in ['Team line','SRS_diff','Spread Diff']]]
            c=match_cell(dict(identity=ident,archived_p_min=p,archived_p_max=p,distinct_probabilities=1),source)
        except (ValueError,KeyError,TypeError):
            records.append(dict(forecast_index0=i,status='INVALID_FORECAST',test_year=r.get('test_year','')))
            byyear[r.get('test_year','')]['INVALID_FORECAST']+=1;continue
        states={tuple(finite(x['stored_fields'][k]) for k in ['Away SRS','Home SRS','Away Slope','Home Slope']) for x in c['candidates']}
        status='NO_SOURCE_MATCH' if not states else 'ONE_STORED_STATE' if len(states)==1 else 'MULTIPLE_STORED_STATES'
        byyear[r['test_year']][status]+=1
        records.append(dict(forecast_index0=i,test_year=r['test_year'],game_key=r['game_key'],side=r['side'],
            team_line=r['Team line'],archived_probability=r['prob'],status=status,
            source_row_count=c['matching_source_rows'],stored_state_count=len(states),
            source_indexes0=[x['source_csv_index0'] for x in c['candidates']]))
    totals=Counter(r['status'] for r in records)
    return dict(raw_forecasts=len(forecasts),distinct_complete_forecasts=len(unique),
        exact_duplicate_rows=len(forecasts)-len(unique),counts=dict(totals),byyear=dict(byyear),
        one_source_row_forecasts=sum(r.get('source_row_count')==1 for r in records),
        one_state_multiple_source_rows=sum(r.get('status')=='ONE_STORED_STATE' and r['source_row_count']>1 for r in records),
        multiple_state_game_keys=len({r['game_key'] for r in records if r['status']=='MULTIPLE_STORED_STATES'}),
        executed_runtime_bindings_certified=0,independent_timing_certified=False,
        interpretation='Candidate stored-state coverage only. ONE_STORED_STATE is not an executed fit or calibration membership receipt.'),records

if __name__=='__main__':
    fp,sp=map(Path,sys.argv[1:3]);summary,records=account(read_rows(fp),read_rows(sp))
    summary['source_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [fp,sp]}
    Path(sys.argv[3]).write_text(json.dumps(summary,indent=2)+'\n')
    with Path(sys.argv[4]).open('w',newline='') as f:
        columns=['forecast_index0','test_year','game_key','side','team_line','archived_probability','status','source_row_count','stored_state_count','source_indexes0']
        writer=csv.DictWriter(f,fieldnames=columns);writer.writeheader()
        for r in records:
            r=dict(r)
            if 'source_indexes0' in r:r['source_indexes0']='|'.join(map(str,r['source_indexes0']))
            writer.writerow(r)
    print(json.dumps(summary,indent=2))
