"""Partition canonical manual NHL boards into independently dated scoring inputs."""
import datetime as dt
import re
from . import pasted_board as pb


def partition(raw):
    """Preserve quote tokens; reject missing dates and orphan/duplicate GS headers.

    The caller must first normalize copied formatting into the existing 15-line
    game blocks and supported 13/17-line Grand Salami headers. No date inference.
    """
    lines = [line.strip() for line in raw.decode('utf-8-sig').splitlines() if line.strip()]
    if lines and lines[-1] == 'American Odds':
        lines.pop()
    games, aggregates, seen = {}, {}, set()
    i = 0
    while i < len(lines):
        if lines[i] in ('Spread','iSpread'):
            candidates = []
            for n in (13,17):
                if i+n <= len(lines):
                    match = re.fullmatch(r'NHL Grand Salami - (\d{2}/\d{2}/\d{2}) - All games must go official time', lines[i+n-1])
                    if match:
                        candidates.append((n,dt.datetime.strptime(match[1],'%m/%d/%y').date()))
            if len(candidates) != 1:
                raise ValueError('invalid Grand Salami header')
            n, day = candidates[0]
            header = lines[i:i+n]
            pb.parse_gs_header(header,day)
            key = day.isoformat()
            if key in aggregates:
                raise ValueError('duplicate Grand Salami date')
            aggregates[key] = header
            i += n
            continue
        block = lines[i:i+15]
        if len(block) != 15:
            raise ValueError('incomplete dated game block')
        key = dt.datetime.strptime(block[0],'%m/%d/%Y').date().isoformat()
        dt.datetime.strptime(block[1],'%I:%M %p')
        if block[12] not in pb.TEAMS or block[13] not in pb.TEAMS or not re.fullmatch(r'\+\s*\d+',block[14]):
            raise ValueError('invalid team or market count in dated block')
        identity = (key,pb.TEAMS[block[12]],pb.TEAMS[block[13]])
        if identity in seen or identity[1] == identity[2]:
            raise ValueError('duplicate or invalid dated matchup')
        seen.add(identity)
        games.setdefault(key,[]).extend(block)
        i += 15
    if not games or set(aggregates)-set(games):
        raise ValueError('missing games for supplied slate date')
    return {day: ('\n'.join(aggregates.get(day,[])+games[day])+'\n').encode('utf-8') for day in sorted(games)}


def dispatch(raw, *, schedules, external_specs, archive, nhl_db, accounts_db,
             history_start, output, archived_csv=None, saved_dir=None,
             csv_only=False, allow_partial=False, runner=None):
    """Run one independent historical refresh and scoring command per slate date.

    All input partitions are materialized before the first run. Each date retains
    its own verified outputs and history evidence; a failed date cannot silently
    disappear. No combined workbook or display is asserted by this dispatcher.
    """
    import csv
    import io
    import json
    from pathlib import Path
    if runner is None:
        from .run_with_history import main as runner
    parts = partition(raw)
    if set(schedules) != set(parts) or set(external_specs)-set(parts):
        raise ValueError('date-specific input coverage mismatch')
    if archived_csv is not None and saved_dir is not None:
        raise ValueError('choose one historical source mode')
    start = dt.date.fromisoformat(history_start)
    if start >= dt.date.fromisoformat(min(parts)):
        raise ValueError('history start must precede each slate')
    if Path(nhl_db).resolve() == Path(accounts_db).resolve():
        raise ValueError('state and accounts databases must be distinct')
    for path in (archive,nhl_db,accounts_db,*schedules.values(),
                 *(p for paths in external_specs.values() for p in paths)):
        if not Path(path).is_file():
            raise FileNotFoundError(path)
    for day,path in schedules.items():
        if json.loads(Path(path).read_text(encoding='utf-8'))['date_ct'] != day:
            raise ValueError('schedule date mismatch')
    history_inputs = {}
    history_source_hash = None
    if archived_csv is not None:
        source = Path(archived_csv).read_bytes()
        history_source_hash = pb.sha(source)
        reader = csv.DictReader(io.StringIO(source.decode('utf-8-sig'),newline=''))
        fields = reader.fieldnames
        if not fields or 'date' not in fields or len(fields)!=len(set(fields)):
            raise ValueError('invalid historical CSV header')
        dated = []
        for row in reader:
            if None in row or any(v is None for v in row.values()):
                raise ValueError('ragged historical CSV row')
            dated.append((dt.date.fromisoformat(row['date']),row))
        for day in parts:
            cutoff = dt.date.fromisoformat(day)
            selected = [row for date,row in dated if date < cutoff]
            if not selected:
                raise ValueError('no historical CSV rows before '+day)
            stream = io.StringIO(newline='')
            writer = csv.DictWriter(stream,fieldnames=fields)
            writer.writeheader(); writer.writerows(selected)
            history_inputs[day] = stream.getvalue().encode('utf-8')
    out = Path(output).resolve()
    out.mkdir(parents=True,exist_ok=False)
    (out/'raw.txt').write_bytes(raw)
    inputs = out/'inputs'
    inputs.mkdir()
    for day,data in parts.items():
        (inputs/(day+'.txt')).write_bytes(data)
    if history_inputs:
        history_dir = out/'history_inputs'
        history_dir.mkdir()
        for day,data in history_inputs.items():
            (history_dir/(day+'.csv')).write_bytes(data)
    report = dict(format='nhl-mixed-date-dispatch/1',raw_sha256=pb.sha(raw),
                  historical_source_sha256=history_source_hash,
                  status='STARTED',dates={},combined_delivery=False,
                  live_certified=False,wager_authorization=False)
    for day,data in parts.items():
        entry = dict(status='STARTED',input_sha256=pb.sha(data),history_cutoff_exclusive=day)
        report['dates'][day] = entry
        args = ['--date',day,'--history-start',history_start,'--archive',str(archive),
                '--nhl-db',str(nhl_db),'--accounts-db',str(accounts_db),
                '--paste',str(inputs/(day+'.txt')),'--schedule',str(schedules[day]),
                '--output',str(out/day)]
        if archived_csv is not None:
            path = history_dir/(day+'.csv')
            entry['historical_csv_sha256'] = pb.sha(history_inputs[day])
            args.extend(['--archived-csv',str(path)])
        if saved_dir is not None: args.extend(['--saved-dir',str(saved_dir)])
        for path in external_specs.get(day,[]): args.extend(['--external-spec',str(path)])
        if csv_only: args.append('--csv-only')
        if allow_partial: args.append('--allow-partial')
        try:
            code = runner(args)
            entry.update(status='COMPLETE' if code==0 else 'FAILED',exit_code=code)
        except Exception as exc:
            entry.update(status='FAILED',error_type=type(exc).__name__,error=str(exc))
    report['status'] = 'COMPLETE' if all(e['status']=='COMPLETE' for e in report['dates'].values()) else 'PARTIAL_OR_FAILED'
    with (out/'dispatch_receipt.json').open('x',encoding='utf-8') as stream:
        json.dump(report,stream,indent=2,allow_nan=False)
    return report
