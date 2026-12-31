"""Own-price Active evaluation of five new outcomes; no forecast generation."""
import csv,json,math,hashlib
from pathlib import Path
import numpy as np
from scripts.research.ncaafb_five_final_increment import check,clock,implied

def binary(p,y):
    check(math.isfinite(p) and 0<p<1,'invalid probability')
    return dict(brier=(p-y)**2,log_loss=-math.log(p if y else 1-p))
def score(r,quotes,final,receipt):
    check(r['release']==receipt['version']=='NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220' and r['production']=='NO','release')
    check(clock(receipt['sealed'])<clock(r['start_utc']),'seal after start')
    ml=[x for x in quotes if x['event_id']==r['event_id'] and x['market']=='Moneyline']
    sp=[x for x in quotes if x['event_id']==r['event_id'] and x['market']=='Spread']
    for pair in [ml,sp]:
        check(len(pair)==2 and {x['side'] for x in pair}=={'Away','Home'},'quote pair')
        for q in pair:
            check(q['start_utc']==r['start_utc'] and q['snapshot_as_of_utc']=='2026-12-20T13:45:26+00:00','quote identity/time')
            check(clock(q['snapshot_as_of_utc'])<=clock(q['received_utc'])<=clock(receipt['frozen'])<=clock(receipt['sealed']),'quote chronology')
    away=next(x for x in ml if x['side']=='Away');home=next(x for x in ml if x['side']=='Home')
    book=implied(away['odds_american'])/(implied(away['odds_american'])+implied(home['odds_american']))
    check(abs(book-float(r['book_win']))<1e-12,'market anchor')
    a,h=[next(x for x in sp if x['side']==side) for side in ['Away','Home']]
    check(float(a['line'])==-float(h['line']) and -float(a['line'])==float(r['book_margin']),'margin anchor')
    margin=final['away']-final['home'];check(margin!=0,'tied final')
    out=dict(espn_id=r['espn_id'])
    for name in ['r1','strength','active','book']:
        p=float(r[name+'_win']);m=float(r[name+'_margin']);check(math.isfinite(m),'invalid margin')
        out.update({name+'_'+k:v for k,v in binary(p,int(margin>0)).items()})
        out[name+'_absolute_margin_error']=abs(m-margin)
    return out
def summarize(rows):
    result={name:{metric:float(np.mean([r[name+'_'+metric] for r in rows])) for metric in ['brier','log_loss','absolute_margin_error']} for name in ['r1','strength','active','book']}
    differences=[]
    for ref in ['r1','strength','book']:
        for metric in ['brier','log_loss','absolute_margin_error']:
            d=np.array([r['active_'+metric]-r[ref+'_'+metric] for r in rows])
            means=np.random.default_rng(20261231).choice(d,(10000,len(d))).mean(axis=1)
            differences.append(dict(reference=ref,metric=metric,active_minus_reference=float(d.mean()),nominal_95=np.quantile(means,[.025,.975]).tolist()))
    return dict(n=len(rows),models=result,differences=differences)
def main():
    p=Path('a1raw');b={n:(p/n).read_bytes() for n in ['receipt.json','forward.csv','quote_evidence.csv']}
    hashes={n:hashlib.sha256(v).hexdigest() for n,v in b.items()}
    check(hashes['receipt.json']=='9965e0480e0686632fc46a49f397ba96372d6c58c06bea2f7dc610139bf4ab17','receipt pin');rec=json.loads(b['receipt.json'])
    for n in ['forward.csv','quote_evidence.csv']:check(hashes[n]==rec['files'][n],n+' pin')
    f=list(csv.DictReader(b['forward.csv'].decode('utf-8-sig').splitlines()));q=list(csv.DictReader(b['quote_evidence.csv'].decode('utf-8-sig').splitlines()))
    check(len(f)==31 and len({r['espn_id'] for r in f})==31,'active population')
    prior_b=Path('m_prior10.json').read_bytes();check(hashlib.sha256(prior_b).hexdigest()=='61fd9eb724a3de72350ecd5221b1363570ac833d8729230bab8e093a9db94738','old score pin');prior=json.loads(prior_b);old=prior['active_scores']
    newdata=json.loads(Path('docs/research/ncaafb/evidence/five_final_increment_20261231_0000.json').read_text())
    pf=list(csv.DictReader(Path('r23raw/forward.csv').read_text(encoding='utf-8-sig').splitlines()))
    new=[]
    for final in newdata['new_finals']:
        r=next(x for x in f if x['espn_id']==final['espn_id']);pr=next(x for x in pf if x['espn_id']==final['espn_id'])
        check(all(r[k]==pr[k] for k in ['event_id','espn_id','away_id','home_id','start_utc']),'frozen crosswalk')
        check(not any(x['espn_id']==r['espn_id'] for x in old),'duplicate admission')
        new.append(score(r,q,final,rec))
    check(len(old)==10 and len(new)==5,'increment counts');combined=old+new
    check(combined[:10]==old,'old score mutation')
    out=dict(night='2026-12-30',slot='01:00 December31',hashes=hashes,feature_cutoff=rec['feature_cutoff'],frozen=rec['frozen'],sealed=rec['sealed'],quote='2026-12-20T13:45:26+00:00',new_scores=new,active_scores=combined,increment_summary=summarize(new),combined_summary=summarize(combined),old_scores_reused=10,old_probabilities_rescored=0,source_observed=newdata['observed'],physical_games=15,active_forward_games=31,quote_rows=len(q),new_ml_sides_verified=10,new_spread_sides_verified=10,bootstrap=dict(draws=10000,seed=20261231,unit='game',limitations='Pointwise descriptive intervals; no interim, multiplicity, dependence or parameter adjustment'),evidence_class='Retrospective recorded-lock diagnostic; independent possession unverified')
    Path('docs/research/ncaafb/evidence/active_increment_20261231_0100.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out['combined_summary'],indent=2));print('NEW',json.dumps(out['increment_summary']['models']))
if __name__=='__main__':main()
