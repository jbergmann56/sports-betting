"""Update historical NHL state before invoking the unchanged pasted-board runner."""
import argparse
import hashlib
import json
from pathlib import Path
from . import results_update, run_paste

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("archive","paste","schedule","nhl-db","accounts-db","output"):
        p.add_argument("--"+key,type=Path,required=True)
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
        raise ValueError("state and accounts input paths must be distinct")
    for path in (a.archive,a.paste,a.schedule,a.nhl_db,a.accounts_db,*a.external_spec):
        if not path.is_file(): raise FileNotFoundError(path)
    # Preserve caller spelling in the downstream command contract; absolute
    # paths are sufficient and avoid Windows case canonicalization.
    out=a.output.absolute()
    out.mkdir(parents=True,exist_ok=False)
    history=out/"history"
    receipt=results_update.update(a.archive,a.nhl_db,history,start=a.history_start,
        cutoff=a.date,archived_csv=a.archived_csv,saved_dir=a.saved_dir)
    if receipt.get("status")!="COMPLETE_STAGED" or receipt.get("cutoff_exclusive")!=a.date:
        raise ValueError("historical update not accepted for scoring date")
    db=history/"nhl.sqlite"
    if not db.is_file(): raise FileNotFoundError(db)
    evidence={"history_receipt_sha256":hashlib.sha256((history/"update_receipt.json").read_bytes()).hexdigest(),
              "history_db_sha256":hashlib.sha256(db.read_bytes()).hexdigest(),
              "history_evidence":receipt["evidence"],"coverage_certified":receipt["coverage_certified"],
              "date":a.date}
    (out/"history_link.json").write_text(json.dumps(evidence,indent=2))
    args=["--archive",str(a.archive),"--paste",str(a.paste),"--schedule",str(a.schedule),
          "--nhl-db",str(db),"--accounts-db",str(a.accounts_db),"--output",str(out/"betsheet"),
          "--date",a.date]
    for path in a.external_spec: args.extend(["--external-spec",str(path)])
    if a.allow_partial: args.append("--allow-partial")
    if a.csv_only: args.append("--csv-only")
    return run_paste.main(args)

if __name__=="__main__":
    raise SystemExit(main())
