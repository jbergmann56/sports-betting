"""Explicit external capture replay using pinned V1, without live authorization."""
from __future__ import annotations
import argparse,csv,json,os,shutil,subprocess,sys,tempfile,zipfile
from datetime import datetime,timezone
from pathlib import Path
from zoneinfo import ZoneInfo
from gambling.betsheets.nfl.authority_v1 import RELEASES,adapt,read,number
from gambling.betsheets.nfl.authority_v1_runner import ARCHIVE_SHA256,extract_verified,sha
from gambling.betsheets.nfl.capture_v1 import export as normalize
from gambling.core.quotes import QuoteSide
from gambling.models.base import ScoreRow,BLOCKED
from gambling.scoring.sheet import COLUMNS,assemble,sort_rows

def identity(r):return str(r['event_id']),r['market'],r['side']

def complete_sheet(captured,scored,gate_blockers=()):
    index={identity(r):r for r in captured}
    if len(index)!=len(captured) or len({r['capture_quote_id'] for r in captured})!=len(captured):raise ValueError('Duplicate capture identity')
    expected={(k,rid) for k,r in index.items() if r['input_status']=='READY_FOR_RESEARCH_GATE' and not gate_blockers for rid in RELEASES.values()}
    actual={(identity(r),r['model_release_id']) for r in scored}
    if len(actual)!=len(scored) or actual!=expected:raise ValueError('Scored-row coverage mismatch')
    quotes=[];scores=[]
    for k,r in index.items():
        if r['input_status']=='READY_FOR_RESEARCH_GATE' and not gate_blockers:continue
        reasons=sorted(set(filter(None,r['input_blockers'].split(';')))|set(gate_blockers))
        if not reasons:raise ValueError('Missing blocker reason')
        a,h=r['matchup'].split(' @ ');s=r['side']
        start=datetime.strptime(r['tip_ct'],'%Y-%m-%d %H:%M CT').replace(tzinfo=ZoneInfo('America/Chicago')).astimezone(timezone.utc).isoformat()
        q=QuoteSide('NFL',r['event_id'],start,a,h,r['market'],s,a if s=='Away' else h if s=='Home' else s,number(r['line']),number(r['odds']),r['capture_quote_id'],r['book_quote_utc'],r['quote_status'],'Bovada',r['source_url'])
        quotes.append(q)
        for role,rid in RELEASES.items():scores.append(ScoreRow(rid,q.quote_id,BLOCKED,reason=';'.join(reasons),recorded_role=role,adjusted_kelly_null_reason='NO_CALIBRATED_MODEL_PROBABILITY'))
    result=list(scored)+assemble(quotes,scores,authority=None,releases=list(RELEASES.values()))
    for r in result:
        q=index[identity(r)]
        r.update(quote_id=q['capture_quote_id'],release_wager_authorized=False,release_scoring_authority=False,new_vs_previous='NO_PREVIOUS_SHEET')
        for key in ('capture_quote_id','source_attempt_id','raw_sha256','quote_observed_utc','snapshot_as_of_utc','quote_timestamp_basis','source_url','game_key','price_id','market_id','outcome_id','input_status','input_blockers','original_status_detail'):r['nfl_'+key]=q[key] or None
        if r['status']=='PRODUCTION_QUALIFIED':raise ValueError('Unexpected authorization')
    if len(result)!=2*len(captured):raise ValueError('Incomplete shared sheet')
    return sort_rows(result)

def run_external_v1(archive,capture,history,reference,season,week,cutoff,output,*,final_observations=None,nfelo=None,research_replay=False,timeout=180):
    if season!=2026 or not 8<=week<=18:raise ValueError('Supported external scope: 2026 regular season weeks 8–18')
    output=Path(output).resolve();output.mkdir(parents=True,exist_ok=False)
    report=dict(status='FAILED',production_authority=False,wagering_authorized=False,archive_sha256=ARCHIVE_SHA256,research_replay_requested=research_replay,season=season,week=week,cutoff_utc=cutoff)
    try:
        with tempfile.TemporaryDirectory(prefix='nfl-v1-external-') as temp:
            root=Path(temp);report['verified_payload_files']=extract_verified(archive,root)
            ext=root/'external';ext.mkdir();hashes={};args=[]
            for label,src in {'history':history,'reference':reference,'final-observations':final_observations,'nfelo':nfelo}.items():
                if src is None:continue
                data=Path(src).read_bytes();dst=ext/(label+'.csv');dst.write_bytes(data);hashes[label]=sha(data);args+=['--'+label,str(dst.relative_to(root))]
            report['external_input_hashes']=hashes
            norm=ext/'normalized';report['capture_report']=normalize(capture,ext/'reference.csv',season,week,cutoff,norm);shutil.copytree(norm,output/'normalized')
            captured=read(norm/'all_capture_contracts.csv');ready=read(norm/'v1_quotes.csv');report['normalized_quote_sha256']=sha((norm/'v1_quotes.csv').read_bytes())
            blocks=[];scored=[];source=root/'external_score'
            if not ready:blocks=['NO_COMPLETE_ELIGIBLE_CAPTURE_GAMES']
            else:
                cmd=[sys.executable,'-B','nfl_run_betsheet.py','--runner','frozen/nfl_score_week11.py','--models','inputs/models.json','--segment-archive','inputs/segment_archive.zip','--quotes','external/normalized/v1_quotes.csv','--season',str(season),'--week',str(week),'--cutoff',cutoff,'--output','external_score',*args]
                if research_replay:cmd.append('--research-replay')
                child_env=os.environ.copy();child_env.update(PYTHONUTF8='1',PYTHONIOENCODING='utf-8',ARTIFACT_TOOL_RPC_DAEMON_STARTUP_TIMEOUT_S='120')
                done=subprocess.run(cmd,cwd=root,capture_output=True,text=True,timeout=timeout,env=child_env);report['returncode']=done.returncode;(output/'runner.log').write_text(done.stdout+'\n'+done.stderr,encoding='utf-8')
                audit=json.loads((source/'chronology_report.json').read_text()) if (source/'chronology_report.json').is_file() else None
                if done.returncode==2:
                    if not audit or audit.get('execution_decision')!='BLOCKED_NO_SCORING' or {p.name for p in source.iterdir()}!={'chronology_report.json'}:raise ValueError('Unexpected gate output')
                    blocks=audit['blockers'];shutil.copyfile(source/'chronology_report.json',output/'chronology_report.json')
                elif done.returncode:raise RuntimeError('External V1 runner failed: '+str(done.returncode))
                else:
                    if not audit or audit.get('execution_decision') not in ('INPUT_GATES_PASSED_NOT_CERTIFIED','RESEARCH_REPLAY_WITH_PROVENANCE_GAPS'):raise ValueError('Unexpected scoring gate result')
                    if any(audit['source_hashes'].get(k.replace('-','_'))!=v for k,v in hashes.items()) or audit['source_hashes']['quotes']!=report['normalized_quote_sha256']:raise ValueError('Scorer input hash mismatch')
                    with zipfile.ZipFile(source/'betsheet.xlsx') as z:
                        if z.testzip() is not None:raise ValueError('Corrupt workbook')
                    scored=adapt(ready,read(source/'ledger.csv'));report['scorer_output_hashes']={p.name:sha(p.read_bytes()) for p in sorted(source.iterdir()) if p.is_file()}
            result=complete_sheet(captured,scored,blocks)
            report.update(status='BLOCKED_NO_SCORING' if blocks else 'EXTERNAL_REPLAY_NOT_CERTIFIED',blockers=blocks,model_rows=len(result),scorer_rows=len(scored),blocked_model_rows=len(result)-len(scored))
            name='blocked_sheet.csv' if blocks else 'shared_sheet.csv';fields=list(COLUMNS)+sorted(set().union(*(r.keys() for r in result))-set(COLUMNS))
            with (output/name).open('x',newline='',encoding='utf-8') as f:
                w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(result)
            report['sheet_sha256']=sha((output/name).read_bytes())
            if not blocks:shutil.copytree(source,output/'v1_output')
            return report
    except Exception as exc:
        for name in ('shared_sheet.csv','blocked_sheet.csv'):(output/name).unlink(missing_ok=True)
        if (output/'v1_output').exists():shutil.rmtree(output/'v1_output')
        report.update(status='FAILED',error=str(exc));raise
    finally:(output/'run_report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('archive','capture','history','reference','output'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--season',type=int,required=True);p.add_argument('--week',type=int,required=True);p.add_argument('--cutoff',required=True)
    p.add_argument('--final-observations',type=Path);p.add_argument('--nfelo',type=Path);p.add_argument('--research-replay',action='store_true')
    a=p.parse_args();r=run_external_v1(a.archive,a.capture,a.history,a.reference,a.season,a.week,a.cutoff,a.output,final_observations=a.final_observations,nfelo=a.nfelo,research_replay=a.research_replay)
    print(json.dumps(r,indent=2));return 2 if r['status']=='BLOCKED_NO_SCORING' else 0
if __name__=='__main__':raise SystemExit(main())
