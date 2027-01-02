"""Archived dependency closure only; never execute fitting or scoring code."""
import csv,hashlib,io,json,zipfile
from pathlib import Path
PIN='d26edebb597baa5aafa9a470380546fda084d5aba9f6041ad79c1dc16aab84c5'
OLD='021852c4f025e4696f6b6161daae37347edee8d8e430a72201a7af45f0683b2e'
P='slope_calibration_oct23/'
MISSING=['analyze.py','outer_predictions.csv','training_prequential_predictions.csv','nested_choices.csv']
def sha(b):return hashlib.sha256(b).hexdigest()
def need(c,m):
 if not c:raise ValueError(m)
def archive(raw):
 z=zipfile.ZipFile(io.BytesIO(raw));need(len(z.namelist())==len(set(z.namelist())),'duplicate archive member');return z
def shared(a,b):
 names=sorted(set(a.namelist())&set(b.namelist()))
 need(all(a.read(n)==b.read(n) for n in names),'shared member differs')
 return names
def audit(raw,old):
 need(sha(raw)==PIN and sha(old)==OLD,'archive pin')
 a,b=archive(raw),archive(old);links=shared(a,b);src=json.loads(a.read(P+'source_hash.json'));target='segmentation_scoring_oct23/strict_close_universe.csv'
 need(src['source'].endswith('/outputs/'+target),'source relative binding')
 need(sha(a.read(target))==src['sha256'],'upstream source hash')
 restored=[P+n for n in MISSING if P+n in a.namelist()];need(len(restored)==4,'annual fold members missing')
 deps=[target,'segmentation_scoring_oct23/betsheet.csv'];need(all(n in a.namelist() for n in deps),'analysis input missing')
 counts={n:len(list(csv.DictReader(io.StringIO(a.read(n).decode('utf-8-sig'))))) for n in [target,P+'outer_predictions.csv',P+'training_prequential_predictions.csv',P+'nested_choices.csv']}
 return {'night':'2027-01-01','slot_date':'2027-01-02','slot':'05:00','archive':{'filename':'NCAAFB_SLOPE_CALIBRATION_SUPPORT.zip','bytes':len(raw),'sha256':sha(raw),'members':len(a.namelist())},'previously_missing_restored':restored,'shared_members_byte_identical':links,'analysis_inputs_present':deps,'upstream_source':{'path':target,'sha256':src['sha256']},'saved_row_counts_not_new_samples':counts,'member_hashes':{n:sha(a.read(n)) for n in a.namelist()},'archived_analysis_executed':False,'original_august_or_final_selected_producer_verified':False,'independent_timing_certified':False,'new_probability_scores':0,'new_fits':0,'bootstrap_replays':0,'authority_changed':False}
def inputs():return next(Path('slope5_originals').rglob('*.zip')).read_bytes(),next(Path('continuous4_originals').rglob('*.zip')).read_bytes()
if __name__=='__main__':
 r=audit(*inputs());Path('docs/research/ncaafb/evidence/slope_support_closure_20270102_0500.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='member_hashes'},indent=2))
