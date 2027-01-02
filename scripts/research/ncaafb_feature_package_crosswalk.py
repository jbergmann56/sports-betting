"""Football-only manifest and source-version audit; no builder/scorer execution."""
import csv,hashlib,io,json,zipfile
from collections import Counter
from pathlib import Path
PIN='77d7637777806501e8bf47b62003e7d48864d85bf0a4cd63ee5e23287f2ac46a'
ROOT='GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112/'
A='NCAAFB/nov02_production_feature_rebuild/'
B='NCAAFB/nov08_week11_rollforward/'
def sha(b):return hashlib.sha256(b).hexdigest()
def need(c,m):
 if not c:raise ValueError(m)
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def semantic(b):return Counter(tuple((k,v) for k,v in sorted(r.items()) if k!='Source') for r in rows(b))
def verify_manifest(z,manifest):
 selected=[r for r in manifest if r['path'].startswith('NCAAFB/')]
 need(len({r['path'] for r in selected})==len(selected),'duplicate football manifest path')
 for r in selected:
  b=z.read(ROOT+r['path']);need(sha(b)==r['sha256'] and len(b)==int(r['bytes']),'football manifest mismatch')
 return selected
def audit(raw,prior):
 need(sha(raw)==PIN,'feature package pin')
 need(sha(prior)=='d69c731fe77421e122f95f854298c64cbe2417d3bd0e9fd25b017136ca958fdb','prior archive pin')
 z=zipfile.ZipFile(io.BytesIO(raw));q=zipfile.ZipFile(io.BytesIO(prior));names=z.namelist()
 need(len(set(names))==len(names),'duplicate archive members')
 manifest=verify_manifest(z,rows(z.read(ROOT+'FILE_SHA256.csv')))
 football={n[len(ROOT):] for n in names if n.startswith(ROOT+'NCAAFB/')}
 need(football=={r['path'] for r in manifest},'football manifest coverage')
 oldhash=json.loads(z.read(ROOT+A+'FILE_HASHES.json'));stale=[]
 for n,h in oldhash.items():
  actual=sha(z.read(ROOT+A+n))
  if actual!=h:stale.append({'path':n,'declared_sha256':h,'actual_sha256':actual})
 changed=[n for n in q.namelist() if q.read(n)!=z.read(ROOT+B+n)]
 need(changed==['results/week10_result_provenance.csv'],'unexpected prior archive differences')
 n=changed[0];ob=q.read(n);nb=z.read(ROOT+B+n)
 need(semantic(ob)==semantic(nb),'provenance semantic multiset changed')
 deps=[]
 for n in ['results/updated_schedule2026.csv','results/features_weeks8_10.csv']:
  b=z.read(ROOT+B+n);need(b==z.read(ROOT+A+n),'copied dependency bytes differ')
  r=rows(b);need(len(r)==len({v['game_id'] for v in r}),'duplicate dependency game ID')
  deps.append({'path':n,'bytes':len(b),'sha256':sha(b),'rows':len(r),'same_nov02_bytes':True})
 return {'night':'2027-01-01','slot_date':'2027-01-02','slot':'02:00','package':{'bytes':len(raw),'sha256':sha(raw),'members':len(names),'metadata_version':'1'},
 'football_manifest_verified':len(manifest),'football_members':len(football),'lineage':[r for r in rows(z.read(ROOT+'LINEAGE.csv')) if r['sport']=='NCAAFB'],
 'nov02_internal_manifest':{'entries':len(oldhash),'matching':len(oldhash)-len(stale),'mismatches':stale},
 'nov08_prior_crosswalk':{'prior_members':len(q.namelist()),'byte_identical':len(q.namelist())-len(changed),'changed':changed,'provenance_semantic_multiset_equal':True,'provenance_rows':len(rows(nb)),'unique_game_ids':len({r['game_id'] for r in rows(nb)}),'position_game_id_differences':sum(x['game_id']!=y['game_id'] for x,y in zip(rows(ob),rows(nb))),'extra_members':sorted({n[len(ROOT+B):] for n in names if n.startswith(ROOT+B)}-set(q.namelist()))},
 'recovered_dependencies':deps,'football_manifest':manifest,'original_august_execution_receipt_verified':False,'independent_timing_certified':False,'new_admissions':0,'probabilities_rescored':0,'fits':0,'authority_changed':False}
def inputs():return Path('feature2_originals/Gambling/GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip').read_bytes(),Path('authority1_football.zip').read_bytes()
if __name__=='__main__':
 r=audit(*inputs());Path('docs/research/ncaafb/evidence/feature_package_crosswalk_20270102_0200.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ['football_manifest','lineage']},indent=2))
