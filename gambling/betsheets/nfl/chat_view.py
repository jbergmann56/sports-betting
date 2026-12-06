"""Project-wide positive-only chat presentation payload; never scores or sizes."""
from collections import Counter
from datetime import datetime
import hashlib
import json
from pathlib import Path

SCHEMA = 'NFL_CHAT_VIEW_V1'
FILTERS = {'model':['All','CHAMPION','CHALLENGER'], 'market':['All','Spread','Moneyline','Total'], 'display':['EV','Kelly','Historical P&L','All columns']}
COLUMNS = {
    'identity':['tip_ct','bet','signal_model','tier','authorization','signal_status','signal_status_reason','source_action'],
    'EV':['signal_ev','ev_basis','champ_ev','champ_ev_basis','chall_ev','chall_ev_basis','nfelo_ev','nfelo_status'],
    'Kelly':['full_kelly','adjusted_kelly','adjusted_kelly_status'],
    'Historical P&L':['segment','cash_bets','cash_pnl','cash_pnl_per_bet','actual_coverage','paper_bets','paper_pnl','paper_pnl_per_bet','paper_coverage'],
}

def build(ledger, frozen, report):
    """Use the pinned presentation functions as the sole EV-basis policy."""
    gs, _, compact = frozen.compact(ledger, context='OBSERVATION_TIME_UNAVAILABLE' if report['previous_supplied'] else 'NO_PREVIOUS_BOARD')
    if len(ledger)!=report['model_rows'] or len(gs)!=report['contracts'] or len(compact)!=report['positive_records']:
        raise ValueError('Chat coverage differs from complete ledger')
    out=[]
    for g in gs:
        c,h=g['CHAMPION'],g['CHALLENGER']
        ce,cb=frozen.ev(c); he,hb=frozen.ev(h)
        for r in (c,h):
            v,b=frozen.ev(r)
            if r['status']=='BLOCKED_NO_SCORING' and v is not None:
                raise ValueError('Blocked record contains EV')
            if v is None or v<=0:continue
            n=frozen.number
            row=dict(tip_ct=r['tip_ct'],game_key=r['game_key'],event_id=r['event_id'],market=r['market'],side=r['side'],bet=r['bet'],odds=n(r['odds']),line=n(r['line']),signal_model=r['role'],model_release=r['model'],tier=r['tier'] or None,segment=r['segment'] or None,signal_ev=v,ev_basis=b,champ_ev=ce,champ_ev_basis=cb,chall_ev=he,chall_ev_basis=hb,nfelo_ev=n(r.get('nfelo_ev')),nfelo_status=r.get('nfelo_status'),full_kelly=n(r.get('full_kelly')),adjusted_kelly=n(r.get('adjusted_kelly')),adjusted_kelly_status=r.get('adjusted_kelly_status'),cash_bets=n(r.get('cash_bets')),cash_pnl=n(r.get('cash_pnl')),cash_pnl_per_bet=n(r.get('cash_pnl_per_bet')),actual_coverage=r.get('actual_coverage'),paper_bets=n(r.get('paper_bets')),paper_pnl=n(r.get('paper_pnl')),paper_pnl_per_bet=n(r.get('paper_pnl_per_bet')),paper_coverage=r.get('paper_coverage'),quote_change=r.get('quote_change_vs_prior_paste'),signal_change_status=r.get('signal_change_status'),authorization=r['authorization'],signal_status=r.get('status'),signal_status_reason=r.get('status_reason') or r.get('feature_scope') or r.get('input_blockers') or r.get('proxy_status'),source_action=r.get('source_action'))
            if report.get('nfelo_provisional'):
                row.update(nfelo_provisional_ev=n(r.get('nfelo_provisional_ev')),nfelo_provisional_binary_ml_ev=n(r.get('nfelo_provisional_binary_ml_ev')),nfelo_provisional_status=r.get('nfelo_provisional_status'),nfelo_provisional_source_commit=r.get('nfelo_provisional_source_commit'),nfelo_provisional_observed_utc=r.get('nfelo_provisional_observed_utc'))
            if row['signal_model'] not in FILTERS['model'][1:] or row['market'] not in FILTERS['market'][1:]:raise ValueError('Unsupported filter category')
            out.append(row)
    # Verify full compact table identity and values, not merely positive row count.
    expected=[[r['tip_ct'],f"{r['bet']} ({r['odds']:+g})",r['tier'],r['champ_ev'],r['chall_ev'],r['nfelo_ev'],r['full_kelly'],r['adjusted_kelly'],r['segment'],r['cash_bets'],r['cash_pnl'],r['cash_pnl_per_bet'],r['signal_model'],r['champ_ev_basis'],r['chall_ev_basis'],r['paper_bets'],r['paper_pnl'],r['paper_pnl_per_bet']] for r in out]
    if expected!=[r[:18] for r in compact]:raise ValueError('Chat/Excel positive view disagreement')
    columns={k:list(v) for k,v in COLUMNS.items()}
    if report.get('nfelo_provisional'):
        columns['EV']+=['nfelo_provisional_ev','nfelo_provisional_binary_ml_ev','nfelo_provisional_status']
    coverage = {key: report[key] for key in ('board_status', 'model_ev_coverage') if key in report}
    return dict(**coverage, schema=SCHEMA,scope=report['status'],execution_mode=report.get('execution_mode'),slate_date=report['slate_date'],cutoff=report.get('cutoff'),timezone='America/Chicago',benchmark='nfelo',filters=FILTERS,default_filters={'model':'All','market':'All','display':'All columns'},columns=columns,counts={'contracts':len(gs),'model_records':len(ledger),'blocked_records':report['blocked_rows'],'positive_records':len(out)},units={'EV':'fraction of stake','Kelly':'fraction of bankroll; theoretical','cash_pnl':'USD','paper_pnl':'flat units, not cash'},notes=['Positive EV only; original basis retained per model.','No substitution of paper performance for cash or benchmark EV.','Null values remain unavailable.','Archived research signals are not live or wagering certified.'],rows=out,production_authority=False,wagering_authorized=False)

def select(payload, model='All', market='All', display='All columns'):
    for k,v in [('model',model),('market',market),('display',display)]:
        if v not in FILTERS[k]:raise ValueError('Invalid filter: '+k)
    available=payload.get('columns',COLUMNS)
    columns=available['identity']+[x for k in ('EV','Kelly','Historical P&L') if display in (k,'All columns') for x in available[k]]
    return columns,[r for r in payload['rows'] if (model=='All' or r['signal_model']==model) and (market=='All' or r['market']==market)]

def export(path, ledger, frozen, report):
    payload=build(ledger,frozen,report)
    with Path(path).open('x',encoding='utf-8') as f:json.dump(payload,f,indent=2,ensure_ascii=False,allow_nan=False);f.write('\n')
    return payload
