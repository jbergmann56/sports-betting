"""Preflight R13 ledger compatibility with shared quote identity.

This is an audit, not a scoring adapter. Never synthesize provider identities,
timestamps, model authorization or missing prices. The original ledger remains
the complete output, including unsupported periods.
"""
from collections import Counter
from math import isfinite
from datetime import datetime

FULL_GAME = {"full game", "full_game", "game", "fg"}
KEY = ("date", "tip", "matchup", "period", "market", "side", "selection", "line", "odds")

def number(value):
    if value in (None, ""):
        return None
    n = float(value)
    if not isfinite(n):
        raise ValueError("Nonfinite contract value")
    return n

def contract_key(row):
    return tuple(number(row[k]) if k in ("line", "odds") else str(row[k]) for k in KEY)

def aware(value):
    if not value:
        return False
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).utcoffset() is not None
    except (TypeError, ValueError):
        return False

def audit(rows, identity_records=()):
    """Require explicit crosswalk records keyed by the entire R13 contract.

    Identity records carry event_id, quote_id, start_utc and quote_as_of_utc.
    The caller must independently establish their provenance. This function
    only checks structure, cardinality and temporal consistency.
    """
    identities = {}
    quote_ids = set()
    for record in identity_records:
        key = contract_key(record)
        if key in identities or not record.get("event_id") or not record.get("quote_id"):
            raise ValueError("Missing or duplicate identity")
        if record["quote_id"] in quote_ids:
            raise ValueError("Reused quote identity")
        quote_ids.add(record["quote_id"])
        identities[key] = record
    seen = set()
    contracts = {}
    counts = Counter()
    for row in rows:
        if row.get("production") != "NO":
            raise ValueError("R13 research authority violation")
        if any(k.startswith("paper_") for k in row):
            raise ValueError("Paper performance in daily output")
        key = contract_key(row)
        model = row.get("model_version")
        if not model or (key, model) in seen:
            raise ValueError("Missing model or duplicate model-contract")
        seen.add((key, model))
        if key in contracts:
            continue
        identity = identities.get(key)
        if str(row["period"]).strip().lower() not in FULL_GAME:
            reason = "PERIOD_NOT_REPRESENTABLE"
        elif identity is None:
            reason = "IDENTITY_NOT_SUPPLIED"
        elif not all(aware(identity.get(k)) for k in ("start_utc", "quote_as_of_utc")):
            reason = "TIMESTAMP_NOT_VERIFIED"
        elif datetime.fromisoformat(identity["quote_as_of_utc"].replace("Z", "+00:00")) >= datetime.fromisoformat(identity["start_utc"].replace("Z", "+00:00")):
            reason = "QUOTE_NOT_PREGAME"
        else:
            reason = "STRUCTURALLY_MAPPABLE"
        contracts[key] = reason
        counts[reason] += 1
    if set(identities) - set(contracts):
        raise ValueError("Identity crosswalk contains unmatched contracts")
    return {"model_rows": len(seen), "contracts": len(contracts),
            "coverage": dict(sorted(counts.items())),
            "production_authorized": False,
            "source_authentication": "NOT_ESTABLISHED_BY_AUDIT"}
