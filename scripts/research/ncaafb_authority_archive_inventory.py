"""Read-only football archive integrity, dependency and duplicate-evidence audit."""
import csv,hashlib,io,json,zipfile
from collections import Counter,defaultdict
from decimal import Decimal
from pathlib import Path
OUTER='6d1ad03b2bfcca1bbc87e34d65be0ec5c2f5ec03f04893a06db52e58e6917de6'
ROOT='GAMBLING_RECOVERED_AUTHORITIES_20261117/'
NAME='NCAAFB_week11_complete_dual_score.zip'
def sha(b):return hashlib.sha256(b).hexdigest()
def need(c,m):
 if not c:raise ValueError(m)
def archive(b):
 z=zipfile.ZipFile(io.BytesIO(b));names=z.namelist();need(len(names)==len(set(names)),'duplicate archive member');return z
def rows(z,n):return list(csv.DictReader(io.StringIO(z.read(n).decode('utf-8-sig'))))
def provenance(pr,schedule):
 groups=defaultdict(list)
 for r in pr:groups[r['game_id']].append((Decimal(r['AwayScore']),Decimal(r['HomeScore'])))
 need(all(len(set(v))==1 for v in groups.values()),'conflicting duplicate final evidence')
 s={r['game_id']:r for r in schedule};need(set(groups)<=set(s),'provenance ID absent from schedule')
 need(all((Decimal(s[k]['away_points']),Decimal(s[k]['home_points']))==v[0] for k,v in groups.items()),'provenance score differs from saved schedule')
 return groups
def audit(raw):
 need(sha(raw)==OUTER,'outer source pin');z=archive(raw)
 manifest=json.loads(z.read(ROOT+'ORIGINAL_ARCHIVE_SHA256.json'))[NAME]
 inner=z.read(ROOT+'original_archives/'+NAME)
 need(sha(inner)==manifest['sha256'] and len(inner)==manifest['size_bytes'],'nested manifest pin')
 q=archive(inner);need(len(q.namelist())==manifest['zip_members'],'nested member count')
 feature=rows(q,'results/features_weeks8_11.csv');schedule=rows(q,'results/schedule_through_week10.csv');pr=rows(q,'results/week10_result_provenance.csv')
 for r in [feature,schedule]:need(len({x['game_id'] for x in r})==len(r),'duplicate game ID')
 groups=provenance(pr,schedule);s={r['game_id']:r for r in schedule}
 verification=json.loads(q.read('VERIFICATION.json'))
 authority=json.loads(q.read('inputs/authority.json'))
 deps=['results/updated_schedule2026.csv','results/features_weeks8_10.csv','inputs/evidence/replay.py','ratings_tail.py','week10.json','nov7.json']
 return {'night':'2027-01-01','slot_date':'2027-01-02','slot':'01:00','outer':{'bytes':len(raw),'sha256':sha(raw),'members':len(z.namelist())},
 'football':{'filename':NAME,'bytes':len(inner),'sha256':sha(inner),'members':len(q.namelist()),'manifest_match':True},
 'member_hashes':{n:sha(q.read(n)) for n in sorted(q.namelist())},
 'features':{'rows':len(feature),'unique_ids':len({x['game_id'] for x in feature}),'week_counts':dict(Counter(r['week'] for r in feature))},
 'schedule':{'rows':len(schedule),'unique_ids':len(s)},
 'result_provenance':{'rows':len(pr),'unique_ids':len(groups),'redundant_rows':len(pr)-len(groups),'repeated_id_count':sum(len(v)>1 for v in groups.values()),'max_rows_per_id':max(map(len,groups.values())),'score_conflicts':0,'schedule_score_matches':len(groups)},
 'builder_dependencies_present':[n for n in deps if n in q.namelist()],
 'builder_dependencies_missing':[n for n in deps if n not in q.namelist()],
 'saved_claims_not_reexecuted':{k:verification[k] for k in ['Games','MarketRows','PriorFeatureParityGames','MaxPriorSlopeError','MaxPriorZError','QuoteCaptureCT','FeatureAsOf','CalibrationRefit']},
 'safe_authority_projection':{k:authority[k] for k in ['ModelVersion','Scope','TrainingPopulation','ProspectiveValidationCaveat']},
 'scope_limits':'Nested weekly scoring snapshot and later recovery catalog; not original August producer or execution indexes; no independent timestamp certification',
 'new_forecast_scores':0,'model_fits':0,'bootstrap_replays':0,'authority_changed':False}
def inputs():return Path('authority1_originals/Gambling/GAMBLING_RECOVERED_AUTHORITIES_EXISTING_MODELS_20261117.zip').read_bytes()
if __name__=='__main__':
 r=audit(inputs());Path('docs/research/ncaafb/evidence/authority_archive_inventory_20270102_0100.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ['member_hashes','safe_authority_projection']},indent=2))
