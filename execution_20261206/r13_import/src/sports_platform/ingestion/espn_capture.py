"""Raw scoreboard capture and normalization. Source receipt does not certify completeness.
No final or schedule corrections are applied automatically. Team names/IDs are source-native.
"""
import argparse,hashlib,json,re
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen,Request
from ..contracts import utc

LEAGUES={'NBA':'basketball/nba','NCAABB':'basketball/mens-college-basketball','NFL':'football/nfl','NCAAFB':'football/college-football','NHL':'hockey/nhl'}

def normalize(raw,sport,observed_at,cutoff):
    sport=sport.upper();obs,cut=utc(observed_at),utc(cutoff)
    if sport not in LEAGUES or obs>cut:raise ValueError('Unsupported sport or source observed after cutoff')
    d=json.loads(raw);events=d['events'];out=[];seen=set();skipped={};digest=hashlib.sha256(raw).hexdigest()
    leagues=d.get('leagues',[])
    if not any(l.get('slug')==LEAGUES[sport].split('/')[-1] for l in leagues):raise ValueError('Scoreboard league mismatch')
    for e in events:
        eid=str(e['id']);start=utc(e['date'])
        if not eid or eid in seen:raise ValueError('Duplicate or blank source event')
        seen.add(eid);status=e['status']['type'];reason=None
        if not (status.get('completed') is True and status.get('state')=='post' and status.get('name')=='STATUS_FINAL'):reason='not_final'
        elif not start<obs:raise ValueError('Final observed before start')
        if reason:skipped[eid]=reason;continue
        if len(e['competitions'])!=1:raise ValueError('Ambiguous competition')
        c=e['competitions'][0];teams=c['competitors'];sides={t['homeAway']:t for t in teams}
        if len(teams)!=2 or set(sides)!={'away','home'}:raise ValueError('Ambiguous team sides')
        row=dict(sport=sport,provider='ESPN',event_id=eid,start_utc=start.isoformat(),observed_utc=obs.isoformat(),status='FINAL',source_sha256=digest)
        for side,t in sides.items():
            team=t['team'];score=str(t['score'])
            if not re.fullmatch(r'\d+',score) or not team.get('id') or not team.get('shortDisplayName'):raise ValueError('Missing final score or identity')
            row.update({side:team['shortDisplayName'],side+'_id':str(team['id']),side+'_points':int(score)})
        if row['away_id']==row['home_id'] or (row['away_points']==row['home_points'] and sport!='NFL'):raise ValueError('Invalid final identity or tie')
        if sport=='NHL':
            # Do not infer shootout or overtime from ambiguous textual results.
            detail=status.get('shortDetail','').upper().replace(' ','');period=e['status'].get('period')
            outcome='SO' if detail=='FINAL/SO' else 'OT' if detail=='FINAL/OT' else 'REG' if detail=='FINAL' and period==3 else None
            if outcome is None:skipped[eid]='unverified_reg_ot_so';continue
            row['outcome']=outcome
        out.append(row)
    return out,{'events':len(events),'final_rows':len(out),'skipped':skipped,'source_sha256':digest,'observed_at':obs.isoformat(),'scope':'raw provider-declared final records; no D1/FBS classification or source completeness assertion'}

def capture(sport,day,dest,timeout=10):
    sport=sport.upper();datetime.strptime(day,'%Y%m%d');dest=Path(dest)
    if sport not in LEAGUES or dest.exists():raise ValueError('Unsupported sport or output exists')
    params={'dates':day,'limit':1000}
    if sport=='NCAABB':params['groups']=50
    if sport=='NCAAFB':params['groups']=80
    url='https://site.api.espn.com/apis/site/v2/sports/'+LEAGUES[sport]+'/scoreboard?'+urlencode(params)
    with urlopen(Request(url,headers={'User-Agent':'SportsAnalyticsResearch/0.8.4','Accept':'application/json'}),timeout=timeout) as resp:
        raw=resp.read(30_000_001)
    if len(raw)>30_000_000:raise ValueError('Capture exceeds size bound')
    now=datetime.now(timezone.utc).isoformat();rows,receipt=normalize(raw,sport,now,now);receipt.update(url=url,date=day)
    dest.mkdir(parents=True,exist_ok=False);(dest/'raw.json').write_bytes(raw);(dest/'finals.json').write_text(json.dumps(rows,indent=2));(dest/'receipt.json').write_text(json.dumps(receipt,indent=2));return receipt

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--sport',required=True);p.add_argument('--day',required=True);p.add_argument('--output',required=True);p.add_argument('--timeout',type=int,default=10);a=p.parse_args();print(json.dumps(capture(a.sport,a.day,a.output,a.timeout),indent=2))
