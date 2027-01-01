"""Seven new own-price Active evaluations; preserve prior15 recorded scores."""
import csv,json,hashlib
from pathlib import Path
import numpy as np
from scripts.research.ncaafb_active_increment import score
from scripts.research.ncaafb_five_final_increment import check,clock
from scripts.research.ncaafb_seven_final_increment import IDS

E=Path('docs/research/ncaafb/evidence')
def sha(b):return hashlib.sha256(b).hexdigest()
def inputs():
    paths={'receipt.json':'a1raw/receipt.json','forward.csv':'a1raw/forward.csv','quote_evidence.csv':'a1raw/quote_evidence.csv',
           'p7_forward':'r23raw/forward.csv','prior15':str(E/'active_increment_20261231_0100.json'),'new_finals':str(E/'seven_final_increment_20270101_0000.json')}
    b={k:Path(p).read_bytes() for k,p in paths.items()};h={k:sha(v) for k,v in b.items()}
    check(h['receipt.json']=='9965e0480e0686632fc46a49f397ba96372d6c58c06bea2f7dc610139bf4ab17','receipt pin');rec=json.loads(b['receipt.json'])
    for n in ['forward.csv','quote_evidence.csv']:check(h[n]==rec['files'][n],n+' pin')
    check(h['p7_forward']=='4b8bf279c2e85e02ceea1aa51446713b9fbc862c5d50c75f98c8eafdd9b8b9c9','p7 forward pin')
    check(h['prior15']=='d3b3479fb41d27f09c7495b103bcac11f44646b18edd431669bd4492dba86143','prior score pin')
    check(h['new_finals']=='f881e90aced600927e67d0dd65f5bf7c414af163ad685603512a9ae7719b0ce4','new final evidence pin')
    parse=lambda k:list(csv.DictReader(b[k].decode('utf-8-sig').splitlines()))
    return parse('forward.csv'),parse('quote_evidence.csv'),rec,json.loads(b['prior15']),json.loads(b['new_finals']),parse('p7_forward'),h

def build(f,q,rec,prior,finals,pf,hashes):
    check(len(f)==31 and len({r['espn_id'] for r in f})==31,'active population')
    old=prior['active_scores'];check(len(old)==15 and len({r['espn_id'] for r in old})==15,'prior population')
    newfinals=finals['new_finals'];check(len(newfinals)==7 and {r['espn_id'] for r in newfinals}==IDS,'new ID set')
    check(not IDS & {r['espn_id'] for r in old},'duplicate admission');new=[]
    for final in newfinals:
        r=next(x for x in f if x['espn_id']==final['espn_id']);p7=[x for x in pf if x['espn_id']==final['espn_id']]
        check(all(all(r[k]==p[k] for k in ['event_id','espn_id','away_id','home_id','start_utc']) for p in p7) and len(p7)==6,'frozen identity crosswalk')
        check(r['start_utc']==final['start_utc'],'final start mismatch')
        check(clock(rec['feature_cutoff'])<=clock(rec['frozen'])<=clock(rec['sealed'])<clock(r['start_utc'])<clock(finals['observed']),'feature/freeze/observation order')
        new.append(score(r,q,final,rec))
    combined=old+new;check(combined[:15]==old and len({r['espn_id'] for r in combined})==22,'prior scores changed or duplicate')
    return dict(new_scores=new,active_scores=combined,old_scores_reused=15,old_probabilities_rescored=0,new_games=7,physical_games=22,
                active_forward_games=31,coverage=dict(final=22,pending=8,quarantined=1),new_ml_sides_verified=14,new_spread_sides_verified=14,
                source_observed=finals['observed'],feature_cutoff=rec['feature_cutoff'],frozen=rec['frozen'],sealed=rec['sealed'],
                quote='2026-12-20T13:45:26+00:00',hashes=hashes)

def summarize(rows):
    models={name:{metric:float(np.mean([r[name+'_'+metric] for r in rows])) for metric in ['brier','log_loss','absolute_margin_error']} for name in ['r1','strength','active','book']}
    diffs=[]
    for ref in ['r1','strength','book']:
        for metric in ['brier','log_loss','absolute_margin_error']:
            d=np.array([r['active_'+metric]-r[ref+'_'+metric] for r in rows]);draws=np.random.default_rng(20270101).choice(d,(10000,len(d))).mean(axis=1)
            diffs.append(dict(reference=ref,metric=metric,active_minus_reference=float(d.mean()),nominal_95=np.quantile(draws,[.025,.975]).tolist()))
    return dict(n=len(rows),models=models,differences=diffs)

if __name__=='__main__':
    args=inputs();r=build(*args);r.update(night='2026-12-31',slot='01:00 January1',increment_summary=summarize(r['new_scores']),combined_summary=summarize(r['active_scores']),bootstrap=dict(draws=10000,seed=20270101,unit='paired game',limitations='pointwise descriptive; no interim/multiplicity/dependence/parameter correction'),evidence_class='retrospective recorded-lock; independent pregame possession unverified')
    r['change_vs_prior15']={k:v-args[3]['combined_summary']['models']['active'][k] for k,v in r['combined_summary']['models']['active'].items()}
    (E/'active_seven_increment_20270101_0100.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({k:r[k] for k in ['coverage','combined_summary','change_vs_prior15']},indent=2))
