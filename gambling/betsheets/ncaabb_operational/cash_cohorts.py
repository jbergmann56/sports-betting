import csv, hashlib, io, json
from pathlib import Path

def require(condition, message):
 if not condition: raise ValueError(message)

def load(data_root):
 root=Path(data_root).resolve()
 manifest=json.loads((root/'cash_manifest.json').read_text())
 require(manifest['schema_version']==1 and manifest['sport']=='NCAABB','Unsupported cash manifest')
 def read(key):
  entry=manifest['sources'][key]; path=(root/entry['path']).resolve()
  require(path.is_relative_to(root),f'{key}: source outside data root')
  data=path.read_bytes()
  require(hashlib.sha256(data).hexdigest()==entry['sha256'],f'{key}: checksum mismatch')
  return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))
 ledger=[r for r in read('ledger') if r['sport']=='NCAABB' and r['status']=='Settled']
 def totals(rows):
  return {'bets':len(rows),'pnl_cents':sum(int(x['net_pnl_cents']) for x in rows),'risk_cents':sum(int(x['stake_cents']) for x in rows)}
 require(len({r['wager_id'] for r in ledger})==len(ledger),'Duplicate wager IDs')
 require(totals(ledger)==manifest['settled_totals'],'Ledger control totals mismatch')
 require(all(r['settled_date_chicago'] and r['settled_date_chicago']<=manifest['as_of_date'] for r in ledger),'Settlement outside manifest cutoff')
 report=[r for r in read('cohorts') if r['sport']=='NCAABB']
 parents=[r for r in report if r['match_basis']=='parent'];parent={r['market']:r for r in parents}
 require(len(parent)==len(parents),'Duplicate market cohorts')
 require(set(parent)==set(manifest['covered_markets']),'Unexpected market cohort coverage')
 for m,r in parent.items():
  require(totals([x for x in ledger if x['market'].lower()==m])=={k:int(r[k]) for k in ('bets','pnl_cents','risk_cents')},f'{m}: market reconciliation failed')
 exact=read('exact_segments')
 for r in report+exact:
  require(int(r['bets'])>0 and int(r['risk_cents'])>=0,'Invalid cohort metrics')
 versions={'V4':'NCAABB_V4_THROUGH2025','V5':'NCAABB_V5_PROSPECTIVE_SHADOW'}
 exact_map={(r['model_version'],r['market'].lower(),r['segment']):r for r in exact}
 original={(r['model_or_role'],r['market'],r['direction'],r['tier']):r for r in report if r['match_basis']=='original_exact'}
 role={(r['model_or_role'],r['market'],r['direction'],r['tier']):r for r in report if r['match_basis']=='current_role_tier'}
 require(len(exact_map)==len(exact),'Duplicate exact segment keys')
 require(len(original)==sum(r['match_basis']=='original_exact' for r in report),'Duplicate original cohort keys')
 require(len(role)==sum(r['match_basis']=='current_role_tier' for r in report),'Duplicate role cohort keys')
 # Role cohorts are retrospective, not version-certified. Keep explicitly distinct.
 def lookup(row):
  m=str(row['Market']).lower();v=versions.get(row['Model']);d=str(row['Side']).lower();t=row['Original tier'];s=row['Exact structural segment']; k=(v,m,s)
  if v is None:
   if m in parent:return 'Market only — no model attribution',parent[m]
   return 'Unavailable',None
  if k in exact_map:
   a=exact_map[k];return 'Exact structural segment',a
  if (v,m,d,t) in original:return 'Original model-tier cohort',original[v,m,d,t]
  k=({'V4':'Champion','V5':'Challenger'}.get(row['Model']),m,d,t)
  if k in role:return 'Retrospective role-tier cohort',role[k]
  if m in parent:return 'Market only — no model attribution',parent[m]
  return 'Unavailable',None
 return lookup
