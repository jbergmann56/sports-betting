"""Retryable mixed-date workbook from accepted per-date scoring ledgers."""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from . import delivery, inline_export as ie, mixed_delivery as md, output_contract as oc
from .publication import publish_new

FILENAME = 'betsheet.xlsx'


def verified(root):
    """Check combined files against a fresh reconstruction of accepted inputs."""
    root = Path(root).resolve()
    result = md.collect(root)
    out = root/'combined'
    receipt_path = delivery.safe(out,'receipt.json')
    receipt = json.loads(receipt_path.read_text())
    if (receipt['format'] != 'nhl-mixed-date-delivery-receipt/1'
            or receipt['status'] != 'COMPLETE_CSV_JSON'
            or receipt['dispatch_sha256'] != result['dispatch_sha256']
            or receipt['counts'] != result['counts']
            or receipt.get('wager_authorization') is not False):
        raise ValueError('unaccepted combined delivery')
    expected = {'all_scored.csv':'all_rows','positive_ev.csv':'positive_rows'}
    if set(receipt['files']) != {*expected,'betsheet.json'}:
        raise ValueError('combined file coverage mismatch')
    for name,digest in receipt['files'].items():
        if delivery.digest(delivery.safe(out,name)) != digest:
            raise ValueError('combined file digest mismatch: '+name)
    for name,key in expected.items():
        fields,rows = ie.read(delivery.safe(out,name))
        if fields != result['fields'] or rows != result[key]:
            raise ValueError('combined CSV differs from accepted scores')
    if json.loads(delivery.safe(out,'betsheet.json').read_text()) != result:
        raise ValueError('combined JSON differs from accepted scores')
    return result,delivery.digest(receipt_path)


def views(result):
    fields = [('Slate date (CT)','slate_date')]+ie.FIELDS
    def dated(rows):
        return [dict(r,slate_date=r['slate_date']+' (CT)') for r in rows]
    notes = []
    for day,source in result['sources'].items():
        h=source['history']; p=source['actual_cash_pnl']
        notes.append(dict(slate_date=day+' (CT)',history_cutoff=h['cutoff_exclusive']+' (CT)',
                          history_games=str(h['games_before_cutoff']),
                          last_result=str(h['latest_result_date'])+' (source)',
                          actual_cutoff=', '.join(p['last_settlement_dates']) or 'No sample',
                          all_rows=str(source['counts']['all_rows']),
                          positive_rows=str(source['counts']['positive_rows']),
                          gs_rows=str(source['counts']['gs_rows']),
                          manifest_sha256=source['manifest_sha256'],score_sha256=source['score_sha256']))
    return [('Inline Betsheet',fields,dated(result['positive_rows'])),
            ('Inline All Scored',fields,dated(result['all_rows'])),
            ('Grand Salami',fields,dated(result['grand_salami'])),
            ('Date Readiness',[(k.replace('_',' ').title(),k) for k in notes[0]],notes),
            ('Audit and Notes',[('Topic','Topic'),('Value','Value')],[
                {'Topic':'Status','Value':'Offline research only; no wagering authorization'},
                {'Topic':'Actual P&L','Value':'Cash dollars; overlapping segments are not additive. GS P&L is market-side.'},
                {'Topic':'Kelly','Value':'Full Kelly diagnostic; missing Adjusted Kelly is not zero.'},
                {'Topic':'Chronology','Value':'Per-date historical cutoffs; coverage not certified.'},
                {'Topic':'Dispatch SHA-256','Value':result['dispatch_sha256']}])]


def worker(root,destination):
    from artifact_tool import Workbook, SpreadsheetFile
    result,_ = verified(root)
    destination=Path(destination)
    if destination.exists():
        raise FileExistsError(destination)
    wb=Workbook.create()
    for name,fields,rows in views(result):
        if name=='Grand Salami' and not rows:
            fields=[('Status','Status')]; rows=[{'Status':'NOT SUPPLIED'}]
        ie.add_tab(wb,name,fields,rows)
    SpreadsheetFile.export_xlsx(wb).save(str(destination))


def deliver(root,timeout=180,*,runner=subprocess.run):
    root=Path(root).resolve()
    if not 1<=timeout<=1800:
        raise ValueError('invalid export timeout')
    out=root/'combined'
    if not out.is_dir():
        raise ValueError('combined CSV/JSON delivery required')
    attempts=out/'excel_attempts'; attempts.mkdir(exist_ok=True)
    attempt=Path(tempfile.mkdtemp(prefix='excel-',dir=attempts))
    staged=attempt/'staged.xlsx'
    report=dict(status='STARTED',started_utc=delivery.utcnow(),source_receipts_unchanged=True,
                wager_authorization=False)
    delivery.write_new(attempt/'started.json',report)
    try:
        result,receipt_hash=verified(root)
        report['combined_receipt_sha256']=receipt_hash
        if (out/FILENAME).exists():
            raise FileExistsError('combined workbook already exists')
        with (attempt/'renderer.log').open('wb') as log:
            runner([sys.executable,'-m','gambling.betsheets.nhl.mixed_excel','--worker',str(root),str(staged)],
                   stdout=log,stderr=subprocess.STDOUT,timeout=timeout,check=True)
        if verified(root)!=(result,receipt_hash):
            raise ValueError('combined source changed during render')
        report['cells_verified']=oc.verify_views(staged,views(result))
        report['workbook_sha256']=delivery.digest(staged)
        publish_new(staged,out/FILENAME)
        report['status']='COMPLETE'
        return 0
    except (Exception,KeyboardInterrupt) as exc:
        report.update(status='DELIVERY_FAILED',error_type=type(exc).__name__,error=str(exc))
        return delivery.DELIVERY_FAILED
    finally:
        report['finished_utc']=delivery.utcnow()
        delivery.write_new(attempt/'receipt.json',report)


def main(argv=None):
    args=list(sys.argv[1:] if argv is None else argv)
    if args and args[0]=='--worker':
        if len(args)!=3:
            raise ValueError('worker arguments')
        worker(Path(args[1]),Path(args[2]))
        return 0
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run-dir',type=Path,required=True)
    p.add_argument('--timeout',type=int,default=180)
    a=p.parse_args(args)
    return deliver(a.run_dir,a.timeout)


if __name__=='__main__':
    raise SystemExit(main())
