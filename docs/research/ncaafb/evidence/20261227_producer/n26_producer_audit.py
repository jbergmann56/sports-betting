"""Audit selected producer receipts and code fingerprints. No operational code execution."""
import json,hashlib
from pathlib import Path
from datetime import datetime

def digest(b):return hashlib.sha256(b).hexdigest()
def clock(s):
 d=datetime.fromisoformat(s.replace('Z','+00:00'))
 if d.tzinfo is None:raise ValueError('naive timestamp')
 return d

def archive_index(data):
 out={}
 for r in data['files']:
  if r['path'] in out:raise ValueError('duplicate archive path')
  out[r['path']]=r
 return out

def bind(index,path,body):
 r=index[path]
 if r['sha256']!=digest(body) or r['bytes']!=len(body):raise ValueError('archive pin conflict')
 return True

def run():
 names={'primary':'n26_primary_receipt.json','daily':'n26_daily_receipt.json','parent':'n26_new_receipt.json','archive':'n26_archive_receipt.json'};data={k:Path(p).read_bytes() for k,p in names.items()};obj={k:json.loads(b) for k,b in data.items()};ix=archive_index(obj['archive']);p,d,parent,a=[obj[k] for k in ['primary','daily','parent','archive']]
 for key,path in [('primary','primary_receipt.json'),('daily','daily_betsheet/receipt.json'),('parent','run_receipt.json')]:bind(ix,path,data[key])
 if p['parent_sha256']!=digest(data['parent']) or d['parent_sha256']!=digest(data['parent']) or p['daily_sha256']!=digest(data['daily']):raise ValueError('parent/daily linkage')
 report_pin=d['implementation']['morning_report.py']
 if p['implementation']!=report_pin:raise ValueError('report implementation linkage')
 clocks={'source_observed':parent['observed'],'selection':p['selection_utc'],'parent_score':parent['score_utc'],'daily_score':d['score_utc'],'published':d['published_utc'],'archive_sealed':a['sealed_utc']};vv=[clock(x) for x in clocks.values()]
 if vv!=sorted(vv):raise ValueError('recorded chronology order')
 refs=[{'name':name,'matching_paths':[path for path in [name,'daily_betsheet/'+name] if path in ix and ix[path]['sha256']==h]} for name,h in p['files'].items()]
 linked=sum(bool(x['matching_paths']) for x in refs)
 old={'ncaafb_p6.py':'37fe1feb9b15569f01e3159ea5cfd0d3576f2b4ca903e5612d3eb741b590a34c','ncaafb_p6_report.py':'07c4412a51b04d796907192d6a6271199145493df2c769d4511214f0d3ba2020'}
 candidates=json.loads(Path('n26_historical_sources.json').read_text());code=[]
 for x in candidates:
  h=digest(x['content'].encode());name=x['path'].split('/')[-1];code.append({'path':x['path'],'commit':x['sha'],'sha256':h,'receipt_sha256':d['implementation'][name],'matches_daily':h==d['implementation'][name],'historical_pin_match':h==old.get(name)})
 return {'night':'2026-12-26','run_id':'20261226T063139Z_8e552d69','receipt_files':[{'kind':k,'bytes':len(b),'sha256':digest(b)} for k,b in data.items()],'archive_entries':len(ix),'selected_receipt_pins_match':True,'parent_daily_links_match':True,'primary_output_refs':len(p['files']),'primary_output_refs_matching_archive':linked,'output_reference_matches':refs,'output_payloads_not_downloaded':True,'recorded_clocks':clocks,'recorded_clock_order_pass':True,'p6_parameter_pin':d['phase6_sha256'],'known_p6_parameter_pin_matches':d['phase6_sha256']=='916c190201ca7d639aaf1ab519c94ead071d2b24283e419aae3a8ec4beb2a461','daily_implementation':d['implementation'],'historical_runtime_comparison':[{'name':n,'historical_sha256':h,'daily_sha256':d['implementation'][n],'matches':h==d['implementation'][n]} for n,h in old.items()],'code_candidates':code,'code_candidate_matches':sum(x['matches_daily'] for x in code),'main_reference':json.loads(Path('n26_main_sources.json').read_text())['commit'],'new_model_scores':0,'new_performance_evaluations':0,'limits':['Receipt clocks are declarations, not independently attested file existence times','Output hash references checked against archive index only; payloads not retrieved','Main/history path search is bounded; no global code-absence claim','Same parameter artifact does not certify same runtime or historical execution','Private account/cash fields and archive references omitted from saved evidence']}
if __name__=='__main__':
 r=run();Path('n26_producer_result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ['code_candidates','daily_implementation','receipt_files']},indent=2))
