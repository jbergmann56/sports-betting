"""Manual-paste NFL V1 orchestration; strictly research/audit only."""
import argparse,csv,hashlib,importlib.util,json,os,shutil,subprocess,sys,tempfile,zipfile
from datetime import datetime
from pathlib import Path,PurePosixPath
from collections import Counter
from zoneinfo import ZoneInfo
try:
    from .nfelo_provisional import compare as provisional_compare
    from .manual_v1 import normalize,read,FIELDS
    from .operational_preflight import preflight
    from .chat_view import export as export_chat
    from .board_compare import export as export_comparison
    from .scoring_archive import register as archive_register, now as archive_now
except ImportError:
    from nfelo_provisional import compare as provisional_compare
    from manual_v1 import normalize,read,FIELDS
    from operational_preflight import preflight
    from chat_view import export as export_chat
    from board_compare import export as export_comparison
    from scoring_archive import register as archive_register, now as archive_now

INVENTORY_SHA256='2c91c7f767d4cd594c13c60383db85bf65f863806aeabfae89262d587317e156'

def ensure_artifact_tool_alias(root):
    """Expose the pinned v2 runtime under the frozen exporter's import name.

    The archived exporter is immutable and imports ``artifact_tool``.  The
    bundled Windows runtime publishes the same API as ``artifact_tool_v2``.
    Keep the compatibility file inside the disposable replay root so the
    frozen archive and its hashes are never changed.
    """
    if importlib.util.find_spec('artifact_tool') is not None:
        return None
    if importlib.util.find_spec('artifact_tool_v2') is None:
        return None
    alias=Path(root)/'artifact_tool.py'
    alias.write_text('from artifact_tool_v2 import SpreadsheetFile, Workbook\n',encoding='utf-8',newline='\n')
    return 'artifact_tool_v2'

def validate_mode(a):
    options=[getattr(a,k,None) for k in ('nfelo_forecast_sha256','nfelo_approved_commit','nfelo_max_age_seconds')]
    if any(x is not None for x in options) and (not all(x is not None for x in options) or not getattr(a,'nfelo',None) or a.archived_replay):raise ValueError('Provisional benchmark requires all approval inputs and operational mode')
    if a.archived_replay:
        if a.inventory or a.paste_received:raise ValueError('Archived mode cannot accept operational-only inputs')
        return
    missing=[k for k in ('history','reference','final_observations','inventory','cutoff','paste_received') if not getattr(a,k,None)]
    if missing:raise ValueError('Mandatory operational inputs missing: '+', '.join(missing))

def apply_preflight(text,history,reference,inventory,a):
    if sha(inventory.read_bytes())!=INVENTORY_SHA256:raise ValueError('Unapproved season inventory hash')
    audit=preflight(text,history,reference,read(inventory),slate_date=a.slate_date,cutoff=a.cutoff,paste_received=a.paste_received)
    lines=text.splitlines()
    while lines and not lines[-1].strip():lines.pop()
    if audit['known_footer_removed']:lines.pop()
    clean='\n'.join(lines)
    quotes,norm=normalize(clean,history,reference,a.season,a.slate_date)
    if norm['paste_sha256']!=audit['normalized_paste_sha256'] or len(quotes)!=audit['contracts']:raise ValueError('Preflight normalization mismatch')
    by_game={r['game_key']:r for r in audit['games']}
    if Counter(q['game_key'] for q in quotes)!=Counter({k:r['contracts'] for k,r in by_game.items()}):raise ValueError('Preflight coverage mismatch')
    blocks={k:';'.join(r['blockers']) for k,r in by_game.items() if r['status']=='BLOCKED'}
    for q in quotes:
        if q['game_key'] in blocks:q.update(input_status='BLOCKED',input_blockers=blocks[q['game_key']])
    return clean,quotes,norm,blocks,audit


PIN='6431b1f6e4861e308f203ef4cf9f8f869d921a7779307c43e16c0a8265d297d3'
ROLES={'CHAMPION':'NFL_REV2_CAL','CHALLENGER':'NFL_W8_FULL_SLOPE'}
BASE='tip_ct event_id matchup market bet line odds model role tier segment conditional_p p_push p_win p_loss conditional_ev ev full_kelly adjusted_kelly nfelo_ev cash_bets cash_pnl cash_pnl_per_bet paper_bets paper_pnl paper_pnl_per_bet actual_coverage paper_coverage source_action status authorization quote_source feature_scope proxy_ev proxy_full_kelly proxy_status research_push_proxy research_push_source nfelo_status adjusted_kelly_status historical_signal_tier historical_policy_tier paper_wins paper_losses paper_pushes paper_eligible nested_bets nested_pnl nested_pnl_per_bet nfelo_binary_diagnostic_ev nfelo_p_win nfelo_p_push nfelo_p_loss nfelo_full_kelly nfelo_source_commit nfelo_observed_utc nfelo_quote_observed_utc nfelo_skew_seconds adjusted_kelly_method joint_scenario_status exposure_status sizing_authorization'.split()
CT=ZoneInfo('America/Chicago')
def sha(b):return hashlib.sha256(b).hexdigest()
def extract(path,root):
    data=Path(path).read_bytes()
    if sha(data)!=PIN:raise ValueError('Authority archive hash mismatch')
    with zipfile.ZipFile(path) as z:
        m=json.loads(z.read('authority_manifest.json'));f=m['files'];names=z.namelist()
        if m['scope']!='REPRODUCIBLE_RESEARCH_SCORING_AND_PRESENTATION_ONLY' or m['production_authority'] or m['wagering_authorized'] or len(f)!=83 or len(names)!=len(set(names)) or set(names)!=set(f)|{'authority_manifest.json'}:raise ValueError('Invalid authority manifest')
        for name,h in f.items():
            p=PurePosixPath(name);b=z.read(name)
            if p.is_absolute() or '..' in p.parts or '\\' in name or ':' in name or sha(b)!=h:raise ValueError('Invalid authority member: '+name)
            dest=root/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
    return len(f)
def write(path,rows,fields=None):
    fields=fields or list(dict.fromkeys(k for r in rows for k in r))
    with Path(path).open('x',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)

def display_projection(positive,headers,chat_payload,report):
    fields=['signal_ev','ev_basis','authorization','signal_status','signal_status_reason','source_action','actual_coverage','paper_coverage']
    labels=['Signal EV','Signal EV basis','Authorization','Signal status','Signal status reason','Original source action','Cash P&L coverage','Paper P&L coverage']
    if report.get('nfelo_provisional'):
        fields+=['nfelo_provisional_ev','nfelo_provisional_binary_ml_ev','nfelo_provisional_status']
        labels+=fields[-3:]
    if len(positive)!=len(chat_payload['rows']):raise ValueError('Positive display and compact records differ')
    rows=[list(values)+[row.get(k) for k in fields] for values,row in zip(positive,chat_payload['rows'])]
    return list(headers)+labels,rows

def write_utf8_bytes(path,text):
    """Write hashed replay text without platform newline translation."""
    Path(path).write_bytes(text.encode('utf-8'))
def num(x):return None if x in ('',None) else float(x)
def key(r):return str(r.get('event_id') or r.get('game_key') or ''),r['market'],r['bet'],num(r['line']),num(r['odds'])
def week(q):return q.get('week') if q.get('week') is not None else (int(q['game_key'].split('_')[1]) if q['game_key'].split('_')[0].isdigit() else None)
def blank(q,role,reason):
    r=dict.fromkeys(BASE,'');r.update({k:q[k] for k in ('tip_ct','event_id','matchup','market','bet','line','odds')})
    r.update(model=ROLES[role],role=role,status='BLOCKED_NO_SCORING',authorization='NOT_CERTIFIED',sizing_authorization='NOT_CERTIFIED',quote_source='User paste',feature_scope=reason,actual_coverage='NO_MODEL_SCORE',paper_coverage='NO_MODEL_SCORE',proxy_status='NO_MODEL_SCORE',adjusted_kelly_status='BLOCKED_NO_CALIBRATED_MODEL_PROBABILITY',nfelo_status='UNSUPPORTED_TOTAL' if q['market']=='Total' else 'NO_MODEL_SCORE')
    return r

def assemble(quotes,scored,blocks,previous=()):
    idx={(*key(r),r['role']):r for r in scored}
    expected={(*key(q),role) for q in quotes if q['game_key'] not in blocks for role in ROLES}
    if len(idx)!=len(scored) or set(idx)!=expected:raise ValueError('Unexpected scorer coverage')
    prior={ (r['game_key'],r['market'],r['side']):r for r in previous if r.get('model')=='CHAMPION'}
    if len(prior)!=sum(r.get('model')=='CHAMPION' for r in previous):raise ValueError('Duplicate previous quote')
    result=[]
    for q in quotes:
        p=prior.get((q['game_key'],q['market'],q['side']));flags=[]
        if p:
            for field,label in [('line','LINE_CHANGED'),('odds','PRICE_CHANGED')]:
                if num(q[field])!=num(p[field]):flags.append(label)
        for role in ROLES:
            reason=blocks.get(q['game_key'],'');r=dict(blank(q,role,reason) if reason else idx[(*key(q),role)])
            if r['authorization']!='NOT_CERTIFIED' or r['sizing_authorization']!='NOT_CERTIFIED' or r.get('adjusted_kelly') not in ('',None):raise ValueError('Unexpected authority or sizing')
            r.update(game_key=q['game_key'],side=q['side'],week=week(q),quote_status=q['quote_status'],input_blockers=reason,quote_timestamp_basis=q['quote_timestamp_basis'],prior_paste_line=p['line'] if p else None,prior_paste_odds=p['odds'] if p else None,quote_change_vs_prior_paste=';'.join(flags) if flags else 'UNCHANGED' if p else 'NOT_ON_PRIOR_PASTE' if previous else 'NO_PREVIOUS_BOARD',signal_change_status='OBSERVATION_TIME_UNAVAILABLE' if previous else 'NO_PREVIOUS_BOARD')
            result.append(r)
    return sorted(result,key=lambda r:(r['tip_ct'],r['event_id'],r['market'],r['bet'],r['role']!='CHAMPION'))

def board_coverage(ledger, read_ev, scorer_rows, positive_records):
    totals = Counter(row['role'] for row in ledger)
    numerical = Counter(row['role'] for row in ledger if read_ev(row)[0] is not None)
    count = sum(numerical.values())
    if positive_records:
        status = 'POSITIVE_SIGNALS_AVAILABLE'
    elif not scorer_rows:
        status = 'BLOCKED'
    elif not count:
        status = 'MODEL_EV_UNAVAILABLE'
    elif count < len(ledger):
        status = 'INSUFFICIENT_MODEL_COVERAGE'
    else:
        status = 'PASS'
    return {
        'board_status': status,
        'model_ev_coverage': {
            'numerical_records': count,
            'total_records': len(ledger),
            'unavailable_records': len(ledger) - count,
            'by_role': {role: {'numerical': numerical[role], 'total': totals[role]} for role in ROLES},
        },
    }


def present(root,out,ledger,quotes,report,refs,cash=None):
    spec=importlib.util.spec_from_file_location('verified_v1_presentation',root/'nfl_checkpoint_export.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    try:
        from artifact_tool import Workbook,SpreadsheetFile
    except ModuleNotFoundError:
        from artifact_tool_v2 import Workbook,SpreadsheetFile
    gs,allrows,positive=m.compact(ledger,context='OBSERVATION_TIME_UNAVAILABLE' if report['previous_supplied'] else 'NO_PREVIOUS_BOARD')
    report['positive_records']=len(positive);report['contracts']=len(gs)
    report.update(board_coverage(ledger, m.ev, report['scorer_rows'], len(positive)))
    ev_count = report['model_ev_coverage']['numerical_records']

    chat_payload=export_chat(out/'chat_view.json',ledger,m,report)
    positive_headers=list(m.HEADERS);all_headers=list(m.ALL_HEADERS)
    positive_headers,positive=display_projection(positive,positive_headers,chat_payload,report)

    wb=Workbook.create()
    def table(name,headers,data,pct=m.PCT):
        s=wb.worksheets.add(name);n=len(data)+1;s.get_range_by_indexes(0,0,n,len(headers)).values=[headers]+data
        s.get_range_by_indexes(0,0,1,len(headers)).format={'fill':'#17365D','font':{'bold':True,'color':'#FFFFFF'},'wrap_text':True,'row_height':32}
        for i,k in enumerate(headers):
            wide=any(t in k.lower() for t in ('status','basis','coverage','scope','reason','source','segment','change','matchup','tip','blocker'))
            s.get_range_by_indexes(0,i,n,1).format.column_width=32 if wide else min(24,max(14,len(k)+2))
            if data and (k in pct or k in ('nfelo ML diagnostic EV','nfelo_provisional_ev','nfelo_provisional_binary_ml_ev')):s.get_range_by_indexes(1,i,len(data),1).set_number_format('0.00%')
        s.freeze_panes.freeze_rows(1);return s
    intro=[['Scope','Research replay / audit only; no production or wagering authorization.'],['Slate date',report['slate_date']],['Contracts',len(gs)],['Model rows',len(ledger)],['Scorer records',report['scorer_rows']],['Blocked model records',report['blocked_rows']],['Positive EV records',len(positive)],['EV basis','Conditional EV per decisive outcome; refunds excluded. No borrowed push proxies.'],['Sizing','Full Kelly is theoretical. Adjusted Kelly unavailable.'],['Paper vs cash','Historical rule returns in units; no inferred cash attribution.'],['Comparison','Descriptive price/line changes only, not time-certified new signals.'],['Archive SHA256',PIN],['Paste SHA256',report['paste_sha256']]]+[[f'Week {w}',json.dumps(v)] for w,v in report['weeks'].items()]
    intro.extend([['Board status',report['board_status']],['Numerical model EV coverage',f'{ev_count}/{len(ledger)}']])
    s=table('Read me',['Field','Value'],intro);s.get_range_by_indexes(0,1,len(intro)+1,1).format.column_width=90;s.get_range_by_indexes(1,1,len(intro),1).format.wrap_text=True;s.get_range_by_indexes(1,0,len(intro),2).format.row_height=44
    table('Positive signals',positive_headers,positive,m.PCT|{'Signal EV'});table('All contracts',all_headers,allrows)
    if report.get('nfelo_provisional'):
        # Dedicated contract-level audit avoids assuming the frozen compact row layout.
        benchmark_fields=['game_key','event_id','tip_ct','market','side','bet','line','odds','nfelo_provisional_ev','nfelo_provisional_binary_ml_ev','nfelo_provisional_status','nfelo_provisional_source_commit','nfelo_provisional_observed_utc']
        benchmark_rows=[]
        for g in gs:
            c,h=g['CHAMPION'],g['CHALLENGER']
            if any(c.get(k)!=h.get(k) for k in benchmark_fields):
                raise ValueError('Provisional benchmark disagreement between model roles')
            benchmark_rows.append([m.number(c.get(k)) if k in ('line','odds','nfelo_provisional_ev','nfelo_provisional_binary_ml_ev') else c.get(k) or None for k in benchmark_fields])
        if len(benchmark_rows)!=len(quotes):raise ValueError('Provisional benchmark contract coverage mismatch')
        table('Provisional nfelo audit',benchmark_fields,benchmark_rows)

    fields=list(dict.fromkeys(BASE+[k for r in ledger for k in r]));numeric=m.NUM|{'week','prior_paste_line','prior_paste_odds','nfelo_provisional_ev','nfelo_provisional_binary_ml_ev'}
    def typed(rows,cols,nums):return [[m.number(r.get(k)) if k in nums else r.get(k) or None for k in cols] for r in rows]
    table('All model records',fields,typed(ledger,fields,numeric));table('Blocked records',fields,typed([r for r in ledger if r['status']=='BLOCKED_NO_SCORING'],fields,numeric))
    table('Pasted odds',list(quotes[0]),typed(quotes,list(quotes[0]),{'line','odds'}))
    for name,rows in refs.items():
        if rows:table(name,list(rows[0]),typed(rows,list(rows[0]),m.NUM|{'games','eligible','bets','wins','losses','pushes','profit','roi'}),m.PCT|{'roi'})
    if cash:
        rows=read(cash)
        if rows:table('Cash market reference',list(rows[0]),typed(rows,list(rows[0]),m.NUM))
    print(wb.inspect({'kind':'table','range':'Positive signals!A1:K3','table_max_rows':3,'table_max_cols':11}).ndjson)
    print(wb.inspect({'kind':'match','search_term':'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A','options':{'use_regex':True,'max_results':20}}).ndjson)
    wb.render({'sheet_name':'Positive signals','range':'A1:K3','scale':1}).save(str(out/'preview.png'))
    SpreadsheetFile.export_xlsx(wb).save(str(out/'betsheet.xlsx'))
    with zipfile.ZipFile(out/'betsheet.xlsx') as z:
        if z.testzip() is not None:raise ValueError('Workbook integrity failure')
    for name,headers,data in [('positive_signals.csv',positive_headers,positive),('all_contracts.csv',all_headers,allrows)]:
        with (out/name).open('x',newline='',encoding='utf-8') as f:w=csv.writer(f);w.writerow(headers);w.writerows(data)

def stage_nfelo(source,destination,report):
    """An optional forecast file must not block primary scoring."""
    try:
        shutil.copyfile(source,destination)
    except OSError as exc:
        report['nfelo_source_error']=type(exc).__name__
        return False
    return True

def _run(a):
    validate_mode(a)
    if a.season!=2026:raise ValueError('Only 2026 authority scope')
    cutoff=datetime.fromisoformat(a.cutoff.replace('Z','+00:00')) if a.cutoff else None
    if cutoff and cutoff.tzinfo is None:raise ValueError('Cutoff must have offset')
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    report=dict(status='FAILED',production_authority=False,wagering_authorized=False,slate_date=a.slate_date,research_replay_requested=a.research_replay,previous_supplied=bool(a.previous),weeks={},execution_mode='ARCHIVED_REPLAY' if a.archived_replay else 'OPERATIONAL_PREFLIGHT_REQUIRED')
    try:
        with tempfile.TemporaryDirectory(prefix='nfl-manual-') as t:
            root=Path(t);report['verified_payloads']=extract(a.archive,root)
            runtime_alias=ensure_artifact_tool_alias(root)
            if runtime_alias:
                report['artifact_tool_runtime_alias']=runtime_alias
            sources={k:Path(getattr(a,k)) if getattr(a,k,None) else root/'inputs'/default for k,default in [('history','history.csv'),('reference','reconciled_reference.csv'),('final_observations','archived_final_observations.csv')]}
            # Copy explicit inputs into isolated run to pin the bytes actually used.
            for k,p in sources.items():
                dest=root/'external'/f'{k}.csv';dest.parent.mkdir(exist_ok=True);shutil.copyfile(p,dest);sources[k]=dest
            optional={}
            for k in ('nfelo','previous','cash_reference'):
                p=getattr(a,k,None)
                if p:
                    dest=root/'external'/f'{k}.csv'
                    if k=='nfelo':
                        if stage_nfelo(p,dest,report):optional[k]=dest
                    else:
                        shutil.copyfile(p,dest);optional[k]=dest
            text=a.paste.read_text(encoding='utf-8');history=read(sources['history']);ref=read(sources['reference'])
            if a.archived_replay:
                quotes,norm=normalize(text,history,ref,a.season,a.slate_date)
                blocks={k:';'.join(v) for k,v in norm['blocked_games'].items()}
            else:
                inv=root/'external'/'inventory.csv';shutil.copyfile(a.inventory,inv)
                raw=a.paste.read_bytes();text=raw.decode('utf-8')
                (out/'raw_paste.txt').write_bytes(raw)
                text,quotes,norm,blocks,audit=apply_preflight(text,history,ref,inv,a)
                audit['input_hashes']={k:sha(p.read_bytes()) for k,p in {**sources,'inventory':inv}.items()}
                (out/'preflight.json').write_text(json.dumps(audit,indent=2)+'\n')
                report.update(preflight=audit,preflight_sha256=sha((out/'preflight.json').read_bytes()),inventory_sha256=sha(inv.read_bytes()))
            report.update(paste_sha256=norm['paste_sha256'],input_hashes={k:sha(p.read_bytes()) for k,p in {**sources,**optional}.items()},cutoff=a.cutoff,normalization=norm,input_basis={k:'EXPLICIT_FILE' if getattr(a,k,None) else 'PINNED_ARCHIVE_HISTORICAL_INPUT' for k in sources})
            scored=[];refs={};write_utf8_bytes(out/'paste.txt',text)
            for w in sorted({week(q) for q in quotes if week(q) is not None}):
                group=[q for q in quotes if week(q)==w]
                missing=[r['game_id'] for r in history if int(r['season'])==a.season and r['game_type']=='REG' and int(r['week'])<w and (not r['away_score'] or not r['home_score'])]
                for q in group:
                    flags=blocks.get(q['game_key'],'').split(';') if q['game_key'] in blocks else []
                    if not 8<=w<=18:flags.append('UNSUPPORTED_WEEK')
                    if missing:flags.append('MISSING_PRIOR_FINALS')
                    if cutoff and cutoff>=datetime.strptime(q['tip_ct'],'%Y-%m-%d %H:%M CT').replace(tzinfo=CT):flags.append('RUN_CUTOFF_AT_OR_AFTER_KICKOFF')
                    if flags:blocks[q['game_key']]=';'.join(dict.fromkeys(flags))
                ready=[q for q in group if q['game_key'] not in blocks];wr=dict(quoted=len(group),admitted=len(ready),missing_prior_finals=len(missing),status='NO_ELIGIBLE_GAMES');report['weeks'][str(w)]=wr
                if not ready:continue
                name=f'week{w:02}';path=root/'external'/f'{name}_quotes.csv';write(path,ready,FIELDS);dest=root/name
                args=[sys.executable,'-B','nfl_run_betsheet.py','--quotes',str(path),'--history',str(sources['history']),'--reference',str(sources['reference']),'--final-observations',str(sources['final_observations']),'--runner','frozen/nfl_score_week11.py','--models','inputs/models.json','--segment-archive','inputs/segment_archive.zip','--season',str(a.season),'--week',str(w),'--output',name]
                if a.cutoff:args+=['--cutoff',a.cutoff]
                if a.research_replay:args+=['--research-replay']
                # Pasted quotes have no independently evidenced receipt; never pass external forecasts.
                if 'nfelo' in optional:wr['nfelo_admission']='BLOCKED_MANUAL_QUOTE_RECEIPT_UNAVAILABLE'
                child_env=os.environ.copy();child_env.update(PYTHONUTF8='1',PYTHONIOENCODING='utf-8',ARTIFACT_TOOL_RPC_DAEMON_STARTUP_TIMEOUT_S='120')
                done=subprocess.run(args,cwd=root,capture_output=True,text=True,timeout=a.timeout,env=child_env);(out/f'{name}.log').write_text(done.stdout+'\n'+done.stderr)
                audit=json.loads((dest/'chronology_report.json').read_text());wr.update(status=audit['execution_decision'],blockers=audit['blockers'],exit_code=done.returncode)
                if done.returncode==2 and audit['execution_decision']=='BLOCKED_NO_SCORING':
                    if {p.name for p in dest.iterdir()}!={'chronology_report.json'}:raise ValueError('Unexpected blocked artifacts')
                    for q in ready:blocks[q['game_key']]=';'.join(audit['blockers'])
                elif done.returncode==0 and audit['execution_decision'] in ('INPUT_GATES_PASSED_NOT_CERTIFIED','RESEARCH_REPLAY_WITH_PROVENANCE_GAPS'):
                    if audit['source_hashes']['quotes']!=sha(path.read_bytes()) or any(audit['source_hashes'].get(k)!=sha(p.read_bytes()) for k,p in sources.items()):raise ValueError('Scorer input hash mismatch')
                    rr=read(dest/'ledger.csv')
                    if {(*key(r),r['role']) for r in rr}!={(*key(q),role) for q in ready for role in ROLES} or len(rr)!=2*len(ready):raise ValueError('Scorer contract mismatch')
                    if 'nfelo' in optional:
                        for r in rr:
                            if r['market']!='Total':r['nfelo_status']='BLOCKED_MANUAL_QUOTE_RECEIPT_UNAVAILABLE'
                            if r.get('nfelo_ev') not in ('',None) or r.get('nfelo_binary_diagnostic_ev') not in ('',None):raise ValueError('Unexpected benchmark on manual input')
                    scored+=rr
                    for title,f in [('Segment reference','segment_reference.csv'),('Market policy reference','market_policy_reference.csv')]:
                        if (dest/f).exists():
                            r=read(dest/f)
                            if title in refs and refs[title]!=r:raise ValueError('Conflicting reference evidence')
                            refs[title]=r
                else:raise RuntimeError('Unexpected V1 exit: '+str(done.returncode))
                shutil.copytree(dest,out/name)
            ledger=assemble(quotes,scored,blocks,read(optional['previous']) if 'previous' in optional else [])
            report['nfelo_admission']='BLOCKED_OPTIONAL_SOURCE_UNAVAILABLE' if 'nfelo_source_error' in report else 'BLOCKED_MANUAL_QUOTE_RECEIPT_UNAVAILABLE' if 'nfelo' in optional else 'NOT_SUPPLIED'
            if getattr(a,'nfelo_forecast_sha256',None) is not None:
                try:
                    comparisons=provisional_compare([q for q in quotes if q['game_key'] not in blocks],optional['nfelo'],forecast_sha256=a.nfelo_forecast_sha256,approved_commit=a.nfelo_approved_commit,cutoff=a.cutoff,max_age_seconds=a.nfelo_max_age_seconds)
                    by_contract={key(q):{k:v for k,v in q.items() if k.startswith('nfelo_provisional_')} for q in comparisons}
                    if len(by_contract)!=len(comparisons):raise ValueError('Duplicate provisional benchmark contract')
                    for row in ledger:
                        row.update(by_contract.get(key(row),dict(nfelo_provisional_ev=None,nfelo_provisional_binary_ml_ev=None,nfelo_provisional_status='NO_MODEL_SCORE',nfelo_provisional_source_commit=None,nfelo_provisional_observed_utc=None)))
                    report['nfelo_provisional']={'scope':'MANUAL_QUOTE_RECEIPT_UNVERIFIED','approved_commit':a.nfelo_approved_commit,'forecast_sha256':a.nfelo_forecast_sha256,'max_age_seconds':a.nfelo_max_age_seconds,'contract_counts':dict(Counter(q['nfelo_provisional_status'] for q in comparisons))}
                except Exception as exc:
                    for row in ledger:
                        row.update(nfelo_provisional_ev=None,nfelo_provisional_binary_ml_ev=None,nfelo_provisional_status='BLOCKED_OPTIONAL_BENCHMARK',nfelo_provisional_source_commit=None,nfelo_provisional_observed_utc=None)
                    report['nfelo_provisional']={'scope':'MANUAL_QUOTE_RECEIPT_UNVERIFIED','error_type':type(exc).__name__,'contract_counts':{'BLOCKED_OPTIONAL_BENCHMARK':len(quotes)}}
            report.update(status='RESEARCH_REPLAY_NOT_CERTIFIED' if scored else 'AUDIT_ONLY_BLOCKED',scorer_rows=len(scored),blocked_rows=len(ledger)-len(scored),model_rows=len(ledger),blocked_games=blocks)
            write(out/'pasted_odds.csv',quotes);write(out/'ledger.csv',ledger,list(dict.fromkeys(BASE+[k for r in ledger for k in r])))
            present(root,out,ledger,quotes,report,refs,optional.get('cash_reference'))
            report['output_hashes']={name:sha((out/name).read_bytes()) for name in ('ledger.csv','betsheet.xlsx','pasted_odds.csv','positive_signals.csv','all_contracts.csv','chat_view.json')}
            if getattr(a,'previous_run',None):
                spec=importlib.util.spec_from_file_location('comparison_frozen',root/'nfl_checkpoint_export.py'); frozen=importlib.util.module_from_spec(spec);spec.loader.exec_module(frozen)
                report['board_comparison']=export_comparison(a.previous_run,read(out/'ledger.csv'),report,frozen,out)
                for name in ('board_comparison.csv','board_comparison.json'):report['output_hashes'][name]=sha((out/name).read_bytes())
            return 0 if scored else 2
    except Exception as exc:
        report.update(status='FAILED',error=str(exc))
        for name in ('ledger.csv','betsheet.xlsx','positive_signals.csv','all_contracts.csv','preview.png','chat_view.json','board_comparison.csv','board_comparison.json'):(out/name).unlink(missing_ok=True)
        for child in out.glob('week[0-9][0-9]'):
            if child.is_dir():shutil.rmtree(child)
        raise
    finally:(out/'run_report.json').write_text(json.dumps(report,indent=2)+'\n')

def run(a):
    started=archive_now()
    code=_run(a)
    completed=archive_now()
    out=a.output.resolve()
    store=getattr(a,'ledger_store',None) or out/'scoring_archive'
    source=Path(__file__).resolve().parent
    workflow_hashes={name:sha((source/name).read_bytes()) for name in ('manual_run.py','manual_v1.py','operational_preflight.py','chat_view.py','board_compare.py','scoring_archive.py','nfelo_guard.py','nfelo_provisional.py')}
    receipt=archive_register(out,store,execution_started=started,execution_completed=completed,authority_sha256=PIN,workflow_hashes=workflow_hashes)
    with (out/'archive_receipt.json').open('x') as f:json.dump(receipt,f,indent=2);f.write('\n')
    return code

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('archive','paste','output'):p.add_argument('--'+name,type=Path,required=True)
    for name in ('history','reference','final-observations','nfelo','previous','cash-reference'):p.add_argument('--'+name,type=Path)
    p.add_argument('--nfelo-forecast-sha256');p.add_argument('--nfelo-approved-commit');p.add_argument('--nfelo-max-age-seconds',type=int)
    p.add_argument('--ledger-store',type=Path,help='Optional shared append-only file archive; defaults to run-local scoring_archive');
    p.add_argument('--previous-run',type=Path,help='Completed earlier manual run directory; descriptive comparison only');
    p.add_argument('--inventory',type=Path);p.add_argument('--paste-received');p.add_argument('--archived-replay',action='store_true',help='Explicit archived regression mode; never routine operation');
    p.add_argument('--season',type=int,default=2026);p.add_argument('--slate-date',required=True);p.add_argument('--cutoff');p.add_argument('--research-replay',action='store_true');p.add_argument('--timeout',type=int,default=180)
    return run(p.parse_args())
if __name__=='__main__':raise SystemExit(main())

