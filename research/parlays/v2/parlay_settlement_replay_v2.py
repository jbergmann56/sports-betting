#!/usr/bin/env python3
"""Append-only settlement overlay for the frozen 2026-11-10 six-leg parlay study.

This module intentionally does not mutate the authority SQLite DB, frozen cohort,
original model scores, quote prices, or production registry.

Execute: python parlay_settlement_replay_v2.py --authority PATH_TO_AUTHORITY_ZIP \
    --evidence NOV10_SETTLEMENT_EVIDENCE.json --out PATH_TO_OUTPUT_DIRECTORY
No external pip dependencies or network requests are required.
"""
import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path
import sqlite3
import tempfile
import zipfile

V1 = 'research/parlays/v1/'
LEDGER = V1 + 'original_assets/parlay_core/PARLAY_FORWARD_OBSERVATIONS_V1_20261110.jsonl'
AUDIT = V1 + 'original_assets/validation_and_score_sheets/NOV10_BONUS_PARLAY_QUOTE_AUDIT.json'
DB = 'GAMBLING_ROLLING_SCORING_HISTORY.sqlite'
EXPECTED_SELECTIONS = [
 'Georgia State ML', 'Wisconsin Green Bay ML', 'UT Rio Grande Valley +5',
 'Fordham -11.5', 'Mississippi -26.5', 'BYU (#25) -29',
]
EXPECTED_FIELDS = [
 ('Georgia State @ Fresno State', 'ML', 'away', None, '+220'),
 ('Wisconsin Green Bay @ Northern Iowa', 'ML', 'away', None, '+150'),
 ('Texas State @ UT Rio Grande Valley', 'spread', 'home', 5.0, '-105'),
 ('Iona @ Fordham', 'spread', 'home', -11.5, '-105'),
 ('SE Louisiana @ Mississippi', 'spread', 'home', -26.5, '-105'),
 ('Queens NC @ BYU (#25)', 'spread', 'home', -29.0, '-105'),
]


def sha256(b):
 return hashlib.sha256(b).hexdigest()


def load_authority(z):
 raw_ledger = z.read(LEDGER)
 rows = [json.loads(line) for line in raw_ledger.decode('utf-8').splitlines() if line]
 assert len(rows) == 41, 'Frozen cohort size changed'
 singles = rows[:6]
 assert [r['selection_names'][0] for r in singles] == EXPECTED_SELECTIONS
 assert [r['instrument_type'] for r in singles] == ['single'] * 6
 assert sum(r['instrument_type'] == 'parlay' and r['leg_count'] == 2 for r in rows) == 15
 assert sum(r['instrument_type'] == 'parlay' and r['leg_count'] == 3 for r in rows) == 20
 assert all(r['source_snapshot_utc'] == '2026-11-10T18:11:49Z' for r in rows)
 return rows, json.loads(z.read(AUDIT)), sha256(raw_ledger)


def verify_db_settlements(z, evidence):
 # Read the original SQL bytes from the authority archive, not a reconstructed dataset.
 with tempfile.TemporaryDirectory() as d:
  path = Path(d) / 'authority_readonly.sqlite'
  with z.open(DB) as src, path.open('wb') as dest:
   import shutil
   shutil.copyfileobj(src, dest)
  cx = sqlite3.connect('file:' + str(path) + '?mode=ro', uri=True)
  try:
   for e in evidence:
    rows = cx.execute('SELECT final_away_score,final_home_score FROM settlements WHERE game_key=?', (e['game_key'],)).fetchall()
    assert len(rows) <= 1, 'Ambiguous primary key'
    if rows and rows[0][0] is not None:
     assert (int(rows[0][0]), int(rows[0][1])) == (e['away'],e['home']), 'Archive settlement conflict: ' + e['game']
    elif e['evidence_class'] == 'AUTHORITY_SQLITE_SETTLEMENT':
     raise AssertionError('Claimed archive settlement not present: ' + e['game'])
  finally: cx.close()


def grade_leg(leg, away, home):
 _, market, side, line, _ = leg
 if market == 'ML':
  margin = (home-away) if side == 'home' else (away-home)
 else:
  margin = (home-away if side == 'home' else away-home) + line
 return 'W' if margin > 0 else ('L' if margin < 0 else 'P')


def grade_parlay(states, decimals):
 # Bovada research assumption: loss anywhere loses ticket; pushed legs removed;
 # all pushes refund stake; never multiply rollover by number of legs.
 if 'L' in states: return 'LOSS', 0.0
 won = [d for state,d in zip(states,decimals) if state == 'W']
 if not won: return 'PUSH', 1.0
 return 'WIN', math.prod(won)


def three_state_probabilities(singles, rows):
 ps = [(float(r['model_win_probabilities_unconditional'][0]),float(r['model_push_probabilities'][0])) for r in singles]
 assert all(0 <= w <= 1 and 0 <= p <= 1 and w+p <= 1 for w,p in ps)
 combinations = [tuple(EXPECTED_SELECTIONS.index(s) for s in r['selection_names']) for r in rows[6:]]
 assert len(set(combinations)) == 35 and all(len(set(c)) == len(c) for c in combinations)
 all_loss = no_profit = one_or_fewer = expected_winning_parlays = 0.0
 total_prob = 0.0
 for states in itertools.product('WPL', repeat=6):
  pr = math.prod({'W':w,'P':p,'L':1-w-p}[state] for state,(w,p) in zip(states,ps))
  total_prob += pr
  nwin = sum(s=='W' for s in states)
  if nwin <= 1: one_or_fewer += pr
  parlay_states = [grade_parlay([states[i] for i in c], [1.01]*len(c))[0] for c in combinations]
  if all(v == 'LOSS' for v in parlay_states): all_loss += pr
  if all(v != 'WIN' for v in parlay_states): no_profit += pr
  expected_winning_parlays += pr*sum(v=='WIN' for v in parlay_states)
 assert abs(total_prob-1) < 1e-10
 return {
  'assumed_model': 'Six distinct-game independent three-state W/P/L marginals; no fitted cross-game posterior',
  'probability_at_most_one_singles_win': round(one_or_fewer, 10),
  'probability_all_35_hypothetical_parlays_lose': round(all_loss, 10),
  'probability_no_parlay_pays_profit_including_pushes': round(no_profit, 10),
  'expected_number_winning_parlay_tickets': round(expected_winning_parlays, 6),
  'probability_warning': 'All 35 tickets share six game outcomes: they are NOT independent Bernoulli observations.'
 }


def replay(authority_path, evidence_path):
 evidence_doc = json.loads(Path(evidence_path).read_text())
 evidence = evidence_doc['records']
 assert [r['game'] for r in evidence] == [x[0] for x in EXPECTED_FIELDS]
 with zipfile.ZipFile(authority_path) as z:
  assert z.testzip() is None, 'Authority ZIP corrupt'
  cohort, audit, ledger_sha = load_authority(z)
  verify_db_settlements(z,evidence)
  source_db_sha256 = sha256(z.read(DB))
 orig = audit['historical_1211_synced_snapshot_comparison']
 results = {}
 singles = cohort[:6]
 for i, (r, e, leg) in enumerate(zip(singles,evidence,EXPECTED_FIELDS)):
  assert r['game_names'] == [e['game']]
  assert r['market_leg_american_prices'] == [leg[4]]
  assert r['selection_names'] == [EXPECTED_SELECTIONS[i]]
  results[r['selection_names'][0]] = grade_leg(leg, e['away'], e['home'])
 assert sum(state=='W' for state in results.values()) == 1
 assert sum(state=='P' for state in results.values()) == 0
 overlay = []
 for r in cohort:
  ss = [results[s] for s in r['selection_names']]
  result,gross = grade_parlay(ss, r['market_leg_decimal_prices'])
  overlay.append({
   'observation_id':r['observation_id'], 'source_v1_ledger_sha256':ledger_sha,
   'scope':'SHADOW_BACKTEST_NOT_ACTUAL_WAGERS',
   'source_snapshot_utc':r['source_snapshot_utc'],
   'ticket_type':r['instrument_type'], 'leg_count':r['leg_count'],
   'legs':r['selection_names'], 'leg_states':ss,
   'grade':result, 'theoretical_gross_return_per_dollar':round(gross,10),
   'theoretical_net_profit_per_dollar':round(gross-1,10),
   'ticket_offered_price_verified_at_frozen_source': False if r['instrument_type']=='parlay' else None,
   'settlement_sources':[evidence[EXPECTED_SELECTIONS.index(s)]['source'] for s in r['selection_names']],
  })
 by_type = {}
 for typ in ('single','parlay'):
  group=[x for x in overlay if x['ticket_type']==typ]
  by_type[typ]={'count':len(group),'wins':sum(x['grade']=='WIN' for x in group),'losses':sum(x['grade']=='LOSS' for x in group),'pushes':sum(x['grade']=='PUSH' for x in group),'net_units_equal_ticket_stakes':round(sum(x['theoretical_net_profit_per_dollar'] for x in group),9)}
 assert by_type['single']['wins']==1 and by_type['single']['losses']==5
 assert by_type['parlay']['losses']==35

 comparison = []
 for key in ('singles_growth_optimal','singles_plus_parlays_growth_optimal','B1_credit_min_400'):
  p=orig[key]
  funds=p['fractions']
  stake=sum(funds.values())*1000
  realized_net=0.0
  credit=0.0
  for ticket, fraction in funds.items():
   # The original V1 names parlay tickets by concatenating leg selections using ' + '.
   matched=next((o for o in overlay if ' + '.join(o['legs'])==ticket),None)
   assert matched is not None, 'Unknown archived ticket allocation: '+ticket
   bet=fraction*1000
   realized_net += bet*matched['theoretical_net_profit_per_dollar']
   if matched['grade']=='LOSS':credit+=bet
   elif matched['grade']=='WIN':credit+=min(bet,bet*matched['theoretical_net_profit_per_dollar'])
   else:assert matched['grade']=='PUSH'
  comparison.append({'source_policy':key,'expected_log_growth_pre_event':p['expected_log_growth'],
   'total_theoretical_stake_usd':round(stake,6),'realized_shadow_profit_usd':round(realized_net,6),
   'realized_shadow_bankroll_usd':round(1000+realized_net,6),
   'realized_shadow_log_growth':round(math.log1p(realized_net/1000),10),
   'hypothetical_bonus_rollover_credit_usd_not_verified':round(credit,6),
   'allocated_qualifying_stake_per_bonus_unverified': True})
 alone,mix,_=comparison
 equal_stake_scale=alone['total_theoretical_stake_usd']/mix['total_theoretical_stake_usd']
 equal_stake_mix_profit=mix['realized_shadow_profit_usd']*equal_stake_scale
 out={'status':'FROZEN_PRE_GAME_OUT_OF_SAMPLE_SETTLEMENT_SHADOW_ONLY',
  'base_authority_archive_sha256':sha256(Path(authority_path).read_bytes()),
  'base_authority_database_sha256':source_db_sha256,
  'original_ledger_sha256':ledger_sha,'date_chicago':'2026-11-10',
  'singles':{x['selection_names'][0]:results[x['selection_names'][0]] for x in singles},
  'ticket_outcomes_by_type':by_type,
  'probability_experiment':three_state_probabilities(singles, cohort),
  'precommitted_theoretical_portfolios':comparison,
  'matched_total_stake_comparison':{'basis':'Post-hoc sensitivity ONLY, NOT a precommitted trading policy',
   'singles_only_shadow_profit_usd':alone['realized_shadow_profit_usd'],
   'mixed_rescaled_shadow_profit_usd':round(equal_stake_mix_profit,6),
   'mixed_minus_singles_shadow_profit_usd':round(equal_stake_mix_profit-alone['realized_shadow_profit_usd'],6),
   'mixed_replay_stake_scale':round(equal_stake_scale,9)},
  'limitations':['One dated slate, six independent physical-game outcomes, not 35 independent parlay outcomes',
   'Model predictions and base single prices frozen pregame; parlay prices theoretical, not contemporaneous Bovada offers',
   'Exact promotion eligibility, bonus value, original deposit and active deadlines not verified',
   'No user bets placed; no authorized staking, no production promotion',
   'Independent W/P/L marginals are a sensitivity baseline, not a validated joint outcome distribution']}
 return overlay,out


def write_outputs(out_dir,overlay,report):
 p=Path(out_dir);p.mkdir(parents=True,exist_ok=True)
 (p/'NOV10_SETTLEMENT_OVERLAY_V2.jsonl').write_text(''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n' for x in overlay))
 (p/'NOV10_PORTFOLIO_REPLAY_V2.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')


def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('--authority',required=True)
 parser.add_argument('--evidence',default=str(Path(__file__).with_name('NOV10_SETTLEMENT_EVIDENCE.json')))
 parser.add_argument('--out',default='.')
 args=parser.parse_args()
 rows,report=replay(args.authority,args.evidence)
 write_outputs(args.out,rows,report)
 print(json.dumps({'ledger_records':len(rows),'results':report['ticket_outcomes_by_type'],
    'p_all_35_loss':report['probability_experiment']['probability_all_35_hypothetical_parlays_lose']},indent=2))

if __name__=='__main__':main()
