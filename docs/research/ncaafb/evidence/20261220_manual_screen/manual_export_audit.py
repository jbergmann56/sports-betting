"""Allowlisted manual-export parity/coverage only; no account, wager or cash fields."""
import csv,hashlib,json,math,argparse
from pathlib import Path
from collections import Counter
SHAS={'NCAAFB_Betsheet_2026-12-19.json':'eee274f0eb307e9170758996b6e820f5e7e52a3deb1febfb531cd1f305fd4873','NCAAFB_Betsheet_2026-12-19.csv':'e00d8826fafc255244efffe922a3fb1a7d4a206b41882813ecbfb43c14e6d939'}
FIELDS=['start_ct','game','market','side','model_version','line','odds','win','push','conditional_probability','ev','conditional_ev','slope_diff','z','pfpa','condition','quote_source','production','reason']
NUMBERS={'line','odds','win','push','conditional_probability','ev','conditional_ev','slope_diff','z','pfpa'}
def require(ok,msg):
 if not ok:raise ValueError(msg)
def val(v,numeric=False):
 if v is None or v=='':return None
 if numeric:
  f=float(v);require(math.isfinite(f),'Nonfinite export');return f
 return str(v)
def compare(csvrows,jsonrows):
 require(len(csvrows)==len(jsonrows),'Export lengths differ');cells=0
 for a,b in zip(csvrows,jsonrows):
  for k in FIELDS:
   if k=='production':require(str(a[k]).lower()==str(b[k]).lower(),'Production flag differs')
   else:
    x,y=val(a[k],k in NUMBERS),val(b[k],k in NUMBERS)
    require(abs(x-y)<=1e-10 if isinstance(x,float) and isinstance(y,float) else x==y,'Export field differs: '+k)
   cells+=1
 return cells
def audit(folder):
 p=Path(folder)
 for n,h in SHAS.items():require(hashlib.sha256((p/n).read_bytes()).hexdigest()==h,'Original export hash mismatch')
 j=json.loads((p/'NCAAFB_Betsheet_2026-12-19.json').read_text());rs=j['rows']
 with (p/'NCAAFB_Betsheet_2026-12-19.csv').open(encoding='utf-8-sig') as f:cs=list(csv.DictReader(f))
 cells=compare(cs,rs);keys=[tuple(r[k] for k in ['game','market','side','model_version']) for r in rs];require(len(set(keys))==len(keys),'Duplicate contract-model key')
 scored=[r for r in rs if r['win'] is not None];conditions=Counter(r['condition'] for r in rs)
 require(all(r['production'] is False for r in rs),'Unexpected production authority')
 return {'analysis':'N19-3h newly located manual export screen','sha256':SHAS,'release_sha256':j['release_sha256'],'rows':len(rs),'safe_fields_compared':cells,'physical_matchup_labels':len({r['game'] for r in rs}),
 'models':dict(Counter(r['model_version'] for r in rs)),'populated_win_rows':len(scored),'ev_rows':sum(r['ev'] is not None for r in rs),'missing_win_rows':sum(r['win'] is None for r in rs),
 'populated_by_model':dict(Counter(r['model_version'] for r in scored)),'condition_rows':dict(conditions),
 'condition_games':{k:len({r['game'] for r in rs if r['condition']==k}) for k in conditions},
 'scored_condition_rows':dict(Counter(r['condition'] for r in scored)),'quote_source_labels':sorted({r['quote_source'] for r in rs}),
 'start_ct_min':min(r['start_ct'] for r in rs),'start_ct_max':max(r['start_ct'] for r in rs),
 'explicit_time_identity_fields_present':[k for k in ['event_id','quote_id','quote_as_of_utc','score_utc','feature_cutoff_utc','source_observed_utc'] if any(k in r for r in rs)],
 'new_performance_games':0,'prospective_admissions':0,'probability_model_fits':0,
 'limitations':['Manual prices with unverified observation time; Library timestamps do not authenticate pregame possession.','Conditional-matchup rows are separate coverage and not confirmed physical-game admissions.','No cash/wager/account/sizing fields inspected or exported; selected CSV/JSON only, XLSX/HTML not audited here.','Parity is export consistency; probability mathematics, feature lineage and outcomes await independent checks.']}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--folder',required=True);p.add_argument('--output',required=True);a=p.parse_args();r=audit(a.folder)
 with open(a.output,'x') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
