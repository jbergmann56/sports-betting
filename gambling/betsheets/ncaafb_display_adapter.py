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


def paper_reference(row):
    """Week 12 settled research reference, never exact postseason cash evidence."""
    ev = numeric(row.get('ev'))
    date = row.get('date') or ''
    if row.get('market') != 'Spread' or ev is None or ev <= 0 or date <= '2026-11-21':
        return {}
    version = row.get('model_version')
    if version == 'FROZEN-CONTINUOUS-v1-20261023' and row.get('tier') == 'B provisional':
        bets, pnl, cohort = 2, -0.1304347826086957, 'B provisional'
    elif version == 'NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119':
        bets, pnl, cohort = 10, 3.3577807056067925, 'Positive EV'
    else:
        return {}
    return {'Paper P&L': pnl, 'paper_reference_bets': bets,
            'paper_reference_cohort': cohort, 'paper_reference_units': 'flat stake units',
            'paper_reference_first': '2026-11-20', 'paper_reference_last': '2026-11-21',
            'paper_reference_source': 'R13 evidence/paper_forward_segments.csv',
            'paper_reference_coverage': 'Regular-season historical reference; not exact postseason segment; repeated cohort not additive'}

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
    cash_verified = row.get('cash_attribution_status') in ('REVIEWED_EXACT_SEGMENT_SOURCE_DECLARED', 'VERIFIED_PREBET_LINK_WINDOWS')
    conditional = numeric(row.get('conditional_ev')) is not None
    ev = numeric(row.get('ev'))
    full_kelly = numeric(row.get('full_kelly'))
    adjusted_kelly = numeric(row.get('adjusted_kelly'))
    ev_null_reason = row.get('ev_null_reason')
    full_kelly_null_reason = row.get('full_kelly_null_reason')
    adjusted_kelly_null_reason = row.get('adjusted_kelly_null_reason')
    segment = row.get('segment') or None
    segment_null_reason = row.get('segment_null_reason')
    row_reason = row.get('status_reason') or row.get('status') or 'NOT_SUPPLIED_BY_RELEASE'
    if ev is None and not ev_null_reason:
        ev_null_reason = row_reason
    if full_kelly is None and not full_kelly_null_reason:
        full_kelly_null_reason = row_reason
    if adjusted_kelly is None and not adjusted_kelly_null_reason:
        adjusted_kelly_null_reason = 'NOT_SUPPLIED_BY_RELEASE'
    if segment is None and not segment_null_reason:
        segment_null_reason = row_reason
    full_kelly_basis = ('CONDITIONAL_SINGLE_BET_DIAGNOSTIC' if conditional
                        else 'SINGLE_BET_UNCONDITIONAL' if numeric(row.get('full_kelly')) is not None
                        else None)
    return dict(row) | {
        'Time CT': timestamp, 'Bet': selection, 'Market': market,
        'Model': MODELS.get(row['model_version'], row['model_version']),
        'Tier': row['tier'], 'EV': ev,
        'Full Kelly': full_kelly,
        'Adj. Kelly': adjusted_kelly,
        'ev_null_reason': ev_null_reason,
        'full_kelly_null_reason': full_kelly_null_reason,
        'adjusted_kelly_null_reason': adjusted_kelly_null_reason,
        'segment_null_reason': segment_null_reason,
        'full_kelly_basis': full_kelly_basis,
        'Hist. P&L': numeric(row.get('cash_pnl')) if cash_verified else None,
        '$/Bet': numeric(row.get('cash_pnl_per_bet')) if cash_verified else None,
        'Paper P&L': None,
    } | paper_reference(row)

