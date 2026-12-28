"""Targeted stored-field/identity availability audit. No feature reconstruction."""
import argparse,csv,hashlib,io,json
from pathlib import Path
from zipfile import ZipFile

def sha(b):return hashlib.sha256(b).hexdigest()
def checked(b,pin):
 if sha(b)!=pin:raise ValueError('Hash mismatch')
 return b

def availability(rows,key='event'):
 years=sorted({str(r.get('year','')) for r in rows})
 required={'year','week',key,'strength','points','margin','total'}
 columns=set(rows[0]) if rows else set()
 y=[r for r in rows if r.get('year')=='2023']
 return dict(rows=len(rows),years=years,year2023_rows=len(y),year2023_unique_ids=len({r.get(key,'') for r in y if r.get(key,'')}),
             required_tuple_fields_present=required<=columns,missing_tuple_fields=sorted(required-columns),
             has_strength='strength' in columns,has_points='points' in columns)

def safe_legacy(rows,target_ids):
 # Deliberately retain only identity coverage; no wagering/account values.
 y=[r for r in rows if r.get('year')=='2023'];ids={r.get('Source Game ID','') for r in y if r.get('Source Game ID','')}
 return dict(rows=len(rows),year2023_rows=len(y),year2023_nonblank_source_ids=len(ids),exact_source_id_overlap=len(ids&set(target_ids)),
             has_strength=bool(rows) and 'strength' in rows[0],has_points=bool(rows) and 'points' in rows[0],
             identifier_normalization='none; exact stored string equality only',wagering_values_retained=False)

def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))

def audit(package,migration):
 pb=checked(Path(package).read_bytes(),'723d7bebefb36a530bff28aacda27a7eb09656ed65da8b26fcac863cd95173c5')
 mb=checked(Path(migration).read_bytes(),'dcb419a078af9848d80fb7da23146e410cfc8186fb1ee207d52b3697e23e2968')
 selected={};target_ids=set()
 with ZipFile(io.BytesIO(pb)) as z:
  for name,pin in [('data/p6_validation.csv','adbeecf23f6985f73297839985332a118da82d6531459e5c239ff4631be3b581'),('data/p7_season_tests.csv','9e5551b2a5fa31dbf6b328230c2bb3bab8c48dd4bfb7cd1d5d6300cfbcdde672'),('data/w8/historical.csv','3c924fec4afdd8d2742368917dbc3fb206f40c95a27bcc21b33a3ffb375fbec0')]:
   b=checked(z.read(name),pin);rows=read(b);key='id' if name.endswith('historical.csv') else 'event'
   selected[name]=dict(bytes=len(b),sha256=sha(b),**availability(rows,key))
   if name.endswith('p6_validation.csv'):target_ids={r['event'] for r in rows if r['year']=='2023'}
  code=z.read('plan_b.py').decode();references=[x.strip() for x in code.splitlines() if ('training.csv' in x or 'p7_season_tests.csv' in x or 'calibration.json' in x)]
 with ZipFile(io.BytesIO(mb)) as z:
  legacy=[]
  for name,pin in [('sources/attachments/NCAAFB_DB_CLEAN(3).csv','271b7290340747a5501a18728620de9485873a2922579852f944ecdef7272d23'),('sources/attachments/NCAAFB_MASTER_RECONSTRUCTION_STAGING(2).csv','28f8e165afd35560ac9e32ad4e0919bea35f6f2c061e98c65f49d32e6d627784')]:
   b=checked(z.read(name),pin);legacy.append(dict(member=name,bytes=len(b),sha256=sha(b),**safe_legacy(read(b),target_ids)))
 return dict(night='2026-12-27',item='N27-1b',scope='New targeted field/pointer inspection using prior inventories; no repeated global inventory',
             target_2023_events=len(target_ids),target_training_sha256='e20882892f823d816dcc6ccc2fb3926d162bacc5cd9ab6abe7fb55d527ce6891',
             selected_exports=selected,legacy_candidates=legacy,static_archive_script_references=references,
             original_2023_tuple_export_recovered=False,feature_values_regenerated=False,training_hash_reproduced=False,performance_recomputed=False)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for k in ('package','migration','output'):p.add_argument('--'+k,required=True)
 a=p.parse_args();r=audit(a.package,a.migration);Path(a.output).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
