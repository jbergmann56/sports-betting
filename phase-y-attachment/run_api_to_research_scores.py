#!/usr/bin/env python3
"""One-command *research-only* NFL Bovada odds capture and 192-model replay.

Requires ODDS_API_KEY and the already-released Phase Y scorer dependencies.
Does not authorize wagering, assign tiers, store an API key, or import P&L.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path
from the_odds_api_bovada_adapter import main as fetch_main

def read_csv(path):
    with Path(path).open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--phase-y-root',required=True,type=Path,
                   help='Phase Y extracted root, containing nfl_phase_o and its scorer files')
    p.add_argument('--registry-csv',required=True,type=Path,
                   help='Frozen 96-row NFL Phase Y fixture quote registry')
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--max-age-seconds',type=int,default=600)
    args=p.parse_args(argv)
    args.out.mkdir(parents=True,exist_ok=True)
    status=fetch_main(['--fetch','--registry-csv',str(args.registry_csv),
             '--out',str(args.out),'--max-age-seconds',str(args.max_age_seconds)])
    if status!=0:
        print('SCORE_BLOCKED: no full current, verified, timestamped Bovada provider observation',file=sys.stderr)
        return status
    upstream=args.phase_y_root/'nfl_phase_o'
    code=upstream/'phaseg'/'dependencies'/'score_snapshot.py'
    req=[code,upstream/'NORMALIZED_SECOND_SNAPSHOT.csv',
         upstream/'dependencies'/'forecasts.csv',
         upstream/'dependencies'/'NFL_2026_HISTORY_WEEK11_ALL_FINALS_STAGED.csv',
         upstream/'BOVADA_WEEK12_SECOND_192_MODEL_SCORES.csv']
    if any(not q.is_file() for q in req):
        print('SCORE_BLOCKED: missing frozen Phase Y scorer dependencies',file=sys.stderr)
        return 4
    sys.path.insert(0,str(code.parent))
    from score_snapshot import rescore
    sc=args.out/'phase_y_research_scoring_input.csv'
    predicted=args.out/'research_only_192_raw_scores.csv'
    result=rescore(str(sc),str(req[1]),str(req[2]),str(req[3]),
                   str(predicted),str(req[4]))
    if result[0:2]!=(96,192):
        print('SCORE_BLOCKED: partial forecast output',file=sys.stderr)
        return 5
    scored=read_csv(predicted)
    if len(scored)!=192 or len({(x['game_key'],x['market'],x['side'],x['model_version']) for x in scored})!=192:
        print('SCORE_BLOCKED: missing/duplicate model valuations',file=sys.stderr)
        return 6
    base=json.loads((args.out/'provider_capture_manifest.json').read_text())
    base.update({
      'research_scores_sha256':sha(predicted),
      'frozen_scorer_code_sha256':sha(code),
      'research_scores':192,
      'model_versions':sorted(set(x['model_version'] for x in scored)),
      'scores_source_features':'FROZEN_WEEK11_INPUTS; NOT LIVE REBUILT',
      'production_authorized':False,
      'original_tier':'NOT_ASSIGNED_NEW_WEEK',
      'current_model_actual_cash_pnl_usd':None,
      'note':'Completed source-provenance research rescore. This is NOT a staking-eligible prediction or Bovada real cash P&L.'
    })
    (args.out/'research_scoring_manifest.json').write_text(json.dumps(base,indent=2)+'\n')
    print('RESEARCH_SCORES_ONLY: 192 model forecasts. ZERO production authorizations or cash P&L.')
    return 0
if __name__=='__main__':raise SystemExit(main())
