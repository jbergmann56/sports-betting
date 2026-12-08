"""Validate reviewer-supplied verification evidence without fetching sources."""
import json
import re
from datetime import datetime
from urllib.parse import urlparse

ALIASES={'Central Florida':'UCF','Middle Tennessee State':'Middle Tennessee',
 'Sam Houston State':'Sam Houston','Appalachian State':'App State','UL Lafayette':'Louisiana',
 'Connecticut':'UConn','Southern Mississippi':'Southern Miss','San Jose State':'San José State',
 'Miami Florida':'Miami','Miami (FL)':'Miami','Hawaii':"Hawai'i",'ULM':'UL Monroe','FIU':'Florida International'}

def normalize(name):
    name=re.sub(r'\s*\(#\d+\)','',name).strip()
    return ALIASES.get(name,name)

def load_verification_ledger(path,frozen,settled,require_complete=False):
    """Return primary records and explicit states; omitted rows remain missing.

    The status reflects supplied source review, not automatic authentication
    of the source URL. No caller-provided aggregate count is trusted.
    """
    states={gid:'MISSING_VERIFICATION_ROW' for gid in frozen}
    primary={}
    if path is not None:
        doc=json.loads(path.read_text())
        if not isinstance(doc,dict) or not isinstance(doc.get('rows'),list):
            raise ValueError('INVALID_VERIFICATION_LEDGER')
        seen=set()
        for row in doc['rows']:
            if not isinstance(row,dict):raise ValueError('INVALID_VERIFICATION_ROW')
            gid=row.get('game_id')
            if not isinstance(gid,str) or not gid or gid in seen:
                raise ValueError('DUPLICATE_OR_INVALID_VERIFICATION_ID')
            seen.add(gid)
            if gid not in frozen:raise ValueError('OUTSIDE_VERIFICATION_COHORT')
            status=row.get('status')
            if status not in {'PRIMARY_VERIFIED','SECONDARY_ONLY','UNVERIFIED'}:
                raise ValueError('INVALID_VERIFICATION_STATUS')
            states[gid]=status
            if status!='PRIMARY_VERIFIED':continue
            f,z=frozen[gid],settled[gid]
            matchup=row.get('matchup')
            if not isinstance(matchup,str):raise ValueError('VERIFICATION_IDENTITY_CONFLICT')
            sides=matchup.split(' @ ')
            if len(sides)!=2 or list(map(normalize,sides))!=[normalize(f[k]) for k in ['Away','Home']]:
                raise ValueError('VERIFICATION_IDENTITY_CONFLICT')
            if row.get('game_date')!=datetime.fromisoformat(f['KickoffCT']).date().isoformat():
                raise ValueError('VERIFICATION_DATE_CONFLICT')
            scores=(row.get('away_final'),row.get('home_final'))
            if any(type(s) is not int or not 0<=s<=150 for s in scores) or scores[0]==scores[1]:
                raise ValueError('INVALID_VERIFICATION_SCORE')
            if scores!=(int(z['AwayFinal']),int(z['HomeFinal'])):
                raise ValueError('VERIFICATION_SCORE_CONFLICT')
            url=row.get('source_url')
            u=urlparse(url) if isinstance(url,str) else None
            if not u or u.scheme!='https' or not u.hostname or u.username or u.password:
                raise ValueError('MISSING_OR_INVALID_VERIFICATION_SOURCE')
            primary[gid]=row
    if require_complete and len(primary)!=len(frozen):
        raise ValueError('INCOMPLETE_PRIMARY_VERIFICATION')
    return primary,states
