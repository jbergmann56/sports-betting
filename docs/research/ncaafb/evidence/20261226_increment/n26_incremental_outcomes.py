"""Score only newly final games and aggregate previously stored score records."""
import sys,json,zipfile,math
from pathlib import Path
from collections import Counter
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'20261225_opening'))
from n25_forward_outcomes import check,sha,clock,rows,vector,binary,implied

def admit(r,e,observed,sealed):
 check(clock(r['start_utc'])==clock(e['date']),'changed start')
 c=e['competitions'];check(len(c)==1,'competition ambiguity');cc={x['homeAway']:x for x in c[0]['competitors']};check(set(cc)=={'away','home'},'side ambiguity')
 check(all(str(cc[k]['team']['id'])==r[k+'_id'] for k in cc),'participant mismatch')
 st=e['status']['type'];check(st['completed'] and st['state']=='post' and st['name'] in ['STATUS_FINAL','STATUS_FINAL_OVERTIME'],'final state')
 check(clock(sealed)<clock(r['start_utc'])<clock(observed),'final clock')
 scores=[str(cc[k]['score']) for k in ['away','home']];check(all(x.isdigit() for x in scores),'invalid score');a,h=map(int,scores);check(a!=h,'tie final')
 return {'espn_id':r['espn_id'],'matchup':r['matchup'],'start_utc':r['start_utc'],'state':'FINAL','away':a,'home':h}

def outcome(market,line,a,h):
 from decimal import Decimal
 v=Decimal(a)-Decimal(h) if market=='Moneyline' else Decimal(a)-Decimal(h)+Decimal(line) if market=='Spread' else Decimal(a)+Decimal(h)-Decimal(line)
 return 0 if v>0 else 1 if v==0 else 2

def boot(v):
 a=np.array(v);n=len(a);draw=np.random.default_rng(20261226).choice(a,(10000,n),replace=True).mean(axis=1)
 return np.quantile(draw,[.025,.975]).tolist()

def summarize(scores):
 out=[]
 for m in ['Moneyline','Spread','Total']:
  allrows=[r for r in scores if r['market']==m];dec=[r for r in allrows if r['outcome']!='PUSH']
  for metric,pop,models in [('brier',dec,['P6','P7','market']),('log_loss',dec,['P6','P7','market']),('half_brier3',allrows,['P6','P7']),('log3',allrows,['P6','P7'])]:
   if not pop:continue
   d={'market':m,'metric':metric,'n':len(pop),'pushes':len(allrows)-len(dec)}
   for model in models:d['market_reference' if model=='market' else model]=float(np.mean([x[model+'_'+metric] for x in pop]))
   v=[x['P7_'+metric]-x['P6_'+metric] for x in pop];d['P7_minus_P6']=float(np.mean(v));d['P7_minus_P6_interval']=boot(v)
   if 'market' in models:
    v=[x['P7_'+metric]-x['market_'+metric] for x in pop];d['P7_minus_market']=float(np.mean(v));d['P7_minus_market_interval']=boot(v)
   out.append(d)
 return out

def run(package,baseline,receipt,sources,body):
 pb=Path(package).read_bytes();bb=Path(baseline).read_bytes();rb=Path(receipt).read_bytes();sb=Path(sources).read_bytes();eb=Path(body).read_bytes()
 check(sha(pb)=='723d7bebefb36a530bff28aacda27a7eb09656ed65da8b26fcac863cd95173c5','package anchor');check(sha(bb)=='358fab9c7995cc1c471b9402a493d2139e138e05f0678ec94fb35baa76825cf6','baseline anchor')
 prior=json.loads(bb);rec=json.loads(rb);src=json.loads(sb);events=json.loads(eb)['events'];check(sha(sb)==rec['files']['sources.json'],'sources pin');check(sha(eb)==src['espn_bowls.json']['sha256']==rec['files']['espn_bowls.json'],'body pin');observed=src['espn_bowls.json']['observed'];check(clock(observed)==clock(rec['observed'])<=clock(rec['score_utc']),'observation order');check(len(events)==len({e['id'] for e in events}),'duplicate event')
 with zipfile.ZipFile(package) as z:
  lb=z.read('data/p7/lock.json');check(sha(lb)=='c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b','lock pin');lock=json.loads(lb);fb=z.read('data/p7/forward.csv');check(sha(fb)==lock['hashes']['forward.csv'],'forward pin');f=rows(fb)
  ar=json.loads(z.read('data/w8/receipt.json'));check(sha(z.read('data/w8/receipt.json'))=='9965e0480e0686632fc46a49f397ba96372d6c58c06bea2f7dc610139bf4ab17','active pin');ab=z.read('data/w8/forward.csv');check(sha(ab)==ar['files']['forward.csv'],'active forward pin');active=rows(ab)
 check(len(f)==204 and len({r['espn_id'] for r in f})==34,'frozen population');byid={e['id']:e for e in events};roster={r['espn_id']:r for r in f};new={}
 for d in prior['dispositions']:
  if d['state']!='PENDING':continue
  e=byid.get(d['espn_id'])
  if e and e['status']['type']['completed']:new[d['espn_id']]=admit(roster[d['espn_id']],e,observed,lock['sealed'])
 check(set(new)=={'401874415','401874416'},'unexpected increment; review before adoption');scores=[];arows=[]
 for eid,g in new.items():
  game=[r for r in f if r['espn_id']==eid];check(len(game)==6,'six sides')
  for m in ['Moneyline','Spread','Total']:
   pair=[r for r in game if r['market']==m];s1='Over' if m=='Total' else 'Away';s2='Under' if m=='Total' else 'Home';check(len(pair)==2 and {x['side'] for x in pair}=={s1,s2},'paired sides');r=next(x for x in pair if x['side']==s1);o=next(x for x in pair if x['side']==s2)
   for x in pair:check(clock(x['feature_cutoff'])<=clock(x['quote_as_of_utc'])<=clock(x['received_utc'])<=clock(x['score_utc'])<=clock(x['candidate_score_utc'])<=clock(lock['sealed']),'forecast chronology')
   if m=='Spread':check(float(r['line'])==-float(o['line']),'spread lines')
   if m=='Total':check(float(r['line'])==float(o['line']),'total lines')
   k=outcome(m,r['line'],g['away'],g['home']);row={'espn_id':eid,'market':m,'outcome':['WIN','PUSH','LOSS'][k]};v6,v7=vector(r,'raw'),vector(r,'cal');o6,o7=vector(o,'raw'),vector(o,'cal')
   for a,b in [(v6,o6),(v7,o7)]:check(max(abs(a[0]-b[2]),abs(a[1]-b[1]),abs(a[2]-b[0]))<1e-10,'opposite vector')
   for name,v in [('P6',v6),('P7',v7)]:row[name+'_half_brier3']=.5*sum((p-int(j==k))**2 for j,p in enumerate(v));check(v[k]>0,'observed support');row[name+'_log3']=-math.log(v[k])
   if k!=1:
    a,b=implied(r['odds']),implied(o['odds'])
    for name,p in [('P6',v6[0]/(1-v6[1])),('P7',v7[0]/(1-v7[1])),('market',a/(a+b))]:row.update({name+'_'+key:v for key,v in binary(p,int(k==0)).items()})
   scores.append(row)
  r=next(x for x in active if x['espn_id']==eid);check(all(r[k]==roster[eid][k] for k in ['event_id','away_id','home_id','start_utc']),'active identity');check(clock(ar['sealed'])<clock(r['start_utc']),'active chronology');margin=g['away']-g['home'];row={'espn_id':eid}
  for name in ['r1','strength','active','book']:row.update({name+'_'+key:v for key,v in binary(float(r[name+'_win']),int(margin>0)).items()});row[name+'_absolute_margin_error']=abs(float(r[name+'_margin'])-margin)
  arows.append(row)
 old=prior['canonical_scores'];check(not({x['espn_id'] for x in old}&set(new)),'duplicate admission');combined=old+scores;allactive=prior['active_scores']+arows
 active_summary={name:{m:float(np.mean([r[name+'_'+m] for r in allactive])) for m in ['brier','log_loss','absolute_margin_error']} for name in ['r1','strength','active','book']}
 ds=[new.get(d['espn_id'],d) for d in prior['dispositions']];counts=dict(Counter(d['state'] for d in ds))
 return {'night':'2026-12-26','source_hashes':{'baseline':sha(bb),'receipt':sha(rb),'sources':sha(sb),'body':sha(eb),'package':sha(pb)},'observed':observed,'source_url':src['espn_bowls.json']['url'],'new_finals':list(new.values()),'disposition_counts':counts,'dispositions':ds,'new_canonical_scores':scores,'new_active_scores':arows,'increment_summary':summarize(scores),'combined_summary':summarize(combined),'combined_active_summary':active_summary,'canonical_scores':combined,'active_scores':allactive,'prior_game_count':8,'new_game_count':2,'combined_game_count':10,'old_probabilities_rescored':0,'prior_score_records_reused':len(old),'bootstrap':{'draws':10000,'seed':20261226,'unit':'game within market','scope':'combined intervals resample stored scores, not forecasts'},'evidence_class':'Recorded-lock outcome diagnostic; independent pregame possession unestablished','limits':['Two new games only; three markets and Active overlap same physical games','No market three-category score without a push model','Pointwise intervals omit season, selection, multiplicity and parameter uncertainty','Quarantine retained and no model,policy,sizing,cash or import authority changed']}
if __name__=='__main__':
 r=run('n25_recovery/Sports-Betting/NCAAFB_Plan_B_Research_2026-12-21.zip','n26_prior_outcomes.json','n26_new_receipt.json','n26_new_sources.json','n26_new_bowls.json');Path('n26_increment_result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'counts':r['disposition_counts'],'new':r['new_finals'],'increment':[x for x in r['increment_summary'] if x['metric']=='brier'],'combined':[x for x in r['combined_summary'] if x['metric']=='brier'],'active':r['combined_active_summary']},indent=2))
