"""Build operational NFL Week12 second Bovada public-page snapshot workbook.
Research only. Retain four user-required P&L columns next to line on all betting tabs.
"""
import csv,math,json
from collections import defaultdict,Counter
from pathlib import Path
from artifact_tool import Workbook, SpreadsheetFile
root=Path('/mnt/data/nfl_phase_o');nroot=Path('/mnt/data/nfl_phase_n')
URL='https://www.bovada.lv/sports/football/nfl'
def read(p):
 with open(p,newline='') as f:return list(csv.DictReader(f))
scored=read(root/'BOVADA_WEEK12_SECOND_192_MODEL_SCORES.csv')
current_quotes=read(root/'BOVADA_NFL_WEEK12_SECOND_OBSERVED_QUOTES_20261124.csv')
prior_scored=read(nroot/'BOVADA_NFL_WEEK12_192_CHAMPION_CHALLENGER_RESEARCH_SCORES.csv')
prior_quotes=read(nroot/'BOVADA_NFL_WEEK12_OFFICIAL_PAGE_OBSERVED_QUOTES_20261124.csv')
settled=read(root/'dependencies/NFL_WEEK11_ALL_144_RESEARCH_SETTLEMENT_20261124.csv')
assert (len(scored),len(current_quotes),len(prior_scored),len(prior_quotes),len(settled))==(192,96,192,96,144)
positive=[r for r in scored if float(r['ev'])>0]
changed=[r for r in scored if r['contract_change']!='UNCHANGED']
lost=[r for r in scored if r['new_positive_ev_status'] in ('NEW_POSITIVE_EV','LOST_POSITIVE_EV')]
newpos=[r for r in scored if r['new_positive_ev_status']=='NEW_POSITIVE_EV']
assert len(positive)==52 and len(changed)==16 and len(lost)==2 and len(newpos)==0
status=json.load(open(root/'PHASE_O_STATUS.json'))
NAVY='#13253E'; TEAL='#136C81'; PALE='#EDF5F7'; INK='#1C2B3E'; MUTED='#667587'; RED='#9E352D'; GREEN='#E6F3E8'
wb=Workbook.create()
DHEAD=['Kickoff CT','Matchup','Bet Line','Model Name','Segment','Total Profit/Loss','Profit/Loss per Bet',
       'Individual Paper P&L','Actual Bet P&L','P&L Basis','Market','Side','Handicap','Bovada Odds',
       'Previous Handicap','Previous Odds','Previous EV','P Win','P Push','P Loss','Net Payout / $1',
       'Model EV','Full Kelly','Adjusted Kelly','EV Change','EV Crossing','Quote Change','Original Tier',
       'Tier Qualifies','Bookmaker','Observed CT','Prior Observed CT','Book Last Updated UTC','Forecast Signature',
       'Model Version','Validation Status','Bet Authorized','Source URL','Saved EV','EV Check',
       'Saved Full Kelly','Kelly Check','Game ID','Contract ID','Settlement']
assert len(DHEAD)==45

def model(r):return 'Champion' if 'CHAMPION' in r['model_version'] else 'Slope challenger'
def seg(r):return r['market']+(' | EV+' if float(r['ev'])>0 else ' | EV-nonpositive')
def num(x):return float(x) if x not in ('',None) else None
def ordered(rr):return sorted(rr,key=lambda r:(r['kickoff_ct'],r['matchup'],r['market'],r['side'],model(r)))
def by_ev(rr):return sorted(rr,key=lambda r:(r['kickoff_ct'],r['matchup'],-float(r['ev']),model(r)))
# Paper P&L from previous week; carry forward, never mix with current actual wagers.
segments=defaultdict(lambda:{'n':0,'pnl':0.0,'wins':0,'losses':0,'pushes':0})
for r in settled:
 k=(model(r),seg(r));s=segments[k];s['n']+=1;s['pnl']+=float(r['paper_flat_stake_pnl'])
 s['wins']+=int(r['settlement']=='WIN');s['losses']+=int(r['settlement']=='LOSS');s['pushes']+=int(r['settlement']=='PUSH')

def to_row(r,history=False):
 m=model(r);s=seg(r);z=segments[(m,s)];prev_ev=num(r.get('previous_bovada_ev')) if not history else None
 return [r['kickoff_ct'],r['matchup'],r['bet'],m,s,z['pnl'],z['pnl']/z['n'],
         num(r.get('paper_flat_stake_pnl')) if history else None,None,
         'W11 PAPER 1u/per side; NOT ACTUAL',r['market'],r['side'],num(r.get('line')),
         int(float(r['odds_american'])),num(r.get('previous_bovada_handicap')) if not history else None,
         int(float(r['previous_bovada_odds'])) if (not history and r.get('previous_bovada_odds')) else None,
         prev_ev,float(r['p_win']),float(r['p_push']),float(r['p_loss']),None,None,None,None,None,
         r.get('new_positive_ev_status','ARCHIVED_PAPER_W11') if not history else 'SETTLED_PREVIOUS_WEEK',
         r.get('contract_change','HISTORICAL') if not history else 'HISTORICAL',
         r['original_tier'],r.get('tier_qualifies',''),r.get('bookmaker','Bovada') if not history else 'Archived W11',
         '2026-11-24 12:05:49 CT' if not history else 'Archived Week11',
         '2026-11-24 08:04:25 CT' if not history else '',
         'NOT AVAILABLE',r.get('forecast_signature',''),r['model_version'],
         'RESEARCH ONLY; QUOTE LAST UPDATE UNAVAILABLE' if not history else 'PAPER SETTLEMENT',
         'NO',r.get('source_quote_url','https://www.bovada.lv/sports/football/nfl'),float(r['ev']),None,
         float(r['full_kelly']),None,r['game_key'],r['contract_id'],
         r.get('settlement','UNSETTLED') if history else 'UNSETTLED']

def widths(sh):
 for c,w in {'A':23,'B':19,'C':20,'D':20,'E':29,'F':21,'G':23,'H':22,'I':18,'J':35,
             'K':16,'L':12,'M':13,'N':13,'O':19,'P':17,'Q':17,'R':12,'S':12,'T':12,
             'U':19,'V':15,'W':15,'X':18,'Y':17,'Z':22,'AA':18,'AB':24,'AC':17,'AD':17,
             'AE':27,'AF':27,'AG':29,'AH':45,'AI':42,'AJ':45,'AK':17,'AL':65,'AM':16,
             'AN':18,'AO':20,'AP':18,'AQ':30,'AR':89,'AS':17}.items():
  sh.get_range(f'{c}:{c}').format.column_width=w

def scored_tab(name,rows,subtitle,history=False):
 rr=rows
 sh=wb.worksheets.add(name)
 sh.get_range('A1:AS1').values=[['NFL WEEK 12 | BOVADA SECOND OBSERVATION — RESEARCH ONLY | NO AUTHORIZED BETS']+['']*44]
 sh.get_range('A1:AS1').format={'fill':NAVY,'font':{'bold':True,'color':'#FFFFFF'},'row_height':33}
 sh.get_range('A2:B2').values=[[subtitle,'']]
 sh.get_range('A4:AS4').values=[DHEAD]
 sh.get_range('A4:AS4').format={'fill':TEAL,'font':{'bold':True,'color':'#FFFFFF'},'row_height':31}
 n=len(rr)
 if n:
  sh.get_range_by_indexes(4,0,n,len(DHEAD)).values=[to_row(r,history) for r in rr]
  formulas=[]
  for idx,r in enumerate(rr):
   k=idx+5
   # U payout, V EV, W Kelly, X adjusted blank, Y change, ... AN EV check, AP Kelly check
   formulas.append((k,f'=IF(N{k}>0,N{k}/100,100/ABS(N{k}))',f'=R{k}*U{k}-T{k}',
      f'=IF(AND(V{k}>0,R{k}+T{k}>0),V{k}/(U{k}*(R{k}+T{k})),0)',
      f'=IF(ISNUMBER(Q{k}),V{k}-Q{k},"")',
      f'=IF(ABS(V{k}-AM{k})<0.0000001,"OK","CHECK")',
      f'=IF(ABS(W{k}-AO{k})<0.0000001,"OK","CHECK")'))
  sh.get_range_by_indexes(4,20,n,3).formulas=[[a,b,c] for _,a,b,c,_,_,_ in formulas]
  sh.get_range_by_indexes(4,24,n,1).formulas=[[y] for _,_,_,_,y,_,_ in formulas]
  sh.get_range_by_indexes(4,39,n,1).formulas=[[check] for _,_,_,_,_,check,_ in formulas]
  sh.get_range_by_indexes(4,41,n,1).formulas=[[check] for _,_,_,_,_,_,check in formulas]
  sh.get_range(f'F5:I{n+4}').set_number_format('0.000')
  for cell in ('Q','R','S','T','V','W','Y','AM','AO'):
   sh.get_range(f'{cell}5:{cell}{n+4}').set_number_format('0.00%')
  sh.get_range(f'U5:U{n+4}').set_number_format('0.0000')
 widths(sh)
 sh.freeze_panes.freeze_rows(4)
 return sh

# Dashboard
sh=wb.worksheets.add('Dashboard')
sh.get_range('A1:N1').values=[['NFL WEEK 12 · SECOND BOVADA OBSERVATION — CHAMPION vs SLOPE']+['']*13]
sh.get_range('A1:N1').format={'fill':NAVY,'font':{'bold':True,'color':'#FFFFFF'},'row_height':37}
metrics=[
 ['Public-page observation','2026-11-24 12:05:49 CT; source could be cached'],
 ['Prior Bovada observation','2026-11-24 08:04:25 CT'],
 ['Source','https://www.bovada.lv/sports/football/nfl'],
 ['Quote caveat','Market-specific bookmaker last_update NOT PUBLISHED'],
 ['Current Week12 matchups',16],['Unique Bovada contracts',96],['Champion scores',96],['Slope challenger scores',96],
 ['Positive research model rows',52],['Prior positive model rows',54],
 ['Changed contracts',8],['Changed handicaps',4],['Changed odds only',4],['Unchanged contracts',88],
 ['Newly positive EV crossings',0],['Lost positive EV crossings',2],
 ['Historical Week11 paper rows settled',144],['Production-authorized wagers',0],
 ['Model version','Frozen Phase C/Phase D; NO retraining or promotion'],
 ['Existing original-tier settings','Not assigned for Week12; historical W11 original tiers retained'],
 ['P&L basis','W11 hypothetical 1-unit per side, repeated by segment. NEVER SUM segment total across rows'],
 ['Actual wager P&L','UNAVAILABLE — no actual wagers attached'],
 ['nfelo','OPTIONAL; cannot gate internal scoring'],
 ['Next operational action','Capture independent market last_update from provider and continue same-model comparable refreshes'],
]
sh.get_range_by_indexes(2,0,len(metrics),2).values=metrics
sh.get_range(f'A3:A{2+len(metrics)}').format={'fill':PALE,'font':{'bold':True,'color':INK}}
sh.get_range('A:A').format.column_width=38
sh.get_range('B:B').format.column_width=115
sh.get_range('A29:N29').values=[['EV CROSSINGS — RESEARCH ONLY; TIES REFUND IN THIS MODEL']+['']*13]
sh.get_range('A29:N29').format={'fill':NAVY,'font':{'bold':True,'color':'#FFFFFF'},'row_height':28}
sh.get_range('A30:N30').values=[['Matchup','Bet Line','Model Name','Segment','Total Profit/Loss','Profit/Loss per Bet','Prior EV','New EV','EV Change','Status','Previous Odds','Current Odds','Source','Authorization']]
sh.get_range('A30:N30').format={'fill':TEAL,'font':{'bold':True,'color':'#FFFFFF'},'row_height':29}
lossrows=[]
for r in lost:
 z=segments[(model(r),seg(r))]
 lossrows.append([r['matchup'],r['bet'],model(r),seg(r),z['pnl'],z['pnl']/z['n'],
 float(r['previous_bovada_ev']),float(r['ev']),float(r['delta_ev']),r['new_positive_ev_status'],
 int(float(r['previous_bovada_odds'])),int(float(r['odds_american'])),r['source_quote_url'],'NOT AUTHORIZED'])
sh.get_range_by_indexes(30,0,len(lossrows),14).values=lossrows
sh.get_range('G31:I32').set_number_format('0.00%')
sh.get_range('E31:F32').set_number_format('0.000')
sh.get_range('A35:N35').values=[['POSITIVE EV — FIRST 12 ENTRIES CHRONOLOGICALLY; NOT STAKING SIGNALS']+['']*13]
sh.get_range('A35:N35').format={'fill':NAVY,'font':{'bold':True,'color':'#FFFFFF'},'row_height':28}
sh.get_range('A36:N36').values=[['Kickoff CT','Matchup','Bet Line','Model Name','Segment','Total Profit/Loss','Profit/Loss per Bet','Odds','EV','Full Kelly','EV Change','Quote Change','Original Tier','Bet Authorized']]
sh.get_range('A36:N36').format={'fill':TEAL,'font':{'bold':True,'color':'#FFFFFF'},'row_height':29}
subset=by_ev(positive)[:12]
out=[]
for r in subset:
 z=segments[(model(r),seg(r))]
 out.append([r['kickoff_ct'],r['matchup'],r['bet'],model(r),seg(r),z['pnl'],z['pnl']/z['n'],int(float(r['odds_american'])),
            float(r['ev']),float(r['full_kelly']),float(r['delta_ev']),r['contract_change'],r['original_tier'],'NO'])
sh.get_range_by_indexes(36,0,len(out),14).values=out
sh.get_range('I37:K48').set_number_format('0.00%')
sh.get_range('F37:G48').set_number_format('0.000')
sh.freeze_panes.freeze_rows(1)
for c,w in {'C':23,'D':22,'E':30,'F':21,'G':24,'H':16,'I':17,'J':19,'K':19,'L':19,'M':31,'N':24}.items():sh.get_range(f'{c}:{c}').format.column_width=w

scored_tab('Week12 All 192',ordered(scored),'Second public-page observation: all 96 contracts × two research models.')
scored_tab('Positive Research EV',by_ev(positive),'All currently positive-EV model rows. These are NOT authorized bets.')
scored_tab('Changed Lines',ordered(changed),'Eight bookmaker contracts changed; 16 model valuations. New odds and handicap are repriced independently.')
scored_tab('EV Crossings',ordered(lost),'Both lost-positive status transitions. Zero new-positive transitions.')
scored_tab('Champion 96',ordered([r for r in scored if model(r)=='Champion']),'Champion research scores all 96 Bovada markets regardless of tier.')
scored_tab('Challenger 96',ordered([r for r in scored if model(r)=='Slope challenger']),'Slope research scores all 96 Bovada markets regardless of tier.')
scored_tab('Spreads',ordered([r for r in scored if r['market']=='Spread']),'All spread sides for both models, including new handicaps.')
scored_tab('Moneylines',ordered([r for r in scored if r['market']=='Moneyline']),'All moneyline sides for both models, even when previously Pass or Lean.')
scored_tab('Totals',ordered([r for r in scored if r['market']=='Total']),'All total sides for both models, including NFL push probability.')
scored_tab('Week11 Paper Settled',ordered(settled),'Frozen original Week11 paper settlement history; NOT actual wagers.',True)

# Historical per-segment cumulative P&L summary
sh=wb.worksheets.add('P&L by Segment')
headers=['Week','Market','Bet Line','Model Name','Segment','Total Profit/Loss','Profit/Loss per Bet','Settled Paper Bets','Wins','Losses','Pushes','P&L Source']
sh.get_range('A1:L1').values=[['MODEL-SEGMENT WEEK11 PAPER P&L — REPEATED NEXT TO BET LINES; NOT ACTUAL WAGER P&L']+['']*11]
sh.get_range('A1:L1').format={'fill':NAVY,'font':{'bold':True,'color':'#FFFFFF'},'row_height':32}
sh.get_range('A4:L4').values=[headers];sh.get_range('A4:L4').format={'fill':TEAL,'font':{'bold':True,'color':'#FFFFFF'},'row_height':29}
rows=[]
for (mdl,segment),z in sorted(segments.items()):
 rows.append([11,segment.split(' | ')[0],'ALL GRADED',mdl,segment,z['pnl'],z['pnl']/z['n'],z['n'],z['wins'],z['losses'],z['pushes'],'1u / market side; paper results only'])
sh.get_range_by_indexes(4,0,len(rows),len(headers)).values=rows
sh.get_range(f'F5:G{len(rows)+4}').set_number_format('0.000')
for c,w in {'A':12,'B':18,'C':20,'D':21,'E':31,'F':22,'G':24,'H':24,'I':12,'J':12,'K':12,'L':40}.items():sh.get_range(f'{c}:{c}').format.column_width=w
sh.freeze_panes.freeze_rows(4)

# Rowwise, bookmaker-quote differences (with model / P&L columns as requested in any betting-data worksheet)
sh=wb.worksheets.add('Quote Movement Audit')
qheaders=['Kickoff CT','Matchup','Bet Line','Model Name','Segment','Total Profit/Loss','Profit/Loss per Bet',
          'Market','Side','Prior Line','New Line','Prior Odds','New Odds','Change Type','Observation 1 CT','Observation 2 CT','Book Update UTC','Source']
sh.get_range('A1:R1').values=[['BOVADA SAME-BOOK QUOTE MOVEMENTS — PER-MARKET TIMESTAMP NOT PUBLISHED']+['']*17]
sh.get_range('A1:R1').format={'fill':NAVY,'font':{'bold':True,'color':'#FFFFFF'},'row_height':31}
sh.get_range('A4:R4').values=[qheaders];sh.get_range('A4:R4').format={'fill':TEAL,'font':{'bold':True,'color':'#FFFFFF'},'row_height':28}
qrows=[]
for r in sorted(current_quotes,key=lambda r:(r['kickoff_ct'],r['matchup'],r['market'],r['side'])):
 qrows.append([r['kickoff_ct'],r['matchup'],r['bet'],'QUOTE ONLY','N/A',None,None,r['market'],r['side'],num(r['prior_handicap']),num(r['handicap']),
  int(r['prior_odds_american']),int(r['odds_american']),r['change_status'],'2026-11-24 08:04:25 CT','2026-11-24 12:05:49 CT','NOT PUBLISHED',URL])
sh.get_range_by_indexes(4,0,len(qrows),len(qheaders)).values=qrows
for c,w in {'A':23,'B':17,'C':20,'D':18,'E':18,'F':21,'G':23,'H':17,'I':12,'J':19,'K':16,'L':17,'M':17,'N':18,'O':25,'P':25,'Q':21,'R':60}.items():sh.get_range(f'{c}:{c}').format.column_width=w
sh.freeze_panes.freeze_rows(4)

# Previous Bovada predictions for audit; the saved original is preserved in CSV & original workbook.
# Compare same model/market and unmodified forecast hashes, with readable P&L labels.
prev=wb.worksheets.add('Prior Baseline Comparison')
phead=['Kickoff CT','Matchup','Bet Line','Model Name','Segment','Total Profit/Loss','Profit/Loss per Bet',
       'Previous EV','Current EV','EV Delta','Old Odds','New Odds','Old Handicap','New Handicap','Quote Status','EV Crossing','Identical Forecast','Book Source']
prev.get_range('A1:R1').values=[['COMPARABLE SAME-BOOK PRICE + FORECAST SIGNATURE AUDIT']+['']*17]
prev.get_range('A1:R1').format={'fill':NAVY,'font':{'bold':True,'color':'#FFFFFF'},'row_height':31}
prev.get_range('A4:R4').values=[phead];prev.get_range('A4:R4').format={'fill':TEAL,'font':{'bold':True,'color':'#FFFFFF'},'row_height':29}
pr=[]
for r in ordered(scored):
 z=segments[(model(r),seg(r))]
 pr.append([r['kickoff_ct'],r['matchup'],r['bet'],model(r),seg(r),z['pnl'],z['pnl']/z['n'],float(r['previous_bovada_ev']),float(r['ev']),float(r['delta_ev']),
            int(float(r['previous_bovada_odds'])),int(float(r['odds_american'])),num(r['previous_bovada_handicap']),num(r['line']),
            r['contract_change'],r['new_positive_ev_status'],'YES',URL])
prev.get_range_by_indexes(4,0,len(pr),len(phead)).values=pr
prev.get_range(f'H5:J{len(pr)+4}').set_number_format('0.00%')
for c,w in {'A':23,'B':17,'C':19,'D':20,'E':30,'F':22,'G':23,'H':17,'I':16,'J':16,'K':15,'L':15,'M':19,'N':19,'O':18,'P':24,'Q':22,'R':65}.items():prev.get_range(f'{c}:{c}').format.column_width=w
prev.freeze_panes.freeze_rows(4)

methods=wb.worksheets.add('Methodology')
notes=[
 ['Topic','Documented methodology / limitation'],
 ['Current observation','Public Bovada NFL coupon accessed 2026-11-24 around 12:05:49 CT. This is not a verified market last_update timestamp.'],
 ['Previous observation','Bovada-only public coupon observed 2026-11-24 at 08:04:25 CT.'],
 ['Source','https://www.bovada.lv/sports/football/nfl'],
 ['Game coverage','16 Week12 games, 96 unique Bovada contracts, 192 champion and slope model valuations.'],
 ['Scoring logic','Research Phase C/Phase D models and full-market empirical discrete distribution; every market side regardless of tier.'],
 ['Comparable EV delta','Same Bovada source, same game/market/side/model, identical frozen forecast signature. Betting quotes are unverified for execution.'],
 ['Repriced handicap','When the exact spread or total changes, win/push/loss probabilities recalculated at new handicap.'],
 ['Contract identity','Every new quote observation has distinct contract ID; do not treat correlated outcomes as independent bankroll exposures.'],
 ['Crossings','NEW_POSITIVE requires prior EV <= 0 and new EV > 0; LOST_POSITIVE requires prior EV > 0 and new EV <= 0.'],
 ['Changes observed','4 handicaps, 4 price-only changes, 88 unchanged; 0 new positive and 2 lost positive model valuations.'],
 ['Source risk','Web source retrieval could be cached; cannot establish individual market updated times or real-time executable Bovada availability.'],
 ['Old original tiers','Week12 original tier NOT ASSIGNED; do not invent tier. Archived original Week11 tiers maintained in history.'],
 ['P&L unit and segment','Week11 HYPOTHETICAL flat 1u per quoted side; model+market+EV-sign segments; excludes actual bets.'],
 ['Repeated P&L values','Segment Total Profit/Loss and P&L per Bet repeat across qualifying rows. Do NOT sum segment total down the bet sheet.'],
 ['Actual P&L','Not connected; individual Actual Bet P&L blank. No wagering claims.'],
 ['Full Kelly','Formula displays diagnostic only. No staking authorizations; adjusted Kelly unavailable.'],
 ['Tie/push handling','Research uses ties-refund moneyline and explicit push outcomes where relevant; check bookmaker-specific settlement.'],
 ['Frozen champion','Original NFL-v1.1-REV2-CAL-2026-10-24 remains unchanged. Unvalidated research scores not promoted.'],
 ['Nfelo','Optional external benchmark; not needed to score champion or challenger.'],
 ['Next step','Capture another Bovada snapshot and, ideally, provider-level last_updated status; continue event-aware changes and score settlement.'],
]
methods.get_range_by_indexes(0,0,len(notes),2).values=notes
methods.get_range('A1:B1').format={'fill':NAVY,'font':{'bold':True,'color':'#FFFFFF'},'row_height':30}
methods.get_range(f'A2:A{len(notes)}').format={'fill':PALE,'font':{'bold':True,'color':INK}}
methods.get_range('A:A').format.column_width=38
methods.get_range('B:B').format.column_width=113
methods.freeze_panes.freeze_rows(1)

wb.recalculate()
print('SHEETS',wb.inspect({'kind':'sheet','include':'id,name'}).ndjson[:2400])
print('POSITIVES',wb.inspect({'kind':'table','range':"'Positive Research EV'!C4:G6",'include':'values','table_max_rows':3,'table_max_cols':5}).ndjson[:900])
print('CROSSINGS',wb.inspect({'kind':'table','range':"'EV Crossings'!O4:AA6",'include':'values','table_max_rows':3,'table_max_cols':13}).ndjson[:1200])
print('MATH',wb.inspect({'kind':'table','range':"'Week12 All 192'!U4:W7",'include':'values,formulas','table_max_rows':4,'table_max_cols':3}).ndjson[:1600])
print('CHECK',wb.inspect({'kind':'table','range':"'Week12 All 192'!AM4:AP7",'include':'values','table_max_rows':4,'table_max_cols':4}).ndjson[:1100])
print('ERRORS',wb.inspect({'kind':'match','search_term':'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A','options':{'use_regex':True,'max_results':10},'summary':'formula error scan'}).ndjson[:900])
OUT='/mnt/data/NFL_WEEK12_BOVADA_SECOND_REFRESH_PNL_20261124.xlsx'
SpreadsheetFile.export_xlsx(wb).save(OUT)
print('SAVED',OUT,Path(OUT).stat().st_size,'SHEETS',15)
