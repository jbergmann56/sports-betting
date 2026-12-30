"""Conservative Day-0 market-level recovery using verified frozen V11 functions."""
import csv
import importlib.util
import json
import sys
from datetime import datetime
from zoneinfo import ZoneInfo
from collections import defaultdict
from pathlib import Path

MODEL = 'Day-0 Champion'


def read(path):
    from .v11_text import read_csv    # frozen V11 CSVs may be cp1252 (em dash 0x97)
    return read_csv(path)[1]


def load_frozen(root):
    """Caller must have already verified/staged the exact V11 archive."""
    root=Path(root)
    spec=importlib.util.spec_from_file_location('partial_frozen_day0',root/'models/FROZEN_day0_production.py')
    d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d)
    params=json.loads((root/'models/FROZEN_DAY0_SEGMENT_PARAMETERS.json').read_text())['coefficients']
    return d,params


def pair(d,params,rows,market,labels,segments):
    """The same pair normalization and segment functions as frozen score_games."""
    q=d.no_vig(*(r['american_odds'] for r in rows))
    rec=[d.evaluate_prob(r['american_odds'],market,side,seg,p,params)
         for r,side,seg,p in zip(rows,labels,segments,q)]
    d.enforce_pair(*rec)
    return rec


def recover_pairs(d,params,rows):
    """Return only mathematically supported Day-0 contracts; no imputed inputs."""
    groups=defaultdict(list)
    for r in rows:
        if r['model']==MODEL and r['scoring_status']=='BLOCKED_INCOMPLETE_GAME_MARKETS':
            groups[r['game']].append(r)
    out=[]
    for game,items in groups.items():
        a,h=game.split(' @ ')
        g={'game_id':'NHL:'+datetime.fromisoformat(items[0]['start_utc']).astimezone(ZoneInfo('America/Chicago')).date().isoformat()+':'+a+'@'+h,
           'start_utc':items[0]['start_utc'],'away':a,'home':h}
        by={m:[r for r in items if r['market']==m] for m in ('ML','PL','OU')}
        def complete(m):
            r=by[m]
            return len(r)==2 and all(x['american_odds'] is not None and (m=='ML' or x['line'] is not None) for x in r)
        def emit(m,recs,push=0):
            for r,z in zip(by[m],recs):
                c=d.make_contract({'ML':'NHL-ML-DAY0-V1-2026-10-25','PL':'NHL-PL-DAY0-V1-2026-10-25','OU':'NHL-OU-DAY0-V1-2026-10-25'}[m],
                    'CHAMPION',g,m,r['selection'],r['line'],r['american_odds'],z['no_vig_probability'],
                    z['coherent_conditional_p']*(1-push),push,'FROZEN_THROUGH_2025__COHERENCE_ROUTER_REV1__UNAPPROVED',z['raw_conditional_p'],'BetUS direct page')
                out.append((r,dict(r,role='CHAMPION',tier=c['tier'],internal_ev=c['model_ev'],p_win=c['model_p_win'],p_push=c['model_p_push'],full_kelly_diagnostic=c['full_kelly_diagnostic'],forecast_version=c['model'],scoring_status='FROZEN_CHAMPION_PARTIAL_MARKET_RESEARCH')))
        if complete('ML'):
            rr=by['ML']
            assert [r['selection'] for r in rr]==[a,h]
            ml=pair(d,params,rr,'ML',('away','home'),[d.ml_segment(r['american_odds']) for r in rr])
            emit('ML',ml)
            if complete('PL'):
                rr=by['PL'];strength=max(z['no_vig_probability'] for z in ml)
                pl=pair(d,params,rr,'PL',('away','home'),[d.pl_segment(r['line'],strength) for r in rr])
                for i in range(2):
                    if rr[i]['line']==-1.5 and pl[i]['coherent_conditional_p']>ml[i]['coherent_conditional_p']:
                        pl[i]['coherent_conditional_p']=ml[i]['coherent_conditional_p']
                        pl[1-i]['coherent_conditional_p']=1-ml[i]['coherent_conditional_p']
                emit('PL',pl)
        if complete('OU'):
            rr=by['OU'];assert [r['selection'] for r in rr]==['Over','Under']
            ou=pair(d,params,rr,'OU',('over','under'),[d.total_segment(s,r['line']) for s,r in zip(('over','under'),rr)])
            push=(ou[0]['p_push']+ou[1]['p_push'])/2 if float(rr[0]['line']).is_integer() else 0.0
            emit('OU',ou,push)
    return out


def enrich(recovered,scored):
    """Reuse the frozen scorer's historical segment aggregates and coverage dates."""
    scored=Path(scored)
    def index(name):
        p=scored/name
        return {(r['model'],r['tier'],r['market'],r['side']):r for r in read(p)} if p.exists() else {}
    actual=index('actual_segment_pnl.csv');paper=index('paper_segment_pnl.csv')
    ledger=read(scored/'paper_ledger.csv') if (scored/'paper_ledger.csv').exists() else []
    cash=read(scored/'actual_ledger.csv') if (scored/'actual_ledger.csv').exists() else []
    cutoff=max((r['Settled Chicago'][:10] for r in cash),default='No sample')
    def tier(t):return 'Lean' if t.startswith('Lean') else t
    for _,r in recovered:
        k=(r['model'],tier(r['tier']),r['market'],r['selection'] if r['market']=='OU' else 'All sides')
        aa,bb=actual.get(k,{}),paper.get(k,{})
        dates=[p['Date'] for p in ledger if (p['Model'],tier(p['Original Tier']),p['Market'],p['Selection'] if p['Market']=='OU' else 'All sides')==k]
        r.update(segment=' | '.join(k),actual_pnl_usd=aa.get('total_pnl'),actual_bets=aa.get('bets',0),actual_pnl_per_bet=aa.get('pnl_per_bet'),paper_pnl_units=bb.get('total_pnl'),paper_bets=bb.get('bets',0),paper_pnl_per_bet=bb.get('pnl_per_bet'),paper_coverage=f'{min(dates)} to {max(dates)}' if dates else 'No sample',actual_cutoff=cutoff)


def baseline(root,recovered,date,specs):
    """Run unchanged frozen exact-contract/pregame benchmark validator."""
    if not recovered or not specs:return
    sys.path.insert(0,str(Path(root)/'pipeline'))
    try:
        sp=importlib.util.spec_from_file_location('partial_frozen_external',Path(root)/'pipeline/external.py')
        ext=importlib.util.module_from_spec(sp);sp.loader.exec_module(ext)
        board={}
        for _,r in recovered:
            a,h=r['game'].split(' @ ');board[r['game']]=dict(away=a,home=h,start_utc=r['start_utc'])
        providers=set()
        for p in specs:
            spec=json.loads(Path(p).read_text());provider=spec['provider']
            if provider in providers:raise ValueError('duplicate provider')
            providers.add(provider)
            matches,_=ext.load_spec(spec,list(board.values()),date)
            field=ext.PROVIDERS[provider][1]+'_ev'
            for _,r in recovered:
                m=matches.get((r['game'],r['market'],r['selection'],r['line']))
                if m:
                    win,push=m['p_win'],m['p_push'];r[field]=win*ext.payout(r['american_odds'])-(1-win-push)
    finally:sys.path.pop(0)
