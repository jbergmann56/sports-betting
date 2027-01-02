"""A1/A2 synthetic clock sensitivity for the registered paired slate.

Supply the exact source bytes keyed as in INPUTS and the pinned manifest module.
No scores, prices from real markets, application code or command entry point.
"""
import csv
from datetime import datetime, timedelta
from hashlib import sha256
from io import StringIO
import json

INPUTS = {
    "boundary": "03db0ff90838d5614db487b693d3ced856bd46fe9753f8df01a3d14094e99c5e",
    "sched": "7e1ecff2f75fa9bf352850d1911ad80cc9d8c7e348b8f50b4c027a53a27e380e",
    "prot": "9ec24c219d985c06536f4f8924664b4c9e3d43abc064efd576745274bf729812",
    "val": "d618ba3c5ccdb271f5c86af219e453a9d98a3b14918488bfeab0675d84955f30",
}


def analyze(raw, gate):
    for name, digest in INPUTS.items():
        if sha256(raw[name]).hexdigest() != digest:
            raise ValueError("input mismatch " + name)
    prior = json.loads(raw["boundary"])
    games = list(csv.DictReader(StringIO(raw["sched"].decode())))
    ids = [row["game_id"] for row in games]
    first = min(datetime.fromisoformat(g["scheduled_start_utc"]) for g in games)
    if (len(set(ids)) != len(ids) or set(ids) != set(prior["starts_utc_to_minute"])
            or first.isoformat() != prior["scheduled_cutoff_exclusive"]):
        raise ValueError("inconsistent reference")
    lag = int(min(prior["start_minus_schedule_minutes"].values()) * 60)
    # For this date the first game has the minimum delay, also shared by others.
    if prior["start_minus_schedule_minutes"][ids[0]] * 60 != lag or lag != 480:
        raise ValueError("unexpected delay")

    def stamp(seconds):
        return (first + timedelta(seconds=seconds)).isoformat()

    def probe(offset, latest, direct_last, span=300, feature=-10800):
        m = gate.baseline_manifest()
        m["official_games"] = [{"game_id": i} for i in ids]
        m["captured_game_ids"] = ids.copy()
        m["first_puck_utc"] = stamp(offset)
        m["feature_cutoff_utc"] = stamp(feature)
        m["direct_gs"]["capture_utc"] = stamp(latest if direct_last else latest - span)
        other = stamp(latest - span if direct_last else latest)
        m["constituents"] = [dict(m["constituents"][0], game_id=i, capture_utc=other)
                             for i in ids]
        return gate.validate_manifest(m)

    results = []
    for direct_last in (True, False):
        for offset in (-60, 0, 60, lag):
            passed = []
            for latest in range(-lag, lag + 1):
                check = probe(offset, latest, direct_last)
                if check["eligible"]:
                    passed.append(latest)
                elif check["blocked_reasons"] != ["quote_capture_not_strictly_prepuck"]:
                    raise ValueError("unexpected exclusion")
            if passed != list(range(-lag, offset)):
                raise ValueError("strict inequality mismatch")
            results.append({
                "latest_group": "direct" if direct_last else "constituents",
                "start_shift_seconds": offset, "grid_seconds": 2 * lag + 1,
                "passed": len(passed), "last_pass_second": max(passed),
                "late_admissions": sum(t >= 0 for t in passed),
                "early_exclusions": lag - sum(t < 0 for t in passed)
            })
    controls = {}
    for key, span, feature, reason in (
        ("span_301", 301, -10800, "five_minute_capture_window_unverified"),
        ("feature_at_schedule", 300, 0, "feature_cutoff_not_strictly_prepuck"),
    ):
        checks = [probe(0, -1, last, span, feature) for last in (True, False)]
        if any(c["eligible"] or c["blocked_reasons"] != [reason] for c in checks):
            raise ValueError("unexpected control result")
        controls[key] = {"rejected": len(checks), "reason": reason}
    return {
        "task": prior["task"], "slot": prior["slot"], "item": "P2/P5 same-slot addendum",
        "baseline_head_94": "b918feaa05e4fc71a0c62b4fbdb9216d6e0a342a",
        "boundary_path": "docs/research/results/2026-12-21-nhl-gs-slate-boundary.json",
        "source_sha256": INPUTS, "paths": {k: prior["sources"][k]["path"] for k in INPUTS if k != "boundary"},
        "schedule_head_80": prior["heads"]["80"], "game_ids": ids,
        "cutoff_utc_exclusive": first.isoformat(), "synthetic_feature_utc": stamp(-10800),
        "span_seconds": 300, "latest_offsets_inclusive_seconds": [-lag, lag],
        "synthetic_only": results, "negative_controls": controls,
        "new_paired_dates": 0, "outcomes_scored": 0,
    }
