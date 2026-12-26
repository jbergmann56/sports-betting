"""Retrospective evaluation of unchanged archived probabilities, without fitting."""
import csv,json,re,unicodedata,hashlib,math
from pathlib import Path
from decimal import Decimal
from datetime import datetime
from zoneinfo import ZoneInfo
import numpy as np

def norm(s):
 s=re.sub(r'\(#[0-9]+\)','',s)
 return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower())
ALIASES={'miamiohio':'miamioh','southernmississippi':'southernmiss','connecticut':'uconn','appalachianstate':'appstate','middletennesseestate':'middletennessee','centralflorida':'ucf','ullafayette':'louisiana','samhoustonstate':'samhouston','mississippi':'olemiss','miamiflorida':'miami'}
def identity(name,team):
 n=norm(name);n=ALIASES.get(n,n)
 return n in {norm(team.get(k,'')) for k in ['displayName','shortDisplayName','location']} - {''}
def implied(o):
 o=Decimal(str(o));return float(-o/(100-o) if o<0 else 100/(100+o))
def settle(market,selection,line,away,home,ascore,hscore):
 if market=='Total':v=Decimal(ascore)+Decimal(hscore)-Decimal(line);return -v if selection=='Under' else v if selection=='Over' else (_ for _ in ()).throw(ValueError('bad total side'))
 if norm(selection) not in [norm(away),norm(home)]:raise ValueError('selection identity')
 v=Decimal(ascore)-Decimal(hscore)
 if norm(selection)==norm(home):v=-v
 return v+Decimal(line) if market=='Spread' else v

def ingest_finals(paths):
 finals={};conf=[];sources=[]
 for path in paths:
  d=json.loads(path.read_text());hit=0
  for e in d.get('events',[d.get('header',{})]):
   if not e.get('id'):continue
   c=e['competitions'][0]
   if not c['status']['type']['completed']:continue
   a=next(x for x in c['competitors'] if x['homeAway']=='away');h=next(x for x in c['competitors'] if x['homeAway']=='home');v=(int(a['score']),int(h['score']))
   if e['id'] in finals and (finals[e['id']]['away_score'],finals[e['id']]['home_score'])!=v:raise ValueError('conflicting final')
   if e['id'] in finals and any(str(finals[e['id']][side].get('id'))!=str(team.get('id')) for side,team in [('away',a['team']),('home',h['team'])]):raise ValueError('conflicting participant IDs')
   finals[e['id']]={'away':a['team'],'home':h['team'],'away_score':v[0],'home_score':v[1],'date':c.get('date',e.get('date'))};hit+=1
  sources.append({'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'final_observations':hit})
 return finals,sources

def probability(p):
 v=float(p)
 if not 0<v<1:raise ValueError('invalid probability')
 return v

def metrics(rows):
 out={}
 for market in ['Spread','ML','Total']:
  cohort=[x for x in rows if x['market']==market and x['settlement']!='PUSH'];n=len(cohort)
  if not n:continue
  y=np.array([x['y'] for x in cohort]);arr={k:np.array([x[k] for x in cohort]) for k in ['champion','challenger','market_p']};b={k:(v-y)**2 for k,v in arr.items()};ll={k:-(y*np.log(v)+(1-y)*np.log(1-v)) for k,v in arr.items()}
  rng=np.random.default_rng(20261226);draw=rng.integers(0,n,(10000,n));pairs={}
  for label,a,c in [('champion_minus_market','champion','market_p'),('challenger_minus_market','challenger','market_p'),('challenger_minus_champion','challenger','champion')]:
   diff=b[a]-b[c];boot=diff[draw].mean(axis=1);pairs[label]={'brier_difference':float(diff.mean()),'nominal_95_interval':np.quantile(boot,[.025,.975]).tolist()}
  out[market]={'n_decisive_games':n,'wins':int(y.sum()),'losses':int(n-y.sum()),'pushes':sum(x['settlement']=='PUSH' for x in rows if x['market']==market),'brier':{k:float(v.mean()) for k,v in b.items()},'log_loss':{k:float(v.mean()) for k,v in ll.items()},'paired_brier':pairs}
 return out

def run(root):
 first=root/'nov02_production_feature_rebuild';later=root/'nov08_week11_rollforward'
 finals,sources=ingest_finals([later/'week10.json',later/'nov7.json',*sorted((later/'finals').glob('*.json'))]);board=list(csv.DictReader((first/'results/CURRENT_PRICED_FEATURES.csv').open()));quotes={x['game_id']:x for x in board};pred=list(csv.DictReader((first/'results/ALL_62_GAMES_BOTH_MODEL_TIERS.csv').open()));
 if len(quotes)!=len(board) or len({(x['GameID'],x['Market']) for x in pred})!=len(pred):raise ValueError('duplicate forecast or target')
 admitted=[];aliases=[];start_changes=[]
 for gid,q in quotes.items():
  f=finals[gid]
  for side,col in [('away','Away'),('home','Home')]:
   if not identity(q[col],f[side]):raise ValueError('participant mismatch '+gid+' '+q[col])
   if norm(q[col]) in ALIASES:aliases.append({'game_id':gid,'side':side,'quoted':q[col],'source_location':f[side].get('location')})
  start=datetime.fromisoformat(q['KickoffCT']).replace(tzinfo=ZoneInfo('America/Chicago'));actual=datetime.fromisoformat(f['date'].replace('Z','+00:00'))
  if start.date()!=actual.astimezone(ZoneInfo('America/Chicago')).date():raise ValueError('game date mismatch')
  if start!=actual:start_changes.append({'game_id':gid,'quoted_start':start.isoformat(),'archived_final_start':actual.isoformat()})
  admitted.append(gid)
 rows=[];missing={m:0 for m in ['Spread','ML','Total']}
 for r in pred:
  if not r['ChampionP'] or not r['ChallengerP']:missing[r['Market']]+=1;continue
  q=quotes[r['GameID']];f=finals[r['GameID']]
  if any(norm(r[k])!=norm(q[k]) for k in ['Away','Home']):raise ValueError('forecast participant conflict')
  away=norm(r['Selection'])==norm(r['Away'])
  if r['Market']=='ML':o=q['AwayML' if away else 'HomeML'];other=q['HomeML' if away else 'AwayML'];line='0'
  elif r['Market']=='Spread':o=q['AwaySpreadOdds' if away else 'HomeSpreadOdds'];other=q['HomeSpreadOdds' if away else 'AwaySpreadOdds'];line=q['AwaySpread' if away else 'HomeSpread']
  else:o=q['UnderOdds' if r['Selection']=='Under' else 'OverOdds'];other=q['OverOdds' if r['Selection']=='Under' else 'UnderOdds'];line=q['Total']
  if Decimal(r['Odds'])!=Decimal(o) or (r['Market']!='ML' and Decimal(r['Line'])!=Decimal(line)):raise ValueError('forecast quote conflict')
  v=settle(r['Market'],r['Selection'],line,r['Away'],r['Home'],str(f['away_score']),str(f['home_score']));mp=implied(o)/(implied(o)+implied(other))
  rows.append({'game_id':r['GameID'],'market':r['Market'],'selection':r['Selection'],'line':r['Line'],'odds':r['Odds'],'away_score':f['away_score'],'home_score':f['home_score'],'settlement':'WIN' if v>0 else 'LOSS' if v<0 else 'PUSH','y':int(v>0) if v else None,'champion':probability(r['ChampionP']),'challenger':probability(r['ChallengerP']),'market_p':mp,'original_champion_tier':r['ChampionTier'],'original_challenger_tier':r['ChallengerTier'],'champion_model':r['ChampionModel'],'challenger_model':r['ChallengerModel']})
 for p in [first/'results/ALL_62_GAMES_BOTH_MODEL_TIERS.csv',first/'results/CURRENT_PRICED_FEATURES.csv',first/'inputs/quoted_lines.csv']:
  expected=json.loads((first/'FILE_HASHES.json').read_text())[str(p.relative_to(first))]
  if hashlib.sha256(p.read_bytes()).hexdigest()!=expected:raise ValueError('forecast/quote manifest mismatch')
 return {'night':'2026-12-25','checkpoint':'2026-12-26 04:00 Central','final_identity_matches':len(admitted),'admitted_game_ids':sorted(admitted),'aliases':aliases,'listed_start_changes':start_changes,'market_rows':len(pred),'rows_with_paired_probabilities':len(rows),'unique_games_with_probabilities':len({x['game_id'] for x in rows}),'missing_probability_rows':missing,'metrics':metrics(rows),'evaluated_rows':rows,'sources':sources,'limits':['Retrospective diagnostics only; independent pregame possession unestablished','Four derived-file manifest conflicts remain; original forecast and quote inputs match their pins','Conditional decisive scoring excludes observed pushes; push probabilities unavailable','Shared ML and total components are not independent model corroboration','Bootstrap nominal only; selection, season, multiplicity and parameter uncertainty omitted','No actual cash or return inference']}
def influence(rows):
 out={}
 for market in ['Spread','ML','Total']:
  cohort=[x for x in rows if x['market']==market and x['settlement']!='PUSH'];values=[]
  for omitted in cohort:
   remaining=[x for x in cohort if x['game_id']!=omitted['game_id']]
   if not remaining:continue
   diff=sum((x['challenger']-x['y'])**2-(x['market_p']-x['y'])**2 for x in remaining)/len(remaining)
   values.append({'omitted_game_id':omitted['game_id'],'remaining_n':len(remaining),'challenger_minus_market_brier':diff})
  if values:out[market]={'values':values,'min':min(x['challenger_minus_market_brier'] for x in values),'max':max(x['challenger_minus_market_brier'] for x in values)}
 return out
if __name__=='__main__':
 r=run(Path('n25e_inputs'));r['leave_one_game_out_brier']=influence(r['evaluated_rows']);Path('n25g_result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ['sources','evaluated_rows','admitted_game_ids','aliases']},indent=2))
