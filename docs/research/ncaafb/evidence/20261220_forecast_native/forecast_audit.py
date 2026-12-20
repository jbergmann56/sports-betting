"""Read-only native quote/forecast audit. Outputs aggregates; excludes cash fields."""
import argparse,csv,json,hashlib,math
from pathlib import Path
from collections import Counter
from datetime import datetime,timedelta

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def clock(s):return datetime.fromisoformat(s.replace('Z','+00:00'))
def rows(p):
 with Path(p).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def require(ok,msg):
 if not ok:raise ValueError(msg)
def number(v):return None if v in [None,''] else float(v)
def american(v):return 100.0 if str(v).upper()=='EVEN' else float(v)
def validate_quotes(qs,raw):
 native={}
 for group in raw:
  for e in group['events']:
   for g in e['displayGroups']:
    for m in g['markets']:
     for o in m['outcomes']:
      p=o.get('price',{})
      if 'id' in p:
       key=(str(e['id']),str(m['id']),str(o['id']),str(p['id']))
       native[key]=(e,m,o,p)
 require(len({q['price_id'] for q in qs})==len(qs),'Duplicate quote ID')
 for q in qs:
  key=(q['event_id'],q['market_id'],q['outcome_id'],q['price_id'])
  require(key in native,'Native quote missing')
  e,m,o,p=native[key]
  require(american(p['american'])==float(q['odds_american']),'Native price mismatch')
  require(number(p.get('handicap'))==number(q['line']),'Native line mismatch')
  require(o['description']==q['selection'] and e['description']==q['description'],'Native identity mismatch')
  require(datetime.fromtimestamp(e['startTime']/1000,clock(q['start_utc']).tzinfo)==clock(q['start_utc']),'Native start mismatch')
  require(e['live'] is False and q['live']=='0' and q['physical_game']=='1','Not pregame physical game')
 return {q['price_id']:q for q in qs}
def validate_forecasts(rs,qs,audit):
 keys=set();numeric=Counter();models=Counter();games=set();cells=0;clock_matches=0
 for r in rs:
  key=(r['event_id'],r['model_version'],r['market'],r['side'])
  require(key not in keys,'Duplicate forecast');keys.add(key)
  require(r['quote_id'] in qs,'Unmatched forecast quote');q=qs[r['quote_id']]
  for a,b in [('event_id','event_id'),('market_id','market_id'),('outcome_id','outcome_id'),('market','market'),('side','side'),('selection','selection'),('source_attempt_id','source_attempt_id'),('quote_as_of_utc','snapshot_as_of_utc')]:
   require(r[a]==q[b],'Forecast quote field mismatch: '+a);cells+=1
  require(number(r['odds'])==number(q['odds_american']) and number(r['line'])==number(q['line']),'Forecast price/line mismatch')
  require(clock(r['start_utc'])==clock(q['start_utc']),'Forecast start mismatch')
  require(clock(r['quote_as_of_utc'])<=clock(r['received_utc'])<=clock(r['score_utc'])<clock(r['start_utc']),'Forecast chronology fails')
  event=audit[r['event_id']]
  require(r['matchup_status']==event['matchup_status'],'Event classification differs')
  if event['matchup_status']=='CONFIRMED':
   require(clock(event['espn_start'])==clock(r['start_utc']),'Provider start mismatch');clock_matches+=1
  numeric[r['numeric_score_status']]+=1
  if r['p_win']:
   require(r['numeric_score_status']=='SCORED_EV','Probability status mismatch')
   p,pp,pl=map(float,[r['p_win'],r['p_push'],r['p_loss']])
   require(all(math.isfinite(x) and 0<=x<=1 for x in [p,pp,pl]) and abs(p+pp+pl-1)<1e-10,'Invalid probability vector')
   models[r['model_version']]+=1;games.add(r['event_id'])
  else:require(not r['p_push'] and not r['p_loss'],'Missing probability partly populated')
 return dict(status_counts=dict(numeric),supported_by_model=dict(models),supported_games=len(games),matched_quote_fields=cells,confirmed_clock_row_matches=clock_matches)
def audit(folder,native):
 p,n=Path(folder),Path(native);r=read(p/'run_receipt.json')
 require(sha(p/'run_receipt.json')=='4573a271ad460d7cae3596f8cd8730bacb7632f9ab026fc03c158f658db2f0b2','Original receipt changed')
 names=['all.csv','frozen_output.json','event_audit.json','cohort.csv']
 for f in names:require(sha(p/f)==r['files'][f],'Forecast file hash mismatch: '+f)
 require(sha(n/'quotes.csv')==r['quotes_sha256'],'Quotes hash mismatch')
 require(sha(n/'manifest.json')=='a8169c6383b64e41e58bc639f17ef9aa3c005c0b9f39953ae7392443386b8398','Native manifest changed')
 require(sha(n/'0002_NCAAFB_coupon_prematch_nolimit.meta.json')=='8cc84a94fe375a1aac10e7d9ee1c2f3335bbc3f60f230d3c73d132a8f6d9d89d','Native metadata changed')
 meta=read(n/'0002_NCAAFB_coupon_prematch_nolimit.meta.json');body=n/meta['body_file']
 require(sha(body)==meta['body_sha256'],'Raw body hash mismatch')
 require(clock(meta['server_date_utc'])-timedelta(seconds=meta['cdn_age_seconds'])==clock(meta['snapshot_as_of_utc']),'CDN clock mismatch')
 qs=validate_quotes(rows(n/'quotes.csv'),read(body));rs=rows(p/'all.csv');frozen=read(p/'frozen_output.json');ea=read(p/'event_audit.json')
 require(len({e['event_id'] for e in ea})==len(ea),'Duplicate audit ID')
 result=validate_forecasts(rs,qs,{e['event_id']:e for e in ea})
 require(len(rs)==len(frozen['rows'])==r['model_rows'],'Output row count mismatch')
 # Compare preserved forecast fields by original order; never inspect private cash/paper columns.
 safe=['date','tip','matchup','period','market','side','selection','line','odds','model_version','tier','segment','p_win','p_push','conditional_probability','conditional_ev','ev','full_kelly','adjusted_kelly','baseline_ev','status','production','feature_source','quote_source']
 numeric={'line','odds','p_win','p_push','conditional_probability','conditional_ev','ev','full_kelly','adjusted_kelly','baseline_ev'}
 enrichments=Counter()
 for x,y in zip(rs,frozen['rows']):
  for k in safe:
   if k=='status' and x[k]=='PENDING_PLAYOFF_OPPONENT' and y[k] in ['Missing or invalid price','Missing paired spread quotes']:
    require(x['numeric_score_status']=='UNSCORED' and not x['p_win'],'Pending status became scored');enrichments['pending_status']+=1;continue
   if k in ['line','odds'] and y[k] is None and x[k]!='':
    require(x['matchup_status']=='PENDING_PLAYOFF_OPPONENT' and x['numeric_score_status']=='UNSCORED','Unsafe frozen quote enrichment');enrichments[k]+=1;continue
   require(number(x[k])==number(y[k]) if k in numeric else (x[k] or None)==(y[k] or None),'Frozen output parity: '+k)
 require(frozen['receipt']['retrospective'] is True,'Retrospective receipt missing')
 require(all(x['source_attempt_id']==meta['attempt_id'] and x['received_utc']==meta['received_utc'] for x in rs),'Source receipt mismatch')
 cohort=rows(p/'cohort.csv');confirmed=[c for c in cohort if c['matchup_status']=='CONFIRMED']
 return {**result,'run':'20261219T130003Z_c48912d6','native_capture':r['capture'],
 'source_files_sha256':{**{f:sha(p/f) for f in names},**{'native/'+f:sha(n/f) for f in ['quotes.csv','manifest.json',meta['body_file'],'0002_NCAAFB_coupon_prematch_nolimit.meta.json']}},
 'forecast_rows':len(rs),'native_quotes':len(qs),'native_events':len(ea),'unique_forecast_quotes':len({x['quote_id'] for x in rs}),
 'native_verified_pending_quote_enrichments':dict(enrichments),'safe_frozen_fields_compared':len(rs)*len(safe),'model_rows':dict(Counter(x['model_version'] for x in rs)),
 'cohort_rows':len(cohort),'confirmed_cohort':len(confirmed),'confirmed_listed_games':len({x['event_id'] for x in rs if x['matchup_status']=='CONFIRMED'}),
 'confirmed_unlisted':[{k:c[k] for k in ['reference_id','matchup']} for c in confirmed if c['listing']!='LISTED'],
 'quote_as_of':meta['snapshot_as_of_utc'],'received_utc':meta['received_utc'],'score_utc':r['score_utc'],
 'start_min':min(x['start_utc'] for x in rs),'start_max':max(x['start_utc'] for x in rs),
 'feature_receipt':frozen['receipt'],'scope':r['scope'],'probability_model_fits':0,'prospective_admissions':0,'new_performance_games':0,
 'limitations':['Source capture follows retained feature cutoff; numerical parity and scheduled clocks do not prove earlier source possession.','Native feed observations do not prove executable prices.','Research postseason extrapolation; model probability mathematics and outcomes were not recomputed here.','No cash/paper account or settlement fields examined or exported.']}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--folder',required=True);p.add_argument('--native',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 with open(a.output,'x') as f:json.dump(audit(a.folder,a.native),f,indent=2,sort_keys=True);f.write('\n')
