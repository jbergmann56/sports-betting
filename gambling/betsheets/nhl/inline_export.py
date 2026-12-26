"""Render frozen V11 scored CSVs into a complete, research-only Excel workbook."""
import csv, json, math
from pathlib import Path

FIELDS = [('Time CT','tip_ct'),('Game','game'),('Market','market'),('Selection','selection'),('Line','line'),('Odds','american_odds'),('Model','model'),('Original tier','tier'),('Model EV','internal_ev'),('PuckCast EV','puckcast_ev'),('MomentumNHL EV','momentum_ev'),('Full Kelly (diagnostic)','full_kelly_diagnostic'),('Adjusted Kelly','adjusted_kelly'),('Actual segment P&L ($)','actual_pnl_usd'),('Actual $/bet','actual_pnl_per_bet'),('Actual bets','actual_bets'),('Paper segment P&L (u)','paper_pnl_units'),('Paper u/bet','paper_pnl_per_bet'),('Paper bets','paper_bets'),('GS side P&L ($)','gs_market_side_actual_pnl_usd'),('GS side $/bet','gs_market_side_actual_pnl_per_bet'),('GS side bets','gs_market_side_actual_bets'),('GS P&L scope','gs_pnl_scope'),('Segment','segment'),('P(win)','p_win'),('P(push)','p_push'),('Role','role'),('Status','scoring_status'),('Authorized stake ($)','authorized_stake_usd'),('Actual cutoff','actual_cutoff'),('Paper coverage','paper_coverage'),('Quote status','quote_status'),('Quote source','quote_source'),('Start UTC','start_utc'),('Forecast version','forecast_version')]
PERCENT = {'internal_ev','puckcast_ev','momentum_ev','full_kelly_diagnostic','adjusted_kelly','p_win','p_push','ev','Model EV at quote'}
NUMBER = PERCENT | {'line','american_odds','odds','actual_pnl_usd','actual_pnl_per_bet','actual_bets','paper_pnl_units','paper_pnl_per_bet','paper_bets','gs_market_side_actual_pnl_usd','gs_market_side_actual_pnl_per_bet','gs_market_side_actual_bets','authorized_stake_usd','bets','total_pnl','pnl_per_bet','Odds','Staked','P&L','Flat Stake Units','Flat Net Units'}
DIAGNOSTICS = [('Comparison','comparison.csv'),('External Benchmarks','external_benchmarks.csv'),('Day0 Diagnostics','day0_all.csv'),('Week8 Diagnostics','week8_all.csv'),('V15 Totals','v15_all.csv'),('Actual Wagers','actual_ledger.csv'),('Actual Segment P&L','actual_segment_pnl.csv'),('Paper Signals','paper_ledger.csv'),('Paper Segment P&L','paper_segment_pnl.csv'),('Pregame Features','pregame_features.csv'),('Chronology Features','chronology_features.csv'),('V15 Features','v15_features.csv'),('Base Forecasts','base_forecasts.csv')]

def read(path):
    with Path(path).open(newline='',encoding='utf-8-sig') as f:
        r=csv.DictReader(f); return r.fieldnames,list(r)

def value(k,v):
    if v is None or v=='': return None
    if k in NUMBER:
        try:
            n=float(v)
            if math.isfinite(n): return n
        except (ValueError,TypeError): pass
    if k.endswith('_utc') or k in {'actual_cutoff'}: return str(v)+' (source)'
    return str(v) if not str(v).startswith('=') else "'"+str(v)

def add_tab(wb,name,fields,data):
    sh=wb.worksheets.add(name); n=len(fields); m=len(data)
    sh.get_range_by_indexes(0,0,1,n).values=[[h for h,k in fields]]
    sh.get_range_by_indexes(0,0,1,n).format={'fill':'#18304B','font':{'bold':True,'color':'#FFFFFF'},'row_height':32,'wrap_text':True}
    if m:
        sh.get_range_by_indexes(1,0,m,n).values=[[value(k,r.get(k)) for h,k in fields] for r in data]
        sh.tables.add(sh.get_range_by_indexes(0,0,m+1,n),True,'NHL'+''.join(c for c in name if c.isalnum()))
    for j,(h,k) in enumerate(fields):
        width=27 if k in {'game','model','tier','selection','scoring_status','segment','quote_source','quote_status','paper_coverage','gs_pnl_scope','forecast_version','Value'} else 16
        if k=='Value': width=75
        sh.get_range_by_indexes(0,j,max(2,m+1),1).format.column_width=width
        if m and k in PERCENT: sh.get_range_by_indexes(1,j,m,1).set_number_format('0.00%;[Red](0.00%)')
        elif m and (k.endswith('_usd') or 'pnl' in k or k in {'Staked','P&L','Flat Net Units'}): sh.get_range_by_indexes(1,j,m,1).set_number_format('0.00;[Red](0.00)')
    sh.freeze_panes.freeze_rows(1)
    return sh

def build(scored, board_path, paste_receipt, daily_receipt, destination, blocked_rows=(), *, all_rows_path=None):
    from artifact_tool import Workbook, SpreadsheetFile
    scored=Path(scored); destination=Path(destination)
    if destination.exists(): raise FileExistsError(destination)
    if all_rows_path is not None and blocked_rows:raise ValueError('choose derived CSV or explicit additional rows')
    headers,rows=read(all_rows_path or scored/'all_scored_with_pnl.csv')
    missing=set(k for _,k in FIELDS)-set(headers)
    if missing: raise ValueError(f'missing native fields: {missing}')
    rows.extend(blocked_rows)
    rows.sort(key=lambda r:(r['start_utc'],r['game'],r['market'],r['selection'],r['model']))
    positive=[r for r in rows if r.get('internal_ev') and float(r['internal_ev'])>0]
    gs=[r for r in rows if r['market'].startswith('GS ')]
    wb=Workbook.create()
    def tab(name,fields,data):
        return add_tab(wb,name,fields,data)
    tab('Inline Betsheet',FIELDS,positive); tab('Inline All Scored',FIELDS,rows)
    if gs: tab('Grand Salami',FIELDS,gs)
    else: tab('Grand Salami',[('Status','Status')],[{'Status':'NOT SUPPLIED'}])
    for name,file in DIAGNOSTICS:
        if (scored/file).exists():
            h,r=read(scored/file); tab(name,[(k,k) for k in h],r)
    board=json.loads(Path(board_path).read_text()); market=[]
    for g in board:
        for side in ('away','home'):
            market.append(dict(game=g['away']+' @ '+g['home'],side=side,team=g[side],start_utc=g['start_utc'],**g['quote_'+side],book_start_utc=g.get('book_start_utc'),schedule_start_utc=g.get('schedule_start_utc'),quote_source=g.get('source')))
    tab('Market Snapshot',[(k,k) for k in market[0]],market)
    notes={'Status':'Offline research only; no wagering authorization','Positive view':len(positive),'All model rows':len(rows),'Blocked rows':sum(str(r.get('scoring_status','')).startswith('BLOCKED_') for r in rows),'Partial-market recovered rows':sum(r.get('scoring_status') in ('FROZEN_CHAMPION_PARTIAL_MARKET_RESEARCH','WEEK8_PARTIAL_MARKET_RESEARCH','V15_PARTIAL_MARKET_RESEARCH_PARITY_UNVERIFIED') for r in rows),'Grand Salami rows':len(gs),'Actual P&L':'Dollars; GS market-side only, not model attribution. Overlapping model segments are not additive.','Paper P&L':'Hypothetical units; not actual cash. Missing values are not zeros.','Kelly':'Full Kelly diagnostic; Adjusted Kelly unavailable unless frozen model provides it.','Grand Salami':'Reconstructed margin PMF; spread parity partly certified; V15 independent Poisson totals research, not original empirical totals model.','Input receipt':json.dumps(paste_receipt),'V11 run receipt':json.dumps(daily_receipt)}
    tab('Audit and Notes',[('Topic','Topic'),('Value','Value')],[{'Topic':k,'Value':str(v)} for k,v in notes.items()])
    SpreadsheetFile.export_xlsx(wb).save(str(destination))
    return {'all_rows':len(rows),'positive_rows':len(positive),'gs_rows':len(gs),'worksheets':wb.worksheets.get_item_at(0).name}
