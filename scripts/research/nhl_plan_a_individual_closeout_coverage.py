"""Validate official schedule coverage before scoring the registered NHL windows.

The research caller verifies source bytes, scheduling dispositions, quote timing,
final settlement and pair identity before supplying their adjudicated records.
"""
from collections import Counter
from datetime import date, timedelta
import re

from nhl_plan_a_individual_closeout_identity import evaluate_adjudicated
from nhl_plan_a_windows_20261221 import START


PLAYED_REASONS = {
    "admitted",
    "missing_pair",
    "invalid_pair",
    "timing_failed",
    "wrong_line",
}
TERMINAL_STATES = {"played", "canceled", "outside_window"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def calendar_day(value):
    require(isinstance(value, str), "League date must use YYYY-MM-DD")
    parsed = date.fromisoformat(value)
    require(parsed.isoformat() == value, "League date must use YYYY-MM-DD")
    return parsed


def game_index(rows):
    indexed = {}
    for row in rows:
        value = row["game_id"]
        require(type(value) in (int, str) and re.fullmatch(r"20[0-9]{2}02[0-9]{4}", str(value)),
                "Expected NHL regular-season game ID")
        key = str(value)
        require(key not in indexed, f"Duplicate physical NHL game {key}")
        indexed[key] = row
    return indexed


def close(schedule_rows, adjudications, *, initial_ids, verified_league_dates, through, ordered):
    """Prove coverage against the original and reconciled official schedules.

    schedule_rows represent the union of the original frozen calendar and later
    NHL-receipted updates to games that belong to or moved out of the window.
    Dates include confirmed empty league dates. This check cannot authenticate
    raw source receipts or choose the earliest eligible forecast pair.
    """
    require(type(ordered) is bool, "Select one registered study")
    days = 28 if ordered else 56
    end = START+timedelta(days=days-1)
    require(type(through) is date and through >= end, "Registered window is not closed")
    expected_dates = {START+timedelta(days=i) for i in range(days)}
    supplied_dates = [calendar_day(raw) for raw in verified_league_dates]
    require(set(supplied_dates) == expected_dates and len(supplied_dates) == days,
            "Missing or duplicate official league date receipt")

    initial = game_index({"game_id": value} for value in initial_ids)
    schedule = game_index(schedule_rows)
    dispositions = game_index(adjudications)
    require(bool(initial) and set(initial) <= set(schedule),
            "Original scheduled games need reconciliation")
    require(set(schedule) == set(dispositions), "Every scheduled game needs one disposition")

    scored = []
    counts = Counter()
    for gid, official in schedule.items():
        state = official["state"]
        require(state in TERMINAL_STATES, f"Unresolved official schedule state for {gid}")
        row = dispositions[gid]
        reason = row["reason"]
        score = row.get("score")
        actual_date = official.get("played_date")
        if state == "canceled":
            require(actual_date is None and reason == "canceled" and score is None,
                    f"Invalid canceled disposition for {gid}")
        elif state == "outside_window":
            require(actual_date is not None and calendar_day(actual_date) not in expected_dates
                    and reason == "outside_window" and score is None,
                    f"Invalid rescheduled disposition for {gid}")
        else:
            require(actual_date is not None and calendar_day(actual_date) in expected_dates,
                    f"Played game needs official in-window date for {gid}")
            permitted = PLAYED_REASONS - {"wrong_line"} if ordered else PLAYED_REASONS
            require(reason in permitted, f"Invalid played-game disposition for {gid}")
            if reason == "admitted":
                require(isinstance(score, dict) and score.get("eligible") is True,
                        f"Missing eligible score for {gid}")
                require(str(score.get("game_id")) == gid and score.get("date") == actual_date,
                        f"Scored physical game or played date differs for {gid}")
                scored.append(score)
            else:
                require(score is None, f"Excluded game has a score for {gid}")
        counts[reason] += 1

    result = evaluate_adjudicated(scored, through=through, coverage_closed=True, ordered=ordered)
    require(result["n"] == counts["admitted"], "Coverage and scored denominator differ")
    return {"coverage": {"games": len(schedule), "initial_games": len(initial),
                         "added_ids": sorted(set(schedule)-set(initial)),
                         "days": days, "dispositions": dict(sorted(counts.items()))},
            "scores": result}

