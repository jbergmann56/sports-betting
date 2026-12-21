"""Stored prediction-only diagnostic; no fitting, outcomes, eligibility or stakes."""
import argparse,csv,hashlib,json,math,statistics
from collections import defaultdict
from pathlib import Path
def require(x,msg):
 if not x:raise ValueError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def vector(r,prefix):
 v=[float(r[prefix+'_p_'+k]) for k in ['win','push','loss']]
 require(all(math.isfinite(x) and 0<=x<=1 for x in v) and abs(sum(v)-1)<1e-10,'Invalid vector')
 return v
def summarize(rs):
 groups=defaultdict(dict)
 for r in rs:
  key=(r['event_id'],r['market']);require(r['side'] not in groups[key],'Duplicate side');groups[key][r['side']]=r
 out={};max_complement=0
 for market,canon,opposite in [('Moneyline','Away','Home'),('Spread','Away','Home'),('Total','Over','Under')]:
  observations=[]
  for (event,m),sides in groups.items():
   if m!=market:continue
   require(set(sides)=={canon,opposite},'Incomplete side pair');r=sides[canon];other=sides[opposite]
   raw=vector(r,'raw');cal=vector(r,'cal')
   for prefix in ['raw','cal']:
    a=vector(r,prefix);b=vector(other,prefix);err=max(abs(a[0]-b[2]),abs(a[2]-b[0]),abs(a[1]-b[1]));max_complement=max(max_complement,err);require(err<1e-10,'Opposite-side incoherence')
   delta=[(b-a)*100 for a,b in zip(raw,cal)];tv=sum(abs(x) for x in delta)/2
   observations.append({'event_id':event,'matchup':r['matchup'],'raw_win_pp':raw[0]*100,'cal_win_pp':cal[0]*100,'delta_win_pp':delta[0],'delta_push_pp':delta[1],'total_variation_pp':tv})
  require(observations,'Missing market');abswin=[abs(r['delta_win_pp']) for r in observations];n=len(observations)
  out[market]={'canonical_side':canon,'games':n,'stored_sides':n*2,'mean_raw_win_pp':statistics.mean(r['raw_win_pp'] for r in observations),'mean_cal_win_pp':statistics.mean(r['cal_win_pp'] for r in observations),
   'mean_signed_win_change_pp':statistics.mean(r['delta_win_pp'] for r in observations),'mean_abs_win_change_pp':statistics.mean(abswin),'median_abs_win_change_pp':statistics.median(abswin),'max_abs_win_change_pp':max(abswin),
   'win_change_above_0_1pp':sum(x>.1 for x in abswin),'win_change_above_1pp':sum(x>1 for x in abswin),'win_change_above_5pp':sum(x>5 for x in abswin),'max_abs_push_change_pp':max(abs(r['delta_push_pp']) for r in observations),
   'mean_total_variation_pp':statistics.mean(r['total_variation_pp'] for r in observations),'max_total_variation_pp':max(r['total_variation_pp'] for r in observations),
   'largest_abs_win_shift':max(observations,key=lambda r:abs(r['delta_win_pp']))}
 return {'markets':out,'max_opposite_side_error':max_complement,'contract_rows':len(rs),'event_ids':len({r['event_id'] for r in rs})}
def audit(root='new_sources/phase7'):
 p=Path(root);require(sha(p/'lock.json')=='c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b','Lock hash');lock=json.loads((p/'lock.json').read_text());require(sha(p/'forward.csv')==lock['hashes']['forward.csv'],'Forward hash')
 with (p/'forward.csv').open(encoding='utf-8-sig') as f:rs=list(csv.DictReader(f))
 require(all(r['candidate']==lock['version'] and r['production']=='NO' for r in rs),'Release identity');result=summarize(rs)
 require(result['contract_rows']==lock['sides'] and result['event_ids']==lock['events'],'Population binding')
 result.update({'analysis':'N20-3b4 stored raw/calibrated displacement','candidate':lock['version'],'forward_sha256':sha(p/'forward.csv'),'lock_sha256':sha(p/'lock.json'),'feature_cutoffs':sorted({r['feature_cutoff'] for r in rs}),
  'quote_times':sorted({r['quote_as_of_utc'] for r in rs}),'candidate_score_times':sorted({r['candidate_score_utc'] for r in rs}),'new_outcome_games':0,'prospective_admissions':0,'model_fits':0,'interpretation':'Retrospective same-quote stored-vector displacement, not accuracy/calibration benefit. Market observations share 34 games.'})
 return result
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--root',default='new_sources/phase7');a.add_argument('--output',required=True);x=a.parse_args();r=audit(x.root)
 with open(x.output,'x') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
