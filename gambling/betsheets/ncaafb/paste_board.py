"""Strict pasted Bovada board intake; no invented quote IDs or timestamps."""
import argparse,csv,re
from datetime import date,datetime
from decimal import Decimal
from pathlib import Path
FIELDS='sport,date,tip,period,away,home,away_line,away_spread_odds,home_spread_odds,away_ml,home_ml,total,over_odds,under_odds,source,displayed_live_score'.split(',')
MISSING={'-','—','N/A','OFF','LOCKED'}
def odds(s):
    if s.upper() in MISSING:return ''
    if s.upper() in ('EVEN','EV'):return '100'
    if not re.fullmatch(r'[+-]?\d+',s) or abs(int(s))<100:raise ValueError('Invalid odds: '+s)
    return str(int(s))
def line(s):
    if s.upper() in MISSING:return ''
    if s.upper() in ('PK','PICK'):return '0'
    if not re.fullmatch(r'[+-]?\d+(?:\.\d+)?',s):raise ValueError('Invalid line: '+s)
    v=Decimal(s)
    if v*2!=(v*2).to_integral_value():raise ValueError('Unsupported line increment: '+s)
    return format(v.normalize(),'f')
def total_line(s,side):
    if s.upper() in MISSING:return ''
    m=re.fullmatch(side+r'\s*(.+)',s,re.I)
    if not m:raise ValueError('Expected '+side+' total: '+s)
    v=line(m[1]);return v
def parse(text,day):
    date.fromisoformat(day); tokens=[s.strip().replace('−','-') for s in text.splitlines() if s.strip()]; out=[];seen=set();tip='';period='Full game';live='';i=0
    while i<len(tokens):
        s=tokens[i];i+=1
        if s.lower() in {'spread','win','total','american odds','moneyline'}:continue
        if re.fullmatch(r'\d{1,2}/\d{1,2}/\d{4}',s):
            d=datetime.strptime(s,'%m/%d/%Y').date().isoformat()
            if d!=day:raise ValueError('Date mismatch: '+s)
            tip='';period='Full game';live='';continue
        if re.fullmatch(r'\d{1,2}:\d{2}\s*[AP]M',s,re.I):
            tip=day+' '+datetime.strptime(s.upper(),'%I:%M %p').strftime('%H:%M')+' CT';period='Full game';live='';continue
        if s.lower() in {'2h','2nd half','second half'}:period='2H';tip='';live='';continue
        if s.lower().startswith('score:'):
            if period!='2H' or not re.fullmatch(r'\d+-\d+',s[6:].strip()):raise ValueError('Invalid live score')
            live=s[6:].strip();continue
        if re.fullmatch(r'\+\s+\d+',s):continue
        # A board block has ten fixed market tokens, then away/home names.
        # Missing values require explicit placeholders, never shift columns.
        if i+11>len(tokens):raise ValueError('Incomplete game block at '+s)
        t=[s]+tokens[i:i+11];i+=11
        al,hl=line(t[0]),line(t[2]);ao,ho=odds(t[1]),odds(t[3]);am,hm=odds(t[4]),odds(t[5]);ot,ut=total_line(t[6],'o'),total_line(t[8],'u');oo,uo=odds(t[7]),odds(t[9]);away,home=t[10:12]
        if (al=='')!=(hl=='') or (al and Decimal(al)!=-Decimal(hl)):raise ValueError('Nonmirrored spread')
        if ot!=ut or (ot and Decimal(ot)<=0):raise ValueError('Nonmatching total')
        if (not al and (ao or ho)) or (not ot and (oo or uo)):raise ValueError('Price without line')
        if not all(re.search(r'[A-Za-z]',x) and x.upper() not in MISSING for x in (away,home)) or away==home:raise ValueError('Invalid team names')
        if period=='Full game' and not tip:raise ValueError('Missing scheduled tip; supply a Central time before the block')
        k=(day,tip,period,away,home)
        if k in seen:raise ValueError('Duplicate matchup block')
        seen.add(k);out.append(dict(zip(FIELDS,['NCAAFB',day,tip,period,away,home,al,ao,ho,am,hm,ot,oo,uo,'User-pasted Bovada slate',live])))
        # Do not carry a live score to another matchup.
        live=''
    if not out:raise ValueError('Empty board')
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--date',required=True);p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();rows=parse(a.input.read_text(),a.date)
    with a.output.open('x',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,FIELDS);w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
