#!/usr/bin/env python3
"""Read-only Week13 saved V3 probabilities vs original frozen mathematics.
No training, settlement, source refresh, operational output or authority changes.
"""
import argparse
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--source-dir',required=True)
parser.add_argument('--out')
args=parser.parse_args()
from pathlib import Path
import hashlib
expected={'NCAAFB_WEEK13_SHADOW_V3_REPLAY_COMPLETE_20261125.xlsx': '0e873d78adaa29db99759b6bb7419aaf9234fd69bb740df47c7b341ae085ddd4', 'NCAAFB_20261125_WEEK13_REBUILT_SLOPE_Z_PARITY.csv': '8a414740a10765fc44a6862bf9d7d2eb864d575b434ca7684569e993e74fefba', 'NCAAFB_20261125_EVENING_BOVADA_CURRENT_QUOTES_50G.csv': '54820950c4680281e0ff34db20d3125b5b81503839b0a4e50a2cf3c1ea553d6c', 'NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json': '85a745eb7fc6a7e4975a747b5f0965ac3a24ecaac835e36130327655e99645b8', 'NCAAFB_SLOPE_SIGNAL_FORWARD_AUDIT_V0.json': 'aee4ca9e0623199ce0f823e179a31e3f27e2d4cce12dfc8e724c243b5bc784f3', 'NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE.py': 'c791542d878414c6826556208b02b8268e09df106d8f389a34843b463038c189'}
for name,digest in expected.items():
 if hashlib.sha256((Path(args.source_dir)/name).read_bytes()).hexdigest()!=digest:raise ValueError("SOURCE_HASH_MISMATCH: "+name)
from pathlib import Path
import csv,json,openpyxl,collections,hashlib,math,ast
import numpy as np
from scipy.stats import norm
from scipy.optimize import brentq
P=Path(args.source_dir);w=openpyxl.load_workbook(P/'NCAAFB_WEEK13_SHADOW_V3_REPLAY_COMPLETE_20261125.xlsx',read_only=True,data_only=True);vals=list(w['All Model Sides'].values);rows=[dict(zip(vals[0],r)) for r in vals[1:]]
feature_rows=list(csv.DictReader((P/'NCAAFB_20261125_WEEK13_REBUILT_SLOPE_Z_PARITY.csv').open()));features={r['EventID']:r for r in feature_rows}
if len(features)!=len(feature_rows):raise ValueError('DUPLICATE_FEATURE_ID')
quotes=list(csv.DictReader((P/'NCAAFB_20261125_EVENING_BOVADA_CURRENT_QUOTES_50G.csv').open()));aliases={'Boston College @ Miami (FL)':'Boston College @ Miami Florida','New Mexico State @ Middle Tennessee':'New Mexico State @ Middle Tennessee State','Marshall @ Louisiana-Monroe':'Marshall @ UL Monroe','UCF @ Colorado':'Central Florida @ Colorado','Louisiana @ Georgia State':'UL Lafayette @ Georgia State','Sam Houston @ Florida International':'Sam Houston State @ Florida International'};quote_by={r['away']+' @ '+r['home']:r for r in quotes}
if len(quote_by)!=len(quotes):raise ValueError('DUPLICATE_MATCHUP')
manifest=json.loads((P/'NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json').read_text());params=json.loads((P/'NCAAFB_SLOPE_SIGNAL_FORWARD_AUDIT_V0.json').read_text())['frozen_key_params']
ns=dict(np=np,norm=norm,brentq=brentq,math=math,sd=params['sigma'],k3=params['key_3_multiplier'],k7=params['key_7_multiplier'],centers={})
tree=ast.parse((P/'NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE.py').read_text());nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in {'mass','cover','center','implied','profit'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),'<original frozen v3 math>','exec'),ns)
s=[r for r in rows if r['Model']=='Key-aware Shadow v3' and r['P(win)'] is not None];errors=[];price_errors=[];ev_errors=[];slope_errors=[];opposite={}
for r in s:
 q=quote_by[aliases.get(r['Matchup'],r['Matchup'])];f=features[str(r['Event ID'])];line=float(q['spread']);ao=float(q['aspo']);ho=float(q['hspo']);p=ns['implied'](ao)/(ns['implied'](ao)+ns['implied'](ho));center=ns['center'](line,p);pr=ns['cover'](line,center+manifest['beta']*float(f['SlopeDiff_Rebuilt']));away=r['Side']=='Away';expected=[pr[0],pr[1],pr[2]] if away else [pr[2],pr[1],pr[0]]
 errors.extend(abs(float(r[k])-e) for k,e in zip(['P(win)','P(push) — shadow','P(loss) — shadow'],expected));price_errors.extend([abs(r['Line (Nov25)']-(line if away else -line)),abs(r['Odds (Nov25)']-(ao if away else ho))]);ev=expected[0]*ns['profit'](ao if away else ho)-expected[2];ev_errors.append(abs(r['Model EV']-ev));slope_errors.append(abs(r['Shadow raw slope']-float(f['SlopeDiff_Rebuilt'])));opposite.setdefault(str(r['Event ID']),{})[r['Side']]=r
if not (len(quotes)==50 and len(opposite)==50 and len(s)==100):raise ValueError('COVERAGE_MISMATCH')
if not (max(errors)<1e-10 and max(price_errors)==0 and max(ev_errors)<1e-10 and max(slope_errors)<1e-10):raise ValueError('PARITY_MISMATCH')
out={'research_state':'DESCRIPTIVE_RETROSPECTIVE_REPLAY_TIMING_UNVERIFIED','explicit_matchup_aliases':aliases,'model_id':manifest['model_id'],'frozen_beta':manifest['beta'],'input_hashes':{},'roster_games':len(set(r['Matchup'] for r in rows)),'model_side_rows':len(rows),'feature_games':len(features),'quote_games':len(quotes),'shadow_supported_sides':len(s),'shadow_games':len(opposite),'missing_quote_shadow_sides':sum(r['Scoring status']=='NO_SNAPSHOT_QUOTE' for r in rows if r['Model']=='Key-aware Shadow v3'),'roster_games_without_event_id':sorted(set(r['Matchup'] for r in rows if r['Event ID'] is None)),'max_probability_error':max(errors),'max_ev_error':max(ev_errors),'max_line_odds_error':max(price_errors),'max_slope_error':max(slope_errors),'max_probability_sum_error':max(abs(r['P(win)']+r['P(push) — shadow']+r['P(loss) — shadow']-1) for r in s),'integer_line_games':sum(float(q['spread']).is_integer() for q in quotes),'positive_shadow_sides':sum(r['Model EV']>0 for r in s),'production_approved_rows':sum(r['Production approved']!='NO' for r in rows),'model_coverage':{},'quote_columns':list(quotes[0]),'feature_columns':list(next(iter(features.values()))),'eligible_for_new_prospective_validation_games':0}
for name in sorted(set(r['Model'] for r in rows)):
 rs=[r for r in rows if r['Model']==name];out['model_coverage'][name]={'rows':len(rs),'probability_sides':sum(r['P(win)'] is not None for r in rs),'conditional_only_sides':sum(r['Conditional P(win)'] is not None for r in rs),'statuses':dict(collections.Counter(r['Scoring status'] for r in rs))}
for n in ['NCAAFB_WEEK13_SHADOW_V3_REPLAY_COMPLETE_20261125.xlsx','NCAAFB_WEEK13_SCORING_GATE_REPLAY_20261125.xlsx','NCAAFB_WEEK13_CERTIFICATION_ALL_SCORED_20261124.csv','NCAAFB_WEEK13_QUOTES_TO_ARCHIVED_EVENT_IDS_20261125.csv','NCAAFB_20261125_EVENING_BOVADA_CURRENT_QUOTES_50G.csv','NCAAFB_20261125_WEEK13_REBUILT_SLOPE_Z_PARITY.csv','NCAAFB_BETSHEET_20261125_WEEK13_SLOPE_Z_PARITY_PASSED.xlsx','NCAAFB_20261125_WEEK13_RECONSTRUCTED_DESCRIPTIVE_FEATURES.csv','NCAAFB_20261125_EVENING_QUOTES.csv']:
 if (P/n).exists():out['input_hashes'][n]=hashlib.sha256((P/n).read_bytes()).hexdigest()
if args.out:
 with Path(args.out).open('x') as f:f.write(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
