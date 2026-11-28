"""Convert the project's normalized intake workbook to reusable board CSV without guessing odds."""
import argparse,re
from collections import OrderedDict
from pathlib import Path
from artifact_tool import Blob,SpreadsheetFile
from score_all import write

def convert(path):
    w=SpreadsheetFile.import_xlsx(Blob.load(str(path)));s=w.worksheets.get_item('All Contracts')
    raw=s.get_used_range().values; header=raw[0];groups=OrderedDict()
    for values in raw[1:]:
        r=dict(zip(header,values)); day=r['Date'];matchup=r['Matchup'];period=r['Period'];time=r['Kickoff CT (assumed)']
        if not day or not matchup:continue
        away,home=matchup.split(' vs ',1); norm=lambda s:re.sub(r'\s*\(#\d+\)','',s).strip(); key=(day,time,matchup,period)
        q=groups.setdefault(key,dict(sport='NCAAFB',date=day,tip=f'{day} {time} CT' if time else '',period=period,away=norm(away),home=norm(home),away_line=None,away_spread_odds=None,home_spread_odds=None,away_ml=None,home_ml=None,total=None,over_odds=None,under_odds=None,source=r['Source'],displayed_live_score=r['Displayed live score']))
        selection=norm(r['Selection']);market=r['Market'];line=r['Line'];odds=r['American odds']
        if market in ('Spread','Moneyline'):
            if selection not in (q['away'],q['home']):raise ValueError('Unknown selection: '+selection)
            side='away' if selection==q['away'] else 'home'
            if market=='Spread':
                q[side+'_spread_odds']=odds
                if side=='away':q['away_line']=line
                elif line is not None and q['away_line'] is not None and line!=-q['away_line']:raise ValueError('Non-opposite spread')
            else:q[side+'_ml']=odds
        elif market=='Total':
            if selection not in ('Over','Under'):raise ValueError('Unknown total selection')
            if q['total'] is not None and q['total']!=line:raise ValueError('Nonmatching total')
            q['total']=line;q[selection.lower()+'_odds']=odds
        else:raise ValueError('Unknown market: '+market)
    return list(groups.values())
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--input',required=True,type=Path);a.add_argument('--output',required=True,type=Path);p=a.parse_args();write(p.output,convert(p.input))
