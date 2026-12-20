"""Synthetic boundary check against selected frozen pure feature functions.

No full scorer, imports, filesystem writes or fitting are executed by check().
"""
import ast,hashlib,statistics
from collections import defaultdict
from datetime import date
PINS={'r3':'d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e','r4':'774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864'}

def check(sources):
 out={};wanted={'newteam','fallback','snapshot','makefeature'}
 hd=[1,2,3,4,5,6,12,13,14,15];ad=[1,2,3,4,5,6,7,8,10,13]
 for model,raw in sources.items():
  if hashlib.sha256(raw).hexdigest()!=PINS[model]:raise ValueError('Frozen core pin mismatch')
  tree=ast.parse(raw.decode());nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in wanted]
  if {n.name for n in nodes}!=wanted:raise ValueError('Missing pure feature functions')
  # Only these four hash-verified definitions are compiled. No top-level code/import runs.
  module=ast.Module(body=nodes,type_ignores=[]);ns={'statistics':statistics}
  exec(compile(module,'<frozen-feature-functions>','exec'),ns)
  teams=defaultdict(ns['newteam']);ns['teams']=teams;ns['league_totals']=[201.]*20
  for team,days in [('H',hd),('A',ad)]:
   t=teams[team];t.update(elo=1500.,previous_margin=0.,margins=[1.]*10,pf=[101.]*10,pa=[100.]*10,ewma=1-.9**10,games=10,last=date(2026,11,max(days)),dates=[date(2026,11,d) for d in days])
  f=ns['makefeature']('H','A',date(2026,11,16));sign=-1 if model=='r3' else 1
  for k in ['b2b_diff_home','three4_diff_home','four6_diff_home']:
   if f[k]!=sign:raise ValueError('Fatigue sign mismatch')
  if f['rest_diff_home']!=-2 or f['home_b2b']!=1 or f['away_b2b']!=0:raise ValueError('Rest/b2b boundary mismatch')
  out[model]={k:f[k] for k in ['rest_diff_home','b2b_diff_home','three4_diff_home','four6_diff_home']}
 return {'validation_class':'SYNTHETIC_FROZEN_FEATURE_BOUNDARY','synthetic_fixture_games':20,'real_evaluation_games_added':0,'fatigue_sign_checks':6,'passed':True,'models':out}
