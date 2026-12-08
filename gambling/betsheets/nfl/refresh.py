"""Refresh NFL history/reference from explicit, independently reviewed weekly observations.
No retrieval, invented receipt timestamps, changes to archived scores or production authority.
"""
import argparse,csv,hashlib,json
from pathlib import Path
from datetime import date,datetime

def read(p):
    with Path(p).open(newline='',encoding='utf-8') as f:
        r=csv.DictReader(f);return r.fieldnames,list(r)

def write(p,fields,rows):
    with Path(p).open('x',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

def index(rows):
    d={r['game_id']:r for r in rows}
    if len(d)!=len(rows) or '' in d:raise ValueError('duplicate or blank game id')
    return d

def scores(r):
    a,h=r['away_score'],r['home_score']
    if not a and not h:return None
    if not a or not h:raise ValueError('partial final score')
    x,y=float(a),float(h)
    if not (0<=x and 0<=y and x.is_integer() and y.is_integer()):raise ValueError('invalid final score')
    return int(x),int(y)

def refresh(history,reference,observations,season,asof):
    hi=index([r for r in history if r['season']==str(season) and r['game_type']=='REG']);ri=index(reference);oi=index(observations)
    changes=[];weeks=sorted({int(r['week']) for r in observations});asof=date.fromisoformat(asof)
    if not weeks:raise ValueError('empty observations')
    for w in weeks:
        if {k for k,r in oi.items() if int(r['week'])==w}!={k for k,r in hi.items() if int(r['week'])==w}:raise ValueError(f'Incomplete or unknown weekly schedule: {w}')
    for k,o in oi.items():
        h=hi[k];w=int(o['week']);old=ri.get(k);day=date.fromisoformat(o['gameday']);obs=date.fromisoformat(o['observed_date']);datetime.strptime(o['gametime_et'],'%H:%M')
        if obs>asof or not o['source_url'].startswith('https://www.nfl.com/') or k!=f"{season}_{w:02}_{h['away_team']}_{h['home_team']}":raise ValueError('invalid observation identity/source/date')
        s=scores(o);prev=scores(h);oldfinal=scores(old) if old else None
        if o['status'] not in ('FINAL','SCHEDULED') or (o['status']=='FINAL')!=(s is not None):raise ValueError('invalid observation status')
        if s is not None and (day>obs or not o['corroboration_url'].startswith('https://')):raise ValueError('unverified or future final')
        if (prev is not None and prev!=s) or (oldfinal is not None and oldfinal!=s):raise ValueError('existing final conflict: '+k)
        before={f:h[f] for f in ('gameday','gametime','away_score','home_score')}
        h.update(gameday=str(day),gametime=o['gametime_et'],weekday=day.strftime('%A'))
        if s is not None:
            a,b=s;h.update(away_score=str(a),home_score=str(b),result=str(b-a),total=str(a+b))
        r=dict(week=str(w),game_id=k,gameday=str(day),gametime_et=o['gametime_et'],away_score=o['away_score'],home_score=o['home_score'],kickoff_independently_verified='True',final_value_independently_verified=str(s is not None),source_url=o['source_url']);ri[k]=r
        after={f:h[f] for f in before}
        changes.append(dict(game_id=k,before=before,after=after,reference_added=old is None,final_added=prev is None and s is not None,observation_date=str(obs),raw_receipt_present=False))
    return history,sorted(ri.values(),key=lambda r:(int(r['week']),r['gameday'],r['gametime_et'],r['game_id'])),dict(weeks=weeks,observations=len(oi),finals_added=sum(r['final_added'] for r in changes),references_added=sum(r['reference_added'] for r in changes),schedule_changes=sum((r['before']['gameday'],r['before']['gametime'])!=(r['after']['gameday'],r['after']['gametime']) for r in changes),changes=changes,raw_receipts_added=0,production_authority=False,wagering_authorized=False)

def run(a):
    hf,h=read(a.history);rf,r=read(a.reference);_,o=read(a.observations)
    h,r,report=refresh(h,r,o,a.season,a.asof)
    a.output.mkdir(parents=True,exist_ok=False)
    write(a.output/'history.csv',hf,h);write(a.output/'reference.csv',rf,r)
    report['input_hashes']={k:hashlib.sha256(getattr(a,k).read_bytes()).hexdigest() for k in ('history','reference','observations')}
    report['output_hashes']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in a.output.glob('*.csv')}
    (a.output/'refresh_report.json').write_text(json.dumps(report,indent=2)+'\n')
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('history','reference','observations','output'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--season',type=int,required=True);p.add_argument('--asof',required=True)
    print(json.dumps({k:v for k,v in run(p.parse_args()).items() if k!='changes'},indent=2))
