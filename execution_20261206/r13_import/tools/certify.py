"""Independent contract coverage and arithmetic checks on a completed daily run."""
import csv,json,hashlib,math,sys
from collections import Counter
from pathlib import Path

def read(p):
    with open(p,newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def num(x):return None if x in ('',None) else float(x)
def key(r):return (r['tip'],r['matchup'],r['period'],r['market'],r['selection'],num(r['line']),num(r['odds']))
def certify(board,out):
    out=Path(out);receipt=json.loads((out/'run_receipt.json').read_text()); rows=read(out/'all.csv');positive=read(out/'positive.csv'); expected=set()
    for q in read(board):
        if q['date']!=receipt['date']:continue
        l=num(q['away_line']);t=num(q['total']);a=q['away'];h=q['home']
        for m,s,line,o in [('Spread',a,l,q['away_spread_odds']),('Spread',h,-l if l is not None else None,q['home_spread_odds']),('Moneyline',a,None,q['away_ml']),('Moneyline',h,None,q['home_ml']),('Total','Over',t,q['over_odds']),('Total','Under',t,q['under_odds'])]:expected.add((q['tip'],a+' @ '+h,q['period'],m,s,line,num(o)))
    actual={key(r) for r in rows}; assert actual==expected,'Contract coverage mismatch'
    assert len({(key(r),r['model_version']) for r in rows})==len(rows),'Duplicate model contract'
    assert all(r['production']=='NO' and not any(k.startswith('paper_') for k in r) for r in rows),'Authority or paper columns'
    positives={key(r) for r in rows if num(r['ev']) is not None and num(r['ev'])>0}
    assert positives=={key(r) for r in positive if 'matchup' in r} and len(positives)==sum('matchup' in r for r in positive),'Positive view mismatch'
    count=0;err=0
    for r in rows:
        p=num(r['p_win']);push=num(r['p_push']);ev=num(r['ev']);o=num(r['odds']);k=num(r['full_kelly']);cp=num(r['conditional_probability']);ce=num(r['conditional_ev'])
        if p is None and cp is None:assert ev is None and ce is None and k is None;continue
        b=o/100 if o>0 else -100/o
        if cp is not None:assert p is None and push is None and ev is None; p=cp;push=0;ev=ce
        assert 0<=p<=1 and 0<=push<=1 and p+push<=1+1e-12
        e=p*b-(1-p-push);kel=max(0,e/(b*(1-push))) if push<1 else 0
        err=max(err,abs(e-ev),abs(kel-k));count+=1
    assert err<1e-10,'Arithmetic mismatch'
    for name,h in receipt['outputs'].items():assert hashlib.sha256((out/name).read_bytes()).hexdigest()==h,'Output hash mismatch'
    return {'unique_contracts':len(actual),'priced_contracts':sum(k[-1] is not None for k in actual),'model_rows':len(rows),'positive_contracts':len(positives),'arithmetic_rows':count,'max_error':err,'period_rows':dict(Counter(r['period'] for r in rows)),'scope':'Offline research replay only'}
if __name__=='__main__':print(json.dumps(certify(*sys.argv[1:]),indent=2))
