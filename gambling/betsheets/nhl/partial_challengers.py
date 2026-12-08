"""Partial Week 8 / V15 replay from pinned V11 source, no fabricated quotes."""
import csv
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

STRUCT='3f7e8aa3eb32685eab33231ef3293c2c020a08c40b8a7afa1d91ef2b3ef8c01e'
SCORE='efe1f509b2a5f69f5baffffb8550348a67d5aaf571356993e9df7a3096ed8263'
W8='Week 8 Structural'
V15='V15 Conditional Count'


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def prepare(board, blocked, date):
    """Preserve exact offered prices; absent markets stay null, never substitutes."""
    by={}
    for r in blocked:
        if r['model']=='Day-0 Champion' and r['scoring_status']=='BLOCKED_INCOMPLETE_GAME_MARKETS':
            by.setdefault(r['game'],[]).append(r)
    result=[]
    for game,rows in by.items():
        a,h=game.split(' @ ')
        ml,pl,ou=([r for r in rows if r['market']==m] for m in ('ML','PL','OU'))
        if not all(len(x)==2 for x in (ml,pl,ou)): raise ValueError('partial slot coverage')
        g=dict(game_id=f'NHL:{date}:{a}@{h}',event_id=f'NHL:{date}:{a}@{h}',away=a,home=h,start_utc=rows[0]['start_utc'],start_ct=rows[0]['tip_ct'],source=rows[0]['quote_source'],event_last_modified_utc=None)
        for i,side in enumerate(('away','home')):
            g['quote_'+side]=dict(ml_price=ml[i]['american_odds'],pl_line=pl[i]['line'],pl_price=pl[i]['american_odds'],total_line=ou[i]['line'],total_price=ou[i]['american_odds'])
        result.append(g)
    return sorted(result,key=lambda g:(g['start_utc'],g['game_id']))


def worker(root, board_path, results, output, date):
    """Execute hash-pinned feature reconstruction, then original eligible track logic.

    Only quote eligibility and empty-track guards are changed in memory. The
    frozen source on disk, fit/reconstruction code and model parameters are untouched.
    """
    root=Path(root).resolve(); output=Path(output).resolve()
    st=root/'pipeline/structural.py'; sc=root/'pipeline/score.py'
    if sha(st)!=STRUCT or sha(sc)!=SCORE: raise ValueError('frozen source mismatch')
    os.environ.update(NHL_OUTPUT=str(output),NHL_DATE=date,NHL_BOARD=str(Path(board_path).resolve()),NHL_RESULTS=str(Path(results).resolve()))
    s=st.read_text(); old='ml_eligible=1,pl_eligible=1,over_roi_eligible=1,under_roi_eligible=1)'
    new='ml_eligible=int(qA["ml_price"] is not None and qH["ml_price"] is not None and qA["total_line"] is not None and qA["total_line"]==qH["total_line"]),pl_eligible=int(qA["pl_price"] is not None and qH["pl_price"] is not None and qA["pl_line"] is not None and qH["pl_line"]==-qA["pl_line"] and qA["total_line"] is not None and qA["total_line"]==qH["total_line"]),over_roi_eligible=int(qA["total_price"] is not None and qH["total_price"] is not None and qA["total_line"] is not None and qA["total_line"]==qH["total_line"]),under_roi_eligible=int(qA["total_price"] is not None and qH["total_price"] is not None and qA["total_line"] is not None and qA["total_line"]==qH["total_line"]))'
    guard='    h=seg.track_frame(current,track)'; marker='# Invoke exact frozen SegmentChampion'
    if s.count(old)!=1 or s.count(guard)!=1 or s.count(marker)!=1: raise ValueError('unexpected structural layout')
    s=s.replace(old,new).replace(guard,guard+'\n    if h.empty: continue')
    # Coerce unavailable numeric quote fields to NaN; eligible tracks only see real values.
    s=s.replace(marker,'for c in ("ml_away","ml_home","pl_away","pl_price_away","pl_price_home","total_line","over_price","under_price"):\n    current[c]=pd.to_numeric(current[c],errors="raise")\n'+marker)
    # No eligible Week 8 rows is valid (e.g. missing totals line).
    s=s.replace('    cols=list(all_rows[0]);','    cols=list(all_rows[0]) if all_rows else ["matchup"];')
    ns={'__file__':str(st),'__name__':'__main__'}
    exec(compile(s,str(st),'exec'),ns)
    # V15 uses only paired totals and the pregame feature rows; reuse its exact frozen code slice.
    board=json.loads(Path(board_path).read_text())
    B=[g for g in board if g['quote_away']['total_line'] is not None and g['quote_away']['total_line']==g['quote_home']['total_line'] and all(g['quote_'+k]['total_price'] is not None for k in ('away','home'))]
    if not B:return
    v=sc.read_text(); start='now=rd(BASE/\'pregame_features.csv\')';end='# Exact one-sided comparison by quote.'
    if v.count(start)!=1 or v.count(end)!=1:raise ValueError('unexpected V15 source layout')
    prefix=v[v.index('def rd('):v.index('spec=importlib.util.spec_from_file_location')]
    segment=v[v.index(start):v.index(end)].replace('assert len(now)==N','assert len(now)>=N')
    for g in B:g.setdefault('start_ct','')
    import math,joblib,numpy as np
    from scipy.stats import poisson
    exec(compile(prefix+segment,str(sc),'exec'),dict(BASE=output,CODE=root/'models',DATE=date,SOURCE='Partial pasted research',B=B,N=len(B),csv=csv,math=math,np=np,joblib=joblib,poisson=poisson))


def recover(root, board, blocked, date, results, output, env):
    partial=prepare(board,blocked,date)
    if not partial:return []
    output=Path(output).resolve();output.mkdir(exist_ok=False)
    b=output/'board.json';b.write_text(json.dumps(partial,indent=2))
    subprocess.run([sys.executable,str(Path(__file__).resolve()),'--worker',str(root),str(b),str(results),str(output),date],env=env,check=True)
    def read(name):
        p=output/name
        if not p.exists():return []
        with p.open(newline='') as f:return list(csv.DictReader(f))
    def key(game,m,s,l,o):return game,m,s,None if l in ('',None) else float(l),int(o)
    week={key(r['matchup'],r['family'],f"{r['selection']} {float(r['handicap']):+g}" if r['family']=='PL' else r['selection'],r['handicap'],r['american_odds']):r for r in read('week8_all.csv') if r.get('model')=='Legacy SegmentChampion (research)'}
    v15={key(r['game'],'OU',r['selection'],r['line'],r['american_odds']):r for r in read('v15_all.csv')}
    recovered=[]
    for r in blocked:
        if r['scoring_status']!='BLOCKED_INCOMPLETE_GAME_MARKETS' or r['american_odds'] is None:continue
        if r['model'] not in (W8,V15):continue
        k=key(r['game'],r['market'],r['selection'],r['line'],r['american_odds'])
        if r['model']==W8 and k in week:
            e=week[k]; ev=float(e['ev']);z=dict(role='RESEARCH_CHALLENGER',tier='Lean' if ev>0 else 'Pass',internal_ev=ev,p_win=float(e['probability_win']),p_push=float(e['probability_push']),full_kelly_diagnostic=float(e['full_kelly_diagnostic']),forecast_version=e['model'],scoring_status='WEEK8_PARTIAL_MARKET_RESEARCH')
        elif r['model']==V15 and k in v15:
            e=v15[k];z=dict(role='FROZEN_RESEARCH_CHALLENGER',tier=e['tier'],internal_ev=float(e['model_ev']),p_win=float(e['model_p_win']),p_push=float(e['model_p_push']),full_kelly_diagnostic=float(e['full_kelly_diagnostic']),forecast_version=e['model_version'],scoring_status='V15_PARTIAL_MARKET_RESEARCH_PARITY_UNVERIFIED')
        else:continue
        recovered.append((r,dict(r,**z)))
    return recovered

if __name__=='__main__':
    if len(sys.argv)!=7 or sys.argv[1]!='--worker':raise SystemExit('internal worker only')
    worker(*sys.argv[2:])
