"""Export provisional NFL replay ledger without changing any model value."""
import csv
from pathlib import Path

HEADERS = ['Tip CT','Bet','Tier','Champ EV','Chall EV','nfelo EV','Full Kelly','Adj. Kelly','Segment','Cash bets','Cash P&L','P&L/bet','Signal model']

def number(value):
    return None if value in (None, '') else float(value)

def compact(rows):
    groups = {}
    for r in rows:
        key = tuple(r[k] for k in ('tip_ct','event_id','market','bet','odds'))
        group = groups.setdefault(key, {})
        if r['role'] in group:
            raise ValueError('Duplicate model-contract record')
        group[r['role']] = r
    output = []
    for key, group in sorted(groups.items()):
        if set(group) != {'CHAMPION','CHALLENGER'}:
            raise ValueError('Missing model-contract record')
        c, h = group['CHAMPION'], group['CHALLENGER']
        ce, he = number(c['proxy_ev']), number(h['proxy_ev'])
        for r in (c,h):
            ev = number(r['proxy_ev'])
            if ev is not None and ev > 0:
                output.append([key[0],f'{key[3]} ({key[4]})',r['tier'],ce,he,number(r.get('nfelo_ev')),number(r.get('proxy_full_kelly')),number(r.get('adjusted_kelly')),r.get('segment'),number(r.get('cash_bets')),number(r.get('cash_pnl')),number(r.get('cash_pnl_per_bet')),r['role']])
    return groups, output

def export(ledger, output):
    try:
        from artifact_tool import Workbook, SpreadsheetFile
    except ModuleNotFoundError:
        from artifact_tool_v2 import Workbook, SpreadsheetFile
    output = Path(output)
    with open(ledger, newline='') as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError('Empty ledger')
    groups, positive = compact(rows)
    wb = Workbook.create()
    def sheet(name, headers, data, pct=()):
        s = wb.worksheets.add(name)
        s.get_range_by_indexes(0,0,len(data)+1,len(headers)).values = [headers]+data
        s.get_range_by_indexes(0,0,1,len(headers)).format = {'fill':'#17365D','font':{'bold':True,'color':'#FFFFFF'},'wrap_text':True,'row_height':32}
        for i,k in enumerate(headers):
            s.get_range_by_indexes(0,i,len(data)+1,1).format.column_width = 30 if k in ('status','authorization','feature_scope','Segment','Tip CT','Field','Value') else 18
            if k in pct and data:
                s.get_range_by_indexes(1,i,len(data),1).set_number_format('0.00%')
        s.freeze_panes.freeze_rows(1)
    sheet('Read me',['Field','Value'],[['Status','PROVISIONAL_NOT_CERTIFIED'],['Contracts',len(groups)],['Model rows',len(rows)],['Positive proxy rows',len(positive)],['EV basis','Research push proxy; not production'],['Missing inputs','Blank means unavailable; no probability inferred']])
    sheet('Positive provisional',HEADERS,positive,('Champ EV','Chall EV','nfelo EV','Full Kelly','Adj. Kelly'))
    fields=list(rows[0]); pct={'conditional_p','p_push','p_win','p_loss','conditional_ev','ev','full_kelly','adjusted_kelly','nfelo_ev','proxy_ev','proxy_full_kelly','research_push_proxy'}
    numeric=pct|{'line','odds','cash_bets','cash_pnl','cash_pnl_per_bet','paper_bets','paper_pnl','paper_pnl_per_bet'}
    sheet('All model records',fields,[[number(r[k]) if k in numeric else r[k] or None for k in fields] for r in rows],pct)
    SpreadsheetFile.export_xlsx(wb).save(str(output/'betsheet.xlsx'))
    def fmt(v,i):
        if v is None or v=='': return '—'
        if i in (3,4,5,6,7): return f'{v:.2%}'
        return str(v).replace('|','\\|')
    lines=['# Provisional NFL replay — not certified','', '| '+' | '.join(HEADERS)+' |','| '+' | '.join(['---']*len(HEADERS))+' |']
    lines += ['| '+' | '.join(fmt(v,i) for i,v in enumerate(r))+' |' for r in positive]
    (output/'betsheet.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    return len(groups),len(rows),len(positive)
