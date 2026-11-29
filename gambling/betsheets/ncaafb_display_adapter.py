"""Translate frozen NCAAFB ledger rows without modifying scoring fields."""
from datetime import datetime
from zoneinfo import ZoneInfo
from .chat_display import numeric

MODELS = {
    'FROZEN-CONTINUOUS-v1-20261023': 'Challenger',
    'NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028': 'Champion',
    'NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119': 'Shadow V3',
    'EXISTING-W8PLUS-ML-UNCHANGED': 'Shared ML',
    'EXISTING-OU-RESEARCH-UNCHANGED': 'Shared PFPA',
}

def translate(row):
    tip = row.get('tip')
    timestamp = None
    if tip:
        if not tip.endswith(' CT'):
            raise ValueError('Expected CT ledger timestamp')
        timestamp = datetime.strptime(tip[:-3], '%Y-%m-%d %H:%M').replace(tzinfo=ZoneInfo('America/Chicago')).isoformat()
    market = row['market']
    selection = row['selection']
    line = numeric(row.get('line'))
    if market == 'Spread' and line is not None:
        selection += f' {line:+g}'
    elif market == 'Total' and line is not None:
        selection += f' {line:g}'
    # Retain identity and provenance; do not infer missing historical values.
    cash_verified = row.get('cash_attribution_status') == 'REVIEWED_EXACT_SEGMENT_SOURCE_DECLARED'
    return dict(row) | {
        'Time CT': timestamp, 'Bet': selection, 'Market': market,
        'Model': MODELS.get(row['model_version'], row['model_version']),
        'Tier': row['tier'], 'EV': numeric(row.get('ev')),
        'Full Kelly': numeric(row.get('full_kelly')),
        'Adj. Kelly': numeric(row.get('adjusted_kelly')),
        'Hist. P&L': numeric(row.get('cash_pnl')) if cash_verified else None,
        '$/Bet': numeric(row.get('cash_pnl_per_bet')) if cash_verified else None,
        'Paper P&L': None,
    }
