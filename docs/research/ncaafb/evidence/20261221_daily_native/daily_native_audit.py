"""Read-only saved-source audit. No model scoring, live fetching or account output."""
import argparse,csv,json,hashlib
from pathlib import Path
from collections import Counter
from datetime import datetime,timedelta
from email.utils import parsedate_to_datetime
def require(x,msg):
 if not x:raise ValueError(msg)
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
 with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def clock(t):return datetime.fromisoformat(t.replace('Z','+00:00'))
def eqnum(a,b):
 def n(v):return 100 if str(v).upper()=='EVEN' else float(v)
 return (not a and not b) or (bool(a) and bool(b) and n(a)==n(b))
def audit(native='daily_native',daily='new_sources/dec20'):
 p=Path(native);d=Path(daily);rec=read(d/'run_receipt.json')
 require(sha(d/'run_receipt.json')=='c271a381e05e53c5535b91696cf144b85a12c0c20def488cf4c3e67128209525','Receipt hash')
 for name in ['all.csv','features.csv','cohort.csv','sources.json']:require(sha(d/name)==rec['files'][name],'Daily payload hash')
 require(sha(p/'quotes.csv')==rec['quotes_sha256'],'Quotes hash')
 metas={};nativekeys={};bodycount=0
 for path in sorted(p.glob('*.meta.json')):
  m=read(path);body=p/m['body_file'];require(sha(body)==m['body_sha256'],'Body hash');require(body.stat().st_size==m['body_bytes'],'Body length')
  require(parsedate_to_datetime(m['response_headers']['Date'])-timedelta(seconds=int(m['response_headers']['Age']))==clock(m['snapshot_as_of_utc']),'Date/Age')
  require(m['run_id']==rec['capture'],'Capture identity');metas[m['attempt_id']]=m;bodycount+=1
  for group in read(body):
   for e in group.get('events',[]):
    for dg in e.get('displayGroups',[]):
     for ma in dg.get('markets',[]):
      for o in ma.get('outcomes',[]):
       price=o.get('price',{})
       if price.get('id'):
        key=(m['attempt_id'],str(e['id']),str(ma['id']),str(o['id']),str(price['id']))
        require(key not in nativekeys,'Duplicate native key');nativekeys[key]=(e,ma,o,price)
 q=rows(p/'quotes.csv');qmap={};allrows=rows(d/'all.csv')
 for r in q:
  key=(r['event_id'],r['market_id'],r['outcome_id'],r['price_id']);require(key not in qmap,'Duplicate extracted key');qmap[key]=r
  e,ma,o,price=nativekeys[(r['source_attempt_id'],)+key]
  require(eqnum(r['odds_american'],price['american']) and eqnum(r['line'],price.get('handicap','')),'Extracted/native values')
 matched=[]
 for r in allrows:
  key=(r['event_id'],r['market_id'],r['outcome_id'],r['quote_id']);qr=qmap[key];m=metas[r['source_attempt_id']]
  e,ma,o,price=nativekeys[(r['source_attempt_id'],)+key]
  require(eqnum(r['odds'],price['american']) and eqnum(r['line'],price.get('handicap','')),'Model/native values')
  require(qr['source_attempt_id']==r['source_attempt_id'],'Selected source attempt')
  require(r['quote_as_of_utc']==m['snapshot_as_of_utc']==qr['snapshot_as_of_utc'] and r['received_utc']==m['received_utc'],'Selected clocks')
  require(datetime.fromtimestamp(e['startTime']/1000,clock(r['start_utc']).tzinfo)==clock(r['start_utc']),'Native scheduled start')
  require(clock(r['quote_as_of_utc'])<=clock(r['received_utc'])<=clock(r['score_utc'])<clock(r['start_utc']),'Recorded prestart chain')
  require(r['score_utc']==rec['score_utc'],'Score receipt');matched.append(key)
 require(len(allrows)==rec['model_rows'],'Row count');counts=dict(Counter(r['numeric_score_status'] for r in allrows))
 require(all(counts.get(k,0)==rec[k] for k in ['SCORED_EV','EVALUATED_NO_PROBABILITY','UNSCORED']),'Status count')
 manifest=read(p/'manifest.json');sport=manifest['sports']['NCAAFB'];times=sorted({m['snapshot_as_of_utc'] for m in metas.values()});skew=(clock(times[-1])-clock(times[0])).total_seconds()
 return {'analysis':'N20-3c Dec20 daily native-source binding','receipt_sha256':sha(d/'run_receipt.json'),'quotes_sha256':sha(p/'quotes.csv'),'capture':rec['capture'],
 'native_bodies_checked':bodycount,'native_price_key_occurrences':len(nativekeys),'extracted_quote_rows':len(q),'extracted_quote_events':len({r['event_id'] for r in q}),
 'model_rows_matched':len(matched),'distinct_model_quote_keys':len(set(matched)),'model_events':len({r['event_id'] for r in allrows}),'status_counts':counts,
 'populated_by_release':dict(Counter(r['model_version'] for r in allrows if r['p_win'])),'missing_probability_rows':sum(not r['p_win'] for r in allrows),
 'recorded_prestart_chains':len(matched),'source_attempt_counts':dict(Counter(r['source_attempt_id'] for r in allrows)),
 'quote_times':times,'receipt_times':sorted({r['received_utc'] for r in allrows}),
 'manifest_declared_skew_seconds':manifest['snapshot_skew_seconds'],'actual_attempt_skew_seconds':skew,
 'manifest_declared_range':[sport['snapshot_as_of_min_utc'],sport['snapshot_as_of_max_utc']],
 'manifest_range_matches_all_attempts':sport['snapshot_as_of_min_utc']==times[0] and sport['snapshot_as_of_max_utc']==times[-1],
 'score_utc':rec['score_utc'],'feature_cutoff':rec['feature_cutoff'],'source_observed':rec['observed'],
 'start_range':[min(r['start_utc'] for r in allrows),max(r['start_utc'] for r in allrows)],'features_sha256':sha(d/'features.csv'),
 'new_outcome_games':0,'prospective_admissions':0,'model_math_replayed':False,'independent_temporal_attestation':False}
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--native',default='daily_native');a.add_argument('--daily',default='new_sources/dec20');a.add_argument('--output',required=True);x=a.parse_args();r=audit(x.native,x.daily)
 with open(x.output,'x') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
