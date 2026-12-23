"""Read-only data-readiness report for a manifest-verified NHL scoring run.

This describes evidence and coverage, not prospective price validation,
complete historical coverage, model promotion, or wagering authorization.
"""
import argparse
import datetime as dt
import json
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path

from . import delivery, inline_export as ie
from .publication import publish_new

FILENAME = "data_readiness.json"


def summarize(rows, receipt, history=None):
    day = dt.date.fromisoformat(receipt["date"])
    prior = (day - dt.timedelta(days=1)).isoformat()
    def contracts(records):
        return {tuple(r[k] for k in ("game","market","selection","line","american_odds"))
                for r in records}
    ml = [r for r in rows if r["market"] == "ML" and r["american_odds"] != ""]
    observed = contracts(r for r in ml if r["puckcast_ev"] != "")
    quoted = contracts(ml)
    cutoffs = sorted({r["actual_cutoff"] for r in rows if r["actual_cutoff"] not in ("","No sample")})
    for value in cutoffs:
        if dt.date.fromisoformat(value) >= day:
            raise ValueError("actual settlement cutoff is not pregame")
    # A last settlement date is not a ledger ingestion or completeness timestamp.
    actual_status = ("NO_SAMPLE" if not cutoffs else "MIXED_CUTOFFS" if len(cutoffs) > 1
                     else "LAST_SETTLEMENT_BEFORE_PRIOR_DAY" if cutoffs[0] < prior
                     else "LAST_SETTLEMENT_PRIOR_DAY")
    gs = [r for r in rows if r["market"].startswith("GS ")]
    scored = [r for r in rows if r["internal_ev"] != ""]
    gs_scored = sum(r["internal_ev"] != "" for r in gs)
    return {
        "format": "nhl-data-readiness/1", "date": day.isoformat(),
        "scoring_status": receipt["status"],
        "manual_quotes": {"status": receipt["quote_status"], "authenticated": False},
        "schedule": {"source": receipt["schedule_source"],
                     "raw_verified_in_intake": bool(receipt.get("official_schedule_raw_sha256")),
                     "partial_slate": bool(receipt.get("partial_slate",False))},
        "history": history or {"status":"SNAPSHOT_UNAVAILABLE","coverage_certified":False},
        "puckcast": {"quoted_ml_contracts":len(quoted), "matched_ml_contracts":len(observed),
                     "status": ("NOT_APPLICABLE" if not quoted else "MISSING" if not observed
                                else "COMPLETE_QUOTED_ML" if observed == quoted else "PARTIAL"),
                     "publication_freshness_certified":False},
        "actual_cash_pnl": {"last_settlement_dates":cutoffs, "status":actual_status,
                            "ledger_freshness_certified":False},
        "grand_salami": {"rows":len(gs),"scored_rows":gs_scored,
                         "status":("NOT_SUPPLIED" if not gs else "UNSCORED" if not gs_scored
                                   else "PARTIAL_RESEARCH" if gs_scored < len(gs) else "RESEARCH_ONLY")},
        "coverage": {"rows":len(rows),"scored":len(scored),
                     "positive":sum(float(r["internal_ev"]) > 0 for r in scored),
                     "blocked":sum(r["scoring_status"].startswith("BLOCKED_") for r in rows),
                     "unsupported":sum(r["scoring_status"] == "UNSUPPORTED_MARKET" for r in rows),
                     "adjusted_kelly_available":sum(r["adjusted_kelly"] != "" for r in scored)},
        "live_certified":False, "model_promotion":False, "wager_authorization":False
    }


def history_snapshot(root, daily):
    """Use only the snapshot pinned by the native scoring receipt."""
    expected = daily.get("state_snapshot_sha256",{}).get("nhl.sqlite")
    path = root / "native/state_snapshot/nhl.sqlite"
    if not expected or not path.is_file():
        return {"status":"SNAPSHOT_UNAVAILABLE","coverage_certified":False}
    path = delivery.safe(root,"native/state_snapshot/nhl.sqlite")
    if delivery.digest(path) != expected:
        raise ValueError("history snapshot checksum mismatch")
    cutoff = dt.date.fromisoformat(daily["date"]).isoformat()
    # immutable ignores unpinned WAL files; native snapshot is a SQLite backup.
    with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        count, latest = db.execute("SELECT count(*),max(date) FROM games WHERE date < ?",(cutoff,)).fetchone()
    if delivery.digest(path) != expected:
        raise ValueError("history snapshot changed during report")
    prior = (dt.date.fromisoformat(cutoff)-dt.timedelta(days=1)).isoformat()
    return {"status":"NO_PRIOR_GAMES" if not count else "PRIOR_DAY_PRESENT" if latest == prior
            else "LATEST_RESULT_BEFORE_PRIOR_DAY",
            "games_before_cutoff":count,"latest_result_date":latest,
            "cutoff_exclusive":cutoff,"snapshot_sha256":expected,"coverage_certified":False}


def inspect(root):
    root = Path(root).resolve()
    plan, receipt, daily = delivery.load_verified(root)
    if receipt["date"] != daily["date"]:
        raise ValueError("scoring date mismatch")
    manifest_hash = delivery.digest(delivery.safe(root, delivery.PLAN))
    _, rows = ie.read(delivery.safe(root,plan["all_rows_path"]))
    report = summarize(rows,receipt,history_snapshot(root,daily))
    # Recheck accepted source before returning the read-only report.
    if (delivery.load_verified(root) != (plan,receipt,daily)
            or delivery.digest(delivery.safe(root, delivery.PLAN)) != manifest_hash):
        raise ValueError("delivery inputs changed during report")
    report["manifest_sha256"] = manifest_hash
    return report


def publish(root):
    """Publish a derived report atomically without replacing an existing report."""
    root = Path(root).resolve()
    result = inspect(root)
    with tempfile.TemporaryDirectory(prefix="readiness-", dir=root) as stage:
        path = Path(stage) / FILENAME
        path.write_text(json.dumps(result, indent=2, allow_nan=False), encoding="utf-8")
        publish_new(path, root / FILENAME)
    return result


def publish_for_delivery(root):
    """Record a failed diagnostic separately; never rewrite accepted scores.

    Return a delivery status, allowing the caller to attempt other products.
    """
    root = Path(root).resolve()
    try:
        publish(root)
    except Exception as exc:
        delivery.write_new(root / "readiness_delivery_failure.json",
                           {"status":"READINESS_DELIVERY_FAILED",
                            "error_type":type(exc).__name__,"error":str(exc),
                            "score_receipt_unchanged":True})
        return delivery.DELIVERY_FAILED
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run-dir",type=Path,required=True)
    p.add_argument("--publish", action="store_true", help="Publish a new report without overwriting")
    args = p.parse_args(argv)
    result = publish(args.run_dir) if args.publish else inspect(args.run_dir)
    print(json.dumps(result,indent=2,allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
