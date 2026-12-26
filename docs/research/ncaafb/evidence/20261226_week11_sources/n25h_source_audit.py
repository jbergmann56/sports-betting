"""Source/status reconciliation only. No model performance evaluation."""
import json,csv,hashlib,zipfile,re,os
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from decimal import Decimal
from n25g_retrospective import identity,norm

def changed_start(quoted,observed):
 a=datetime.fromisoformat(quoted);b=datetime.fromisoformat(observed.replace('Z','+00:00'))
 if a.tzinfo is None or b.tzinfo is None:raise ValueError('timezone required')
 return a!=b,a.astimezone(ZoneInfo('America/Chicago')).date()!=b.astimezone(ZoneInfo('America/Chicago')).date()

def projection_equal(old,new):
 if set(old)-set(new):raise ValueError('missing original field')
 return all(new[k]==v for k,v in old.items())

def run():
 root=Path('n25h_recovery');old=Path('n25e_inputs/nov08_week11_rollforward');files=[]
 for p in sorted(root.rglob('*')):
  if p.is_file():files.append({'name':p.name,'library_id':os.getxattr(p,'user.library-file-id').decode(),'size_bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
 zips=list(root.rglob('*.zip'));assert len({hashlib.sha256(p.read_bytes()).hexdigest() for p in zips})==1
 with zipfile.ZipFile(zips[0]) as z:
  assert z.testzip() is None
  common=[i.filename for i in z.infolist() if (old/i.filename).exists()];diff=[p for p in common if (old/p).read_bytes()!=z.read(p)]
 rows=list(csv.DictReader((old/'NCAAFB_WEEK11_ALL_67_GAMES_DUAL_SCORE.csv').open()));targets={r['GameID']:r for r in rows};events={e['id']:e for e in json.loads(Path('n25h_week11.json').read_text())['events']};assert set(events)==set(targets)
 changes=[];matches=0
 for gid,row in targets.items():
  c=events[gid]['competitions'][0];assert c['status']['type']['completed']
  for side,key in [('away','Away'),('home','Home')]:
   team=next(x for x in c['competitors'] if x['homeAway']==side)['team']
   if not identity(row[key],team):raise ValueError('participant mismatch')
  matches+=1;a,b=changed_start(row['KickoffCT'],events[gid]['date'])
  if a:changes.append({'game_id':gid,'quoted':row['KickoffCT'],'observed_later_start':events[gid]['date'],'date_change':b,'populated_markets':[r['Market'] for r in rows if r['GameID']==gid and r['ChampionP']]})
 standalone=list(csv.DictReader(next(root.rglob('*LINES*.csv')).open()));inputs=list(csv.DictReader((old/'inputs/quoted_lines.csv').open()));ii={r['EventID']:r for r in inputs};projection=sum(projection_equal(r,ii[r['EventID']]) for r in standalone)
 report=next(root.rglob('*MODEL_COMPARISON.md')).read_text().split('## Qualifying selections')[1].split('## Interpretation')[0];comparisons=[]
 bypair={(norm(r['Away']),norm(r['Home'])):r for r in targets.values()}
 for line in report.splitlines():
  if not line.startswith('|') or '@' not in line:continue
  cells=[x.strip() for x in line.strip('|').split('|')];a,h=cells[0].split(' @ ');q=bypair[(norm(a),norm(h))];market='ML' if cells[1].startswith('Moneyline') else 'Total';r=next(x for x in rows if x['GameID']==q['GameID'] and x['Market']==market);odds=Decimal(cells[2].replace('−','-'));price_match=bool(r['Odds']) and Decimal(r['Odds'])==odds;line_match=True if market=='ML' else bool(r['Line']) and Decimal(r['Line'])==Decimal(cells[1].split()[-1]);comparisons.append({'game_id':q['GameID'],'market':market,'stored_probability_present':bool(r['ChampionP']),'odds_match':price_match,'line_match':line_match})
 return {'night':'2026-12-25','checkpoint':'2026-12-26 05:00 Central','library_sources':files,'duplicate_zip_crc_pass':True,'standalone_common_members':len(common),'member_matches':len(common)-len(diff),'member_differences':diff,'export_bytes_equal':next(root.rglob('*ALL_67*.csv')).read_bytes()==(old/'NCAAFB_WEEK11_ALL_67_GAMES_DUAL_SCORE.csv').read_bytes(),'line_projection_matches':projection,'line_rows':len(standalone),'source_receipt':json.loads(Path('new_sources/phase7/week11_receipt.json').read_text()),'source_body_bytes':Path('n25h_week11.json').stat().st_size,'source_sha_matches_receipt':hashlib.sha256(Path('n25h_week11.json').read_bytes()).hexdigest()==json.loads(Path('new_sources/phase7/week11_receipt.json').read_text())['sha256'],'final_identity_matches':matches,'listed_start_changes':changes,'status_counts':{s:sum(r.get('ScoringStatus')==s for r in rows) for s in {r.get('ScoringStatus') for r in rows}},'prior_report_contract_comparison':comparisons,'original_execution_receipt_found':False,'new_performance_evaluations':0,'limits':['December20 receipt authenticates later archived source bytes, not pregame timing','Finalized report is a separate selected quote cohort; its performance not adopted or repeated','All original Unscored rows preserved; explicit timestamp changes not repaired']}
if __name__=='__main__':
 r=run();Path('n25h_result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ['library_sources','listed_start_changes']},indent=2))
