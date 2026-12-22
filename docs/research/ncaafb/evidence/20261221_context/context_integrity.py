"""Saved context provenance/coverage audit. No context claims or model results adopted."""
import argparse,csv,hashlib,json
from pathlib import Path
from datetime import datetime
from collections import Counter
def require(x,msg):
 if not x:raise ValueError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def rows(p):
 with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def clock(s):return datetime.fromisoformat(s.replace('Z','+00:00'))
def timed(seal,obs,start):return clock(seal)<clock(obs)<clock(start)
def bundle(p):return hashlib.sha256(''.join(sha(f) for f in sorted(p.iterdir())).encode()).hexdigest()
def audit(root='context_originals',prior='new_sources/phase7'):
 p=Path(root);q=Path(prior);require(sha(p/'review/report.json')=='c478b2d98ee58435b32b770fff0b53416c80bf5932d9cd3ac03692cd1711d2a8','Report pin');report=read(p/'review/report.json')
 require(sha(q/'lock.json')==report['phase7']=='c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b','Lock binding');lock=read(q/'lock.json');require(sha(q/'forward.csv')==lock['hashes']['forward.csv'],'Forward hash')
 for name,h in report['files'].items():require(sha(p/'review'/name)==h,'CSV hash')
 sources={};urlmap={}
 for key,meta in report['sources'].items():
  require(read(p/'sources'/str(key+'.json'))==meta,'Source metadata differs');actual=sha(p/'sources'/str(key+'.html'))
  sources[key]={'url':meta['url'],'observed':meta['observed'],'expected_sha256':meta['sha256'],'actual_sha256':actual,'body_matches':actual==meta['sha256']};urlmap[meta['url']]=key
 locked={r['espn_id']:r for r in rows(q/'forward.csv')};teams=rows(p/'review/team_context.csv');gaps=rows(p/'review/market_gaps.csv');ids={r['espn_id'] for r in teams}
 require(ids<={*locked} and ids=={r['espn_id'] for r in gaps},'Context roster mismatch');require(Counter(r['espn_id'] for r in teams)=={i:2 for i in ids},'Team-row population')
 require(len({(r['espn_id'],r['team']) for r in teams})==len(teams),'Duplicate team row');require(len(gaps)==len(ids),'Duplicate gap row')
 for r in gaps:require(clock(r['kickoff'])==clock(locked[r['espn_id']]['start_utc']),'Kickoff differs')
 flags=['portal','opt_out','injury','suspension','head_coach','assistant','qb_flag','qb_portal'];counts={}
 for f in flags:
  require(all(r[f].isdigit() for r in teams),'Invalid annotation count');counts[f]=sum(int(r[f])>0 for r in teams)
 require(counts==report['team_flags'],'Annotation aggregate differs');require(all(r['use']=='POST_FREEZE_CONTEXT_ONLY' for r in teams),'Context-use state')
 links=[]
 for r in teams:
  for field in ['source','crosscheck']:
   if not r[field]:continue
   key=urlmap[r[field]];s=sources[key];links.append({'source':key,'body_matches':s['body_matches'],'postfreeze_prestart_recorded':timed(lock['sealed'],s['observed'],locked[r['espn_id']]['start_utc'])})
 agg=bundle(p/'sources');bad=[k for k,s in sources.items() if not s['body_matches']]
 return {'analysis':'N21-2b context integrity and coverage','report_sha256':sha(p/'review/report.json'),'raw_sources':sources,'matching_bodies':len(sources)-len(bad),'mismatched_bodies':bad,'bundle_expected':report['snapshot'],'bundle_actual':agg,'bundle_matches':agg==report['snapshot'],
 'context_game_ids':len(ids),'locked_game_ids':len(locked),'team_rows':len(teams),'context_only_rows':len(teams),'missing_locked_games':[{'espn_id':i,'matchup':locked[i]['matchup']} for i in sorted(set(locked)-ids)],'annotation_team_counts':counts,
 'generic_unverified_participation_rows':sum(r['context']=='Participation not independently verified' for r in teams),'nonblank_crosschecks':sum(bool(r['crosscheck']) for r in teams),'source_row_links':len(links),'body_verified_row_links':sum(x['body_matches'] for x in links),'recorded_postfreeze_prestart_links':sum(x['postfreeze_prestart_recorded'] for x in links),
 'observed_range':[min(s['observed'] for s in sources.values()),max(s['observed'] for s in sources.values())],'p7_seal':lock['sealed'],'report_checked':report['checked'],'new_outcome_games':0,'prospective_admissions':0,'models_fit':0,'fully_authenticated_context_bundle':not bad and agg==report['snapshot'],
 'limits':['Two retrieved source bodies fail pins; aggregate bundle is not authenticated.','Recorded source clocks are post-freeze,prestart metadata; not evidence of original feature-cutoff possession.','Flags are overlapping tracker annotations,not verified player participation; no model effects estimated.','CSV team rows lack explicit participant IDs; exact ESPN event/kickoff mapping is not independent team-ID authentication.']}
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--root',default='context_originals');a.add_argument('--prior',default='new_sources/phase7');a.add_argument('--output',required=True);x=a.parse_args();r=audit(x.root,x.prior)
 with open(x.output,'x') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
