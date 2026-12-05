"""Read-only data-readiness report for a manifest-verified NHL scoring run.

This describes evidence and coverage, not prospective price validation,
complete historical coverage, model promotion, or wagering authorization.
"""
import argparse
import datetime as dt
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from . import delivery, inline_export as ie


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
        "grand_salami": {"rows":len(gs),"scored_rows":sum(r["internal_ev"] != "" for r in gs),
                         "status":"NOT_SUPPLIED" if not gs else "RESEARCH_ONLY"},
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
    _, rows = ie.read(delivery.safe(root,plan["all_rows_path"]))
    report = summarize(rows,receipt,history_snapshot(root,daily))
    # Recheck accepted source before returning the read-only report.
    if delivery.load_verified(root) != (plan,receipt,daily):
        raise ValueError("delivery inputs changed during report")
    report["manifest_sha256"] = delivery.digest(root/delivery.PLAN)
    return report


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run-dir",type=Path,required=True)
    args = p.parse_args(argv)
    print(json.dumps(inspect(args.run_dir),indent=2,allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
