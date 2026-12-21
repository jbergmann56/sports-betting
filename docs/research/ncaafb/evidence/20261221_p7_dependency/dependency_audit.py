"""External saved-artifact integrity audit; no scoring, fitting or account reads."""
import argparse,csv,json,hashlib
from pathlib import Path
from collections import Counter
from datetime import datetime,timedelta
from email.utils import parsedate_to_datetime
def require(x,msg):
 if not x: raise ValueError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def rows(p):
 with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def clock(t):return datetime.fromisoformat(t.replace('Z','+00:00'))
def eqnum(a,b):
 def number(v):return 100.0 if str(v).upper()=='EVEN' else float(v)
 return (not a and not b) or (bool(a) and bool(b) and number(a)==number(b))
def audit(root='dependencies',prior='new_sources/phase7'):
 p=Path(root);prior=Path(prior);lock=read(prior/'lock.json')
 require(sha(prior/'lock.json')=='c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b','Lock differs')
 rec=read(p/'p6verified_receipt.json');model=read(p/'p6verified_model.json');parent=read(p/'parent/run_receipt.json');old=read(p/'p6_receipt.json')
 require(sha(p/'p6verified_receipt.json')==lock['phase6_receipt'],'P6 receipt binding')
 require(sha(p/'p6verified_model.json')==lock['phase6_sha256']==rec['model_sha256'],'P6 model binding')
 require(sha(p/'parent/run_receipt.json')==rec['parent_receipt'],'Parent receipt binding')
 for name in ['features.csv','model_input.csv','sources.json']:require(sha(p/'parent'/name)==parent['files'][name],'Parent payload binding')
 require(sha(p/'capture/quotes.csv')==rec['quote_hash']==parent['quotes_sha256'],'Quotes binding')
 require(sha(prior/'forward.csv')==lock['hashes']['forward.csv'],'Forward binding')
 require(model['production']==rec['production']==lock['production']=='NO','Production state')
 require(model['release']==rec['release']=='NCAAFB_JOINT_ANALOG_P6_20261219_V1','Release identity')
 metas={};native={};bodies=0;native_count=0
 for mp in sorted((p/'capture').glob('*.meta.json')):
  m=read(mp);bp=p/'capture'/m['body_file'];require(sha(bp)==m['body_sha256'],'Body hash')
  require(bp.stat().st_size==m['body_bytes'],'Body length')
  require(parsedate_to_datetime(m['response_headers']['Date'])-timedelta(seconds=int(m['response_headers']['Age']))==clock(m['snapshot_as_of_utc']),'Date/Age clock')
  metas[m['attempt_id']]=m;bodies+=1
  for group in read(bp):
   for event in group.get('events',[]):
    for dg in event.get('displayGroups',[]):
     for market in dg.get('markets',[]):
      for outcome in market.get('outcomes',[]):
       price=outcome.get('price',{})
       if price.get('id'):
        key=(m['attempt_id'],str(event['id']),str(market['id']),str(outcome['id']),str(price['id']))
        require(key not in native,'Duplicate native key');native[key]=(event,market,outcome,price);native_count+=1
 q=rows(p/'capture/quotes.csv');qmap={(r['event_id'],r['market_id'],r['outcome_id'],r['price_id']):r for r in q};require(len(qmap)==len(q),'Duplicate extracted quote key')
 forward=rows(prior/'forward.csv');matches=0
 for r in forward:
  m=metas[r['source_attempt_id']];key=(r['event_id'],r['market_id'],r['outcome_id'],r['quote_id']);qr=qmap[key]
  e,ma,o,price=native[(r['source_attempt_id'],)+key]
  require(r['raw_sha256']==m['body_sha256'],'Forward raw body link')
  require(r['quote_as_of_utc']==m['snapshot_as_of_utc'] and r['received_utc']==m['received_utc'],'Forward clocks')
  require(qr['source_attempt_id']==r['source_attempt_id'],'Extracted source attempt')
  require(eqnum(r['odds'],price['american']) and eqnum(r['line'],price.get('handicap','')),'Native price/line')
  require(eqnum(r['odds'],qr['odds_american']) and eqnum(r['line'],qr['line']),'Extracted price/line')
  require(datetime.fromtimestamp(e['startTime']/1000,clock(r['start_utc']).tzinfo)==clock(r['start_utc']),'Native start')
  require(clock(r['received_utc'])<=clock(rec['finished'])<=clock(r['candidate_score_utc'])<=clock(lock['sealed'])<clock(r['start_utc']),'Dependency chronology')
  require(r['feature_cutoff']==parent['feature_cutoff'],'Feature cutoff link');matches+=1
 support=model['support'];keys=[(r[0],r[1],str(r[2])) for r in support];require(len(keys)==len(set(keys)),'Support duplicate key')
 safe={'analysis':'N20-3b dependency/native binding','p6_model_sha256':sha(p/'p6verified_model.json'),'p6_receipt_sha256':sha(p/'p6verified_receipt.json'),'parent_receipt_sha256':sha(p/'parent/run_receipt.json'),
 'native_bodies_checked':bodies,'native_outcome_price_keys_across_attempts':native_count,'extracted_quote_rows':len(q),'forward_contracts_matched':matches,'forward_events':len({r['event_id'] for r in forward}),
 'support_rows':len(support),'support_year_counts':dict(sorted(Counter(r[0] for r in support).items())),'support_week_range':[min(r[1] for r in support),max(r[1] for r in support)],'support_unique_keys':len(set(keys)),
 'parent_feature_rows':len(rows(p/'parent/features.csv')),'parent_input_rows':len(rows(p/'parent/model_input.csv')),'feature_cutoff':parent['feature_cutoff'],'source_observed':parent['observed'],
 'p6_finished':rec['finished'],'p7_sealed':lock['sealed'],'quote_as_of':sorted({r['quote_as_of_utc'] for r in forward}),'capture':rec['capture'],
 'old_and_verified_model_bytes_equal':sha(p/'p6_model.json')==sha(p/'p6verified_model.json'),'earlier_receipt_matches_lock':sha(p/'p6_receipt.json')==lock['phase6_receipt'],
 'changed_input_code_names':[k for k,v in old['inputs'].items() if rec['inputs'].get(k)!=v],'changed_output_names':[k for k,v in old['outputs'].items() if rec['outputs'].get(k)!=v],
 'training_construction_verified':False,'p7_code_recovered':False,'independent_temporal_attestation':False,'new_outcome_games':0,'prospective_admissions':0}
 return safe
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--root',default='dependencies');a.add_argument('--prior',default='new_sources/phase7');a.add_argument('--output',required=True);x=a.parse_args()
 result=audit(x.root,x.prior)
 with open(x.output,'x') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
