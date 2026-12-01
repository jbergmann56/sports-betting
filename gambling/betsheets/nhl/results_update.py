"""Stage a date range of completed NHL results using the frozen V11 importer.

The input database is never modified. Only a successful complete update
publishes nhl.sqlite for use by the existing daily runner.
"""
import argparse
import csv
import hashlib
import io
import datetime as dt
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path
from contextlib import closing

from .run_paste import stage
from .publication import publish_new


def dates(start, cutoff):
    first, end = map(dt.date.fromisoformat, (start, cutoff))
    if first >= end:
        raise ValueError("start must precede exclusive cutoff")
    return [(first + dt.timedelta(days=i)).isoformat()
            for i in range((end-first).days)]


def update(archive, source_db, output, *, start, cutoff, saved_dir=None, archived_csv=None):
    days = dates(start, cutoff)
    # Keep the caller's absolute spelling.  ``Path.resolve()`` asks Windows
    # to canonicalize the path and can change the case of an existing parent
    # directory (for example ``OpenAI.Codex``).  That makes subprocess
    # arguments unstable and breaks the documented path contract on a
    # case-insensitive filesystem.  We only need absolute paths here; no
    # symlink canonicalization is required by this staging boundary.
    source_db = Path(source_db).absolute()
    archive = Path(archive).absolute()
    output = Path(output).absolute()
    if not source_db.is_file() or not archive.is_file():
        raise FileNotFoundError("explicit archive and source DB required")
    if archived_csv is not None and saved_dir is not None:
        raise ValueError('choose one saved input mode')
    csv_bytes=None
    if archived_csv is not None:
        csv_bytes=Path(archived_csv).read_bytes()
        rows=list(csv.DictReader(io.StringIO(csv_bytes.decode('utf-8-sig'))))
        if not rows or any(dt.date.fromisoformat(r['date'])>=dt.date.fromisoformat(cutoff) for r in rows):
            raise ValueError('empty CSV or result at/after cutoff')
    if saved_dir is not None:
        saved_dir = Path(saved_dir).absolute()
        for day in days:
            if not (saved_dir / (day+".json")).is_file():
                raise FileNotFoundError("missing saved result date: "+day)
    output.mkdir(parents=True, exist_ok=False)
    receipt = dict(status="STARTED", start=start, cutoff_exclusive=cutoff,
                   dates=[], source_db_unchanged_by_design=True,
                   evidence="ARCHIVED_CSV_UNVERIFIED" if csv_bytes is not None else ("SAVED_UNVERIFIED" if saved_dir else "NATIVE_HTTP"),
                   coverage_certified=False)
    def save():
        (output/"update_receipt.json").write_text(json.dumps(receipt,indent=2))
    save()
    try:
        with tempfile.TemporaryDirectory(prefix="results-stage-",dir=output) as tmp:
            tmp=Path(tmp)
            frozen=tmp/"authority"
            receipt["verified_archive_members"]=stage(archive,frozen)
            db=tmp/"nhl.sqlite"
            # SQLite's backup API includes committed WAL pages in a consistent copy.
            with closing(sqlite3.connect(source_db.as_uri()+"?mode=ro",uri=True)) as src:
                if not src.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='games'").fetchone():
                    raise ValueError("source is not a frozen NHL state database")
                with closing(sqlite3.connect(db)) as dst:
                    src.backup(dst)
            env={k:v for k,v in os.environ.items() if not k.startswith("NHL_")}
            if csv_bytes is not None:
                snapshot=output/"archived_results.csv"
                snapshot.write_bytes(csv_bytes)
                receipt["archived_csv_sha256"]=hashlib.sha256(csv_bytes).hexdigest()
                cmd=[sys.executable,str(frozen/"sync_state.py"),"--db",str(db),
                     "import-csv","--cutoff",cutoff,"--results",str(snapshot)]
                result=subprocess.run(cmd,cwd=frozen,env=env,capture_output=True,text=True,timeout=90)
                (output/"csv_import.log").write_text(result.stdout+"\n"+result.stderr)
                if result.returncode:
                    raise RuntimeError("frozen CSV import failed")
                receipt["csv_import"]=json.loads(result.stdout)
                save()
            for day in ([] if csv_bytes is not None else days):
                evidence=output/"receipts"/day
                cmd=[sys.executable,str(frozen/"sync_state.py"),"--db",str(db)]
                if saved_dir is None:
                    cmd+=["fetch-native"]
                else:
                    cmd+=["import-native","--json",str(saved_dir/(day+".json"))]
                cmd+=["--date",day,"--cutoff",cutoff,"--receipts",str(evidence)]
                result=subprocess.run(cmd,cwd=frozen,env=env,capture_output=True,text=True,timeout=90)
                evidence.mkdir(parents=True,exist_ok=True)
                (evidence/"process.log").write_text(result.stdout+"\n"+result.stderr)
                if result.returncode:
                    raise RuntimeError("frozen result import failed: "+day)
                item=json.loads(result.stdout)
                receipt["dates"].append(item)
                if item.get("date")!=day or item.get("nonfinal_ids"):
                    raise ValueError("nonfinal or unmatched result date: "+day)
                save()
            with closing(sqlite3.connect(db)) as c:
                if c.execute("PRAGMA integrity_check").fetchone()[0]!="ok":
                    raise ValueError("staged database integrity failure")
                receipt["games_before_cutoff"]=c.execute(
                    "SELECT COUNT(*) FROM games WHERE date<?",(cutoff,)).fetchone()[0]
                if c.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()[0]!=0:
                    raise ValueError("staged database WAL checkpoint failed")
            publish_new(db,output/"nhl.sqlite")
        receipt["status"]="COMPLETE_STAGED"
        save()
        return receipt
    except Exception as exc:
        receipt.update(status="FAILED",error=str(exc))
        save()
        raise


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("archive","source-db","output"):
        p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--start",required=True)
    p.add_argument("--cutoff",required=True)
    inputs=p.add_mutually_exclusive_group()
    inputs.add_argument("--saved-dir",type=Path)
    inputs.add_argument("--archived-csv",type=Path)
    a=p.parse_args(argv)
    update(a.archive,a.source_db,a.output,start=a.start,cutoff=a.cutoff,
           saved_dir=a.saved_dir,archived_csv=a.archived_csv)
    return 0


if __name__=="__main__":
    raise SystemExit(main())
