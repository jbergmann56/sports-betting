"""Join reviewed cash cohorts by exact release/market/segment, never by tier.
Input is a local reviewed cash registry, not raw account records. A review flag
is source-declared; this adapter cannot independently authenticate a ledger.
"""
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from score_all import read

KEYS=('model_version','market','segment')
FIELDS=(*KEYS,'verification','coverage','cash_bets','cash_pnl_cents','first_settlement_ct','last_settlement_ct','observed_date_ct','source_ref')

def registry(path,day):
    day=date.fromisoformat(day); result={}; rejected=0; seen=set()
    if path is None:return result,{'eligible_cohorts':0,'excluded_cohorts':0,'scope':'No reviewed exact-segment cash registry supplied'}
    for r in read(Path(path)):
        if not set(FIELDS)<=set(r):raise ValueError('Incomplete cash registry schema')
        key=tuple(r[k].strip() for k in KEYS)
        if r['verification']!='REVIEWED_EXACT_SEGMENT' or not all(key):rejected+=1;continue
        if key in seen:raise ValueError('Duplicate reviewed cash cohort: '+str(key))
        seen.add(key)
        if r['coverage'] not in ('PARTIAL','COMPLETE') or not r['source_ref'].strip():raise ValueError('Cash cohort coverage or provenance missing')
        first,last,obs=(date.fromisoformat(r[k]) for k in ('first_settlement_ct','last_settlement_ct','observed_date_ct'))
        if not first<=last<=obs:raise ValueError('Invalid settlement/observation chronology')
        try:n=int(r['cash_bets']);cents=int(r['cash_pnl_cents'])
        except (ValueError,TypeError):raise ValueError('Cash counts and cents must be integers')
        if n<=0:raise ValueError('Cash cohort requires positive settled bet count')
        if obs>=day:rejected+=1;continue  # dates alone cannot prove same-day point-in-time availability
        pnl=Decimal(cents)/100
        result[key]={'cash_bets':n,'cash_pnl':float(pnl),'cash_pnl_per_bet':float((pnl/n).quantize(Decimal('0.01'),rounding=ROUND_HALF_UP)),'cash_coverage':r['coverage']+'; '+first.isoformat()+' to '+last.isoformat()+'; '+r['source_ref'],'cash_attribution_status':'REVIEWED_EXACT_SEGMENT_SOURCE_DECLARED'}
    return result,{'eligible_cohorts':len(result),'excluded_cohorts':rejected,'scope':'Reviewed source-declared cash registry; ledger authentication external'}

def attach(rows,path,day):
    index,receipt=registry(path,day); out=[]; matched=set(); count=0
    for row in rows:
        r=dict(row);r.update(cash_bets=None,cash_pnl=None,cash_pnl_per_bet=None,cash_coverage=None,cash_attribution_status='NO_VERIFIED_EXACT_SEGMENT')
        key=tuple(str(r.get(k) or '').strip() for k in KEYS)
        if key in index and r.get('period','').lower() in ('full game','full_game','game','fg'):
            r.update(index[key]);count+=1;matched.add(key)
        out.append(r)
    receipt.update(matched_model_rows=count,matched_cohorts=len(matched));return out,receipt
