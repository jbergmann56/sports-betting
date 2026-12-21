"""Fail-closed operational input gate; does not generate or alter model features."""

import csv
import json
import sys
from datetime import datetime, timezone


def audit(rows):
    out = []
    seen = set()
    for r in rows:
        failures = []
        tip = None
        for field in (
            "espn_game_id",
            "start_time_utc",
            "season_week",
            "away_games_before",
            "home_games_before",
            "neutral_site",
        ):
            if not str(r.get(field, "")).strip():
                failures.append("MISSING_" + field.upper())
        if r.get("start_time_utc"):
            try:
                tip = datetime.fromisoformat(
                    str(r["start_time_utc"]).replace("Z", "+00:00")
                )
                if tip.utcoffset() is None:
                    tip = None
                    raise ValueError()
            except ValueError:
                failures.append("INVALID_START_TIME_UTC")
        eid = r.get("espn_game_id", "")
        if eid and eid in seen:
            failures.append("DUPLICATE_EVENT_ID")
        if eid:
            seen.add(eid)
        for field in (
            "schedule_verified",
            "counts_verified",
            "week_verified",
            "quote_verified",
        ):
            if str(r.get(field, "")).lower() != "true":
                failures.append("UNVERIFIED_" + field.removesuffix("_verified").upper())
        if "scoring_timestamp_utc" in r:
            try:
                scored = datetime.fromisoformat(
                    str(r["scoring_timestamp_utc"]).replace("Z", "+00:00")
                )
                if (
                    scored.utcoffset() is None
                    or scored > datetime.now(timezone.utc)
                    or (tip and scored >= tip)
                ):
                    raise ValueError()
            except ValueError:
                failures.append("INVALID_SCORING_TIMESTAMP_UTC")
        for field in ("away_games_before", "home_games_before"):
            try:
                if int(r[field]) < 0:
                    raise ValueError()
            except (ValueError, KeyError, TypeError):
                failures.append("INVALID_" + field.upper())
        if r.get("block_reason"):
            failures.append("SOURCE_BLOCKED")
        out.append(
            {
                "game_id": r.get("game_id"),
                "status": "BLOCKED" if failures else "INPUT_GATE_PASSED",
                "reasons": failures,
            }
        )
    return out


if __name__ == "__main__":
    with open(sys.argv[1], newline="") as f:
        result = audit(csv.DictReader(f))
    print(json.dumps(result, indent=2))
    sys.exit(1 if any(r["status"] == "BLOCKED" for r in result) else 0)
