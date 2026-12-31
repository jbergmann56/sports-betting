"""Validate and score only five new frozen-contract outcomes; reuse saved old scores."""
import csv,json,math,hashlib
from pathlib import Path
from datetime import datetime
from decimal import Decimal
from collections import Counter
import numpy as np

IDS={'401874417','401874418','401874419','401874420','401874422'}
def check(v,m):
    if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def clock(s):return datetime.fromisoformat(s.replace('Z','+00:00'))
def outcome(m,line,a,h):
    x=Decimal(a)-Decimal(h) if m=='Moneyline' else Decimal(a)-Decimal(h)+Decimal(line) if m=='Spread' else Decimal(a)+Decimal(h)-Decimal(line)
    return 0 if x>0 else 1 if x==0 else 2
def vector(r,p):
    v=[float(r[p+'_p_'+s]) for s in ['win','push','loss']]
    check(all(math.isfinite(x) and 0<=x<=1 for x in v) and abs(sum(v)-1)<1e-10 and v[0]>0 and v[2]>0,'invalid vector');return v
def implied(o):
    a=float(o);check(math.isfinite(a) and abs(a)>=100,'invalid price')
    return 100/(100+a) if a>0 else -a/(100-a)
def score_game(game,a,h,seal):
    check(len(game)==6,'six sides');out=[]
    for m in ['Moneyline','Spread','Total']:
        pair=[r for r in game if r['market']==m];s='Over' if m=='Total' else 'Away';other='Under' if m=='Total' else 'Home'
        check(len(pair)==2 and {r['side'] for r in pair}=={s,other},'market sides')
        r=next(r for r in pair if r['side']==s);o=next(r for r in pair if r['side']==other)
        for x in pair:
            check(x['candidate']=='NCAAFB_P7_JOINT_TILT_20261219_V1' and x['model_version']=='NCAAFB_JOINT_ANALOG_P6_20261219_V1' and x['production']=='NO','release identity')
            check(x['quote_as_of_utc']=='2026-12-20T03:41:49+00:00','original quote')
            times=[clock(x[k]) for k in ['feature_cutoff','quote_as_of_utc','received_utc','score_utc','candidate_score_utc']]+[clock(seal),clock(x['start_utc'])]
            check(times==sorted(times) and times[-2]<times[-1],'forecast chronology')
        if m=='Spread':check(Decimal(r['line'])==-Decimal(o['line']),'spread symmetry')
        if m=='Total':check(Decimal(r['line'])==Decimal(o['line']),'total symmetry')
        k=outcome(m,r['line'],a,h);row=dict(espn_id=r['espn_id'],market=m,outcome=['WIN','PUSH','LOSS'][k])
        for name,prefix in [('P6','raw'),('P7','cal')]:
            v,w=vector(r,prefix),vector(o,prefix)
            check(max(abs(v[0]-w[2]),abs(v[1]-w[1]),abs(v[2]-w[0]))<1e-10,'opposite vector')
            check(v[k]>0,'observed support')
            row[name+'_half_brier3']=.5*sum((p-int(j==k))**2 for j,p in enumerate(v));row[name+'_log3']=-math.log(v[k])
            if k!=1:
                p=v[0]/(1-v[1]);y=int(k==0)
                row[name+'_brier']=(p-y)**2;row[name+'_log_loss']=-math.log(p if y else 1-p)
        if k!=1:
            q=implied(r['odds'])/(implied(r['odds'])+implied(o['odds']));y=int(k==0)
            row['market_brier']=(q-y)**2;row['market_log_loss']=-math.log(q if y else 1-q)
        out.append(row)
    return out
def summarize(rows):
    out=[]
    for m in ['Moneyline','Spread','Total']:
        rr=[r for r in rows if r['market']==m and r['outcome']!='PUSH']
        for metric in ['brier','log_loss']:
            x=dict(market=m,metric=metric,n=len(rr),pushes=sum(r['market']==m and r['outcome']=='PUSH' for r in rows))
            for name in ['P6','P7','market']:x['market_reference' if name=='market' else name]=float(np.mean([r[name+'_'+metric] for r in rr]))
            for ref in ['P6','market']:
                d=np.array([r['P7_'+metric]-r[ref+'_'+metric] for r in rr]);samples=np.random.default_rng(20261231).choice(d,(10000,len(d))).mean(axis=1)
                x['P7_minus_'+ref]=float(d.mean());x['P7_minus_'+ref+'_95']=np.quantile(samples,[.025,.975]).tolist()
            out.append(x)
    return out
def main():
    p=Path('r23raw');b={n:(p/n).read_bytes() for n in ['forward.csv','lock.json','run_receipt.json','sources.json','espn_bowls.json']}
    check(sha(b['lock.json'])=='c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b','lock pin')
    lock=json.loads(b['lock.json']);rec=json.loads(b['run_receipt.json']);src=json.loads(b['sources.json'])
    check(sha(b['forward.csv'])==lock['hashes']['forward.csv'],'forward pin')
    check(sha(b['sources.json'])==rec['files']['sources.json'],'manifest pin')
    check(sha(b['espn_bowls.json'])==rec['files']['espn_bowls.json']==src['espn_bowls.json']['sha256'],'body pin')
    prior_b=Path('m_prior10.json').read_bytes();check(sha(prior_b)=='61fd9eb724a3de72350ecd5221b1363570ac833d8729230bab8e093a9db94738','prior score pin')
    prior=json.loads(prior_b);old=prior['canonical_scores'];check(len(old)==30 and len({r['espn_id'] for r in old})==10,'prior count')
    f=list(csv.DictReader(b['forward.csv'].decode('utf-8-sig').splitlines()));events=json.loads(b['espn_bowls.json'])['events']
    check(len(events)==len({e['id'] for e in events}),'duplicate event');byid={e['id']:e for e in events}
    check(not(IDS & {r['espn_id'] for r in old}),'duplicate admission')
    new=[];finals=[];observed=src['espn_bowls.json']['observed']
    for eid in sorted(IDS):
        game=[r for r in f if r['espn_id']==eid];r=game[0];e=byid[eid]
        check(clock(e['date'])==clock(r['start_utc']),'changed start')
        st=e['status']['type'];check(st['completed'] and st['state']=='post' and st['name'] in ['STATUS_FINAL','STATUS_FINAL_OVERTIME'],'final state')
        cc=e['competitions'];check(len(cc)==1,'competition ambiguity');s={c['homeAway']:c for c in cc[0]['competitors']}
        check(set(s)=={'away','home'} and all(str(s[k]['team']['id'])==r[k+'_id'] for k in s),'participants')
        check(clock(lock['sealed'])<clock(r['start_utc'])<clock(observed)<=clock(rec['score_utc']),'observation order')
        ss=[str(s[k]['score']) for k in ['away','home']];check(all(x.isdigit() for x in ss),'score validity');a,h=map(int,ss);check(a!=h,'tied final')
        finals.append(dict(espn_id=eid,matchup=r['matchup'],away=a,home=h,start_utc=r['start_utc']))
        new+=score_game(game,a,h,lock['sealed'])
    combined=old+new;check(combined[:30]==old,'old score mutation')
    ds=[dict(d,state='FINAL',**{k:next(x for x in finals if x['espn_id']==d['espn_id'])[k] for k in ['away','home']}) if d['espn_id'] in IDS else d for d in prior['dispositions']]
    result=dict(night='2026-12-30',slot='00:00 December31',source_hashes={n:sha(v) for n,v in b.items()},prior_score_sha256=sha(prior_b),observed=observed,new_finals=finals,new_canonical_scores=new,canonical_scores=combined,dispositions=ds,coverage=dict(Counter(d['state'] for d in ds)),increment_summary=summarize(new),combined_summary=summarize(combined),old_probabilities_rescored=0,prior_records_reused=30,new_records=15,new_sides=30,bootstrap=dict(replicates=10000,seed=20261231,unit='game within market; descriptive pointwise, no interim/multiplicity adjustment'),active_status='prior n10 unchanged; five-game Active increment not evaluated',evidence_class='Recorded-lock retrospective diagnostic, independent pregame possession unverified')
    Path('docs/research/ncaafb/evidence/five_final_increment_20261231_0000.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ['coverage','increment_summary','combined_summary']},indent=2))
if __name__=='__main__':main()
