"""Related-format parity and exact-label feature lineage; no private-field output."""
import argparse,csv,hashlib,json,math,re,statistics,zipfile
from pathlib import Path
from openpyxl import load_workbook
from manual_export_audit import SHAS,FIELDS,NUMBERS,val,require
XLSX_SHA='7623580184bffccee500f5450a21ccf5e6b1a4b308534c68865e8bf89f5bafbb'
HTML_SHA='ee69fa4b214943c9f3890660f54861ddaf4908fb212404e76958c5de04e3a51a'
OLD_SHA='ad36c3bb248a68737550b2a353af2669ef07d3019ba6136215690edfa704416d'
MAP={'Kickoff CT':'start_ct','Matchup':'game','Selection':'pick','Odds':'odds','Model EV':'ev','Tier':'tier','Model':'model','Win':'win','Push':'push','Market':'market','Game status':'condition','Segment':'segment','Prior line':'prior_line','Prior odds':'prior_odds','Prior EV':'prior_ev','PFPA total':'pfpa','PFPA gap':'pfpa_gap','Slope Z':'z','Sensitivity EV':'sensitivity_ev','Rule result':'reason','Release':'model_version','Decisive EV':'conditional_ev','Side':'side'}
NUM=NUMBERS|{'prior_line','prior_odds','prior_ev','pfpa_gap','sensitivity_ev'}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def key(r):return tuple(r[k] for k in ['game','market','side','model_version'])
def equal(a,b,k):
 x,y=val(a,k in NUM),val(b,k in NUM)
 require(abs(x-y)<=1e-10 if isinstance(x,float) and isinstance(y,float) else x==y,'Related-format mismatch: '+k)
def normalize(s):return ' '.join(re.sub(r'\s*\(#\d+\)','',s).split())
def unique_label(rs,field):
 out={}
 for r in rs:
  label=normalize(r[field]);require(label not in out,'Ambiguous normalized label');out[label]=r
 return out
def audit(related,manual,old_features):
 p,m=Path(related),Path(manual);h=p/'NCAAFB_Betsheet_2026-12-19.html';x=p/'NCAAFB_Betsheet_2026-12-19.xlsx';j=m/'NCAAFB_Betsheet_2026-12-19.json'
 for path,d in [(h,HTML_SHA),(x,XLSX_SHA),(j,SHAS[j.name]),(old_features,OLD_SHA)]:require(sha(path)==d,'Original hash mismatch')
 original=json.loads(j.read_text());expected=original['rows'];html=json.loads(re.search(r'<script id=database type=application/json>(.*?)</script>',h.read_text(),re.S).group(1))
 require(html['release_sha256']==original['release_sha256'],'HTML release differs');require(len(expected)==len(html['rows'])==400,'HTML population differs')
 html_cells=0
 for a,b in zip(expected,html['rows']):
  require(key(a)==key(b),'HTML identity differs')
  for k in FIELDS:
   if k=='production':require(a[k]==b[k],'HTML production differs')
   else:equal(a[k],b[k],k)
   html_cells+=1
 w=load_workbook(x,read_only=True,data_only=True);it=w['All Scored'].iter_rows(values_only=True);headers=next(it);indices={name:headers.index(name) for name in MAP};data=[]
 for row in it:
  if all(v is None for v in row):continue
  r={MAP[n]:row[i] for n,i in indices.items()}
  r['start_ct']=r['start_ct'].strftime('%Y-%m-%d %H:%M');data.append(r)
 require(len(data)==400 and len({key(r) for r in data})==400,'XLSX identity/population differs')
 idx={key(r):r for r in expected};sheet_cells=0
 for r in data:
  require(key(r) in idx,'XLSX identity missing')
  for k,v in r.items():equal(v,idx[key(r)][k],k);sheet_cells+=1
 # Preserve repeated rows only after checking all stored feature values agree.
 manual_labels={}
 for r in expected:
  name=normalize(r['game'])
  if name in manual_labels:
   for f in ['slope_diff','pfpa','z','condition']:equal(r[f],manual_labels[name][f],f)
  else:manual_labels[name]=r
 with Path(old_features).open(encoding='utf-8-sig') as f:old=unique_label(list(csv.DictReader(f)),'matchup')
 require(set(manual_labels)<=set(old),'Unmatched original feature label')
 joined=[]
 for name,r in sorted(manual_labels.items()):
  o=old[name];err={f:abs(float(r[f])-float(o[f])) for f in ['slope_diff','pfpa','z']}
  require(err['slope_diff']<1e-10 and err['pfpa']<1e-10,'Raw feature lineage conflicts')
  require(float(r['z'])!=0 and float(o['z'])!=0,'Zero Z ratio needs explicit handling')
  joined.append({'matchup':name,'archived_reference_id':o['game_id'],'join_basis':'Original label after rank/whitespace normalization; not new provider-ID authentication','condition':r['condition'],
   'slope_error':err['slope_diff'],'pfpa_error':err['pfpa'],'z_error':err['z'],'manual_implied_sd':float(r['slope_diff'])/float(r['z']),'old_implied_sd':float(o['slope_diff'])/float(o['z'])})
 with zipfile.ZipFile(x) as z:core_present='docProps/core.xml' in z.namelist()
 result={'analysis':'N20-1/N20-2a related-format and raw-feature lineage','input_sha256':{h.name:HTML_SHA,x.name:XLSX_SHA,j.name:SHAS[j.name],'dec15_features.csv':OLD_SHA},
 'html_rows':400,'html_safe_cells_compared':html_cells,'xlsx_rows':len(data),'xlsx_safe_cells_compared':sheet_cells,'xlsx_sheets':w.sheetnames,'xlsx_core_properties_present':core_present,
 'joined_matchup_labels':len(joined),'listed_labels':sum(r['condition']=='Listed' for r in joined),'if_played_labels':sum(r['condition']=='If played' for r in joined),
 'max_slope_error':max(r['slope_error'] for r in joined),'max_pfpa_error':max(r['pfpa_error'] for r in joined),'z_disagreements_above_1e_10':sum(r['z_error']>1e-10 for r in joined),'max_z_difference':max(r['z_error'] for r in joined),
 'manual_implied_sd':{'min':min(r['manual_implied_sd'] for r in joined),'max':max(r['manual_implied_sd'] for r in joined)},'old_implied_sd':{'min':min(r['old_implied_sd'] for r in joined),'max':max(r['old_implied_sd'] for r in joined)},
 'joins':joined,'new_performance_games':0,'prospective_admissions':0,'probability_model_fits':0,'missing_probability_rows_preserved':319,
 'limitations':['Exact-label/raw-feature numerical lineage does not authenticate provider IDs or historical possession.','Z normalization differs; source denominator/population/recipe remains unexplained.','Related exports are later representations, not independent quote/cutoff/training receipts.','No cash/account/wager/sizing/parlay sheets or fields examined;no model or operational changes.']}
 w.close();return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--related',required=True);p.add_argument('--manual',required=True);p.add_argument('--old-features',required=True);p.add_argument('--output',required=True);a=p.parse_args();r=audit(a.related,a.manual,a.old_features)
 with open(a.output,'x') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
