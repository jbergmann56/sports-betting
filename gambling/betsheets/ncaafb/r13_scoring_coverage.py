"""Read-only audit of frozen R13 forecast coverage; never emits forecasts."""
import csv
from collections import Counter, defaultdict
from math import isfinite

ELIGIBILITY = frozenset(("Original spread eligibility not met",
                         "Original ML eligibility not met",
                         "Original PFPA Under eligibility not met"))
MISSING = frozenset(("Missing or invalid price", "Missing slope or line",
                     "Missing feature", "Missing paired ML or total quote",
                     "Missing PFPA or total"))
UNSUPPORTED = frozenset(("Unsupported period", "Unsupported spread increment",
                         "Unsupported total increment"))
WITHHELD = "Week 13 probability authority withheld; no ML probability emitted"


def number(value):
    if value is None or value == "":
        return None
    if isinstance(value, bool) or not isfinite(float(value)):
        raise ValueError("Invalid numerical scoring value")
    return float(value)


def classify(row):
    if row.get("production") != "NO":
        raise ValueError("Unexpected production authority")
    ev, conditional = (number(row[k]) for k in ("ev", "conditional_ev"))
    if ev is not None and conditional is not None:
        raise ValueError("Mixed EV semantics")
    if ev is not None:
        return "UNCONDITIONAL_EV"
    if conditional is not None:
        return "CONDITIONAL_ONLY"
    status = row["status"]
    if status in ELIGIBILITY:
        return "ORIGINAL_ELIGIBILITY_EXCLUDED"
    if status in MISSING:
        return "MISSING_INPUT"
    if status in UNSUPPORTED:
        return "UNSUPPORTED_CONTRACT"
    if status == WITHHELD:
        return "WITHHELD_AUTHORITY"
    return "UNCLASSIFIED"


def audit(rows):
    states, reasons = Counter(), Counter()
    models, markets = defaultdict(Counter), defaultdict(Counter)
    for row in rows:
        state = classify(row)
        states[state] += 1
        reasons[row["status"]] += 1
        models[row["model_version"]][state] += 1
        markets[row["market"]][state] += 1
    return {"records": sum(states.values()), "states": dict(states),
            "by_model": {k: dict(v) for k, v in models.items()},
            "by_market": {k: dict(v) for k, v in markets.items()},
            "source_status": dict(reasons), "production_authorized": False}


if __name__ == "__main__":
    import argparse
    import json
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ledger")
    args = p.parse_args()
    with open(args.ledger, encoding="utf-8-sig", newline="") as f:
        print(json.dumps(audit(csv.DictReader(f)), indent=2, sort_keys=True))
