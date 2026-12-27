"""Audit only existing populated archive values. Does not generate replacement forecasts."""
import ast,csv,json,hashlib,re,unicodedata
from pathlib import Path
from decimal import Decimal,localcontext
def norm(s):
 s=re.sub(r'\(#[0-9]+\)','',s)
 return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower())
ALIASES={'ullafayette':'louisiana'}

def finite(v):
 if v is None or str(v).strip()=='':raise ValueError('missing value')
 d=Decimal(str(v))
 if not d.is_finite():raise ValueError('nonfinite value')
 return d

def implied(v):
 d=finite(v)
 if abs(d)<100:raise ValueError('invalid American price')
 return -d/(100-d) if d<0 else 100/(100+d)

def ml_rule(odds,opposite,srs):
 with localcontext() as c:
  c.prec=50;a=implied(odds);b=implied(opposite);p=a/(a+b)
  if finite(srs)<10:
   shift=Decimal('.1').exp();p=p*shift/(1-p+p*shift)
  return p

def literal_gates(text):
 tree=ast.parse(text);values=[n.value for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='srs' for x in n.targets)]
 if len(values)!=1:raise ValueError('ambiguous gate assignment')
 return ast.literal_eval(values[0])

EXPECTED_PINS={'NCAAFB_WEEK11_ALL_67_GAMES_DUAL_SCORE.csv': 'fbe0b2650108bad70777d93d7b6f2c291ecb6792ca2eeea2fd7871641a0ab2f3', 'inputs/quoted_lines.csv': '18a9fa4069249314aa844ed0a1bc2a5bd14fc43494d562a39ae84d7576126a6c', 'results/published_srs_gates.csv': 'e944ffb2899b58a3ccd66ce0535e65eea3e81f8b636b8ad20969866d591d616d', 'score_both.py': 'c814b5073ed49b3b91b5135598c45afc4bf6944dc7d27c82e163f4af5da597f6'}

def run(root):
 for rel,h in EXPECTED_PINS.items():
  if hashlib.sha256((root/rel).read_bytes()).hexdigest()!=h:raise ValueError("source pin conflict")
 rows=list(csv.DictReader((root/'NCAAFB_WEEK11_ALL_67_GAMES_DUAL_SCORE.csv').open()));quotes={r['EventID']:r for r in csv.DictReader((root/'inputs/quoted_lines.csv').open())};gates=literal_gates((root/'score_both.py').read_text());published={norm(r['Team']):r for r in csv.DictReader((root/'results/published_srs_gates.csv').open())};results=[];missing=0;status_matches=0
 for r in rows:
  q=quotes[r['EventID']];status_matches+=r['ScoringStatus']==q['ScoringStatus']
  if not r['ChampionP'] and not r['ChallengerP']:missing+=1;continue
  if not r['ChampionP'] or not r['ChallengerP']:raise ValueError('one-sided role coverage')
  if r['Market']=='ML':
   side='Away' if norm(r['Selection'])==norm(r['Away']) else 'Home' if norm(r['Selection'])==norm(r['Home']) else None
   if side is None:raise ValueError('selection mismatch')
   other='Home' if side=='Away' else 'Away';a=q[side+'ML'];b=q[other+'ML']
   if finite(r['Odds'])!=finite(a):raise ValueError('quote conflict')
   n=norm(r['Favorite']);n=ALIASES.get(n,n);srs,url=gates[n];g=published[n]
   if finite(r['FavoritePublishedSRS'])!=finite(srs) or finite(g['SRS'])!=finite(srs) or g['SourceURL']!=url:raise ValueError('gate lineage conflict')
   anchor=implied(a)/(implied(a)+implied(b))
   if abs(anchor-finite(r['NoVigP']))>Decimal('1e-12'):raise ValueError('anchor conflict')
   expected=ml_rule(a,b,srs);state='fixed log-odds uplift' if srs<10 else 'market anchor';uplift=float(expected-anchor)
  elif r['Market']=='Total':
   if r['Selection']!='Under' or finite(r['Line'])!=finite(q['Total']) or finite(r['Odds'])!=finite(q['UnderOdds']):raise ValueError('total quote conflict')
   gap=finite(r['PFPA'])-finite(r['Line'])
   if gap!=finite(r['PFPA_Gap']) or gap>Decimal(-5):raise ValueError('total gate conflict')
   expected=Decimal(54)/99;state='shared fixed54/99';uplift=None
  else:raise ValueError('unexpected populated market')
  errors={role:float(abs(finite(r[role+'P'])-expected)) for role in ['Champion','Challenger']}
  results.append({'game_id':r['GameID'],'market':r['Market'],'selection':r['Selection'],'rule_state':state,'role_absolute_errors':errors,'within_1e_12':all(x<=1e-12 for x in errors.values()),'uplift_above_market_anchor':uplift,'original_status':r['ScoringStatus'],'original_champion_tier':r['ChampionTier'],'original_challenger_tier':r['ChallengerTier'],'champion_model':r['ChampionModel'],'challenger_model':r['ChallengerModel']})
 files=[]
 for rel in ['NCAAFB_WEEK11_ALL_67_GAMES_DUAL_SCORE.csv','inputs/quoted_lines.csv','score_both.py','results/published_srs_gates.csv']:
  p=root/rel;files.append({'path':rel,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
 uplift=[r['uplift_above_market_anchor'] for r in results if r['rule_state']=='fixed log-odds uplift']
 return {'night':'2026-12-26','market_rows':len(rows),'populated_pairs':len(results),'role_cells_checked':2*len(results),'missing_pairs_preserved':missing,'status_matches_line_input':status_matches,'max_absolute_error':max(v for r in results for v in r['role_absolute_errors'].values()),'all_within_1e_12':all(r['within_1e_12'] for r in results),'rule_counts':{s:sum(r['rule_state']==s for r in results) for s in {r['rule_state'] for r in results}},'fixed_log_odds_uplift_range':[min(uplift),max(uplift)],'rows':results,'sources':files,'new_forecasts':0,'new_performance_evaluations':0,'original_execution_receipt':False,'limits':['Agreement of existing values does not establish producer execution or independent pregame possession','All original Unscored statuses,tiers and missing values retained','No derived audit value is promoted to a new prediction or stored as a replacement','Stored SRS gate text/CSV agreement is not independent source-time verification']}
if __name__=='__main__':
 r=run(Path('n25e_inputs/nov08_week11_rollforward'));Path('n26_fixed_result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ['rows','sources']},indent=2))
