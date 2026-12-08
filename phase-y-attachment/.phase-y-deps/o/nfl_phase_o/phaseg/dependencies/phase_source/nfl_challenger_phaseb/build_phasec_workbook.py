"""Write Phase C read-only research workbook with artifact_tool."""
from pathlib import Path
import csv, json
from artifact_tool import Workbook,SpreadsheetFile
ROOT=Path('/mnt/data/nfl_phasec/nfl_challenger_phaseb')
OUT=Path('/mnt/data/NFL_PHASE_C_FULL_MARKET_CHALLENGER_EVALUATION_20261122.xlsx')

def read(name):
 with open(ROOT/name,newline='') as f:return list(csv.DictReader(f))

def f(x):
 if x in ('',None):return None
 try:return float(x)
 except (ValueError,TypeError):return x

def rows(sheet,headers,data,headerrow=4,freeze=True):
 last=headerrow+len(data)
 w=len(headers)
 sheet.get_range_by_indexes(headerrow-1,0,1,w).values=[headers]
 if data:sheet.get_range_by_indexes(headerrow,0,len(data),w).values=data
 sheet.get_range_by_indexes(headerrow-1,0,1,w).format={
   'fill':'#14334B','font':{'bold':True,'color':'#FFFFFF','size':10},'row_height':30,'wrap_text':True}
 sheet.get_range_by_indexes(0,0,1,w).format={
   'fill':'#0B2239','font':{'bold':True,'color':'#FFFFFF','size':17},'row_height':35}
 if freeze:sheet.freeze_panes.freeze_rows(headerrow)
 sheet.get_range_by_indexes(0,0,last,w).format.column_width=15
 sheet.get_range_by_indexes(headerrow,0,len(data),w).format.row_height=18 if data else 18
 return headerrow+1,last

def setcol(sh,col,width,end=75):sh.get_range(f'{col}1:{col}{end}').format.column_width=width

wb=Workbook.create()
summary=read('NFL_PHASE_C_WALK_FORWARD_PROBABILITY_SUMMARY.csv')
scored=read('NFL_PHASE_C_WEEK11_FULL_MARKET_RESEARCH.csv')
reliability=read('NFL_PHASE_C_COVER_RELIABILITY_BINS.csv')
push=read('NFL_PHASE_C_KEY_NUMBER_PUSH_CHECK.csv')
prev=read('NFL_PHASE_B_WEEK11_CHALLENGER_ALL_MARKETS_RESEARCH.csv')
meta=json.loads((ROOT/'NFL_PHASE_C_VALIDATION.json').read_text())

# Overview sheet
sh=wb.worksheets.add('Executive')
sh.get_range('A1:H1').values=[['NFL PHASE C | CHAMPION + CHALLENGER | FULL-MARKET RESEARCH','','','','','','','']]
sh.get_range('A1:H1').format={'fill':'#0B2239','font':{'color':'#FFFFFF','bold':True,'size':17},'row_height':36}
info=[
('DATA SNAPSHOT','November 22, 2026 Sunday MORNING quote • not live'),
('STATUS','RESEARCH ONLY • No production-authorized wager or model promotion'),
('AUTHORITATIVE MODEL','NFL-v1.1-REV2-CAL-2026-10-24 remains frozen and unchanged'),
('FEATURE FAMILY','Pregame home/away rest, short-rest flags; no actual-game QB/weather leakage'),
('WALK-FORWARD','2018–2022 → 2023; 2018–2023 → 2024; 2018–2024 → 2025'),
('UNIQUE TEST GAMES',495),
('SCORE CANDIDATES',6),
('MARKETS / MODEL',72),
('CHAMPION + REST SCORES',72),
('SLOPE + REST SCORES',72),
('NFL NFELO REQUIRED?','NO'),
('CHAMPION + REST POSITIVE RESEARCH EV',sum(float(r['ev'])>0 and r['model_version']=='NFL_CHAMPION_REST_PHASE_C_RESEARCH' for r in scored)),
('SLOPE + REST POSITIVE RESEARCH EV',sum(float(r['ev'])>0 and r['model_version']=='NFL_SLOPE_REST_PHASE_C_RESEARCH' for r in scored)),
('PROMOTION DECISION','NONE — rest features failed incremental calibration benefit'),
('MOST IMPORTANT ISSUE','Moneyline probabilities remain market-anchored in live-style repricer'),
('QUOTE TIMESTAMPS','Historical book archive may reflect closing lines; as-of capture not independently verified'),
('MODEL DEVELOPMENT NEXT','Acquire genuine as-of QB status and prior-game opponent-adjusted EPA'),
('TIER/VALUATION POLICY','Score all Pass, Lean and qualifying contracts; tier applied after scoring'),
('CHANGED-LINE POLICY','New handicap and new price are separately priced contracts, but correlated outcomes'),
('STAKE POLICY','Mathematical Full Kelly diagnostic only; Adjusted Kelly unavailable'),
]
sh.get_range('A3:B22').values=[[k,v] for k,v in info]
sh.get_range('A3:A22').format={'fill':'#E7EEF4','font':{'bold':True,'color':'#14334B'},'row_height':25}
sh.get_range('B3:B22').format={'wrap_text':True,'row_height':25}
setcol(sh,'A',37,24);setcol(sh,'B',98,24)
sh.freeze_panes.freeze_rows(2)

# Headline walk-forward
head=wb.worksheets.add('Walk Forward Scorecard')
head.get_range('A1').values=[['WALK-FORWARD: 495 UNIQUE GAMES | lower error is better']]
cols=['Target','Season','Candidate','Games','Margin / Total MAE','3-way Brier','3-way log loss','Decisive-only Brier','Brier gain vs prior','Brier 95% lower','Brier 95% upper','Push actual','Push expected','ML Brier candidate','ML Brier book','Status']
data=[]
for s in summary:
 data.append([s['target'],s['season'],s['variant'],int(s['games']),f(s['mae']),f(s['brier']),f(s['logloss']),f(s['decisive_brier']),
 f(s['brier_gain_vs_ref']),f(s['brier_gain_ci95_lower']),f(s['brier_gain_ci95_upper']),int(s['pushes_observed']),f(s['pushes_expected']),
 f(s.get('decisive_ml_brier')),f(s.get('market_ml_brier')),'RESEARCH_ONLY'])
start,end=rows(head,cols,data);setcol(head,'C',29,end);setcol(head,'P',18,end)
head.get_range(f'E{start}:K{end}').set_number_format('0.000000')
head.get_range(f'N{start}:O{end}').set_number_format('0.000000')

# Decisions summarized
ab=wb.worksheets.add('Rest Ablation Decision')
ab.get_range('A1').values=[['REST ABALATION | model addition is not approved for production']]
cols=['Outcome','Candidate','Compared with','MAE gain','MAE CI low','MAE CI high','Brier gain','Brier CI low','Brier CI high','Logloss gain','Verdict']
data=[]
for s in summary:
 if s['season']!='ALL' or s['variant'] not in ('champion_plus_rest','slope_plus_rest'):continue
 data.append([s['target'],s['variant'],s['reference_variant'],f(s['mae_gain_vs_ref']),f(s['mae_gain_ci95_lower']),f(s['mae_gain_ci95_upper']),
 f(s['brier_gain_vs_ref']),f(s['brier_gain_ci95_lower']),f(s['brier_gain_ci95_upper']),f(s['logloss_gain_vs_ref']),'NO DEMONSTRATED GAIN'])
start,end=rows(ab,cols,data);setcol(ab,'B',26,end);setcol(ab,'C',25,end);setcol(ab,'K',28,end)
ab.get_range(f'D{start}:J{end}').set_number_format('0.000000')

# Core contract tabs. All research-only; formulas validate EV/Kelly calculation.
cols=['Kickoff CT','Matchup','Bet','Market','Side','Line','Odds','Model','Original tier','Tier qualifies','P win','P push','P loss','Profit/1 unit','Research EV','Full Kelly','Change status','Home rest days','Away rest days','Home margin forecast','Total forecast','Bet authorized','Status','Contract ID','Stored EV','Formula delta']
def mkcontract(z):
 isprev=('model_version' not in z)
 return [z.get('kickoff_ct',''),z.get('matchup',''),z.get('bet',''),z.get('market',''),z.get('side',''),f(z.get('line')),int(float(z.get('odds_american',z.get('american_odds',0)))),
 z.get('model_version',z.get('model_version','')),z.get('original_tier',''),z.get('tier_qualifies',z.get('historical_tier_qualifies','')),
 f(z['p_win']),f(z['p_push']),f(z['p_loss']),None,None,None,z.get('contract_change',''),f(z.get('home_rest_days')),f(z.get('away_rest_days')),
 f(z.get('research_home_margin')),f(z.get('research_total')),str(z.get('bet_authorized',False)),z.get('probability_status',''),z.get('contract_id',''),f(z['ev']),None]

def draw_contract_sheet(name,dataset):
 sh=wb.worksheets.add(name);sh.get_range('A1').values=[['FROZEN NOV 22 QUOTES | RESEARCH ONLY | NOT A BETTING CARD']]
 datum=[mkcontract(z) for z in dataset]
 start,end=rows(sh,cols,datum)
 setcol(sh,'A',24,end);setcol(sh,'B',17,end);setcol(sh,'C',17,end);setcol(sh,'H',35,end)
 setcol(sh,'I',15,end);setcol(sh,'Q',21,end);setcol(sh,'W',30,end);setcol(sh,'X',68,end)
 for col in ['K','L','M','O','P','Y','Z']:
  sh.get_range(f'{col}{start}:{col}{end}').set_number_format('0.00%')
 for col in ['N']:
  sh.get_range(f'{col}{start}:{col}{end}').set_number_format('0.000')
 # Formula-driven valuation: EV = p(win)*net profit - p(loss). 3-way Kelly push refund.
 sh.get_range(f'N{start}:N{end}').formulas=[[f'=IF(G{i}>0,G{i}/100,100/ABS(G{i}))'] for i in range(start,end+1)]
 sh.get_range(f'O{start}:O{end}').formulas=[[f'=K{i}*N{i}-M{i}'] for i in range(start,end+1)]
 sh.get_range(f'P{start}:P{end}').formulas=[[f'=IF(L{i}<1,MAX(0,O{i}/(N{i}*(1-L{i}))),"")'] for i in range(start,end+1)]
 sh.get_range(f'Z{start}:Z{end}').formulas=[[f'=O{i}-Y{i}'] for i in range(start,end+1)]
 sh.get_range(f'O{start}:O{end}').conditional_formats.add_cell_is({'operator':'greaterThan','formula':0,'format':{'fill':'#E3F2E6','font':{'color':'#165B38'}}})
 return sh,start,end

champ=[r for r in scored if r['model_version']=='NFL_CHAMPION_REST_PHASE_C_RESEARCH']
slope=[r for r in scored if r['model_version']=='NFL_SLOPE_REST_PHASE_C_RESEARCH']
champ.sort(key=lambda x:(x['kickoff_ct'],x['game_key'],x['market'],x['side']))
slope.sort(key=lambda x:(x['kickoff_ct'],x['game_key'],x['market'],x['side']))
allrows=sorted(scored,key=lambda x:(x['kickoff_ct'],x['game_key'],x['market'],x['side'],x['model_version']))
positives=[r for r in allrows if float(r['ev'])>0]
draw_contract_sheet('Champion Rest All 72',champ)
draw_contract_sheet('Slope Rest All 72',slope)
draw_contract_sheet('Combined Research All 144',allrows)
draw_contract_sheet('Positive Research 33',positives)

# Reliability diagnostic
sh=wb.worksheets.add('Reliability By Band')
sh.get_range('A1').values=[['COVER PROBABILITY RELIABILITY | excluding pushes; small sample bins flagged']]
cols=['Target','Model','Predicted P band','Games','Predicted P','Observed win rate','P minus observed','Small sample','Status']
data=[[r['target'],r['model'],r['probability_band'],int(r['n_games']),f(r['mean_predicted_cover_probability']),f(r['observed_cover_rate']),f(r['predicted_minus_observed']),r['small_sample'],'RESEARCH_ONLY'] for r in reliability]
start,end=rows(sh,cols,data);setcol(sh,'B',29,end);setcol(sh,'C',22,end)
sh.get_range(f'E{start}:G{end}').set_number_format('0.0%')

# Push diagnostics
sh=wb.worksheets.add('Key Number Push Audit')
sh.get_range('A1').values=[['KEY NUMBER PUSH VALIDATION | identical contract selection across models']]
cols=['Market','Model','Handicap bucket','Games','Observed push count','Expected push count','Expected push rate','Observed push rate']
data=[[r['target'],r['variant'],r['handicap_group'],int(r['n']),int(r['observed_push_count']),f(r['expected_push_count']),f(r['mean_push_probability']),f(r['observed_push_rate'])] for r in push]
start,end=rows(sh,cols,data);setcol(sh,'B',28,end);setcol(sh,'C',25,end)
sh.get_range(f'G{start}:H{end}').set_number_format('0.0%')

# Frozen previous Phase B for reference, not overwriting provenance
sh=wb.worksheets.add('Phase B Original Diagnostics')
sh.get_range('A1').values=[['FROZEN PHASE B BASELINE | unchanged historical reference']]
cols=['Kickoff','Matchup','Bet','Model','Original tier','P win','P push','P loss','EV','Full Kelly','Line','Odds','Status']
data=[[r['kickoff_ct'],r['matchup'],r['bet'],r['model_version'],r['original_tier'],f(r['p_win']),f(r['p_push']),f(r['p_loss']),f(r['ev']),f(r['full_kelly']),f(r['line']),int(float(r['american_odds'])),r['status']] for r in prev]
start,end=rows(sh,cols,data);setcol(sh,'D',38,end);setcol(sh,'M',30,end)
sh.get_range(f'F{start}:J{end}').set_number_format('0.00%')

# Methodology and pipeline gates
sh=wb.worksheets.add('Provenance and Gates')
sh.get_range('A1').values=[['METHODOLOGY, SOURCE LINEAGE, AND NEXT ENGINEERING GATES']]
notes=[
('RESEARCH STATUS','All current positive EV and Full Kelly estimates are hypothetical. No production authorization.'),
('SOURCE GAMES','Source file: nfl_full_market_build/nfl_scoring_fix/source/games_snapshot.csv'),
('SOURCE QUOTES','Saved 2026-11-22 Sunday morning Bovada quotes; not current and some games already began.'),
('MARGIN/TOTAL TARGET','Model centers fitted by prior-season ridge regression against archival bookmaker spread/total.'),
('NEW AS-OF FEATURES','Rest days and short-rest flags only; pregame known from published schedule.'),
('NOT INCLUDED','Actual current-game QB starters, realized weather, or unavailable opponent-adjusted EPA.'),
('SCORING CONTRACTS','72 per model; Pass/Lean and new lines priced independently; opposing sides coherent.'),
('PROBABILITY ENGINE','Prior-year empirical integer-lattice outcome distribution, recentered to forecast mean.'),
('ML CAVEAT','Current-sheet probabilities forced to historical/no-vig bookmaker ML; not independent model predictions.'),
('MARKET CAVEAT','Archived book quotes have no independently verified capture timestamps; may be closing.'),
('TIE RULE','Moneyline tie-as-push assumes a sportsbook refund policy that is not independently verified.'),
('VALIDATION RESULT','Rest feature does not improve Brier/logloss on 2023-25 historical walk-forward.'),
('OUT-OF-SAMPLE LIMIT','2025 previously inspected; prospective 2026 holdout needed before promotion.'),
('FUTURE QB/EPA GATE','Source event timestamp + observed UTC strictly before kickoff; no game-after information.'),
('SOURCE NFLREADR','https://nflreadr.nflverse.com/reference/load_pbp.html'),
('SOURCE DATA SCHEDULE','https://nflreadr.nflverse.com/articles/nflverse_data_schedule.html'),
('FROZEN CHAMPION','NFL-v1.1-REV2-CAL-2026-10-24 was not modified.'),
('PIPELINE AUTHORITY','This is a research branch. Scoring coverage does not grant staking permission.'),
('DETAILS','NFL_PHASE_C_CALIBRATION_REPORT_20261122.md'),
]
sh.get_range('A3:B21').values=[[a,b] for a,b in notes]
sh.get_range('A3:A21').format={'fill':'#E7EEF4','font':{'bold':True,'color':'#14334B'},'row_height':28}
sh.get_range('B3:B21').format={'row_height':28,'wrap_text':True}
setcol(sh,'A',32,22);setcol(sh,'B',105,22)
sh.freeze_panes.freeze_rows(2)

wb.recalculate()
checks=[]
for sheet in ['Champion Rest All 72','Slope Rest All 72','Positive Research 33']:
 c=wb.inspect({'kind':'table','range':f"'{sheet}'!K4:Q7",'include':'values,formulas','table_max_rows':4,'table_max_cols':7})
 checks.append((sheet,c.ndjson[:650]))
print('SHEETS',wb.inspect({'kind':'sheet','include':'name,id'}).ndjson[:2600])
for x in checks:print('VALIDATION',x)
print('EXPORTING')
SpreadsheetFile.export_xlsx(wb).save(str(OUT))
print('EXPORTED',OUT,OUT.stat().st_size)
