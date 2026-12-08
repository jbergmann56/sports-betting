"""Source-declared point-in-time SP+ comparison; never modifies internal model scores."""
from collections import Counter
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
import hashlib
from score_all import read,number,valid_odds
from sports_platform.analytics import expected_value
from sports_platform.contracts import utc

BASE='NCAAFB-SPPLUS-PUBLISHED-BASELINE-V1-20261117'
FIELDS=('baseline_id','baseline_forecast_id','baseline_probability','baseline_ev','baseline_point_edge','baseline_status','baseline_source_url','baseline_observed_utc')

def attach(rows,board,path,week,source_dir=None):
    index={}; hashes=set(); counts=Counter()
    if path:
        for f in read(path):
            if f['baseline_id']!=BASE:raise ValueError('Unknown SP+ release')
            if int(f['week'])!=week:continue
            p=number(f['home_win_probability']); k=utc(f['kickoff_utc']); obs=utc(f['observed_at_utc'])
            if p is None or not 0<=p<=1:raise ValueError('Invalid SP+ probability')
            sha=f['source_sha256']; src=Path(source_dir or Path(path).parent/'sources')
            if sha not in hashes:
                if not any(hashlib.sha256(x.read_bytes()).hexdigest()==sha for x in src.glob('*.xlsx')):raise ValueError('SP+ source workbook checksum not verified')
                hashes.add(sha)
            key=(f['away']+' @ '+f['home'],k)
            if key in index:raise ValueError('Ambiguous SP+ forecast identity')
            index[key]=(f,p,obs)
    quotes={}
    for q in board:
        key=(q['away']+' @ '+q['home'],q.get('tip',''),q.get('period') or 'Full Game')
        if key in quotes:raise ValueError('Duplicate board matchup/time/period')
        quotes[key]=q
    out=[]
    for row in rows:
        r=dict(row);r.update(dict.fromkeys(FIELDS));r['baseline_id']=BASE
        status='NO_FORECAST_MATCH'; tip=r.get('tip','');period=r['period']; q=quotes.get((r['matchup'],tip,period),{})
        if period.lower() not in ('full game','full_game','game','fg'):status='UNSUPPORTED_PERIOD'
        elif not tip:status='MISSING_KICKOFF'
        else:
            kick=datetime.strptime(tip,'%Y-%m-%d %H:%M CT').replace(tzinfo=ZoneInfo('America/Chicago'))
            match=index.get((r['matchup'],kick))
            if match:
                f,p,obs=match;r.update(baseline_forecast_id=f['forecast_id'],baseline_source_url=f['source_url'],baseline_observed_utc=f['observed_at_utc'])
                qt=q.get('quote_observed_utc')
                if f['timing_status']!='OBSERVED_PREGAME' or f['pregame_observed']!='1' or obs>=kick:status='FORECAST_TIMING_UNVERIFIED'
                elif not qt or not obs<=utc(qt)<kick:status='QUOTE_TIMING_UNVERIFIED'
                elif r['market']=='Moneyline':
                    o=number(r.get('odds')); side=r['side']
                    if not valid_odds(o) or side not in ('Home','Away'):status='INVALID_PRICE_OR_SIDE'
                    else:
                        prob=p if side=='Home' else 1-p;r.update(baseline_probability=prob,baseline_ev=expected_value(prob,0,o));status='PAIRED_SOURCE_DECLARED_ML'
                elif r['market'] in ('Spread','Total'):
                    l=number(r.get('line')); side=r['side']; v=number(f['home_margin'] if r['market']=='Spread' else f['projected_total'])
                    if l is not None and v is not None and side in ('Home','Away','Over','Under'):
                        r['baseline_point_edge']=(v if side=='Home' else -v)+l if r['market']=='Spread' else (v-l if side=='Over' else l-v)
                    status='POINT_EDGE_ONLY_NO_CALIBRATED_PROBABILITY'
        r['baseline_status']=status;counts[status]+=1;out.append(r)
    return out,{'week_forecasts':len(index),'source_workbooks_verified':len(hashes),'row_status_counts':dict(counts),'scope':'Exact team names and kickoff; source-declared timestamps, not independently authenticated; comparison only'}
