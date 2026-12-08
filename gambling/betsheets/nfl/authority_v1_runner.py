"""Invoke the pinned NFL V1 archived-replay contract from the application.

No database, network, live-input fallback, or wagering authority. A fresh output
folder is required; strict chronology validation is the default.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tempfile
import zipfile

from gambling.betsheets.nfl.authority_v1 import build_authority_v1_sheet
from gambling.scoring.sheet import COLUMNS

ARCHIVE_SHA256 = '6431b1f6e4861e308f203ef4cf9f8f869d921a7779307c43e16c0a8265d297d3'
BOARDS = {
    'replay11': (11, 'week11_quotes.csv', None, ('--nfelo', 'inputs/nov18_nfelo.csv')),
    'replay12': (12, 'quotes.csv', None, ('--push-proxy', 'inputs/research_push_proxy.csv')),
    'nov17_replay': (11, 'nov17_quotes.csv', '2026-11-17T13:42:53.996078+00:00', ('--nfelo', 'inputs/nov18_nfelo.csv')),
    'nov18_replay': (11, 'nov18_quotes.csv', '2026-11-18T14:04:46.849511+00:00', ('--nfelo', 'inputs/nov18_nfelo.csv', '--previous-dir', 'nov17_replay', '--previous-quotes', 'inputs/nov17_quotes.csv')),
}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def extract_verified(archive, root):
    raw = Path(archive).read_bytes()
    if sha(raw) != ARCHIVE_SHA256:
        raise ValueError('V1 archive SHA-256 mismatch')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        manifest = json.loads(z.read('authority_manifest.json'))
        entries = manifest['files']
        names = z.namelist()
        if (manifest['release'] != 'NFL_BETSHEET_AUTHORITY_V1' or
            manifest['scope'] != 'REPRODUCIBLE_RESEARCH_SCORING_AND_PRESENTATION_ONLY' or
            manifest['production_authority'] is not False or manifest['wagering_authorized'] is not False or
            len(entries) != 83 or len(names) != len(set(names)) or set(names) != set(entries) | {'authority_manifest.json'}):
            raise ValueError('Unexpected V1 manifest')
        for name, digest in entries.items():
            p = PurePosixPath(name)
            if p.is_absolute() or '..' in p.parts or '\\' in name or ':' in name:
                raise ValueError('Unsafe archive path')
            data = z.read(name)
            if sha(data) != digest:
                raise ValueError('Payload checksum mismatch: ' + name)
            dst = root / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(data)
    return len(entries)

def command(board, research):
    week, quotes, cutoff, extras = BOARDS[board]
    args = [sys.executable, '-B', 'nfl_run_betsheet.py', '--history', 'inputs/history.csv',
            '--runner', 'frozen/nfl_score_week11.py', '--models', 'inputs/models.json',
            '--season', '2026', '--segment-archive', 'inputs/segment_archive.zip',
            '--reference', 'inputs/reconciled_reference.csv', '--final-observations', 'inputs/archived_final_observations.csv',
            '--quotes', 'inputs/'+quotes, '--week', str(week), '--output', board, *extras]
    if cutoff: args += ['--cutoff', cutoff]
    if research: args += ['--research-replay']
    return args

def run_authority_v1(archive, board, output, *, research_replay=False, timeout=180):
    """Return a run report, not authorized picks. Only the four pinned boards are supported."""
    if board not in BOARDS: raise ValueError('Unknown archived V1 board')
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    report = {'board':board, 'archive_sha256':ARCHIVE_SHA256, 'research_replay_requested':research_replay,
              'production_authority':False, 'wagering_authorized':False, 'status':'FAILED', 'executions':[]}
    try:
        with tempfile.TemporaryDirectory(prefix='nfl-v1-') as temp:
            root = Path(temp)
            report['verified_payload_files'] = extract_verified(archive, root)
            # Previous board is required only for the explicitly requested research comparison.
            boards = ['nov17_replay', board] if board == 'nov18_replay' and research_replay else [board]
            expected = json.loads((root/'authority_validation/output_hashes.json').read_text())
            for name in boards:
                args = command(name,research_replay)
                done = subprocess.run(args,cwd=root,capture_output=True,text=True,timeout=timeout)
                report['executions'].append({'board':name,'returncode':done.returncode,'args':args[1:]})
                (output/(name+'.log')).write_text(done.stdout+'\n'+done.stderr,encoding='utf-8')
                source = root/name
                if done.returncode == 2:
                    audit = json.loads((source/'chronology_report.json').read_text())
                    if audit.get('execution_decision')!='BLOCKED_NO_SCORING' or set(p.name for p in source.iterdir())!={'chronology_report.json'}:
                        raise ValueError('Unexpected blocked output')
                    shutil.copyfile(source/'chronology_report.json',output/'chronology_report.json')
                    report.update(status='BLOCKED_NO_SCORING',blockers=audit['blockers'],model_rows=0)
                    return report
                if done.returncode: raise RuntimeError(f'V1 runner failed: {done.returncode}')
                hashes={k:v for k,v in expected.items() if k.startswith(name+'/')}
                if not hashes or any(sha((root/k).read_bytes())!=v for k,v in hashes.items()):
                    raise ValueError('Deterministic replay output mismatch: '+name)
                with zipfile.ZipFile(source/'betsheet.xlsx') as z:
                    if z.testzip() is not None: raise ValueError('Corrupt Excel output')
                report['executions'][-1]['verified_outputs']=len(hashes)
            rows=build_authority_v1_sheet(root/'inputs'/BOARDS[board][1], root/board/'ledger.csv')
            if any(r['release_wager_authorized'] is not False or r['status']=='PRODUCTION_QUALIFIED' for r in rows):
                raise ValueError('Unexpected authorization')
            fields=list(COLUMNS)+sorted(set().union(*(r.keys() for r in rows))-set(COLUMNS))
            with (output/'shared_sheet.csv').open('w',newline='',encoding='utf-8') as f:
                writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)
            shutil.copytree(root/board,output/'v1_output')
            report.update(status='RESEARCH_REPLAY_VERIFIED_NOT_CERTIFIED',model_rows=len(rows),
                          shared_sheet_sha256=sha((output/'shared_sheet.csv').read_bytes()))
            return report
    except Exception as exc:
        # Never leave a consumable sheet behind when the invocation fails.
        (output/'shared_sheet.csv').unlink(missing_ok=True)
        if (output/'v1_output').exists(): shutil.rmtree(output/'v1_output')
        report['error']=str(exc)
        raise
    finally:
        (output/'run_report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archive',type=Path,required=True);p.add_argument('--board',choices=BOARDS,required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--research-replay',action='store_true')
    a=p.parse_args(); report=run_authority_v1(a.archive,a.board,a.output,research_replay=a.research_replay)
    print(json.dumps(report,indent=2));return 2 if report['status']=='BLOCKED_NO_SCORING' else 0

if __name__=='__main__': raise SystemExit(main())
