"""Audit saved event mappings without changing forecasts or adopting quotes."""
import csv
import hashlib
import io
import json
from datetime import datetime
from pathlib import Path

PINS = {
    "audit": "e908984b60c2e831e9b60a89f19d99d110c07d06e536daec0c2ebe7e72f689d2",
    "board": "ad5b1760ea0a0a3c12587b5314770343f9521b14ec70b0f96a74df9b593b9c4c",
    "cohort": "1bc4d982f95745799913ecbc7204a13df23fd7005224804f9b47b7c17d9e958f",
}
def pinned(raw, digest):
    actual = hashlib.sha256(raw).hexdigest()
    if actual != digest:
        raise ValueError("Source hash mismatch")
    return actual

def unique(rows, key):
    result = {}
    for row in rows:
        value = row[key]
        if not value or value in result:
            raise ValueError("Missing or duplicate identity")
        result[value] = row
    return result

def instant(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))

def audit_mapping(audit, board, cohort):
    listed = [r for r in cohort if r["listing"] == "LISTED"]
    by_event = unique(audit, "event_id")
    by_espn = unique(audit, "espn_id")
    by_ref = unique(board, "reference_id")
    unique(listed, "event_id")
    unique(listed, "espn_id")
    if len(audit) != len(board) or len(listed) != len(board):
        raise ValueError("Population mismatch")
    discrepancies = []
    for row in listed:
        event = by_event.get(row["event_id"])
        quoted = by_ref.get(row["reference_id"])
        if event is None or quoted is None:
            raise ValueError("Unmatched original row")
        if event["espn_id"] != row["espn_id"] or by_espn[row["espn_id"]] is not event:
            raise ValueError("ESPN mapping conflict")
        if event["description"] != row["matchup"] or row["matchup"] != quoted["away"] + " @ " + quoted["home"]:
            raise ValueError("Participant conflict")
        if event["matchup_status"] != "CONFIRMED" or row["matchup_status"] != "CONFIRMED":
            raise ValueError("Unconfirmed mapping")
        if instant(event["start_utc"]) != instant(event["espn_start"]):
            raise ValueError("Start conflict")
        # All saved board tips use Central standard time in this Dec/Jan cohort.
        tip = datetime.strptime(quoted["tip"].replace(" CT", " -0600"), "%Y-%m-%d %H:%M %z")
        if tip != instant(event["start_utc"]):
            raise ValueError("Board start conflict")
        if row["reference_id"] != row["event_id"]:
            discrepancies.append({
                "matchup": row["matchup"], "board_reference": row["reference_id"],
                "saved_event_id": row["event_id"], "espn_id": row["espn_id"],
                "start_utc": event["start_utc"],
                "status": "REFERENCE_ALIAS_UNEXPLAINED",
            })
    return {
        "audit_rows": len(audit), "board_rows": len(board),
        "cohort_rows": len(cohort), "listed_rows": len(listed),
        "event_espn_participant_start_matches": len(listed),
        "reference_equal_rows": len(listed) - len(discrepancies),
        "reference_discrepancies": discrepancies,
        "independent_pregame_certifications": 0,
        "new_probability_rows": 0,
        "frozen_changes": 0,
    }

def run(paths):
    raw = {k: Path(v).read_bytes() for k, v in paths.items()}
    hashes = {k: pinned(v, PINS[k]) for k, v in raw.items()}
    result = audit_mapping(json.loads(raw["audit"]), json.loads(raw["board"]),
                           list(csv.DictReader(io.StringIO(raw["cohort"].decode("utf-8-sig")))))
    result["source_hashes"] = hashes
    result["source_bytes"] = {k: len(v) for k, v in raw.items()}
    return result

if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    for key in PINS:
        p.add_argument("--" + key, required=True)
    args = p.parse_args()
    print(json.dumps(run(vars(args)), indent=2, sort_keys=True))
