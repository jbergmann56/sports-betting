"""Enforce point-in-time integrity of future NFL QB/EPA/roster/weather features.

A validation gateway only: it neither creates nor estimates missing EPA, QB status
or injury data. Use verified externally recorded data with timestamps.
"""
from __future__ import annotations
from datetime import datetime, timezone
from dataclasses import dataclass
import math

ALLOWED={'offense_epa_rolling','defense_epa_rolling','qb_dropback_epa_rolling',
         'starting_qb_availability','injury_availability','forecast_temp','forecast_wind'}


def utc(s):
    d=datetime.fromisoformat(s.replace('Z','+00:00'))
    if d.tzinfo is None:raise ValueError('As-of timestamps must be timezone-aware UTC')
    return d.astimezone(timezone.utc)


def validate_feature(row):
    """Return a verified normalized row, or raise (never silently fill)."""
    required=['game_id','team','feature_name','value','provider','observed_at_utc',
              'source_event_end_utc','game_kickoff_utc','source_document_id','prior_games_count']
    absent=[k for k in required if row.get(k) in (None,'')]
    if absent:raise ValueError('Missing provenance / input fields: '+','.join(absent))
    if row['feature_name'] not in ALLOWED:raise ValueError('Unknown / unapproved feature')
    kickoff=utc(row['game_kickoff_utc']);seen=utc(row['observed_at_utc']);event_end=utc(row['source_event_end_utc'])
    if seen>=kickoff:raise ValueError('Feature observed at or after kickoff: POSTGAME LEAKAGE')
    if event_end>seen:raise ValueError('Feature includes future event/results')
    if event_end>=kickoff:raise ValueError('Feature uses same game')
    if not str(row['source_document_id']).strip():raise ValueError('Source document identity missing')
    val=float(row['value'])
    if not math.isfinite(val):raise ValueError('Invalid feature value')
    if row['feature_name'] in ('starting_qb_availability','injury_availability') and not 0<=val<=1:
        raise ValueError('Availability requires numeric probability 0..1')
    if int(row['prior_games_count'])<1:raise ValueError('Insufficient prior-game provenance')
    return {**row,'value':val,'observed_at_utc':seen.isoformat(),
            'source_event_end_utc':event_end.isoformat(),
            'game_kickoff_utc':kickoff.isoformat(),'asof_validated':True}
