"""Parse pasted Bovada NCAABB boards without requesting sportsbook data."""
import re
from datetime import datetime
from decimal import Decimal

LINK = re.compile(r'\[([^\]]+)\]\(https?://[^)]+\)')
TIP = re.compile(r'(\d{1,2}/\d{1,2}/\d{4})\s*(\d{1,2}:\d{2}\s*[AP]M)', re.I)
ODDS = re.compile(r'(?:[+-]\d+|EVEN)', re.I)
TOTAL = re.compile(r'([ou])\s*(\d+(?:\.\d+)?)', re.I)
SPREAD = re.compile(r'[+-]?\d+(?:\.\d+)?')

def odds(s):
    if not ODDS.fullmatch(s): raise ValueError(f'Invalid odds: {s}')
    n = 100 if s.upper() == 'EVEN' else int(s)
    if abs(n)<100: raise ValueError(f'Invalid American odds: {s}')
    return n

def parse(text):
    tokens=[]
    for raw in text.splitlines():
        s=LINK.sub(r'\1',raw).strip().lstrip('#').strip().replace('-','-')
        if not s or s.lower() in {'spread','win','total','american odds'} or re.fullmatch(r'\+\s+\d+',s): continue
        tokens.append(s)
    out=[]; i=0; tip=None
    while i<len(tokens):
        if t:=TIP.fullmatch(tokens[i]):
            tip=datetime.strptime(' '.join(t.groups()),'%m/%d/%Y %I:%M %p');i+=1
        elif re.fullmatch(r'\d{1,2}/\d{1,2}/\d{4}',tokens[i]):
            tip=datetime.strptime(tokens[i]+' '+tokens[i+1],'%m/%d/%Y %I:%M %p');i+=2
        try:
            a,ao,h,ho=tokens[i:i+4]; i+=4
            if not SPREAD.fullmatch(a) or not SPREAD.fullmatch(h) or Decimal(a)+Decimal(h)!=0: raise ValueError('non-mirrored spreads')
            ao,ho=odds(ao),odds(ho); am=hm=None
            if not TOTAL.fullmatch(tokens[i]): am,hm=odds(tokens[i]),odds(tokens[i+1]);i+=2
            over,oo,under,uo=tokens[i:i+4];i+=4
            o,u=TOTAL.fullmatch(over),TOTAL.fullmatch(under)
            if not o or not u or o[1].lower()!='o' or u[1].lower()!='u' or Decimal(o[2])!=Decimal(u[2]): raise ValueError('invalid total pair')
            away,home=tokens[i:i+2];i+=2
            if any(not re.search('[A-Za-z]',x) or TIP.fullmatch(x) or ODDS.fullmatch(x) or TOTAL.fullmatch(x) for x in (away,home)): raise ValueError('invalid team names')
            out.append(dict(away_team=away,home_team=home,tip_local=tip.isoformat() if tip else None,away_spread=float(a),home_spread=float(h),spread_away_odds=ao,spread_home_odds=ho,away_moneyline=am,home_moneyline=hm,total_line=float(o[2]),over_odds=odds(oo),under_odds=odds(uo)))
            tip=None
        except (IndexError,ValueError,ArithmeticError) as e: raise ValueError(f'Invalid block {len(out)+1} near token {i}: {e}') from e
    keys=[(r['away_team'],r['home_team'],r['tip_local']) for r in out]
    if len(keys)!=len(set(keys)): raise ValueError('Duplicate matchup block')
    if not out:
        raise ValueError('No complete matchup blocks found')
    return out
