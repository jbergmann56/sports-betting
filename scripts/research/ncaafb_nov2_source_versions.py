"""Pinned original-versus-recovery output comparison; no producer/scorer replay."""
import csv,io,json,hashlib,zipfile
from collections import Counter
from decimal import Decimal,InvalidOperation
from pathlib import Path
OLD='4efdb983fa5f2cea1bcaceb6f5b44aa47aa876a8cf9b8df5763419027763b320'
NEW='77d7637777806501e8bf47b62003e7d48864d85bf0a4cd63ee5e23287f2ac46a'
PREFIX='GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112/NCAAFB/nov02_production_feature_rebuild/'
def sha(b):return hashlib.sha256(b).hexdigest()
def need(c,m):
 if not c:raise ValueError(m)
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def compare(a,b,keys,ignore=()):
 aa,bb=rows(a),rows(b);need(list(aa[0])==list(bb[0]),'schema changed')
 def idx(rr):
  d={tuple(r[k] for k in keys):r for r in rr};need(len(d)==len(rr),'duplicate key');return d
 x,y=idx(aa),idx(bb);need(set(x)==set(y),'ID population changed')
 count=Counter();maxd={};null=0;other=0;ignored=0;changed=set()
 for k,r in x.items():
  for c,v in r.items():
   w=y[k][c]
   if v==w:continue
   if c in ignore:ignored+=1;continue
   changed.add(k)
   if (v=='')!=(w==''):null+=1;continue
   try:d=abs(Decimal(v)-Decimal(w));need(d.is_finite(),'nonfinite difference');count[c]+=1;maxd[c]=max(maxd.get(c,Decimal(0)),d)
   except InvalidOperation:other+=1
 return {'rows':len(aa),'unique_keys':len(x),'schema_equal':True,'key_sets_equal':True,'changed_keys_excluding_ignored':len(changed),'numeric_cell_differences':dict(count),'maximum_absolute_numeric_difference':{c:str(v) for c,v in maxd.items()},'null_pattern_changes':null,'other_text_changes':other,'ignored_source_path_changes':ignored}
def audit(ob,nb):
 need(sha(ob)==OLD and sha(nb)==NEW,'source archive pin')
 o=zipfile.ZipFile(io.BytesIO(ob));n=zipfile.ZipFile(io.BytesIO(nb));m=json.loads(o.read('FILE_HASHES.json'))
 need(all(sha(o.read(k))==v for k,v in m.items()),'original manifest mismatch')
 differences=[f for f in o.namelist() if o.read(f)!=n.read(PREFIX+f)]
 expected=['results/feature_parity.csv','results/features_weeks8_10.csv','results/result_update_provenance.csv','results/weekly_ratings.csv']
 need(sorted(differences)==expected,'unexpected changed members')
 result={}
 for f in expected:
  key=['Week','Team'] if 'weekly_ratings' in f else ['GameID'] if 'provenance' in f else ['game_id']
  a,b=o.read(f),n.read(PREFIX+f);r=compare(a,b,key,('Source',) if 'provenance' in f else ())
  r.update(original_bytes=len(a),recovery_bytes=len(b),original_sha256=sha(a),recovery_sha256=sha(b),old_manifest_matches_original=True);result[f]=r
 return {'night':'2027-01-01','slot_date':'2027-01-02','slot':'03:00','original_archive':{'filename':'NCAAFB_CHAMPION_CHALLENGER_TIERS_20261102.zip','bytes':len(ob),'sha256':sha(ob),'members':len(o.namelist()),'manifest_matches':len(m),'manifest_entries':len(m)},'recovery_archive_sha256':sha(nb),'byte_identical_members':len(o.namelist())-len(differences),'compared_outputs':result,'original_execution_or_independent_timing_certified':False,'new_probabilities_scored':0,'fits':0,'bootstrap_replays':0,'authority_changed':False}
def inputs():return next(Path('nov2_3_originals').rglob('*.zip')).read_bytes(),Path('feature2_originals/Gambling/GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip').read_bytes()
if __name__=='__main__':
 r=audit(*inputs());Path('docs/research/ncaafb/evidence/nov2_source_versions_20270102_0300.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
