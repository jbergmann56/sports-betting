"""Opt-in lossless consolidated export of shared sheets, including NFL evidence.

Requires artifact_tool for Excel rendering; CSV and projections are stdlib-only.
This is a presentation layer, not a scorer or authorization mechanism.
"""
from __future__ import annotations
import csv
import hashlib
import json
import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path


def read_sheet(path):
    with Path(path).open(newline='', encoding='utf-8') as f:
        reader=csv.DictReader(f)
        if not reader.fieldnames or len(reader.fieldnames)!=len(set(reader.fieldnames)):
            raise ValueError('Missing or duplicate headers')
        rows=list(reader)
        if any(None in r or None in r.values() for r in rows):
            raise ValueError('Malformed CSV row')
        return reader.fieldnames,rows


def key(r):
    return r['sport'],r['quote_id'],r['model_release_id']


def positive(r):
    return r.get('model_status') in ('SCORED','CONDITIONAL_SCORED') and bool(r.get('ev')) and float(r['ev'])>0


def project(inputs):
    columns=[];rows=[];sources=[];modes=set()
    for p in map(Path,inputs):
        fields, data=read_sheet(p)
        required={'sport','event_id','quote_id','model_release_id','recorded_role','start_time_utc','market','side','model_status','status','ev'}
        if not required<=set(fields):raise ValueError('Missing shared columns')
        mode='AUDIT_ONLY' if p.name=='blocked_sheet.csv' else 'SHARED_REPLAY'
        if mode=='AUDIT_ONLY' and any(r['model_status']!='BLOCKED' or r['ev'] for r in data):raise ValueError('Audit contains scoring')
        modes.add(mode)
        columns.extend(c for c in fields if c not in columns)
        rows.extend(data)
        sources.append(dict(file=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),rows=len(data),mode=mode))
    if not rows or len(modes)!=1:raise ValueError('Empty or mixed audit/scoring export')
    if len({key(r) for r in rows})!=len(rows):raise ValueError('Duplicate quote/release identity')
    rows.sort(key=lambda r:(datetime.fromisoformat(r['start_time_utc'].replace('Z','+00:00')),r['sport'],r['event_id'],r['market'],r['side'],r['recorded_role'],r['model_release_id']))
    groups=defaultdict(list)
    for r in rows:groups[(r['sport'],r['quote_id'])].append(r)
    common=['start_time_ct','sport','event_id','away','home','market','side','selection','line','american_odds','quote_status','quote_id']
    detail=['recorded_role','model_release_id','original_tier','model_status','status','status_reason','ev','ev_basis','full_kelly','adjusted_kelly','adjusted_kelly_null_reason','nfl_v1_segment','nfl_v1_paper_bets','nfl_v1_paper_pnl','nfl_v1_paper_pnl_per_bet','nfl_v1_cash_bets','nfl_v1_cash_pnl','nfl_v1_cash_pnl_per_bet','nfl_v1_nfelo_ev','nfl_v1_nfelo_binary_diagnostic_ev','nfl_v1_nfelo_status']
    detail += [c for c in ('new_vs_previous','nfl_comparison_flags','nfl_signal_change','nfl_previous_observed_utc') if c in columns]
    maxroles=max(len(v) for v in groups.values())
    compare_cols=common+[f'model_{i+1}_{c}' for i in range(maxroles) for c in detail]
    comparison=[]
    for g in groups.values():
        for c in common:
            if len({r.get(c,'') for r in g})!=1:raise ValueError('Conflicting contract metadata: '+c)
        g.sort(key=lambda r:(r['recorded_role']!='CHAMPION',r['recorded_role'],r['model_release_id']))
        row={c:g[0].get(c,'') for c in common}
        for i,r in enumerate(g):row.update({f'model_{i+1}_{c}':r.get(c,'') for c in detail})
        comparison.append(row)
    return columns,rows,compare_cols,comparison,dict(mode=next(iter(modes)),sources=sources,model_rows=len(rows),contracts=len(groups),blocked_rows=sum(r['model_status']=='BLOCKED' for r in rows),positive_rows=sum(positive(r) for r in rows),columns=len(columns))


def export(inputs,output):
    from artifact_tool import Workbook,SpreadsheetFile
    cols,rows,cc,cr,report=project(inputs)
    output=Path(output);output.mkdir(parents=True,exist_ok=False)
    def write_csv(name,fields,data):
        with (output/name).open('x',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=fields,restval='');w.writeheader();w.writerows(data)
    write_csv('all_rows.csv',cols,rows)
    wb=Workbook.create()
    numeric={'line','american_odds','break_even','p_win','p_loss','p_push','p_win_given_decisive','ev','full_kelly','adjusted_kelly','legacy_ev','legacy_full_kelly','nfl_v1_nfelo_ev','nfl_v1_nfelo_binary_diagnostic_ev','nfl_v1_paper_bets','nfl_v1_paper_pnl','nfl_v1_paper_pnl_per_bet','nfl_v1_cash_bets','nfl_v1_cash_pnl','nfl_v1_cash_pnl_per_bet'}
    percent={'break_even','p_win','p_loss','p_push','p_win_given_decisive','ev','full_kelly','adjusted_kelly','legacy_ev','legacy_full_kelly','nfl_v1_nfelo_ev','nfl_v1_nfelo_binary_diagnostic_ev'}
    def base(c):
        return c.split('_',2)[2] if c.startswith('model_') and c.split('_',2)[1].isdigit() else c
    def cell(c,v):
        if v in ('',None):return None
        if base(c) in numeric:
            n=float(v)
            if not math.isfinite(n):raise ValueError('Nonfinite display value')
            return n
        return "'"+v if isinstance(v,str) and v.startswith('=') else v
    def table(name,fields,data,typed=True):
        s=wb.worksheets.add(name)
        values=[fields]+[[cell(c,r.get(c)) if typed else (r.get(c) or None) for c in fields] for r in data]
        s.get_range_by_indexes(0,0,len(values),len(fields)).values=values
        h=s.get_range_by_indexes(0,0,1,len(fields));h.format={'fill':'#17365D','font':{'bold':True,'color':'#FFFFFF'},'wrap_text':True,'row_height':32}
        s.freeze_panes.freeze_rows(1)
        for j,c in enumerate(fields):
            rng=s.get_range_by_indexes(0,j,len(values),1);rng.format.column_width=28 if base(c) in ('start_time_ct','start_time_utc') else min(40,max(15,len(c)*0.95))
            if typed and base(c) in percent and data:s.get_range_by_indexes(1,j,len(data),1).set_number_format('0.00%')
        return s
    overview=[{'item':k,'value':str(v)} for k,v in report.items() if k!='sources']
    overview += [{'item':'scope','value':'Research replay / audit only; not a wagering recommendation.'},{'item':'EV basis','value':'Conditional decisive EV is not unconditional EV; nfelo binary diagnostic stays separate.'},{'item':'performance','value':'Paper units and cash attribution remain separate; blanks mean unavailable.'},{'item':'all rows','value':'Source fields preserved; numeric display rounded, exact text in all_rows.csv.'}]
    overview += [{'item':'source','value':s['file']+' | SHA256 '+s['sha256']} for s in report['sources']]
    s=table('Read me',['item','value'],overview);s.get_range('B1:B20').format.column_width=80
    compact=['start_time_ct','sport','away','home','market','selection','line','american_odds','recorded_role','original_tier','ev','ev_basis','full_kelly','adjusted_kelly','nfl_v1_nfelo_ev','nfl_v1_nfelo_binary_diagnostic_ev','status','nfl_v1_segment','nfl_v1_paper_pnl','nfl_v1_cash_pnl']
    compact += [c for c in ('new_vs_previous','nfl_comparison_flags','nfl_signal_change') if c in cols]
    table('Positive EV view',compact,[r for r in rows if positive(r)])
    table('All rows',cols,rows)
    table('Model comparison',cc,cr)
    table('Blocked records',cols,[r for r in rows if r['model_status']=='BLOCKED'])
    path=output/'consolidated.xlsx';SpreadsheetFile.export_xlsx(wb).save(str(path))
    report['csv_sha256']=hashlib.sha256((output/'all_rows.csv').read_bytes()).hexdigest()
    report['xlsx_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    (output/'export_report.json').write_text(json.dumps(report,indent=2)+'\n')
    return report
