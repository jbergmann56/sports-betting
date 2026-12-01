"""Explicit pre-scoring historical update followed by the existing pasted runner."""
import argparse
import json
import hashlib
from pathlib import Path
from . import results_update, run_paste

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("archive","paste","schedule","nhl-db","accounts-db","output"):
        p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--date",required=True)
    p.add_argument("--history-start",required=True)
    modes=p.add_mutually_exclusive_group()
    modes.add_argument("--archived-csv",type=Path)
    modes.add_argument("--saved-dir",type=Path)
    p.add_argument("--external-spec",type=Path,action="append",default=[])
    p.add_argument("--allow-partial",action="store_true")
    p.add_argument("--csv-only",action="store_true")
    a=p.parse_args(argv)
    if a.nhl_db.absolute()==a.accounts_db.absolute():
        raise ValueError("state and accounts databases must be distinct")
    results_update.dates(a.history_start,a.date)
    for path in (a.archive,a.paste,a.schedule,a.nhl_db,a.accounts_db,*a.external_spec):
        if not path.is_file(): raise FileNotFoundError(path)
    # Preserve the caller's path spelling for the downstream runner contract.
    out=a.output.absolute()
    out.mkdir(parents=True,exist_ok=False)
    receipt=results_update.update(a.archive,a.nhl_db,out/"history",
        start=a.history_start,cutoff=a.date,saved_dir=a.saved_dir,
        archived_csv=a.archived_csv)
    db=out/"history/nhl.sqlite"
    if receipt["status"]!="COMPLETE_STAGED" or receipt["cutoff_exclusive"]!=a.date or not db.is_file():
        raise ValueError("historical update not accepted")
    evidence=dict(history_receipt_sha256=hashlib.sha256((out/"history/update_receipt.json").read_bytes()).hexdigest(),
        staged_db_sha256=hashlib.sha256(db.read_bytes()).hexdigest(),
        coverage_certified=receipt["coverage_certified"], evidence=receipt["evidence"])
    (out/"workflow_inputs.json").write_text(json.dumps(evidence,indent=2))
    args=["--date",a.date,"--archive",str(a.archive),"--paste",str(a.paste),
          "--schedule",str(a.schedule),"--nhl-db",str(db),"--accounts-db",str(a.accounts_db),
          "--output",str(out/"scoring")]
    for path in a.external_spec: args.extend(["--external-spec",str(path)])
    if a.allow_partial: args.append("--allow-partial")
    if a.csv_only: args.append("--csv-only")
    return run_paste.main(args)

if __name__=="__main__":
    raise SystemExit(main())
