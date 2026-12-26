"""Audit saved NHL GS captures against the registered paired-cohort protocol.

This reads private archives but emits aggregate provenance and coverage only. It
does not read account ledgers, import data, score outcomes, or change a release.
"""

from __future__ import annotations

import csv
from datetime import datetime, timedelta
import hashlib
import io
import json
import math
import os
from pathlib import Path
from zipfile import ZipFile


PINS = {
    "NHL_RUN_EVIDENCE_2026-12-11_12.zip":
        "edb3865a060a70d07014c72c202ee927b99c6367f91d133ff1b7104b71574de1",
    "NHL_RUN_EVIDENCE_2026-12-12_UPDATED.zip":
        "0c453375630f7493179b942963522fc60e3ead68fe9b28a8c77dd635db23e5ba",
    "NHL_RUN_EVIDENCE_2026-12-13.zip":
        "31a4465b7202cde28f5ebd38f8bc65f524bd675aef575f6a10d2af627d912be3",
    "NHL_Run_Evidence_2026-12-19.zip":
        "c7f09b1c7a3645f9574e08ce1266ae2371556c23813838d3c2a9c56fe13d4c98",
}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def timestamp(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def within_window(captures: list[str | None], first_puck: str) -> bool:
    """Protocol window: every time exists, is pre-puck, and spans <= 5 min."""
    if not captures or any(value is None for value in captures):
        return False
    try:
        times = [timestamp(value) for value in captures if value is not None]
        puck = timestamp(first_puck)
    except (AttributeError, TypeError, ValueError):
        return False
    if puck.tzinfo is None or any(value.tzinfo is None for value in times):
        return False
    return max(times) < puck and max(times) - min(times) <= timedelta(minutes=5)


def readiness(
    reasons: list[str], captures: list[str | None], first_puck: str
) -> dict:
    """Apply the timing gate to eligibility and retain every blocking reason."""
    blocked = list(reasons)
    window_verified = within_window(captures, first_puck)
    if not window_verified:
        blocked.append("five_minute_prepuck_window_unverified")
    return {
        "five_minute_window_verified": window_verified,
        "eligible": not blocked,
        "blocked_reasons": blocked,
    }


def read_csv(data: bytes) -> list[dict[str, str]]:
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def probability_score(p_over: float, actual_over: bool) -> list[float]:
    """Return three-way Brier and log loss for a half-goal total."""
    probability = p_over if actual_over else 1 - p_over
    brier = 2 * (1 - probability) ** 2
    return [brier, -math.log(probability)]


def poisson_over(mean: float, line: float) -> float:
    """Over probability for the half-integer line used by the saved GS row."""
    assert line % 1 == 0.5
    cutoff = math.floor(line)
    under = math.fsum(math.exp(-mean) * mean ** k / math.factorial(k)
                      for k in range(cutoff + 1))
    return 1 - under


def audit_run(z: ZipFile, archive: str, prefix: str) -> dict:
    date = prefix.split("/")[0]

    def raw(name: str) -> bytes:
        return z.read(f"{prefix}/{name}")

    receipt_raw = raw("daily_receipt.json")
    intake_raw = raw("intake/receipt.json")
    board_raw = raw("intake/board.json")
    state_raw = raw("run/asof/state_receipt.json")
    feature_raw = raw("run/scored/pregame_features.csv")
    score_audit_raw = raw("run/scored/audit.json")
    scored_raw = raw("run/scored/all_scored.csv")
    receipt = json.loads(receipt_raw)
    intake = json.loads(intake_raw)
    board = json.loads(board_raw)
    state = json.loads(state_raw)
    features = read_csv(feature_raw)
    score_audit = json.loads(score_audit_raw)
    scored = read_csv(scored_raw)
    assert receipt["intake"] == intake
    assert receipt["date"] == intake["date_ct"] == date
    assert len(board) == intake["accepted_games"] == len(features)
    assert all(row["feature_cutoff_exclusive"] == date for row in features)
    assert all(
        row[f"{team}_history_through"] < date
        for row in features for team in ("away", "home")
    )
    assert all(row["game_type"] == "R" for row in features)
    first_puck = min(row["start_utc"] for row in board)
    lead = (timestamp(first_puck) - timestamp(receipt["started_utc"])).total_seconds() / 60
    assert lead > 0

    names = set(z.namelist())
    spec_name = f"{prefix}/run/scored/gs_spec.json"
    spec = json.loads(z.read(spec_name)) if spec_name in names else None
    audit = json.loads(raw("run/scored/gs_audit.json"))
    totals = [] if spec is None else [
        row for row in spec["contracts"] if row["market"] == "GS Total"
    ]
    if totals:
        assert {row["selection"] for row in totals} == {"Over", "Under"}
        assert all(row["american_odds"] is not None for row in totals)
        assert len({row["line"] for row in totals}) == 1
        assert audit["spec_sha256"] == digest(z.read(spec_name))

    constituent_times = [row.get("quote_last_modified_utc") for row in board]
    # Saved GS specs have no per-contract timestamp field.
    direct_times = [] if spec is None else [row.get("observed_utc") for row in totals]
    reasons = []
    if len(totals) != 2:
        reasons.append("missing_direct_total_pair")
    if not intake["schedule_coverage_certified"] or not state["coverage_certified"]:
        reasons.append("official_slate_membership_unverified")
    if state["official_ids_present"] != len(board):
        reasons.append("stable_official_game_ids_missing")
    if spec is not None and spec.get("quote_status") != "SOURCE_AUTHENTICATED":
        reasons.append("direct_quote_authentication_unverified")
    if spec is not None and not spec.get("market_rule"):
        reasons.append("settlement_rule_missing")
    if totals and (not direct_times or any(value is None for value in direct_times)):
        reasons.append("direct_original_capture_times_missing")
    if any(value is None for value in constituent_times):
        reasons.append("constituent_original_capture_times_missing")
    if spec is not None and spec.get("source") != "Bovada authenticated capture":
        reasons.append("same_book_identity_not_independently_verified")

    result = {
        "archive": archive,
        "date": date,
        "run_started_utc": receipt["started_utc"],
        "first_puck_utc": first_puck,
        "run_lead_minutes": lead,
        "games": len(board),
        "direct_total_sides": len(totals),
        "constituent_total_sides": len(board) * 2,
        "raw_board_sha256": digest(board_raw),
        "receipt_sha256": digest(receipt_raw),
        "intake_receipt_sha256": digest(intake_raw),
        "state_receipt_sha256": digest(state_raw),
        "pregame_features_sha256": digest(feature_raw),
        "scoring_audit_sha256": digest(score_audit_raw),
        "all_scored_sha256": digest(scored_raw),
        "gs_spec_sha256": None if spec is None else digest(z.read(spec_name)),
        "observed_utc": intake["observed_utc"],
        "quote_status": receipt["quote_status"],
        "frozen_assets_verified": receipt["frozen_assets_verified"],
        "frozen_day0_sha256": score_audit["frozen_day0_sha256"],
        "v15_artifact_sha256": score_audit["v15_artifact_sha256"],
        "forecast_versions": sorted({
            row["forecast_version"] for row in scored if row["forecast_version"]
        }),
        "constituent_quote_times_present": sum(value is not None for value in constituent_times),
        "direct_quote_times_present": sum(value is not None for value in direct_times),
        "feature_history_strictly_prior": True,
        "run_started_before_first_puck": True,
        **readiness(reasons, direct_times + constituent_times, first_puck),
    }

    if date == "2026-12-19":
        over, = [row for row in scored
                 if row["market"] == "GS Total" and row["selection"] == "Over"]
        v15_probability = float(over["p_win"])
        v15_mean = float(audit["expected_goals"])
        market_sum_mean = sum(
            float(row["line"])
            for row in scored
            if row["market"] == "OU"
            and row["selection"] == "Over"
            and row["model"] == "V15 Conditional Count"
        )
        assert market_sum_mean == 55.5
        assert float(over["line"]) == 53.5 and float(over["p_push"]) == 0
        control_probability = poisson_over(market_sum_mean, 53.5)
        result["descriptive_settlement"] = {
            "official_goals": 57,
            "outcome": "Over",
            "direct_line": 53.5,
            "v15_independent_poisson_mean": v15_mean,
            "v15_over_probability": v15_probability,
            "v15_brier_log": probability_score(v15_probability, True),
            "market_sum_poisson_mean": market_sum_mean,
            "market_sum_over_probability": control_probability,
            "market_sum_brier_log": probability_score(control_probability, True),
            "eligible_price_comparison": False,
            "evidence_class": "retrospective descriptive diagnostic",
        }
    return result


def main() -> None:
    source = Path(os.environ.get("NHL_GS_PRIVATE", "."))
    files = {name: source / name for name in PINS}
    assert files.keys() == PINS.keys()
    runs = []
    for name in PINS:
        data = files[name].read_bytes()
        assert digest(data) == PINS[name]
        with ZipFile(io.BytesIO(data)) as z:
            roots = sorted({
                item.rsplit("/daily_receipt.json", 1)[0]
                for item in z.namelist()
                if item.endswith("/daily_receipt.json")
            })
            runs.extend(audit_run(z, name, root) for root in roots)
    assert len(runs) == 5
    latest = {}
    for run in runs:
        previous = latest.get(run["date"])
        if previous is None or timestamp(run["run_started_utc"]) > timestamp(previous["run_started_utc"]):
            latest[run["date"]] = run
    assert sorted(latest) == ["2026-12-11", "2026-12-12", "2026-12-13", "2026-12-19"]

    base = datetime.fromisoformat("2026-12-20T00:00:00+00:00")
    puck = (base + timedelta(minutes=10)).isoformat()
    boundary = {
        "span_4m59s": within_window([base.isoformat(), (base + timedelta(seconds=299)).isoformat()], puck),
        "span_5m00s": within_window([base.isoformat(), (base + timedelta(seconds=300)).isoformat()], puck),
        "span_5m01s": within_window([base.isoformat(), (base + timedelta(seconds=301)).isoformat()], puck),
        "latest_at_first_puck": within_window([base.isoformat(), puck], puck),
        "missing_time": within_window([base.isoformat(), None], puck),
    }
    assert boundary == {
        "span_4m59s": True,
        "span_5m00s": True,
        "span_5m01s": False,
        "latest_at_first_puck": False,
        "missing_time": False,
    }
    selected = list(latest.values())
    report = {
        "protocol": {
            "path": "docs/research/plans/2026-12-04-nhl-grand-salami-paired-cohort.md",
            "primary_window_seconds": 300,
            "window_inclusive": True,
            "all_captures_strictly_before_first_puck": True,
            "selection": "latest saved run per date; all revisions retained below",
        },
        "archive_sha256": PINS,
        "all_runs": runs,
        "latest_date_summary": {
            "dates": len(selected),
            "games": sum(row["games"] for row in selected),
            "direct_total_sides": sum(row["direct_total_sides"] for row in selected),
            "constituent_total_sides": sum(row["constituent_total_sides"] for row in selected),
            "direct_quote_times_present": sum(row["direct_quote_times_present"] for row in selected),
            "constituent_quote_times_present": sum(row["constituent_quote_times_present"] for row in selected),
            "eligible_dates": sum(row["eligible"] for row in selected),
            "prospective_rows_added": 0,
        },
        "synthetic_boundary_tests": boundary,
        "evidence_class": "retrospective capture-readiness audit; not prospective validation",
        "decision": "No December 11-19 date qualifies for the primary paired cohort.",
        "december_19_settlement": latest["2026-12-19"]["descriptive_settlement"],
        "next_action": "Capture a future complete slate with official IDs, authenticated same-book direct and constituent quotes, explicit rules, and original per-quote times within five minutes before first puck.",
    }
    print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
