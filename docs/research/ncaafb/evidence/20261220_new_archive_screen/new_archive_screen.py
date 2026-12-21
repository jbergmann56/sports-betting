"""Read-only receipt/coverage screen; no model fitting, performance or cash inference."""
import argparse,csv,hashlib,json,math
from pathlib import Path
from collections import Counter
from datetime import datetime
PINS={'dec20/run_receipt.json':'c271a381e05e53c5535b91696cf144b85a12c0c20def488cf4c3e67128209525','phase7/lock.json':'c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b','phase7/review.json':'6caed8e0339d9e7b3864119c97d57417a0837c6b0041692931f50f1deacc1d52','phase7/week11_receipt.json':'9457632cb36eb024e7f405d38f3f8928411bca0bd7c2e2a947f9062fd30c5dbc'}
def require(ok,msg):
 if not ok:raise ValueError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def rows(p):
 with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def clock(s):return datetime.fromisoformat(s.replace('Z','+00:00'))
def valid_vector(v):
 require(all(math.isfinite(float(x)) and 0<=float(x)<=1 for x in v) and abs(sum(map(float,v))-1)<1e-10,'Invalid stored vector')
def chronology(r,sealed):
 require(clock(r['quote_as_of_utc'])<=clock(r['received_utc'])<=clock(r['score_utc'])<=clock(r['candidate_score_utc'])<=clock(sealed)<clock(r['start_utc']),'Recorded chronology fails')
def audit(root):
 p=Path(root)
 for name,h in PINS.items():require(sha(p/name)==h,'Pinned receipt hash mismatch: '+name)
 receipt=read(p/'dec20/run_receipt.json');lock=read(p/'phase7/lock.json');review=read(p/'phase7/review.json');week11=read(p/'phase7/week11_receipt.json')
 for name in ['features.csv','cohort.csv','sources.json','all.csv']:require(sha(p/'dec20'/name)==receipt['files'][name],'Daily payload hash mismatch')
 for name in ['forward.csv','calibration.json']:require(sha(p/'phase7'/name)==lock['hashes'][name],'Commitment payload hash mismatch')
 require(review['lock']==sha(p/'phase7/lock.json'),'Review lock differs')
 require(sha(p/'phase7/games.csv')==review['hashes']['games.csv'],'Review games hash mismatch')
 daily=rows(p/'dec20/all.csv');require(len(daily)==receipt['model_rows'],'Daily population mismatch')
 counts=dict(Counter(r['numeric_score_status'] for r in daily));require(all(counts.get(k,0)==receipt[k] for k in ['SCORED_EV','EVALUATED_NO_PROBABILITY','UNSCORED']),'Daily status counts differ')
 for r in daily:
  if r['p_win']:valid_vector([r['p_win'],r['p_push'],r['p_loss']])
 forward=rows(p/'phase7/forward.csv');require(len(forward)==lock['sides'],'Commitment sides mismatch')
 ids={r['event_id'] for r in forward};require(len(ids)==lock['events'],'Commitment event count mismatch')
 require(len({(r['event_id'],r['market'],r['side']) for r in forward})==len(forward),'Duplicate commitment contract')
 for r in forward:
  require(r['candidate']==lock['version'] and r['production']=='NO','Commitment identity differs')
  for prefix in ['raw','cal']:valid_vector([r[prefix+'_p_win'],r[prefix+'_p_push'],r[prefix+'_p_loss']])
  chronology(r,lock['sealed'])
  require(r['status']=='PENDING','Unexpected commitment state')
 cal=read(p/'phase7/calibration.json');require(all(all(y<int(t) for y in c['train_years']) for t,c in cal.items()),'Declared training-year order fails')
 games=rows(p/'phase7/games.csv');require(len(games)==lock['events'] and Counter(r['state'] for r in games)==review['states'],'Review population differs')
 d={r['event_id']:r['matchup'] for r in daily};f={r['event_id']:r['matchup'] for r in forward}
 return {'analysis':'N20-3a Dec20 daily/Phase7 commitment screen','pinned_receipts':PINS,'payload_sha256':{str(q.relative_to(p)):sha(q) for q in [p/'dec20'/n for n in ['features.csv','cohort.csv','sources.json','all.csv']]+[p/'phase7'/n for n in ['forward.csv','calibration.json','games.csv']]},
 'daily':{'run':'20261220T130003Z_fc027a38','scope':receipt['scope'],'archive_sha256':receipt['archive_sha256'],'rows':len(daily),'events':len(d),'status_counts':counts,'matchup_status':dict(Counter(r['matchup_status'] for r in daily)),
 'populated_by_model':dict(Counter(r['model_version'] for r in daily if r['p_win'])),'cohort_states':dict(Counter(r['matchup_status'] for r in rows(p/'dec20/cohort.csv'))),'feature_rows':len(rows(p/'dec20/features.csv')),
 'features_identical_to_prior_dec19':sha(p/'dec20/features.csv')=='3a3ba4c4aab61432daaea72a0654e22962fb987577cff3c1b4b9dfd7133a4849','capture':receipt['capture'],'quote_as_of':receipt['first_quote_utc'],'score_utc':receipt['score_utc'],'feature_cutoff':receipt['feature_cutoff'],'source_observed':receipt['observed']},
 'commitment':{'candidate_release':lock['version'],'base_release_labels':sorted({r['model_version'] for r in forward}),'production':lock['production'],'sealed':lock['sealed'],'contracts':len(forward),'events':len(ids),'markets':dict(Counter(r['market'] for r in forward)),
 'stored_raw_and_calibrated_vectors_checked':len(forward)*2,'recorded_prestart_chains':len(forward),'review_checked':review['checked'],'review_states':review['states'],
 'quote_as_of':sorted({r['quote_as_of_utc'] for r in forward}),'candidate_score_utc':sorted({r['candidate_score_utc'] for r in forward}),'capture_labels':sorted({r['capture'] for r in forward}),'feature_cutoffs':sorted({r['feature_cutoff'] for r in forward}),
 'declared_train_metadata':{k:{'train_years':c['train_years'],'games':c['games'],'training_sha256':c['training_sha256']} for k,c in cal.items()},'training_bytes_verified':False,'model_math_replayed':False,'native_capture_bytes_verified':False},
 'daily_only_event_ids':[{'event_id':k,'label':d[k]} for k in sorted(d.keys()-f.keys())],'commitment_only_event_ids':[{'event_id':k,'label':f[k]} for k in sorted(f.keys()-d.keys())],
 'week11_observation':week11,'new_performance_games':0,'prospective_admissions':0,'probability_model_fits':0,
 'limitations':['Recorded seal/pre-start chain is not independent temporal attestation; original raw capture/training/model dependencies await audit.','Phase6/7 are separate unreviewed research release identities; no reported performance claims adopted or repeated.','Matching labels with changed event IDs are not merged;provider crosswalk remains unverified.','Daily inputs retain retrospective feature cutoff; no new prospective validation or actual cash evidence.']}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',required=True);p.add_argument('--output',required=True);a=p.parse_args();r=audit(a.root)
 with open(a.output,'x') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
