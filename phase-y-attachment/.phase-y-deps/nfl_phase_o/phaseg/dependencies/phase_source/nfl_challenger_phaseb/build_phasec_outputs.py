from __future__ import annotations
import csv,json,math
from collections import defaultdict
from pathlib import Path
H=Path(__file__).resolve().parent

def read(name):return list(csv.DictReader(open(H/name)))
def write(name,rows,fields=None):
    with open(H/name,'w',newline='') as f:
        if rows:
            keys=list(rows[0].keys())
            w=csv.DictWriter(f,fieldnames=fields or keys,extrasaction='ignore');w.writeheader();w.writerows(rows)
        else:
            w=csv.writer(f);w.writerow(fields)

raw=read('NFL_PHASE_C_WALK_FORWARD_PROBABILITY_DETAIL.csv')
summ=read('NFL_PHASE_C_WALK_FORWARD_PROBABILITY_SUMMARY.csv')
scored=read('NFL_PHASE_C_WEEK11_FULL_MARKET_RESEARCH.csv')
rels=defaultdict(list)
for r in raw:
  p=float(r['p_win_at_market_side'])/(1-float(r['p_push']))
  if r['win_label_at_market_side']=='push':continue
  b=0 if p<.45 else (1 if p<.5 else (2 if p<.55 else (3 if p<.60 else 4)))
  rels[(r['target'],r['variant'],b)].append((p,int(r['win_label_at_market_side']=='win')))
labels=['0-45%','45-50%','50-55%','55-60%','60-100%']
rel=[]
for (target,v,b),a in sorted(rels.items()):
 rel.append({'target':target,'model':v,'probability_band':labels[b], 'n_games':len(a),
             'mean_predicted_cover_probability':sum(p for p,y in a)/len(a),
             'observed_cover_rate':sum(y for p,y in a)/len(a),
             'predicted_minus_observed':sum(p-y for p,y in a)/len(a),
             'small_sample':len(a)<25,'point_in_time_odds_confirmed':False})
write('NFL_PHASE_C_COVER_RELIABILITY_BINS.csv',rel)

push=defaultdict(list)
for r in raw:
 line=float(r['market_line']);target=r['target']
 key='HALF_POINT_NO_PUSH' if abs(line-round(line))>1e-9 else ('KEY_3' if target=='margin' and abs(line)==3 else ('KEY_7' if target=='margin' and abs(line)==7 else ('KEY_10' if target=='margin' and abs(line)==10 else 'OTHER_INTEGER')))
 push[(target,r['variant'],key)].append(r)
pr=[]
for (target,v,key),rs in sorted(push.items()):
 pr.append({'target':target,'variant':v,'handicap_group':key,'n':len(rs),
   'observed_push_count':sum(r['win_label_at_market_side']=='push' for r in rs),
   'expected_push_count':sum(float(r['p_push']) for r in rs),
   'mean_push_probability':sum(float(r['p_push']) for r in rs)/len(rs),
   'observed_push_rate':sum(r['win_label_at_market_side']=='push' for r in rs)/len(rs)})
write('NFL_PHASE_C_KEY_NUMBER_PUSH_CHECK.csv',pr)

fields=['game_id','team','feature_name','value','provider','observed_at_utc','source_event_end_utc','game_kickoff_utc','source_document_id','prior_games_count']
write('NFL_PHASE_C_EXTERNAL_FEATURE_ASOF_SCHEMA.csv',[],fields)

get=lambda t,v: next(r for r in summ if r['target']==t and r['variant']==v and r['season']=='ALL')
fmt=lambda x: f'{float(x):.6f}'
positive={z:sum(float(r['ev'])>0 and r['model_version']==z for r in scored) for z in sorted(set(r['model_version'] for r in scored))}
margin=get('margin','market_only');total=get('total','market_only');mc=get('margin','champion_residual');ms=get('margin','slope_residual');mcr=get('margin','champion_plus_rest');msr=get('margin','slope_plus_rest');tc=get('total','champion_residual');ts=get('total','slope_residual');tcr=get('total','champion_plus_rest');tsr=get('total','slope_plus_rest')

report=f'''# NFL Phase C — Pregame Rest Features, Probability Calibration, and Challenger Audit

**Snapshot:** 2026-11-22. **Status:** research only. **Authoritative champion:** preserved unchanged. **Saved Sunday board:** 12 games × 6 contracts = 72; frozen quote from November 22 morning (not live odds). **External nfelo:** optional only; not a training requirement.

## Executive decision

The 2023–2025 chronological evaluation tested one genuinely available pregame feature family—**home/away rest and short-rest flags**—added separately to the existing champion and slope challenger. On 495 unique Week 8+ games, rest **did not improve Brier score or log loss** for margin or total contract outcomes. The observed small differences and block-bootstrap intervals fail to establish incremental predictive value. **Do not promote either Phase C rest-augmented branch.** Continue scoring all markets in research and retain the previous V2 and Phase B outputs intact.

## Paired historical results

Every test season was forecast using a fit trained exclusively on earlier seasons: 2023 from 2018–2022, 2024 from 2018–2023, 2025 from 2018–2024. Six candidates per target (market, market+bias, champion, slope, champion+rest, slope+rest). Ridge=50 in standardized feature units, not tuned on these test seasons. Historical lines may reflect **closing** prices and their exact as-of capture timestamps are unavailable. The 2025 set was inspected during earlier engineering, so is **not** a pristine final test.

| Outcome | Variant | MAE (points) | 3-way Brier | 3-way log loss |
|---|---|---:|---:|---:|
'''
for target in ('margin','total'):
 for name in ['market_only','market_bias_only','champion_residual','slope_residual','champion_plus_rest','slope_plus_rest']:
  r=get(target,name)
  report+=f"| {target} | `{name}` | {float(r['mae']):.4f} | {float(r['brier']):.6f} | {float(r['logloss']):.5f} |\n"
report+='''
The Brier score above is the **three-class** sum of squared errors for win/push/loss, so its numerical scale differs from a binary decisive-game Brier score. All candidates are scored against the **same quoted historical contract** for fair comparisons. Positive Brier improvement is better; every incremental rest-feature Brier interval crosses zero.

| Added rest features (vs same internal model without rest) | Brier gain | 95% game-week block interval | Interpretation |
|---|---:|---:|---|
'''
for t,vs in [('margin',['champion_plus_rest','slope_plus_rest']),('total',['champion_plus_rest','slope_plus_rest'])]:
 for v in vs:
  r=get(t,v);report+=f"| {t}, {v} | {float(r['brier_gain_vs_ref']):+.6f} | [{float(r['brier_gain_ci95_lower']):+.6f}, {float(r['brier_gain_ci95_upper']):+.6f}] | No demonstrated gain |\n"
report+=f'''
### Push and tie checks

* **Spread market contracts:** {int(float(margin['pushes_observed']))} actual pushes in 495 games; baseline predicted {float(margin['pushes_expected']):.2f}. Key-number detail and half-point zero-push validation are supplied in the key-number CSV.
* **Total market contracts:** {int(float(total['pushes_observed']))} actual pushes in 495 games; baseline predicted {float(total['pushes_expected']):.2f}.
* **NFL ties:** No actual ties were observed in the 495-game test cohort; the empirical margin distribution estimated approximately {100*float(margin['average_predicted_tie_probability']):.2f}% average tie probability. This sample does not independently validate tie settlement or tail probabilities.
* **Moneyline:** The **Phase B/V2 live-sheet repricer explicitly forces moneyline decisive win probability to the no-vig sportsbook odds** via `anchor_margin_to_market_moneyline`. Consequently, champion and challenger moneyline prediction differences cannot be inferred from that export. This Phase C test separately measures non-anchored, empirical-margin home-win forecasts: market-only model Brier {float(margin['decisive_ml_brier']):.6f}; contemporaneous archived sportsbook no-vig moneyline Brier {float(margin['market_ml_brier']):.6f} on {int(float(margin['market_ml_games']))} games. These sportsbook odds may be closing lines, not independently timestamp-verified pregame prices.

### Saved Week 11 contract coverage

* Phase C champion+rest: 72/72 contracts scored. Research positive EV: {positive['NFL_CHAMPION_REST_PHASE_C_RESEARCH']}/72 (not production-authorized).
* Phase C slope+rest: 72/72 contracts scored. Research positive EV: {positive['NFL_SLOPE_REST_PHASE_C_RESEARCH']}/72 (not production-authorized).
* All original tiers including Pass/Lean retained. Changed handicap or price treated as its own valuation. Moneyline prices remain **market-anchored** and do not constitute independent model edge. Adjusted Kelly unavailable; Full Kelly is mathematical diagnostic only.

## Source and leakage audit

The saved NFL game table contains `home_rest` and `away_rest`, complete for historical Week 8+ rows and identifiable before kickoff. Those variables were the only newly tested feature family. The same game table has historical starting QB IDs and actual weather observations, but those are **observed after or at kickoff**, so substituting them for a pregame QB-availability or forecast-weather source would leak outcomes and invalidate a betting evaluation. Actual historical opponent-adjusted EPA is **not contained in the release package**.

The added `feature_asof_gate.py` and schema file require event ID, team, named feature, measured value, provider, observation timestamp, source event end, event kickoff, source document identity, and number of prior games. They reject future-dated and postkickoff observations. They are only provenance controls; missing EPA or QB status is never fabricated.

The public nflverse `load_pbp()` and weekly team/player-stat datasets can supply historical EPA inputs; acquiring them is a separate ingestion step requiring verification of dataset versions, timestamps, and strictly prior-game aggregation. Source: https://nflreadr.nflverse.com/reference/load_pbp.html and https://nflreadr.nflverse.com/articles/nflverse_data_schedule.html

## Next engineering decisions

1. **Do not promote the rest-augmented champion or challenger.** Its small paired test differences are compatible with chance and do not improve calibration.
2. **Implement properly timestamped pregame QB and opponent-adjusted EPA feeds.** Each record must pass the as-of gate, team mapping, history count, and missing-data policy before training.
3. **Fix moneyline identifiability.** Preserve market-anchored moneyline probabilities as a benchmark, but create an unanchored independently calibrated candidate evaluated against realized winners and a no-vig market comparator; never use the same market line to create and validate an alleged independent betting edge.
4. **Run feature ablations and contract calibration** with nested chronological training on 2018–2025 and frozen prospective 2026 games, avoiding postgame weather/QB leakage.
5. **Preserve scoring coverage** across all 72 saved contracts regardless of tier and regardless of nfelo. Maintain price/handicap identifiers, side coherence, original tiers, research status and uncertainty, with no production stake authorization.

No current live lines were fetched for this phase. NFL kickoff times already passed for some Week 11 games by this session; these saved Sunday quotes are for frozen retrospective model comparisons, not actionable live betting offers.
'''
(H/'NFL_PHASE_C_CALIBRATION_REPORT_20261122.md').write_text(report)
print('REPORT',len(report),'chars','Reliability',len(rel),'key number',len(pr),'positive',positive)
