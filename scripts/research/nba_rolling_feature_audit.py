"""Independent current-season feature reconstruction from pinned histories.

Checks 18 totals inputs only. Does not fit models or access evaluation outcomes.
"""
import csv,io,json,hashlib,sqlite3,statistics,math
from pathlib import Path
from datetime import date

def identity(row):
 return hashlib.sha256(json.dumps(tuple(row[k] for k in ['Date','Away','Home']),separators=(',',':')).encode()).hexdigest()

def reconstruct(history,day,away,home):
 prior=[r for r in history if r['date']<day]
 if not prior:raise ValueError('No prior history')
 last=max(r['date'] for r in prior);seasons={r['season'] for r in prior if r['date']==last}
 if len(seasons)!=1:raise ValueError('Ambiguous current season')
 season=seasons.pop();current=sorted((r for r in prior if r['season']==season),key=lambda r:(r['date'],r['game_key']))
 values={};counts=[];target=date.fromisoformat(day)
 for side,team in [('away',away),('home',home)]:
  games=[r for r in current if team in (r['away'],r['home'])]
  if len(games)<10:raise ValueError('This bounded audit requires ten current-season games')
  if len({r['date'] for r in games})!=len(games):raise ValueError('Same-day team collision')
  counts.append(len(games));points=[(float(g['home_score']),float(g['away_score'])) if g['home']==team else (float(g['away_score']),float(g['home_score'])) for g in games]
  for window in [5,10]:
   values[f'{side}_pf{window}']=statistics.mean(x[0] for x in points[-window:]);values[f'{side}_pa{window}']=statistics.mean(x[1] for x in points[-window:])
  days=[(target-date.fromisoformat(g['date'])).days for g in games];delta=days[-1]
  values[side+'_rest']=min(7,max(0,delta-1));values[side+'_b2b']=int(delta==1)
  values[side+'_3in4']=int(sum(d<=3 for d in days)>=2);values[side+'_4in6']=int(sum(d<=5 for d in days)>=3)
 values['season_stage']=statistics.mean(counts);values['league_avg_total']=statistics.mean(float(g['away_score'])+float(g['home_score']) for g in current)
 return values,min(counts)

def audit(database,manifest):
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
   row=matched[0];rebuilt,n=reconstruct(history,row['Date'],row['Away'],row['Home']);min_games.append(n)
   for name,v in rebuilt.items():
    original=float(row['f_'+name]);delta=abs(v-original)
    if not math.isfinite(delta):raise ValueError('Nonfinite feature')
    records.append((model,name,delta,delta<=1e-10))
 c.close()
 if len(manifest['candidates'])!=28 or len(records)!=1008:raise ValueError('Unexpected coverage')
 groups=[]
 for model in ['r3','r4']:
  rr=[r for r in records if r[0]==model];groups.append(dict(model=model,checks=len(rr),passed=sum(r[3] for r in rr),max_absolute_difference=max(r[2] for r in rr)))
 return dict(candidate_games=28,features_per_model_game=18,checks=len(records),passed=sum(x[3] for x in records),tolerance=1e-10,verified_unique_source_pins=len(pins),minimum_prior_current_season_games=min(min_games),groups=groups,validation_class='PINNED_HISTORY_TO_TOTAL_FEATURE_CONSISTENCY',scope_exclusions=['Elo','margin/EWMA features','season-opening fallback','historical data authenticity','exact training/selection provenance'])
