"""Combine independently accepted mixed-date NHL runs without rescoring."""
import csv
import datetime as dt
import io
import json
from pathlib import Path

from gambling.betsheets.display import display_view
from . import delivery, inline_export as ie, mixed_date, pasted_board as pb, readiness
from .display_adapter import normalize


def collect(root):
    """Verify partition, per-date history, manifests and conserved output rows."""
    root = Path(root).resolve()
    receipt_path = delivery.safe(root,'dispatch_receipt.json')
    receipt_hash = delivery.digest(receipt_path)
    receipt = json.loads(receipt_path.read_text())
    raw = delivery.safe(root,'raw.txt').read_bytes()
    parts = mixed_date.partition(raw)
    if (receipt['format'] != 'nhl-mixed-date-dispatch/1' or receipt['status'] != 'COMPLETE'
            or receipt['raw_sha256'] != pb.sha(raw) or set(receipt['dates']) != set(parts)):
        raise ValueError('mixed-date dispatch is not fully accepted')
    headers, rows, normalized, sources = None, [], [], {}
    for day,data in parts.items():
        entry = receipt['dates'][day]
        if (entry['status'] != 'COMPLETE' or entry['history_cutoff_exclusive'] != day
                or entry['input_sha256'] != pb.sha(data)
                or delivery.safe(root,'inputs/'+day+'.txt').read_bytes() != data):
            raise ValueError('mixed-date partition evidence mismatch')
        day_root = root/day
        history_path = delivery.safe(day_root,'history/update_receipt.json')
        history = json.loads(history_path.read_text())
        link = json.loads(delivery.safe(day_root,'workflow_inputs.json').read_text())
        if (history['status'] != 'COMPLETE_STAGED' or history['cutoff_exclusive'] != day
                or link['history_receipt_sha256'] != delivery.digest(history_path)
                or link['staged_db_sha256'] != delivery.digest(delivery.safe(day_root,'history/nhl.sqlite'))):
            raise ValueError('mixed-date historical evidence mismatch')
        if 'historical_csv_sha256' in entry:
            if (entry['historical_csv_sha256'] != history.get('archived_csv_sha256')
                    or entry['historical_csv_sha256'] != delivery.digest(delivery.safe(root,'history_inputs/'+day+'.csv'))):
                raise ValueError('mixed-date historical CSV evidence mismatch')
        scoring = day_root/'scoring'
        plan, scored, daily = delivery.load_verified(scoring)
        report = readiness.inspect(scoring)
        if (scored['date'] != day or daily['date'] != day or scored['raw_sha256'] != pb.sha(data)
                or report['history'].get('cutoff_exclusive') != day
                or report['history'].get('games_before_cutoff') != history['games_before_cutoff']):
            raise ValueError('mixed-date scoring chronology mismatch')
        source = delivery.safe(scoring,plan['all_rows_path'])
        source_bytes = source.read_bytes()
        if pb.sha(source_bytes) != plan['inputs'][plan['all_rows_path']]:
            raise ValueError('mixed-date score digest mismatch')
        reader = csv.DictReader(io.StringIO(source_bytes.decode('utf-8-sig'),newline=''))
        fields, native = reader.fieldnames, list(reader)
        if headers is None:
            headers = fields
        if fields != headers or 'slate_date' in fields or len(native) != plan['counts']['all_rows']:
            raise ValueError('mixed-date row schema or count mismatch')
        for row in native:
            start = dt.datetime.fromisoformat(row['start_utc'].replace('Z','+00:00'))
            if start.tzinfo is None or start.astimezone(pb.CT).date().isoformat() != day:
                raise ValueError('mixed-date row starts outside its slate')
        dated = [dict(row,slate_date=day) for row in native]
        rows.extend(dated)
        normalized.extend(normalize(dated,slate_date=day))
        sources[day] = dict(manifest_sha256=report['manifest_sha256'],
                            score_sha256=pb.sha(source_bytes),counts=plan['counts'],
                            history=report['history'],actual_cash_pnl=report['actual_cash_pnl'])
        if delivery.load_verified(scoring) != (plan,scored,daily) or readiness.inspect(scoring) != report:
            raise ValueError('mixed-date scoring evidence changed')
    if delivery.digest(receipt_path) != receipt_hash:
        raise ValueError('mixed-date dispatch receipt changed')
    rows.sort(key=lambda r:(r['slate_date'],r['start_utc'],r['game'],r['market'],r['selection'],r['model']))
    positive = [r for r in rows if r['internal_ev'] and float(r['internal_ev'])>0]
    gs = [r for r in rows if r['market'].startswith('GS ')]
    view = display_view(normalized)
    counts = dict(all_rows=len(rows),positive_rows=len(positive),gs_rows=len(gs))
    if (view['total_signals'] != len(positive)
            or counts != {key:sum(source['counts'][key] for source in sources.values()) for key in counts}):
        raise ValueError('mixed-date row conservation mismatch')
    return dict(format='nhl-mixed-date-delivery/1',dispatch_sha256=receipt_hash,
                sources=sources,fields=['slate_date']+headers,counts=counts,
                all_rows=rows,positive_rows=positive,grand_salami=gs,view=view,
                live_certified=False,wager_authorization=False)


def publish(root):
    """Publish combined CSV/JSON only; original per-date files remain unchanged."""
    root = Path(root).resolve()
    result = collect(root)
    output = root/'combined'
    output.mkdir(exist_ok=False)
    files = {}
    for name,key in (('all_scored.csv','all_rows'),('positive_ev.csv','positive_rows')):
        path = output/name
        with path.open('x',newline='',encoding='utf-8') as stream:
            writer = csv.DictWriter(stream,fieldnames=result['fields'])
            writer.writeheader(); writer.writerows(result[key])
        files[name] = delivery.digest(path)
    path = output/'betsheet.json'
    delivery.write_new(path,result)
    files[path.name] = delivery.digest(path)
    if collect(root) != result:
        raise ValueError('mixed-date sources changed during delivery')
    delivery.write_new(output/'receipt.json',dict(format='nhl-mixed-date-delivery-receipt/1',
                       status='COMPLETE_CSV_JSON',counts=result['counts'],files=files,
                       dispatch_sha256=result['dispatch_sha256'],combined_excel=False,
                       wager_authorization=False))
    return result
