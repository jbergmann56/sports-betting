"""Independent Elo/margin/fatigue state reconstruction for saved NBA histories."""
from collections import defaultdict
import statistics
from datetime import date

def reconstruct(history,day,away,home,model):
 if model not in ('r3','r4'):raise ValueError('Unknown frozen semantics')
 def new():return dict(elo=1500.,previous_margin=0.,margins=[],ewma=0.,last=None,dates=[])
 states=defaultdict(new);current=None;groups=defaultdict(list)
 for r in history:
  if r['date']<day:groups[r['date']].append(r)
 for date_string,games in sorted(groups.items()):
  seasons={r['season'] for r in games}
  if len(seasons)!=1:raise ValueError('Mixed seasons on date')
  season=next(iter(seasons));today=date.fromisoformat(date_string)
  if season!=current:
   if current is not None:
    for t in states.values():
     t['elo']=1500+.65*(t['elo']-1500)
     if t['margins']:t['previous_margin']=statistics.mean(t['margins'])
     t['margins']=[];t['ewma']=t['previous_margin'] if model=='r3' else 0.
     if model=='r3':t['last']=None
   current=season
  names=[team for g in games for team in (g['home'],g['away'])]
  if len(set(names))!=len(names):raise ValueError('Same-day team collision')
  preelo={team:states[team]['elo'] for team in names}
  for g in sorted(games,key=lambda x:x['game_key']):
   h,a=g['home'],g['away'];hs,ass=float(g['home_score']),float(g['away_score'])
   expected=1/(1+10**(-(preelo[h]-preelo[a]+25)/400));shift=15*(int(hs>ass)-expected)
   states[h]['elo']+=shift;states[a]['elo']-=shift
   for team,margin in ((h,hs-ass),(a,ass-hs)):
    t=states[team];t['margins'].append(margin);t['ewma']=.1*margin+.9*t['ewma'];t['last']=today;t['dates'].append(today)
    t['dates']=[d for d in t['dates'] if (today-d).days<=5]
 target=date.fromisoformat(day)
 def snapshot(team):
  t=states[team];m=t['margins'];delta=(target-t['last']).days if t['last'] else None
  if len(m)<10:raise ValueError('Bounded audit requires ten current-season games')
  return dict(elo=t['elo'],prior_margin=t['previous_margin'],cum_margin=statistics.mean(m),ewma_margin=t['ewma'],margin5=statistics.mean(m[-5:]),margin10=statistics.mean(m[-10:]),rest=min(7,max(0,delta-1)) if delta is not None else 3,b2b=int(delta==1),three4=int(sum((target-d).days<=3 for d in t['dates'])>=2),four6=int(sum((target-d).days<=5 for d in t['dates'])>=3),games=len(m))
 h,a=snapshot(home),snapshot(away);v={k+'_diff_home':h[k]-a[k] for k in ('elo','prior_margin','cum_margin','ewma_margin','margin5','margin10','rest','b2b','three4','four6')}
 if model=='r3':
  for k in ('b2b','three4','four6'):v[k+'_diff_home']*=-1
 v['season_stage']=(h['games']+a['games'])/2
 return v,min(h['games'],a['games'])

import csv,io,json,hashlib,sqlite3,math
from pathlib import Path
def identity(row):
 return hashlib.sha256(json.dumps(tuple(row[k] for k in ['Date','Away','Home']),separators=(',',':')).encode()).hexdigest()


def load_corrections(raw):
 if hashlib.sha256(raw).hexdigest()!='2b9ce96b7f63140468e2e03acecf58dff8080ce553676e4ba0f4e007858e692a':raise ValueError('Correction master hash mismatch')
 rr=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
 result={r['Game_Key']:(float(r['Resolved_Away_Score']),float(r['Resolved_Home_Score'])) for r in rr}
 if len(rr)!=8909 or len(result)!=8909:raise ValueError('Correction master identity mismatch')
 return result

def audit(database,manifest,correction_bytes=None):
 corrections=load_corrections(correction_bytes) if correction_bytes is not None else None
 p=Path(database)
 if hashlib.sha256(p.read_bytes()).hexdigest()!=manifest['database_sha256']:raise ValueError('Database mismatch')
 c=sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True);cache={};pins=set();records=[];min_games=[]
 def read(run,name,expected):
  if name not in ['features_r3.csv','features_r4.csv'] and not name.startswith('inputs/nba_history_through_'):raise ValueError('Source outside whitelist')
  k=(run,name)
  if k not in cache:
   sha=c.execute('select source_sha256 from md_run_inputs where run_id=? and stage_path=?',(run,name)).fetchone()[0];b=b''.join(x[0] for x in c.execute('select data from md_source_file_chunks where sha256=? order by chunk_no',(sha,)))
   if sha!=expected or hashlib.sha256(b).hexdigest()!=sha:raise ValueError('Pin mismatch')
   cache[k]=list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))));pins.add(sha)
  return cache[k]
 for item in manifest['candidates']:
  run=item['run_id'];names=[x[0] for x in c.execute("select stage_path from md_run_inputs where run_id=? and stage_path like 'inputs/nba_history_through_%'",(run,))]
  if len(names)!=1:raise ValueError('History ambiguity')
  history=read(run,names[0],item['source_sha256']['history'])
  if max(r['date'] for r in history)>=item['game_date']:raise ValueError('History cutoff violation')
  for model in ['r3','r4']:
   rows=read(run,'features_'+model+'.csv',item['features'][model]['source_sha256']);matched=[r for r in rows if identity(r)==item['candidate_sha256']]
   if len(matched)!=1:raise ValueError('Feature key mismatch')
   row=matched[0];effective=history
   if model=='r3' and corrections is not None:
    effective=[dict(g,away_score=str(corrections[g['game_key']][0]),home_score=str(corrections[g['game_key']][1])) if g['game_key'] in corrections else g for g in history]
   rebuilt,n=reconstruct(effective,row['Date'],row['Away'],row['Home'],model);min_games.append(n)
   for name,v in rebuilt.items():
    original=float(row['f_'+name]);delta=abs(v-original)
    if not math.isfinite(delta):raise ValueError('Nonfinite feature')
    records.append((model,name,delta,delta<=1e-10))
 c.close()
 if len(manifest['candidates'])!=28 or len(records)!=616:raise ValueError('Unexpected coverage')
 groups=[]
 for model in ['r3','r4']:
  rr=[r for r in records if r[0]==model];groups.append(dict(model=model,checks=len(rr),passed=sum(r[3] for r in rr),max_absolute_difference=max(r[2] for r in rr)))
 return dict(correction_master_sha256='2b9ce96b7f63140468e2e03acecf58dff8080ce553676e4ba0f4e007858e692a' if corrections is not None else None,feature_mismatches={model:{name:dict(failures=sum(not x[3] for x in records if x[0]==model and x[1]==name),max_absolute_difference=max(x[2] for x in records if x[0]==model and x[1]==name)) for name in sorted({x[1] for x in records if x[0]==model and not x[3]})} for model in ['r3','r4']},candidate_games=28,features_per_model_game=11,checks=len(records),passed=sum(x[3] for x in records),tolerance=1e-10,verified_unique_source_pins=len(pins),minimum_prior_current_season_games=min(min_games),groups=groups,validation_class='PINNED_HISTORY_TO_MARGIN_ML_FEATURE_CONSISTENCY',scope_exclusions=['season-opening output population','historical data authenticity','exact training/selection provenance'])
