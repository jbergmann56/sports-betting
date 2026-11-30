"""Retryable Excel delivery from a verified, immutable NHL scoring run.

No quote retrieval, scorer execution or database access. A failed delivery
never edits the scoring receipt or its inputs. Every attempt has a receipt.
"""
import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath

from . import inline_export as ie, pasted_board as pb

COMPLETE={'COMPLETE_OFFLINE_RESEARCH','COMPLETE_PARTIAL_OFFLINE_RESEARCH'}
PLAN='excel_delivery_manifest.json'
SCORING_RECEIPT='paste_run_receipt.json'
DELIVERY_FAILED=2


def utcnow():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def safe(root,name):
    p=PurePosixPath(name)
    if not name or p.is_absolute() or '..' in p.parts or '\\' in name or ':' in name:
        raise ValueError('unsafe delivery input path')
    f=root.joinpath(*p.parts)
    if not f.resolve().is_relative_to(root.resolve()) or not f.is_file():
        raise ValueError('missing or escaped delivery input: '+name)
    return f


def digest(path):return pb.sha(path.read_bytes())


def write_new(path,obj):
    with path.open('x',encoding='utf-8') as f:
        json.dump(obj,f,indent=2,sort_keys=True)


def create_manifest(root,receipt,daily):
    """Called after native scoring and derived row conservation passed."""
    root=Path(root).resolve()
    if receipt['status'] not in COMPLETE:raise ValueError('scoring not complete')
    source='native/run/scored/all_scored_with_pnl.csv'
    combined='all_rows_with_blocked.csv' if receipt.get('partial_slate') else source
    # Bind every input the renderer reads, including optional diagnostics.
    files={SCORING_RECEIPT,'native/daily_receipt.json','native/intake/board.json',source,combined,
           'paste_intake/raw.txt','paste_intake/schedule.json','paste_intake/board.json'}
    for name in daily['outputs']:
        files.add('native/run/scored/'+name)
    for _,name in ie.DIAGNOSTICS:
        p='native/run/scored/'+name
        if (root/p).exists():files.add(p)
    for name in ('gs.json','coverage.json','capture_evidence.json','official_raw.json'):
        p='paste_intake/'+name
        if (root/p).exists():files.add(p)
    hashes={name:digest(safe(root,name)) for name in sorted(files)}
    for name,h in daily['outputs'].items():
        if hashes['native/run/scored/'+name]!=h:raise ValueError('native output digest changed')
    native_board_hash=daily.get('intake',{}).get('normalized_sha256')
    if native_board_hash and hashes['native/intake/board.json']!=native_board_hash:
        raise ValueError('native normalized board digest changed')
    for key,name in [('raw_sha256','paste_intake/raw.txt'),('schedule_sha256','paste_intake/schedule.json'),
                     ('board_sha256','paste_intake/board.json'),('gs_sha256','paste_intake/gs.json'),
                     ('coverage_sha256','paste_intake/coverage.json'),('capture_evidence_sha256','paste_intake/capture_evidence.json'),
                     ('official_schedule_raw_sha256','paste_intake/official_raw.json'),
                     ('all_rows_with_blocked_sha256','all_rows_with_blocked.csv')]:
        if key in receipt and hashes.get(name)!=receipt[key]:raise ValueError('scoring input digest changed: '+name)
    plan={'format':'nhl-excel-delivery/1','inputs':hashes,'all_rows_path':combined,
          'counts':{k:receipt[k] for k in ('all_rows','positive_rows','gs_rows')},
          'scoring_status':receipt['status']}
    write_new(root/PLAN,plan)
    return plan


def load_verified(root):
    root=Path(root).resolve()
    plan=json.loads(safe(root,PLAN).read_text())
    if plan['format']!='nhl-excel-delivery/1':raise ValueError('unsupported delivery manifest')
    hashes=plan['inputs']
    for name,h in hashes.items():
        if digest(safe(root,name))!=h:raise ValueError('delivery input checksum mismatch: '+name)
    receipt=json.loads(safe(root,SCORING_RECEIPT).read_text())
    daily=json.loads(safe(root,'native/daily_receipt.json').read_text())
    if receipt['status'] not in COMPLETE or receipt['status']!=plan['scoring_status'] or daily['status']!='COMPLETE_OFFLINE_RESEARCH':
        raise ValueError('unaccepted scoring receipt')
    expected_paths={SCORING_RECEIPT,'native/daily_receipt.json','native/intake/board.json',
                    'native/run/scored/all_scored_with_pnl.csv',plan['all_rows_path'],
                    'paste_intake/raw.txt','paste_intake/schedule.json','paste_intake/board.json'}
    for name,h in daily['outputs'].items():
        key='native/run/scored/'+name
        expected_paths.add(key)
        if hashes.get(key)!=h:raise ValueError('native output not pinned')
    for _,name in ie.DIAGNOSTICS:
        key='native/run/scored/'+name
        if (root/key).exists():expected_paths.add(key)
    for name in ('gs.json','coverage.json','capture_evidence.json','official_raw.json'):
        key='paste_intake/'+name
        if (root/key).exists():expected_paths.add(key)
    if set(hashes)!=expected_paths:raise ValueError('delivery input coverage mismatch')
    native_board_hash=daily.get('intake',{}).get('normalized_sha256')
    if native_board_hash and hashes['native/intake/board.json']!=native_board_hash:
        raise ValueError('native normalized board digest mismatch')
    expected='all_rows_with_blocked.csv' if receipt.get('partial_slate') else 'native/run/scored/all_scored_with_pnl.csv'
    if plan['all_rows_path']!=expected:raise ValueError('incorrect all-row authority')
    for key,name in [('raw_sha256','paste_intake/raw.txt'),('schedule_sha256','paste_intake/schedule.json'),
                     ('board_sha256','paste_intake/board.json'),('gs_sha256','paste_intake/gs.json'),
                     ('coverage_sha256','paste_intake/coverage.json'),('capture_evidence_sha256','paste_intake/capture_evidence.json'),
                     ('official_schedule_raw_sha256','paste_intake/official_raw.json'),
                     ('all_rows_with_blocked_sha256','all_rows_with_blocked.csv')]:
        if key in receipt and hashes.get(name)!=receipt[key]:raise ValueError('scoring receipt digest mismatch')
    headers,rows=ie.read(safe(root,expected))
    from .output_contract import ordered_views
    ordered_views(headers,rows)
    counts={'all_rows':len(rows),'positive_rows':sum(bool(r.get('internal_ev')) and float(r['internal_ev'])>0 for r in rows),
            'gs_rows':sum(r['market'].startswith('GS ') for r in rows)}
    if counts!=plan['counts'] or counts!={k:receipt[k] for k in counts}:
        raise ValueError('delivery record counts mismatch')
    return plan,receipt,daily


def worker(root,destination):
    root=Path(root).resolve()
    plan,receipt,daily=load_verified(root)
    ie.build(root/'native/run/scored',root/'native/intake/board.json',receipt,daily,destination,
             all_rows_path=safe(root,plan['all_rows_path']))


def deliver(root,timeout=180, *, runner=subprocess.run):
    """Separate process, bounded render time, verified atomic publication."""
    from .run_paste import verify_workbook
    root=Path(root).resolve()
    if not 1<=timeout<=1800:raise ValueError('invalid export timeout')
    attempts=root/'delivery_attempts';attempts.mkdir(exist_ok=True)
    attempt=Path(tempfile.mkdtemp(prefix='excel-',dir=attempts))
    staged=attempt/'staged.xlsx';final=root/'betsheet.xlsx'
    report={'status':'STARTED','started_utc':utcnow(),'score_receipt_unchanged':True,
            'live_certified':False}
    # An external process kill cannot execute finally. Persist the start first;
    # a start without a final receipt is incomplete, not evidence of failure or success.
    write_new(attempt/'started.json',report)
    try:
        plan,receipt,_=load_verified(root)
        plan_hash=digest(root/PLAN)
        report.update(manifest_sha256=plan_hash,scoring_status=receipt['status'])
        if final.exists():raise FileExistsError('betsheet.xlsx already exists; refusing overwrite')
        with (attempt/'renderer.log').open('wb') as log:
            runner([sys.executable,'-m','gambling.betsheets.nhl.delivery','--worker',str(root),str(staged)],
                   stdout=log,stderr=subprocess.STDOUT,timeout=timeout,check=True)
        # Recheck after rendering; a changed input must not be published.
        load_verified(root)
        if digest(root/PLAN)!=plan_hash:raise ValueError('delivery manifest changed during rendering')
        report['worksheets']=verify_workbook(staged,plan['counts'])
        from .output_contract import verify
        headers,rows=ie.read(safe(root,plan['all_rows_path']))
        report['standard_view_cells_verified']=verify(staged,headers,rows)
        report['workbook_sha256']=digest(staged)
        os.link(staged,final)  # same-filesystem, atomic, never overwrites another delivery
        report['status']='COMPLETE'
        return 0
    except (Exception,KeyboardInterrupt) as ex:
        report.update(status='DELIVERY_FAILED',error_type=type(ex).__name__,error=str(ex))
        return DELIVERY_FAILED
    finally:
        report['finished_utc']=utcnow()
        write_new(attempt/'receipt.json',report)


def main(argv=None):
    args=list(sys.argv[1:] if argv is None else argv)
    if args and args[0]=='--worker':
        if len(args)!=3:raise ValueError('worker arguments')
        worker(Path(args[1]),Path(args[2]));return 0
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run-dir',type=Path,required=True)
    p.add_argument('--timeout',type=int,default=180)
    a=p.parse_args(args)
    return deliver(a.run_dir,a.timeout)


if __name__=='__main__':raise SystemExit(main())
