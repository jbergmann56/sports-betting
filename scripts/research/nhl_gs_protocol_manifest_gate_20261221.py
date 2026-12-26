"""Synthetic manifest gate for the registered NHL Grand Salami protocol.

This verifies fail-closed identity, coverage, book, rule, cutoff, and chronology
logic. It uses no sportsbook prices, outcomes, account data, or model outputs.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime
import json


REQUIRED_SIDES = {"Over", "Under"}


def parse_time(value: object) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo is not None else None


def validate_manifest(manifest: dict) -> dict:
    """Return complete blocking reasons; never stop at the first failure."""
    reasons: list[str] = []

    def block(reason: str) -> None:
        if reason not in reasons:
            reasons.append(reason)

    official = manifest.get("official_games", [])
    official_ids = [row.get("game_id") for row in official if isinstance(row, dict)]
    if (
        not official_ids
        or any(not isinstance(game_id, str) or not game_id.isdigit() for game_id in official_ids)
        or len(set(official_ids)) != len(official_ids)
    ):
        block("stable_official_game_ids_invalid_or_duplicate")

    captured_ids = manifest.get("captured_game_ids", [])
    if len(captured_ids) != len(set(captured_ids)):
        block("captured_game_ids_duplicate")
    if set(captured_ids) != set(official_ids):
        block("official_slate_membership_incomplete_or_extra")

    direct = manifest.get("direct_gs", {})
    direct_sides = direct.get("sides", {}) if isinstance(direct, dict) else {}
    if set(direct_sides) != REQUIRED_SIDES or any(
        direct_sides.get(side, {}).get("price") is None for side in REQUIRED_SIDES
    ):
        block("direct_gs_side_pair_incomplete")
    if not direct.get("market_rule"):
        block("direct_gs_settlement_rule_missing")

    constituents = manifest.get("constituents", [])
    constituent_ids = [row.get("game_id") for row in constituents if isinstance(row, dict)]
    if (
        len(constituents) != len(official_ids)
        or len(constituent_ids) != len(set(constituent_ids))
        or set(constituent_ids) != set(official_ids)
        or any(set(row.get("sides", {})) != REQUIRED_SIDES for row in constituents)
        or any(
            row.get("sides", {}).get(side, {}).get("price") is None
            for row in constituents for side in REQUIRED_SIDES
        )
    ):
        block("constituent_total_pairs_incomplete")

    books = [direct.get("book")] + [row.get("book") for row in constituents]
    if any(not book for book in books) or len(set(books)) != 1:
        block("same_book_identity_unverified_or_mismatched")

    captures = [direct.get("capture_utc")] + [row.get("capture_utc") for row in constituents]
    parsed_captures = [parse_time(value) for value in captures]
    if any(value is None for value in parsed_captures):
        block("original_capture_time_missing_or_invalid")

    puck = parse_time(manifest.get("first_puck_utc"))
    cutoff = parse_time(manifest.get("feature_cutoff_utc"))
    if puck is None:
        block("first_puck_time_missing_or_invalid")
    if cutoff is None:
        block("feature_cutoff_missing_or_invalid")
    elif puck is not None and cutoff >= puck:
        block("feature_cutoff_not_strictly_prepuck")

    valid_captures = [value for value in parsed_captures if value is not None]
    if puck is not None and valid_captures and any(value >= puck for value in valid_captures):
        block("quote_capture_not_strictly_prepuck")
    if len(valid_captures) != len(captures) or (
        valid_captures and (max(valid_captures) - min(valid_captures)).total_seconds() > 300
    ):
        block("five_minute_capture_window_unverified")

    return {"eligible": not reasons, "blocked_reasons": reasons}


def baseline_manifest() -> dict:
    sides = {"Over": {"price": -110}, "Under": {"price": -110}}
    return {
        "official_games": [{"game_id": game_id} for game_id in ("2026020585", "2026020586", "2026020587")],
        "captured_game_ids": ["2026020585", "2026020586", "2026020587"],
        "direct_gs": {
            "book": "Bovada",
            "market_rule": "official-time aggregate goals; tie refunds",
            "capture_utc": "2026-12-21T00:04:00Z",
            "sides": deepcopy(sides),
        },
        "constituents": [
            {
                "game_id": game_id,
                "book": "Bovada",
                "capture_utc": f"2026-12-21T00:0{minute}:00Z",
                "sides": deepcopy(sides),
            }
            for game_id, minute in zip(("2026020585", "2026020586", "2026020587"), (1, 2, 3))
        ],
        "feature_cutoff_utc": "2026-12-20T23:55:00Z",
        "first_puck_utc": "2026-12-21T00:10:00Z",
    }


def cases() -> list[dict]:
    base = baseline_manifest()
    case_specs = [("eligible_control", base, [])]

    def mutated(name: str, change, expected: list[str]) -> None:
        item = deepcopy(base)
        change(item)
        case_specs.append((name, item, expected))

    mutated(
        "missing_official_game",
        lambda x: x["captured_game_ids"].pop(),
        ["official_slate_membership_incomplete_or_extra"],
    )
    mutated(
        "duplicate_official_id",
        lambda x: x["official_games"].__setitem__(2, {"game_id": "2026020586"}),
        ["stable_official_game_ids_invalid_or_duplicate", "official_slate_membership_incomplete_or_extra", "constituent_total_pairs_incomplete"],
    )
    mutated(
        "duplicate_captured_id",
        lambda x: x["captured_game_ids"].__setitem__(2, "2026020586"),
        ["captured_game_ids_duplicate", "official_slate_membership_incomplete_or_extra"],
    )
    mutated(
        "missing_direct_under",
        lambda x: x["direct_gs"]["sides"].pop("Under"),
        ["direct_gs_side_pair_incomplete"],
    )
    mutated(
        "missing_rule",
        lambda x: x["direct_gs"].__setitem__("market_rule", None),
        ["direct_gs_settlement_rule_missing"],
    )
    mutated(
        "missing_constituent_pair",
        lambda x: x["constituents"][1]["sides"].pop("Under"),
        ["constituent_total_pairs_incomplete"],
    )
    mutated(
        "mixed_book",
        lambda x: x["constituents"][1].__setitem__("book", "OtherBook"),
        ["same_book_identity_unverified_or_mismatched"],
    )
    mutated(
        "missing_original_time",
        lambda x: x["constituents"][0].__setitem__("capture_utc", None),
        ["original_capture_time_missing_or_invalid", "five_minute_capture_window_unverified"],
    )
    mutated(
        "capture_at_first_puck",
        lambda x: x["direct_gs"].__setitem__("capture_utc", x["first_puck_utc"]),
        ["quote_capture_not_strictly_prepuck", "five_minute_capture_window_unverified"],
    )
    mutated(
        "stale_constituent_capture",
        lambda x: x["constituents"][0].__setitem__("capture_utc", "2026-12-20T23:58:59Z"),
        ["five_minute_capture_window_unverified"],
    )
    mutated(
        "feature_cutoff_at_puck",
        lambda x: x.__setitem__("feature_cutoff_utc", x["first_puck_utc"]),
        ["feature_cutoff_not_strictly_prepuck"],
    )
    mutated(
        "compound_identity_book_and_cutoff_failure",
        lambda x: (
            x["captured_game_ids"].pop(),
            x["constituents"][0].__setitem__("book", "OtherBook"),
            x.__setitem__("feature_cutoff_utc", x["first_puck_utc"]),
        ),
        [
            "official_slate_membership_incomplete_or_extra",
            "same_book_identity_unverified_or_mismatched",
            "feature_cutoff_not_strictly_prepuck",
        ],
    )

    report = []
    for name, manifest, expected in case_specs:
        result = validate_manifest(manifest)
        report.append({
            "case": name,
            "expected_blockers": expected,
            **result,
            "expected_blockers_retained": all(reason in result["blocked_reasons"] for reason in expected),
        })
    return report


def analyze() -> dict:
    matrix = cases()
    mutants = matrix[1:]
    return {
        "analysis_id": "nhl-gs-protocol-manifest-gate-20261221",
        "night": "2026-12-20 CT",
        "checkpoint": "2026-12-21 05:00 CST",
        "classification": "synthetic protocol validation; no market or outcome evidence",
        "authority_effect": "none",
        "protocol": "docs/research/plans/2026-12-04-nhl-grand-salami-paired-cohort.md",
        "baseline": "one internally complete three-game synthetic manifest",
        "matrix": matrix,
        "summary": {
            "cases": len(matrix),
            "eligible_controls": sum(row["eligible"] for row in matrix[:1]),
            "mutants": len(mutants),
            "mutants_rejected": sum(not row["eligible"] for row in mutants),
            "mutants_with_all_expected_blockers_retained": sum(row["expected_blockers_retained"] for row in mutants),
            "prospective_dates_added": 0,
            "real_prices_used": 0,
            "outcomes_used": 0,
        },
        "decision": "The manifest gate fails closed and retains concurrent identity, coverage, book, rule, capture, and feature-cutoff blockers. The real prospective cohort remains empty.",
        "missing_evidence": [
            "complete official future slate with stable game IDs",
            "authenticated same-book direct GS and constituent quote pairs",
            "original per-quote timestamps within the registered window",
            "explicit direct-market settlement rule",
            "immutable pre-outcome feature and score manifest",
        ],
        "explicitly_not_supported": [
            "model calibration or comparison",
            "EV, ROI, CLV, Kelly or stake",
            "model promotion or production change",
            "cash-P&L inference",
        ],
    }


def main() -> None:
    print(json.dumps(analyze(), indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
