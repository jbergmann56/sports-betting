"""Convert reviewed NFL reference records into importer schedule evidence."""
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from .nfelo_guard import checked_csv
from .nfelo_import import identity

ET = ZoneInfo('America/New_York')


def transform(path, digest, *, season):
    rows = []
    seen = set()
    for r in checked_csv(path, digest):
        k = identity(r['game_id'])
        if k[0] != season:
            continue
        if k in seen:
            raise ValueError('DUPLICATE_REFERENCE_IDENTITY')
        seen.add(k)
        if k[1] != int(r['week']):
            raise ValueError('REFERENCE_WEEK_MISMATCH')
        if r['kickoff_independently_verified'] != 'True' or not r.get('source_url'):
            raise ValueError('UNVERIFIED_SCHEDULE_REFERENCE')
        local = datetime.strptime(r['gameday']+' '+r['gametime_et'], '%Y-%m-%d %H:%M')
        t = local.replace(tzinfo=ET)
        if t.utcoffset() != local.replace(tzinfo=ET, fold=1).utcoffset():
            raise ValueError('AMBIGUOUS_OR_NONEXISTENT_KICKOFF')
        rows.append(dict(game_key=r['game_id'], start_utc=t.astimezone(timezone.utc).isoformat(),
                         home_score=r['home_score'], away_score=r['away_score'],
                         kickoff_basis='VERIFIED_SCHEDULED_NOT_ACTUAL',
                         schedule_source_url=r['source_url'], reference_sha256=digest))
    return rows
