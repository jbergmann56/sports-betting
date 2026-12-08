"""Replay manual quotes against an existing same-date frozen feature board."""
import argparse,csv,re,subprocess,sys,json,hashlib
from pathlib import Path
from datetime import datetime
from bovada_paste import parse

FIELDS=('away_spread','home_spread','spread_away_odds','spread_home_odds','away_moneyline','home_moneyline','total_line','over_odds','under_odds')

def read(p):
    with open(p,encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def write(p,rows,fields):
    with open(p,'w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

def archive_inputs(paste,ref,out):
    """Keep exact source bytes with the run; a hash alone cannot recover a lost input."""
    archived={}
    for key,source,target in (('paste',paste,'source_paste.txt'),
                              ('feature_reference',ref,'source_reference.csv')):
        data=source.read_bytes()
        (out/target).write_bytes(data)
        archived[key]={'file':target,'sha256':hashlib.sha256(data).hexdigest(),
                       'bytes':len(data)}
    return archived

def norm(s):
    k=re.sub(r'[^a-z0-9]','',re.sub(r'\s*\(#\d+\)','',s.lower()))
    return {'connecticut':'uconn','semissouristate':'southeastmissouristate'}.get(k,k)

def merge(paste,reference,date):
    index={}
    for g in reference:
        if g['game_date']!=date:continue
        k=norm(g['away_team']),norm(g['home_team'])
        if k in index:raise ValueError('Ambiguous feature match: '+str(k))
        index[k]=g
    out=[];seen=set()
    for r in paste:
        k=norm(r['away_team']),norm(r['home_team'])
        if k in seen:raise ValueError('Duplicate event')
        seen.add(k)
        if k not in index:raise ValueError('No same-date feature record: '+str(k))
        g=index[k].copy()
        if r['tip_local']:
            t=datetime.fromisoformat(r['tip_local'])
            if t.date().isoformat()!=date or t.strftime('%I:%M %p').lstrip('0')!=g['tip']:raise ValueError('Tip mismatch: '+str(k))
        for field in FIELDS:g[field]=r[field]
        g['capture_state']='unverified'
        for m in ('spread','moneyline','total'):
            g[m+'_time_status']='Unverified';g[m+'_source']='User pasted Bovada prices; original quote time unknown'
        out.append(g)
    if not out:raise ValueError('Empty pasted board')
    ids=[g['game_id'] for g in out]
    if any(not x for x in ids) or len(set(ids))!=len(ids):raise ValueError('Missing or duplicate game ID')
    return out

def run(paste,ref,date,root,out):
    board=merge(parse(paste.read_text()),read(ref),date)
    out.mkdir(parents=True,exist_ok=True)
    if any(out.iterdir()):raise ValueError('Output directory must be empty')
    source_archive=archive_inputs(paste,ref,out)
    fields=list(board[0]);write(out/'board.csv',board,fields)
    eligible=[r for r in board if not r['block_reason']];write(out/'inputs.csv',eligible,fields)
    if eligible:
        subprocess.run([sys.executable,str(root/'run28/research_adapter/score_ncaabb_v4.py'),str(out/'inputs.csv'),'--model',str(root/'run28/legacy_models/ncaabb_v4/NCAABB_V4_PRODUCTION_CANDIDATE.joblib'),'--output',str(out/'v4.csv')],check=True)
        subprocess.run([sys.executable,str(root/'overlay/run28/v5/score_ncaabb_v5_research_portable.py'),str(out/'inputs.csv'),'--v4-root',str(root/'stage'),'--prediction-output',str(out/'v5pred.csv'),'--opportunity-output',str(out/'v5opp.csv'),'--snapshot-id','OPERATIONAL_REPLAY'],check=True)
        if len(read(out/'v4.csv'))!=len(eligible)*3 or len(read(out/'v5pred.csv'))!=len(eligible)*3:raise ValueError('Prediction inventory mismatch')
    report={'events':len(board),'eligible':len(eligible),'blocked':[{'game_id':r['game_id'],'reason':r['block_reason']} for r in board if r['block_reason']],'expected_export_rows':len(board)*12,'quote_timing':'unverified','feature_source':str(ref),'source_archive':source_archive,'feature_capture_time':'unverified','model_retraining':False,'authorization':'RESEARCH_ONLY'}
    (out/'report.json').write_text(json.dumps(report,indent=2));return report

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('paste',type=Path);p.add_argument('--reference',required=True,type=Path);p.add_argument('--date',required=True);p.add_argument('--root',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args();print(run(a.paste,a.reference,a.date,a.root,a.output))

