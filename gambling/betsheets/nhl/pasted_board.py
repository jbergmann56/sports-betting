"""Strict Bovada copied main-line board parser; saved-input research only."""
import argparse, datetime as dt, hashlib, json, re
from pathlib import Path
from zoneinfo import ZoneInfo

CT = ZoneInfo('America/Chicago')
TEAMS = dict(zip('Anaheim Ducks|Boston Bruins|Buffalo Sabres|Calgary Flames|Carolina Hurricanes|Chicago Blackhawks|Colorado Avalanche|Columbus Blue Jackets|Dallas Stars|Detroit Red Wings|Edmonton Oilers|Florida Panthers|Los Angeles Kings|Minnesota Wild|Montreal Canadiens|Nashville Predators|New Jersey Devils|New York Islanders|New York Rangers|Ottawa Senators|Philadelphia Flyers|Pittsburgh Penguins|San Jose Sharks|Seattle Kraken|St. Louis Blues|Tampa Bay Lightning|Toronto Maple Leafs|Utah Mammoth|Vancouver Canucks|Vegas Golden Knights|Washington Capitals|Winnipeg Jets'.split('|'), 'ANA BOS BUF CGY CAR CHI COL CBJ DAL DET EDM FLA LAK MIN MTL NSH NJD NYI NYR OTT PHI PIT SJS SEA STL TBL TOR UTA VAN VGK WSH WPG'.split()))
SOURCE = 'User-pasted Bovada main lines; schedule matched; quote timestamp unknown; research only'

def sha(b): return hashlib.sha256(b).hexdigest()
def price(s):
    if s.upper() == 'EVEN': return 100
    if not re.fullmatch(r'[+-]\d+', s) or abs(int(s)) < 100: raise ValueError('invalid American price: '+s)
    return int(s)
def line(s, signed=False):
    if not re.fullmatch(r'[+-]\d+(?:\.5|\.0)?' if signed else r'\d+(?:\.5|\.0)?', s): raise ValueError('invalid line: '+s)
    return float(s)
def total(s, side):
    m=re.fullmatch(side+r'\s+(\d+(?:\.5|\.0)?)',s,re.I)
    if not m or line(m[1]) <= 0: raise ValueError('invalid total: '+s)
    return line(m[1])
def iso(t): return t.astimezone(dt.timezone.utc).isoformat().replace('+00:00','Z')
def split_gs_header(x, day):
    title='NHL Grand Salami - '+day.strftime('%m/%d/%y')+' - All games must go official time'
    # Exact supported layouts: full six sides or omitted spread pair.
    for n in (17,13):
        if len(x)>=n and x[n-1]==title:
            return x[:n],x[n:]
    raise ValueError('Grand Salami date, rule or layout mismatch')

def parse_gs_header(x, day):
    title='NHL Grand Salami - '+day.strftime('%m/%d/%y')+' - All games must go official time'
    if len(x) not in (13,17) or x[0] not in ('Spread','iSpread') or x[-1]!=title:
        raise ValueError('unknown Grand Salami layout')
    offset=4 if len(x)==17 else 0
    if x[1+offset]!='Win' or x[4+offset]!='Total' or x[9+offset:11+offset]!=['Away Goals','Home Goals'] or not re.fullmatch(r'\+\s*\d+',x[11+offset]):
        raise ValueError('unknown Grand Salami layout')
    contracts=[]
    if offset:
        a,h=line(x[1],True),line(x[3],True)
        if a!=-h: raise ValueError('unpaired GS spread')
        contracts.extend([dict(market='GS Spread',selection=s,line=l,american_odds=price(p)) for s,l,p in [('Away Goals',a,x[2]),('Home Goals',h,x[4])]])
    o,u=total(x[5+offset],'o'),total(x[7+offset],'u')
    if o!=u: raise ValueError('unpaired GS totals')
    contracts.extend(dict(market=m,selection=s,line=l,american_odds=price(p)) for m,s,l,p in [('GS ML','Away Goals',None,x[2+offset]),('GS ML','Home Goals',None,x[3+offset]),('GS Total','Over',o,x[6+offset]),('GS Total','Under',u,x[8+offset])])
    return contracts

def parse(raw, date, schedule, tolerance=15):
    if not 0<=tolerance<=15: raise ValueError('tolerance must be 0–15 minutes')
    day=dt.date.fromisoformat(date)
    if schedule['date_ct']!=date or schedule['full_slate_attested'] is not True or not schedule.get('source'): raise ValueError('schedule provenance/full-slate attestation required')
    scheduled={}
    for g in schedule['games']:
        key=(g['away'],g['home']); t=dt.datetime.fromisoformat(g['start_utc'].replace('Z','+00:00'))
        if key in scheduled or t.tzinfo is None or t.astimezone(CT).date()!=day or g['state']!='PRE': raise ValueError('invalid or non-pregame schedule')
        scheduled[key]=t
    x=[s.strip() for s in raw.decode('utf-8-sig').splitlines() if s.strip()]
    if x and x[-1]=='American Odds': x.pop()
    gs=None
    if x and x[0] in ('Spread','iSpread'):
        header,x=split_gs_header(x,day)
        gs=parse_gs_header(header,day)
    if not x or len(x)%15: raise ValueError('partial or unsupported game block')
    board=[]; seen=set()
    for i in range(0,len(x),15):
        d,t,al,ap,hl,hp,am,hm,ol,op,ul,up,an,hn,extras=x[i:i+15]
        if dt.datetime.strptime(d,'%m/%d/%Y').date()!=day or not re.fullmatch(r'\+\s*\d+',extras): raise ValueError('invalid date or market count')
        key=(TEAMS[an],TEAMS[hn]); a,h=key
        if key in seen or key not in scheduled: raise ValueError('duplicate or unmatched game: '+str(key))
        seen.add(key); book=dt.datetime.combine(day,dt.datetime.strptime(t,'%I:%M %p').time(),CT); official=scheduled[key]
        if abs((book-official).total_seconds())>tolerance*60: raise ValueError('start time mismatch: '+str(key))
        start=min(book,official); pl,plh=line(al,True),line(hl,True); o,u=total(ol,'o'),total(ul,'u')
        if abs(pl)!=1.5 or pl!=-plh or o!=u: raise ValueError('unpaired or unsupported main lines')
        game_id=f'NHL:{date}:{a}@{h}'
        board.append(dict(game_id=game_id,event_id=game_id,away=a,home=h,source=SOURCE,start_utc=iso(start),book_start_utc=iso(book),schedule_start_utc=iso(official),book_display_time=t,book_display_timezone='America/Chicago',book_time_basis='EXPLICIT_CT_PASTE',start_time_reconciliation='EARLIER_OF_BOOK_AND_SCHEDULE',event_last_modified_utc=None,quote_last_modified_utc=None,quote_away=dict(ml_price=price(am),pl_line=pl,pl_price=price(ap),total_line=o,total_price=price(op),total_side='O'),quote_home=dict(ml_price=price(hm),pl_line=plh,pl_price=price(hp),total_line=u,total_price=price(up),total_side='U')))
    if seen!=set(scheduled): raise ValueError('pasted board does not cover full attested schedule')
    board.sort(key=lambda g:(g['start_utc'],g['game_id']))
    spec=dict(date=date,source=SOURCE,quote_status='USER_PASTED_UNAUTHENTICATED',all_games_official_required=True,full_slate_confirmed=True,game_ids=[g['game_id'] for g in board],contracts=gs) if gs else None
    return board,spec

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--date',required=True);p.add_argument('--paste',type=Path,required=True);p.add_argument('--schedule',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--tolerance',type=int,default=15);a=p.parse_args()
    raw=a.paste.read_bytes(); sch=a.schedule.read_bytes(); board,gs=parse(raw,a.date,json.loads(sch),a.tolerance)
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'raw.txt').write_bytes(raw);(a.output/'schedule.json').write_bytes(sch)
    (a.output/'board.json').write_text(json.dumps(board,indent=2))
    if gs:(a.output/'gs.json').write_text(json.dumps(gs,indent=2))
    receipt=dict(date=a.date,raw_sha256=sha(raw),schedule_sha256=sha(sch),board_sha256=sha((a.output/'board.json').read_bytes()),gs_sha256=sha((a.output/'gs.json').read_bytes()) if gs else None,games=len(board),quoted_sides=6*len(board)+(len(gs['contracts']) if gs else 0),quote_status='USER_PASTED_UNAUTHENTICATED',schedule_source=json.loads(sch)['source'],live_certified=False)
    (a.output/'paste_receipt.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt,indent=2))
if __name__=='__main__':main()
