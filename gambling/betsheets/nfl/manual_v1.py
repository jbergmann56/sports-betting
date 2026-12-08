"""Normalize the Bovada text-board layout to V1 inputs, without capture claims."""
import csv
import hashlib
import json
import re
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo

TEAMS = dict(zip('ARI ATL BAL BUF CAR CHI CIN CLE DAL DEN DET GB HOU IND JAX KC LA LAC LV MIA MIN NE NO NYG NYJ PHI PIT SEA SF TB TEN WAS'.split(), 'Arizona Cardinals|Atlanta Falcons|Baltimore Ravens|Buffalo Bills|Carolina Panthers|Chicago Bears|Cincinnati Bengals|Cleveland Browns|Dallas Cowboys|Denver Broncos|Detroit Lions|Green Bay Packers|Houston Texans|Indianapolis Colts|Jacksonville Jaguars|Kansas City Chiefs|Los Angeles Rams|Los Angeles Chargers|Las Vegas Raiders|Miami Dolphins|Minnesota Vikings|New England Patriots|New Orleans Saints|New York Giants|New York Jets|Philadelphia Eagles|Pittsburgh Steelers|Seattle Seahawks|San Francisco 49ers|Tampa Bay Buccaneers|Tennessee Titans|Washington Commanders'.split('|')))
ALIASES = {v:k for k,v in TEAMS.items()}
FIELDS = 'game_key event_id matchup tip_ct bet market side line odds model bookmaker book_quote_utc quote_observed_utc quote_date_ct source_url day quote_timestamp_basis'.split()
CT, ET = ZoneInfo('America/Chicago'), ZoneInfo('America/New_York')
MISSING = {'--','—','N/A','SUSPENDED','NOT OFFERED'}


def read(path):
    with Path(path).open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))


def odds(token):
    if token.upper() in MISSING:return None
    if token.upper() in ('EVEN','EV'):return 100
    if not re.fullmatch(r'[+-]?\d+',token) or abs(int(token))<100:raise ValueError('Invalid American odds: '+token)
    return int(token)


def handicap(token,prefix=''):
    if token.upper() in MISSING:return None
    if prefix:
        if not token.lower().startswith(prefix+' '):raise ValueError('Expected '+prefix+' total: '+token)
        token=token[2:].strip()
    if not re.fullmatch(r'[+-]?\d+(?:\.\d+)?',token):raise ValueError('Invalid handicap: '+token)
    v=Decimal(token)
    if v*2!=int(v*2) or (prefix and v<=0):raise ValueError('Invalid half-point grid: '+token)
    return float(v)


def _week_from_key(game_key):
    parts=game_key.split('_')
    return int(parts[1]) if len(parts)>2 and parts[0].isdigit() and parts[1].isdigit() else None


def normalize(text,history,reference,season,slate_date):
    # slate_date applies only to the first game if its date/time is omitted.
    date=datetime.strptime(slate_date,'%Y-%m-%d').date()
    history=[r for r in history if int(r['season'])==season and r['game_type']=='REG']
    index={r['game_id']:r for r in history}; ref={r['game_id']:r for r in reference if r['game_id'].startswith(str(season)+'_')}
    if len(index)!=len(history) or len(ref)!=sum(r['game_id'].startswith(str(season)+'_') for r in reference):raise ValueError('Duplicate schedule identity')
    lines=[s.strip() for s in text.splitlines() if s.strip() and s.strip() not in ('Spread','Win','Total')]
    rows=[];seen=set();blocked={}; schedule_inferred=[]; unresolved_counts={}; i=0; day=date; tip=None
    while i<len(lines):
        if lines[i]=='Football - Super Bowl':
            if i!=len(lines)-1:raise ValueError('Unrecognized trailing futures content')
            break
        if re.fullmatch(r'\d{1,2}/\d{1,2}/\d{4}',lines[i]):
            day=datetime.strptime(lines[i],'%m/%d/%Y').date();i+=1
            if i==len(lines):raise ValueError('Missing time')
            tip=datetime.strptime(lines[i],'%I:%M %p').time();i+=1
        elif rows:raise ValueError('Missing game date/time')
        # Ten fixed price/line positions; require explicit placeholders when absent.
        if i+12>len(lines):raise ValueError('Truncated game block')
        tokens=lines[i:i+10]; a,h=lines[i+10:i+12];i+=12
        if a not in ALIASES or h not in ALIASES:raise ValueError('Unknown teams or ambiguous missing quote positions: '+a+' / '+h)
        a,h=ALIASES[a],ALIASES[h]
        if i<len(lines) and re.fullmatch(r'\+\s+\d+',lines[i]):i+=1 # extra markets count, not a price
        matches=[]
        for gid,r in index.items():
            if (r['away_team'],r['home_team'])!=(a,h):continue
            rr=ref.get(gid,{})
            if rr.get('kickoff_independently_verified','').lower()!='true':rr={}
            t=datetime.fromisoformat(rr.get('gameday',r['gameday'])+'T'+rr.get('gametime_et',r['gametime'])).replace(tzinfo=ET).astimezone(CT)
            if t.date()==day:matches.append((gid,t))
        reasons=[]
        if len(matches)==1 and (tip is None or tip==matches[0][1].time()):
            gid,t=matches[0]
            if gid in seen:raise ValueError('Duplicate game: '+gid)
            seen.add(gid)
            if tip is None:schedule_inferred.append(gid)
            schedule_status='RESOLVED'
            event_id=gid
            tip_ct=t.strftime('%Y-%m-%d %H:%M CT')
            schedule_row=index[gid]
            week=int(schedule_row['week'])
            if ref.get(gid,{}).get('kickoff_independently_verified','').lower()!='true':
                reasons.append('TARGET_KICKOFF_NOT_INDEPENDENTLY_VERIFIED')
        else:
            mismatch='SCHEDULE_KICKOFF_MISMATCH' if len(matches)==1 else 'MISSING_OR_AMBIGUOUS_SCHEDULE_MATCH'
            reasons.append(mismatch)
            unresolved_key=(str(day),a,h)
            unresolved_counts[unresolved_key]=unresolved_counts.get(unresolved_key,0)+1
            suffix=unresolved_counts[unresolved_key]
            gid=f'UNRESOLVED_{season}_{day:%Y%m%d}_{a}_{h}_{suffix:02d}'
            t=None
            schedule_status='UNRESOLVED'
            event_id=''
            tip_ct=''
            week=None
        pasted_tip=(f'{day.isoformat()} {tip.strftime("%I:%M %p")}' if tip is not None else '')
        sp1,sp2=handicap(tokens[0]),handicap(tokens[2]); tot1,tot2=handicap(tokens[6],'o'),handicap(tokens[8],'u')
        if sp1 is not None and sp2 is not None and sp1!=-sp2:raise ValueError('Nonmirrored spread: '+gid)
        if tot1 is not None and tot2 is not None and tot1!=tot2:raise ValueError('Mismatched totals: '+gid)
        specs=[('Spread','Away',a,sp1,odds(tokens[1])),('Spread','Home',h,sp2,odds(tokens[3])),('Moneyline','Away',a,None,odds(tokens[4])),('Moneyline','Home',h,None,odds(tokens[5])),('Total','Over','Over',tot1,odds(tokens[7])),('Total','Under','Under',tot2,odds(tokens[9]))]
        game=[]
        for m,s,sel,line,price in specs:
            valid=price is not None and (m=='Moneyline' or line is not None)
            if not valid:reasons.append('MISSING_MARKET_SIDE:'+m+':'+s)
            bet=sel+' ML' if m=='Moneyline' else sel+(f' {line:+g}' if m=='Spread' else f' {line:g}') if line is not None else sel
            game.append(dict(game_key=gid,event_id=event_id,matchup=a+' @ '+h,tip_ct=tip_ct,pasted_tip=pasted_tip,schedule_status=schedule_status,week=week,bet=bet,market=m,side=s,line=line,odds=price,model='CHAMPION',bookmaker='Bovada',book_quote_utc='',quote_observed_utc='',quote_date_ct='User pasted '+slate_date,source_url='',day=str(day),quote_timestamp_basis='USER_PASTE_NO_EXACT_BOOK_TIMESTAMP',quote_status='USER_PASTED' if valid else 'MISSING_MARKET_SIDE'))
            if not valid:reasons.append('MISSING_MARKET_SIDE:'+m+':'+s)
        if reasons:blocked[gid]=list(dict.fromkeys(reasons))
        for r in game:r.update(input_status='BLOCKED' if reasons else 'READY_FOR_RESEARCH_GATE',input_blockers=';'.join(reasons))
        rows.extend(game)
    if not rows:raise ValueError('Empty pasted board')
    report=dict(status='NORMALIZED_NOT_CERTIFIED',games=len({r['game_key'] for r in rows}),resolved_games=len(seen),unresolved_games=len(unresolved_counts),contracts=len(rows),ready_contracts=sum(r['input_status']=='READY_FOR_RESEARCH_GATE' for r in rows),blocked_games=blocked,kickoff_inferred_from_schedule=schedule_inferred,paste_sha256=hashlib.sha256(text.encode()).hexdigest(),production_authority=False,wagering_authorized=False)
    return rows,report


def export(text,history,reference,season,slate_date,output):
    rows,report=normalize(text,read(history),read(reference),season,slate_date)
    output=Path(output);output.mkdir(parents=True,exist_ok=False)
    def write(name,fields,data):
        with (output/name).open('x',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(data)
    write('all_contracts.csv',list(rows[0]),rows)
    for w in sorted({v for r in rows if (v:=_week_from_key(r['game_key'])) is not None}):
        write(f'week{w:02}_quotes.csv',FIELDS,[r for r in rows if _week_from_key(r['game_key'])==w and r['input_status']=='READY_FOR_RESEARCH_GATE'])
    (output/'normalization_report.json').write_text(json.dumps(report,indent=2)+'\n')
    return report

