import csv,math,zipfile,io,os,json,argparse,sys
from pathlib import Path
from cash_cohorts import load
read=lambda p:list(csv.DictReader(open(p)))
parser=argparse.ArgumentParser();parser.add_argument('run_dir',type=Path);parser.add_argument('--data-root',type=Path,required=True);parser.add_argument('--previous',type=Path);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--provenance',type=Path);parser.add_argument('--payload-only',action='store_true');parser.add_argument('--ncaabb-history',type=Path);parser.add_argument('--legacy-cohorts',action='store_true');args=parser.parse_args()
default_config=Path(__file__).resolve().parents[3]/'data/accounts/ncaabb.json'
history_config=args.ncaabb_history or (default_config if default_config.is_file() else None)
if not history_config and not args.legacy_cohorts:parser.error('Missing NCAABB history configuration. For historical replay only use --legacy-cohorts.')
history=None
if history_config:
 sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
 from gambling.accounts.ncaabb_history import refresh,apply
 history=refresh(history_config)
board=read(args.run_dir/'board.csv');v4={(r['game_id'],r['market']):r for r in read(args.run_dir/'v4.csv')} if (args.run_dir/'v4.csv').exists() else {};v5={(r['game_id'],r['market'],r['side']):r for r in read(args.run_dir/'v5opp.csv')} if (args.run_dir/'v5opp.csv').exists() else {};prev={(r['Game ID'],r['Market'],r['Side'],r['Model']) for r in read(args.previous)} if args.previous else set()
lookup=None if history else load(args.data_root)
manifest={'as_of_date':str(history['span'][3].date())} if history else json.loads((args.data_root/'cash_manifest.json').read_text())
context=json.loads(args.provenance.read_text()) if args.provenance else {}
forecast_dates=sorted({g['provider_date'] for g in board if g.get('provider_date')})
def num(x):
 try:
  y=float(x);return y if math.isfinite(y) else None
 except: return None
def profit(o):return o/100 if o>0 else -100/o
headers=['Tip CT','Matchup','Market','Side','Bet','Line','Odds','Model','Original tier','Conditional P(win)','Push P','EV','EV basis','Full Kelly','Adjusted Kelly','Status','New vs previous','Structural segment','T-Rank EV','Cash attribution level','Historical bets','Historical stake ($)','Historical P&L per bet ($)','Historical ROI','Game ID','Historical cash P&L ($)']
rows=[];baseline=[];positives=[]
for g in board:
 for m,sd,ls,od in [('Spread',['Away','Home'],['away_spread','home_spread'],['spread_away_odds','spread_home_odds']),('Moneyline',['Away','Home'],[None,None],['away_moneyline','home_moneyline']),('Total',['Over','Under'],['total_line','total_line'],['over_odds','under_odds'])]:
  s=v4.get((g['game_id'],m))
  for i,side in enumerate(sd):
   line=num(g[ls[i]]) if ls[i] else None;o=num(g[od[i]]);team=g['away_team' if i==0 else 'home_team'];bet=(team+(' ML' if m=='Moneyline' else f' {line:+g}')) if m!='Total' else f'{side} {line:g}'
   tr=None
   if m=='Moneyline' and o is not None:
    p=num(g['trank_away' if i==0 else 'trank_home']);tr=p*profit(o)-(1-p) if p is not None else None;baseline.append([g['tip'],team,o,p,tr,g['provider_date'],g['provider_forecast']])
   for model in ['V4','V5']:
    tier=seg=p=push=ev=full=adj=None;basis=None
    if o is None:status='NOT OFFERED'
    elif g['block_reason']:status='BLOCKED - '+g['block_reason']
    elif model=='V4' and s is None:status='UNSCORED - missing adapter row'
    elif model=='V5' and (g['game_id'],m,side) not in v5:status='UNSCORED - missing adapter row'
    elif model=='V4':
     if side!=s['selected_side']:status='NOT EVALUATED BY MODEL'
     else:
      tier=s['tier'];seg=s['full_segment'];p=num(s['selected_probability']);push=num(s['estimated_push_probability']);ev=num(s['expected_unit_net_at_quote']);full=num(s['full_kelly']);adj=num(s['final_recommended_kelly']);basis='Refund-adjusted';status='RESEARCH ONLY - quote timing unverified'
      assert abs(ev-(1-push)*(p*profit(o)-(1-p)))<1e-9
    else:
     a=v5[g['game_id'],m,side];tier=a['shadow_research_tier'];seg=a['matched_side_segment_ids'];p=num(a['shadow_p']);decisive_ev=num(a['shadow_ev']);full=num(a['shadow_full_kelly'])
     push=num(s['estimated_push_probability']) if m!='Moneyline' and line is not None and line%1==0 and s else 0
     ev=decisive_ev*(1-push) if decisive_ev is not None and push is not None else None
     basis='Refund-adjusted' if push is not None else 'Push estimate unavailable'
     status='RESEARCH ONLY - shadow' if ev is not None else 'UNSCORED - push estimate missing'
     if ev is not None:assert abs(ev-(1-push)*(p*profit(o)-(1-p)))<1e-9
    new=('Existing positive' if (g['game_id'],m,side,model) in prev else ('New positive' if args.previous else 'No previous sheet')) if ev is not None and ev>0 else None
    l,r=lookup({'Market':m,'Model':model,'Side':side,'Original tier':tier,'Exact structural segment':seg}) if ev is not None and lookup else ('Unavailable',None)
    if r:
     n=int(r['bets']);cash=int(r['pnl_cents'])/100;stake=int(r['risk_cents'])/100;h=[l,n,stake,cash/n,cash/stake if stake else None,cash]
    else:h=[l,None,None,None,None,None]
    row=[g['tip'],g['away_team']+' / '+g['home_team'],m,side,bet,line,o,model,tier,p,push,ev,basis,full,adj,status,new,seg,tr]+h[:-1]+[g['game_id'],h[-1]];rows.append(row)
    if ev is not None and ev>0:positives.append(row)
assert len(rows)==len(board)*12
assert len({(r[1],r[2],r[3],r[7]) for r in rows})==len(rows)
assert all(r[11]>0 for r in positives)

provenance=[['Quote','User pasted board; quote timing unverified; no live availability asserted'],['Model','Recovered frozen V4 production candidate and V5 prospective research shadow; prior feature snapshot retained'],['Cash','Bovada settled ledger through '+manifest['as_of_date']+'; exact or labeled fallback cohort, not additive'],['Baseline','T-Rank archived forecast captures: '+(', '.join(forecast_dates) or 'unavailable')+'; moneyline only repriced'],['Kelly','V4 recorded zero authorization; V5 adjusted Kelly unavailable'],['Scope','Twelve rows per matchup; missing prices and blocked inputs explicit'],['Timing','Tip CT from supplied board or reference; current game status not verified'],['Research','No retraining, promotion or authorized wagers']]
for key,label in [('rating_source','Ratings'),('count_source','Game counts'),('venue','Venue'),('season_week','Week'),('first_tip','First tip')]:
 if context.get(key):provenance.append([label,str(context[key])])
payload={'boardDate':board[0]['game_date'],'status':'RESEARCH ONLY','cashAsOf':manifest['as_of_date'],
         'cashAttribution':'Labeled cohorts; market-only when exact attribution unavailable',
         'modelSources':context,'headers':headers,'positiveSignals':positives,'allContracts':rows,
         'baseline':baseline,'matchBoard':[[g['tip'],g['away_team'],g['home_team']]+[num(g[k]) for k in ['away_spread','spread_away_odds','spread_home_odds','away_moneyline','home_moneyline','total_line','over_odds','under_odds']] for g in board],
         'provenance':provenance}
if history:
 apply(payload,history)
 positives=payload['positiveSignals']
with open(args.output.with_suffix(".positive.csv"),"w",newline="") as f:
 writer=csv.writer(f);writer.writerow(headers);writer.writerows(positives)
for r in positives:print('POS',r)
args.output.with_suffix('.json').write_text(json.dumps(payload,indent=2,allow_nan=False)+'\n')
if args.payload_only:
 print(f'Exported {len(rows)} contracts and {len(positives)} positive signals to {args.output.with_suffix(".json")}')
 sys.exit(0)
from artifact_tool import Workbook,SpreadsheetFile
w=Workbook.create()
def sheet(name,head,data):
 sh=w.worksheets.add(name);sh.get_range_by_indexes(0,0,len(data)+1,len(head)).values=[head]+data;sh.get_range_by_indexes(0,0,1,len(head)).format={'fill':'#164E63','font':{'bold':True,'color':'#FFFFFF'},'wrap_text':True,'row_height':32};sh.freeze_panes.freeze_rows(1)
 for i,h in enumerate(head):
  col=sh.get_range_by_indexes(0,i,len(data)+1,1);col.format.column_width=36 if h in ['Matchup','Structural segment','Status','Cash attribution level','Bet','Definition'] else 18
  if data and h in ['Conditional P(win)','Push P','EV','Full Kelly','Adjusted Kelly','T-Rank EV','Historical ROI','Probability']:sh.get_range_by_indexes(1,i,len(data),1).set_number_format('0.00%')
  if data and '($)' in h:sh.get_range_by_indexes(1,i,len(data),1).set_number_format('$#,##0.00;[Red]-$#,##0.00')
 return sh
sheet('Positive EV',headers,positives);sheet('All contracts',headers,rows);sheet('T-Rank ML',['Tip CT','Team','Odds','Probability','EV','Forecast captured UTC','Forecast'],baseline);sheet('Match board',['Tip CT','Away','Home','Away spread','Away spread odds','Home spread odds','Away ML','Home ML','Total','Over odds','Under odds'],payload['matchBoard']);sheet('Provenance',['Item','Definition'],provenance);out=str(args.output);print(w.inspect({'kind':'table','range':'Positive EV!A1:M5','table_max_rows':5,'table_max_cols':13}).ndjson[:2000]);SpreadsheetFile.export_xlsx(w).save(out);assert zipfile.ZipFile(out).testzip() is None;print(out,os.path.getsize(out));print('BASELINE POS', [x for x in baseline if x[4] is not None and x[4]>0])
