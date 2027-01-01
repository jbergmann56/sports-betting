"""Validate seven new frozen contracts; retain all 45 saved prior scores unchanged."""
import csv,json,hashlib
from pathlib import Path
from collections import Counter
import numpy as np
from scripts.research.ncaafb_five_final_increment import score_game,check,clock

IDS={'401874423','401874424','401874425','401874426','401874427','401874428','401915453'}
P=Path('docs/research/ncaafb/evidence')
def sha(b):return hashlib.sha256(b).hexdigest()
def inputs():
    prior_b=(P/'five_final_increment_20261231_0000.json').read_bytes();cw_b=(P/'dec31_source_crosswalk_20261231_2300.json').read_bytes()
    check(sha(prior_b)=='49c78d177c8fbe95c925365fa5f059e6422c8983c1544935443a20a1bf38fa91','prior score pin')
    check(sha(cw_b)=='521278ef9e4222cf90b0da668979c2f8b2a2d53714999fe612a7e9d8c757a02b','source crosswalk pin')
    lock_b=Path('r23raw/lock.json').read_bytes();f_b=Path('r23raw/forward.csv').read_bytes()
    check(sha(lock_b)=='c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b','lock pin')
    lock=json.loads(lock_b);check(sha(f_b)==lock['hashes']['forward.csv'],'forward pin')
    cw=json.loads(cw_b);check({r['espn_id'] for r in cw['new_candidates']}==IDS,'candidate set')
    root=Path('n31_review_recovery');b={n:(root/n).read_bytes() for n in ['run_receipt.json','sources.json','espn_bowls.json']}
    check(all(sha(v)==cw['original_hashes'][n]['sha256'] for n,v in b.items()),'new source pin')
    return list(csv.DictReader(f_b.decode('utf-8-sig').splitlines())),lock,json.loads(prior_b),json.loads(b['espn_bowls.json']),cw,json.loads(b['run_receipt.json'])

def build(forward,lock,prior,body,cw,receipt):
    old=prior['canonical_scores'];check(len(old)==45 and len({r['espn_id'] for r in old})==15,'prior population')
    check(not(IDS & {r['espn_id'] for r in old}),'duplicate admission')
    events={e['id']:e for e in body['events']};check(len(events)==len(body['events']),'duplicate source event')
    new=[];finals=[]
    for eid in sorted(IDS):
        game=[r for r in forward if r['espn_id']==eid];check(len(game)==6,'six original sides');f=game[0];e=events[eid]
        check(all(all(r[k]==f[k] for k in ['away_id','home_id','start_utc']) for r in game),'inconsistent identity')
        check(clock(e['date'])==clock(f['start_utc']),'start mismatch')
        st=e['status']['type'];check(st['completed'] and st['state']=='post' and st['name'] in ['STATUS_FINAL','STATUS_FINAL_OVERTIME'],'incomplete final')
        check(len(e['competitions'])==1,'competition ambiguity');s={c['homeAway']:c for c in e['competitions'][0]['competitors']}
        check(set(s)=={'away','home'} and all(str(s[k]['team']['id'])==f[k+'_id'] for k in s),'participant mismatch')
        check(clock(lock['sealed'])<clock(f['start_utc'])<clock(cw['observed'])<=clock(receipt['score_utc']),'observation order')
        ss=[str(s[k]['score']) for k in ['away','home']];check(all(x.isdigit() for x in ss),'invalid score');a,h=map(int,ss);check(a!=h,'tied final')
        declared=next(r for r in cw['new_candidates'] if r['espn_id']==eid);check((a,h)==(declared['away'],declared['home']),'source score conflict')
        new.extend(score_game(game,a,h,lock['sealed']));finals.append(dict(espn_id=eid,matchup=f['matchup'],away=a,home=h,start_utc=f['start_utc']))
    check(len(new)==21,'new market records');combined=old+new
    check(len({(r['espn_id'],r['market']) for r in combined})==66,'duplicate canonical record')
    check(combined[:45]==old,'prior score mutation')
    ds=[dict(d,state='FINAL',**{k:next(r for r in finals if r['espn_id']==d['espn_id'])[k] for k in ['away','home']}) if d['espn_id'] in IDS else d for d in prior['dispositions']]
    return dict(new_finals=finals,new_canonical_scores=new,canonical_scores=combined,dispositions=ds,coverage=dict(Counter(d['state'] for d in ds)),new_records=21,new_sides=42,prior_records_reused=45,old_probabilities_rescored=0)

def summarize(rows):
    result=[]
    for market in ['Moneyline','Spread','Total']:
        allrows=[r for r in rows if r['market']==market];rr=[r for r in allrows if r['outcome']!='PUSH']
        for metric in ['brier','log_loss']:
            x=dict(market=market,metric=metric,n=len(rr),pushes=len(allrows)-len(rr))
            for model in ['P6','P7','market']:x['market_reference' if model=='market' else model]=float(np.mean([r[model+'_'+metric] for r in rr]))
            for ref in ['P6','market']:
                diff=np.array([r['P7_'+metric]-r[ref+'_'+metric] for r in rr]);draw=np.random.default_rng(20270101).choice(diff,(10000,len(diff))).mean(axis=1)
                x['P7_minus_'+ref]=float(diff.mean());x['P7_minus_'+ref+'_95']=np.quantile(draw,[.025,.975]).tolist()
            result.append(x)
    return result

if __name__=='__main__':
    args=inputs();r=build(*args);r.update(night='2026-12-31',slot='00:00 January1',observed=args[4]['observed'],increment_summary=summarize(r['new_canonical_scores']),combined_summary=summarize(r['canonical_scores']),bootstrap=dict(replicates=10000,seed=20270101,unit='game within market, pointwise descriptive; no multiplicity/interim correction'),evidence_class='recorded-lock retrospective; independent pregame possession unverified',active_status='separate prior15 scores unchanged; own-price seven-game increment next')
    r['P7_brier_change_vs_prior15']={s['market']:s['P7']-next(p['P7'] for p in args[2]['combined_summary'] if p['market']==s['market'] and p['metric']=='brier') for s in r['combined_summary'] if s['metric']=='brier'}
    names={'prior15':'docs/research/ncaafb/evidence/five_final_increment_20261231_0000.json','source_crosswalk':'docs/research/ncaafb/evidence/dec31_source_crosswalk_20261231_2300.json','forward':'r23raw/forward.csv','lock':'r23raw/lock.json','source_body':'n31_review_recovery/espn_bowls.json','source_receipt':'n31_review_recovery/run_receipt.json'}
    r['input_hashes']={k:sha(Path(v).read_bytes()) for k,v in names.items()}
    (P/'seven_final_increment_20270101_0000.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({k:r[k] for k in ['coverage','combined_summary','P7_brier_change_vs_prior15']},indent=2))
