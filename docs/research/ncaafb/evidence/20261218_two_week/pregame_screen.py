"""Read-only pregame evidence screen. No run, import or approval is performed."""
import datetime as dt
import json
import math
import sys
from collections import Counter
from pathlib import Path

CLOCKS = ("quote_as_of_utc", "feature_cutoff_utc", "score_as_of_utc",
          "snapshot_saved_utc", "start_time_utc")
KEYS = ("event_id", "quote_id", "model_release_id", "market", "selection")
EVIDENCE = ("input_hash", "quote_receipt", "feature_receipt", "training_receipt",
            "forecast_receipt", "kickoff_source")


def screen(row):
    reasons = []
    if row.get("probability_status") != "SUPPORTED":
        reasons.append(row.get("probability_reason") or "unsupported")
    if row.get("actual_outcome") or row.get("settled_at_utc") or row.get("settlement_status") != "UNSETTLED":
        reasons.append("not a pregame snapshot")
    for field in KEYS + EVIDENCE:
        if not str(row.get(field) or "").strip():
            reasons.append(field)
    times = {}
    for field in CLOCKS:
        try:
            stamp = dt.datetime.fromisoformat(str(row.get(field)).replace("Z", "+00:00"))
            if stamp.utcoffset() is None:
                raise ValueError
            times[field] = stamp
        except ValueError:
            reasons.append(field)
    if len(times) == len(CLOCKS):
        q, cutoff, score, saved, start = (times[f] for f in CLOCKS)
        if not max(q, cutoff) <= score <= saved < start:
            reasons.append("invalid chronology")
    try:
        p = [float(row[f]) for f in ("p_win", "p_push", "p_loss")]
        if not all(0 <= v <= 1 for v in p) or abs(sum(p)-1) > 1e-9:
            raise ValueError
        price = float(row["american_price"])
        if not math.isfinite(price) or abs(price) < 100:
            raise ValueError
        if row["market"] in ("SPREAD", "TOTAL"):
            line = float(row["line"])
            if not (2*line).is_integer() or (line.is_integer() != (p[1] > 0)):
                raise ValueError
        elif row["market"] != "MONEYLINE" or p[1] != 0:
            raise ValueError
    except (KeyError, TypeError, ValueError):
        reasons.append("vector or price/line")
    return reasons


def audit(rows):
    keys = [tuple(str(row.get(f) or "") for f in KEYS) for row in rows]
    counts = Counter(keys)
    failures = Counter()
    ready = 0
    for row, key in zip(rows, keys):
        reasons = screen(row)
        if counts[key] > 1:
            reasons.append("duplicate contract")
        failures.update(reasons)
        ready += int(not reasons)
    return dict(records=len(rows), pending_independent_review=ready,
                blocked=len(rows)-ready, reasons=dict(failures), automatic_admissions=0)


if __name__ == "__main__":
    records = [json.loads(x) for x in Path(sys.argv[1]).read_text().splitlines() if x.strip()]
    print(json.dumps(audit(records), indent=2))
