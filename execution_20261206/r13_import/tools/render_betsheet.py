"""Consolidated research view plus full model-level CSV; optional Excel via artifact_tool."""
import argparse,csv
from collections import defaultdict
from pathlib import Path
from score_all import read,number,write,ML,OU,CH

def role(x):
    m=x['model_version']
    if m==CH:return 'challenger'
    if 'SHADOW' in m:return 'shadow'
    if m in (ML,OU):return 'shared'
    if 'PARTIAL-POOLING-V2' in m:return 'champion'
    raise ValueError('Unknown model '+m)

def consolidate(rows):
    groups=defaultdict(dict)
    for r in rows:
        key=tuple(r[k] for k in ('date','tip','matchup','period','market','selection','line','odds'))
        group=groups[key]; name=role(r)
        if name in group:raise ValueError('Duplicate model for contract '+str(key))
        group[name]=r
    out=[]
    for key,g in groups.items():
        # Select a positive internal model first. Shadow is only a separate research comparison.
        base=next((g[m] for m in ('champion','shared','challenger','shadow') if m in g and (number(g[m].get('ev')) or 0)>0),None)
        if base is None:continue
        def ev(name):return number(g.get(name,{}).get('ev'))
        d=dict(zip(('date','tip','matchup','period','market','selection','line','odds'),key))
        d.update(tier=base['tier'],champion_ev=ev('champion') if 'shared' not in g else ev('shared'),challenger_ev=ev('challenger'),shared_model='Yes' if 'shared' in g else 'No',shadow_v3_ev=ev('shadow'),baseline_ev=number(base.get('baseline_ev')),full_kelly=number(base.get('full_kelly')),adjusted_kelly=number(base.get('adjusted_kelly')),segment=base.get('segment') or None,cash_bets=number(base.get('cash_bets')),cash_pnl=number(base.get('cash_pnl')),cash_pnl_per_bet=number(base.get('cash_pnl_per_bet')),cash_coverage=base.get('cash_coverage'),cash_attribution_status=base.get('cash_attribution_status','NO_VERIFIED_EXACT_SEGMENT'),driving_model=base['model_version'],status='RESEARCH ONLY',production='NO')
        d.update({k:base.get(k) for k in ('baseline_id','baseline_forecast_id','baseline_probability','baseline_point_edge','baseline_status','baseline_source_url','baseline_observed_utc')})
        out.append(d)
    return sorted(out,key=lambda x:(x['tip'] or '9999',x['matchup'],x['market'],x['selection']))

def daily_rows(rows):
    return [{k:v for k,v in r.items() if not k.startswith('paper_')} for r in rows]

def excel(path,all_rows,positive):
    all_rows=daily_rows(all_rows);positive=daily_rows(positive)
    from artifact_tool import Workbook,SpreadsheetFile
    wb=Workbook.create()
    summary=[['NCAAFB research betsheet','NO PRODUCTION APPROVAL'],['Model/contract records',len(all_rows)],['Priced unique contracts',len({tuple(r[k] for k in ('date','tip','matchup','period','market','side','line','odds')) for r in all_rows if number(r['odds']) is not None})],['Positive unconditional EV contracts',len(positive)],['Quote source','User input / supplied normalized CSV; timestamp not certified'],['Feature scope','Externally supplied snapshot; retrospective research only'],['Integer lines','Legacy decisive EV separately labeled; no inferred push probability'],['Actual P&L','Unverified segment attribution remains blank; see accounting evidence'],['Sizing','Full Kelly mathematical only; no production allocation'],['Moneyline','Latest Week 13 probability restriction preserved'],['SP+','Exact matchup/kickoff and source-declared paired timing required; spread/total point edges only']]
    s=wb.worksheets.add('Run Status');s.get_range_by_indexes(0,0,len(summary),2).values=summary;s.get_range('A1:B1').format={'fill':'#17364D','font':{'bold':True,'color':'#FFFFFF'}};s.get_range('A:A').format.column_width=34;s.get_range('B:B').format.column_width=85
    percent={'paper_roi','p_win','p_push','conditional_probability','conditional_ev','ev','full_kelly','adjusted_kelly','baseline_ev','baseline_probability','champion_ev','challenger_ev','shadow_v3_ev'}
    currency={'cash_pnl','cash_pnl_per_bet','cash_pnl_usd','cash_pnl_per_bet_usd'};numeric=percent|currency|{'baseline_point_edge','line','odds','cash_bets','paper_bets','paper_pnl','paper_pnl_per_bet','paper_bets','cash_bets'}
    for name,data in [('Positive EV',positive),('All Model Records',all_rows),('Cash Evidence',__import__('score_all').read(__import__('score_all').ROOT/'evidence/cash_exact_contract_segments.csv'))]:
        s=wb.worksheets.add(name)
        if not data:
            s.get_range('A1').values=[['No positive unconditional EV records']];continue
        fields=list(data[0]);matrix=[fields]+[[number(r.get(k)) if k in numeric else r.get(k) if r.get(k) not in ('',None) else None for k in fields] for r in data]
        s.get_range_by_indexes(0,0,len(matrix),len(fields)).values=matrix
        head=s.get_range_by_indexes(0,0,1,len(fields));head.format={'fill':'#17364D','font':{'bold':True,'color':'#FFFFFF'},'wrap_text':True,'row_height':32}
        for i,k in enumerate(fields):
            col=s.get_range_by_indexes(0,i,len(matrix),1);col.format.column_width=38 if k in ('model_version','driving_model','matchup','status','feature_source','quote_source') else 20 if k in ('tip','tier','segment') else 15
            if k in percent: s.get_range_by_indexes(1,i,len(data),1).set_number_format('0.00%;[Red](0.00%);0.00%')
            if k in currency: s.get_range_by_indexes(1,i,len(data),1).set_number_format('$#,##0.00;[Red]($#,##0.00)')
        s.freeze_panes.freeze_rows(1)
        s.tables.add(s.get_range_by_indexes(0,0,len(matrix),len(fields)),True,'PositiveResearch' if name=='Positive EV' else 'CashEvidence' if name=='Cash Evidence' else 'AllModelRecords')
    SpreadsheetFile.export_xlsx(wb).save(str(path))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--scores',type=Path,required=True);p.add_argument('--positive',type=Path,required=True);p.add_argument('--xlsx',type=Path);a=p.parse_args();rows=daily_rows(read(a.scores));pos=consolidate(rows)
    if pos:write(a.positive,pos)
    else:a.positive.write_text('status\nNo positive unconditional EV contracts\n')
    if a.xlsx:excel(a.xlsx,rows,pos)
    print(len(rows),'underlying records;',len(pos),'positive unconditional EV contracts')
