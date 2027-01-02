"""Reproduce the NHL Grand Salami totals fallback from pinned research inputs.

This module is read-only. It verifies archive and source hashes, chronology,
release identities, saved Grand Salami rows, and official outcomes. It does not
read account data, write databases, change scoring, or authorize a wager.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
from pathlib import Path
import random
from zipfile import ZipFile


V15_RELEASE = "NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22"
GS_RELEASE = "V15-INDEPENDENT-POISSON"
SEED = 20261204
BOOTSTRAPS = 10_000

ARCHIVES = {
    "2026-12-11": ("NHL_RUN_EVIDENCE_2026-12-11_12.zip", "edb3865a060a70d07014c72c202ee927b99c6367f91d133ff1b7104b71574de1", "2026-12-11"),
    "2026-12-12": ("NHL_RUN_EVIDENCE_2026-12-12_UPDATED.zip", "0c453375630f7493179b942963522fc60e3ead68fe9b28a8c77dd635db23e5ba", "2026-12-12"),
    "2026-12-13": ("NHL_RUN_EVIDENCE_2026-12-13.zip", "31a4465b7202cde28f5ebd38f8bc65f524bd675aef575f6a10d2af627d912be3", "2026-12-13"),
    "2026-12-19": ("NHL_Run_Evidence_2026-12-19.zip", "c7f09b1c7a3645f9574e08ce1266ae2371556c23813838d3c2a9c56fe13d4c98", "2026-12-19/daily"),
}

SOURCE_FILES = {
    "calibration": ("docs/research/results/2026-12-19-nhl-plan-a-market-calibration.json", "85cf11e5a5684d6dd90e37e0ce556cf58bea087bf0cb397121f4e007d9adcd16"),
    "dec19_manifest": ("docs/research/results/2026-12-19-nhl-plan-a-expansion-input.json", "364e6f4af3cc93b5b4b0ad77307df0582df4308fa241f3c6820e02e10d06deb2"),
    "dec19_final": ("docs/research/results/2026-12-20-nhl-plan-a-80.json", "ae2fc84ea2a33f1994ca043c80b8702de2b970e4bf92c92f5bbceaf728db4c8c"),
}

SPREAD_TRACKER = (
    "private/Gambling/NHL_GS_SPREAD_DAY0_TRACKING_V2.zip",
    "f8ae7fe03d6afbf2c682dafe4762bfd4d81a06e631bbe8a3f0c1a6d383fc647e",
)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_json(path: Path, expected: str) -> dict:
    raw = path.read_bytes()
    if digest(raw) != expected:
        raise ValueError(f"hash mismatch: {path}")
    return json.loads(raw)


def read_csv(data: bytes) -> list[dict[str, str]]:
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def poisson_over(mean: float, line: float) -> float:
    if line % 1 != 0.5:
        raise ValueError("fallback supports half-goal totals only")
    cutoff = math.floor(line)
    under = math.fsum(
        math.exp(-mean) * mean ** k / math.factorial(k)
        for k in range(cutoff + 1)
    )
    return 1 - under


def scores(p_over: float, actual_over: bool) -> dict[str, float]:
    p = p_over if actual_over else 1 - p_over
    return {"brier": 2 * (1 - p) ** 2, "log_loss": -math.log(p)}


def paired_summary(rows: list[dict], metric: str) -> dict:
    differences = [row["v15"][metric] - row["market_sum"][metric] for row in rows]
    estimate = math.fsum(differences) / len(differences)
    rng = random.Random(SEED)
    draws = sorted(
        math.fsum(rng.choices(differences, k=len(differences))) / len(differences)
        for _ in range(BOOTSTRAPS)
    )
    loo = {}
    for index, row in enumerate(rows):
        remaining = differences[:index] + differences[index + 1:]
        loo[row["date"]] = math.fsum(remaining) / len(remaining)
    return {
        "v15_mean": math.fsum(row["v15"][metric] for row in rows) / len(rows),
        "market_sum_mean": math.fsum(row["market_sum"][metric] for row in rows) / len(rows),
        "v15_minus_market_sum": estimate,
        "lower_v15_dates": sum(value < 0 for value in differences),
        "dates": len(rows),
        "date_cluster_bootstrap_95": [draws[249], draws[9749]],
        "leave_one_date_out": loo,
        "bootstrap_seed": SEED,
        "bootstrap_replicates": BOOTSTRAPS,
    }


def official_outcomes(root: Path) -> tuple[dict[str, list[int]], dict]:
    calibration = read_json(root / SOURCE_FILES["calibration"][0], SOURCE_FILES["calibration"][1])
    manifest = read_json(root / SOURCE_FILES["dec19_manifest"][0], SOURCE_FILES["dec19_manifest"][1])
    final = read_json(root / SOURCE_FILES["dec19_final"][0], SOURCE_FILES["dec19_final"][1])
    outcomes = {}
    for game in calibration["official_outcomes"]["games"]:
        outcomes[f"NHL:{game['date']}:{game['game'].replace(' @ ', '@')}"] = [game["away_goals"], game["home_goals"]]
    for game in manifest["slate"]:
        if game["goals"] is not None:
            outcomes[f"NHL:2026-12-19:{game['game'].replace(' @ ', '@')}"] = game["goals"]
    appended = final["official"]
    if isinstance(appended, dict) and {"away", "home", "goals"} <= appended.keys():
        outcomes[f"NHL:2026-12-19:{appended['away']}@{appended['home']}"] = appended["goals"]
    elif isinstance(appended, list):
        for game in appended:
            outcomes[f"NHL:2026-12-19:{game['game'].replace(' @ ', '@')}"] = game["goals"]
    return outcomes, {
        name: {"path": path, "sha256": expected}
        for name, (path, expected) in SOURCE_FILES.items()
    }


def audit_date(root: Path, date: str, outcomes: dict[str, list[int]]) -> dict:
    filename, expected_hash, prefix = ARCHIVES[date]
    archive = root / "private/Sports-Betting" / filename
    raw_archive = archive.read_bytes()
    if digest(raw_archive) != expected_hash:
        raise ValueError(f"hash mismatch: {archive}")
    with ZipFile(io.BytesIO(raw_archive)) as z:
        def raw(name: str) -> bytes:
            return z.read(f"{prefix}/{name}")

        board_raw = raw("intake/board.json")
        features_raw = raw("run/scored/pregame_features.csv")
        v15_raw = raw("run/scored/v15_all.csv")
        spec_raw = raw("run/scored/gs_spec.json")
        audit_raw = raw("run/scored/gs_audit.json")
        scored_raw = raw("run/scored/all_scored.csv")
        board = json.loads(board_raw)
        features = read_csv(features_raw)
        v15 = read_csv(v15_raw)
        spec = json.loads(spec_raw)
        audit = json.loads(audit_raw)
        scored = read_csv(scored_raw)

    ids = [row["game_id"] for row in board]
    if ids != spec["game_ids"] or set(ids) != {row["event_id"] for row in features}:
        raise ValueError(f"game identity mismatch: {date}")
    if any(row["feature_cutoff_exclusive"] != date for row in features):
        raise ValueError(f"feature cutoff mismatch: {date}")
    if any(row[team + "_history_through"] >= date for row in features for team in ("away", "home")):
        raise ValueError(f"post-cutoff feature history: {date}")
    if any(row["game_type"] != "R" for row in features):
        raise ValueError(f"non-regular-season game: {date}")
    over_rows = [row for row in v15 if row["selection"] == "Over"]
    if len(over_rows) != len(board) or any(row["model_version"] != V15_RELEASE for row in over_rows):
        raise ValueError(f"V15 release mismatch: {date}")
    if {row["game_id"] for row in over_rows} != set(ids):
        raise ValueError(f"V15 game mismatch: {date}")
    for game in board:
        if {game["quote_away"]["total_side"], game["quote_home"]["total_side"]} != {"O", "U"}:
            raise ValueError(f"constituent side mismatch: {date}")
        if game["quote_away"]["total_line"] != game["quote_home"]["total_line"]:
            raise ValueError(f"constituent line mismatch: {date}")
        v15_row, = [row for row in over_rows if row["game_id"] == game["game_id"]]
        if float(v15_row["line"]) != game["quote_away"]["total_line"]:
            raise ValueError(f"saved line mismatch: {date}")
    if audit["spec_sha256"] != digest(spec_raw) or audit["game_ids"] != ids:
        raise ValueError(f"GS audit mismatch: {date}")
    gs_over, = [row for row in scored if row["market"] == "GS Total" and row["selection"] == "Over"]
    direct_over, = [row for row in spec["contracts"] if row["market"] == "GS Total" and row["selection"] == "Over"]
    line = float(gs_over["line"])
    if line != float(direct_over["line"]) or gs_over["forecast_version"] != GS_RELEASE or float(gs_over["p_push"]) != 0:
        raise ValueError(f"saved GS row mismatch: {date}")
    v15_mean = math.fsum(float(row["expected_goals"]) for row in over_rows)
    market_sum_mean = math.fsum(float(row["line"]) for row in over_rows)
    if not math.isclose(v15_mean, float(audit["expected_goals"]), abs_tol=1e-12):
        raise ValueError(f"V15 mean mismatch: {date}")
    v15_p = poisson_over(v15_mean, line)
    if not math.isclose(v15_p, float(gs_over["p_win"]), abs_tol=1e-12):
        raise ValueError(f"saved GS probability mismatch: {date}")
    if set(ids) - outcomes.keys():
        raise ValueError(f"missing official outcomes: {date}")
    goals = sum(sum(outcomes[game_id]) for game_id in ids)
    actual_over = goals > line
    control_p = poisson_over(market_sum_mean, line)
    return {
        "date": date,
        "games": len(ids),
        "official_goals": goals,
        "direct_line": line,
        "outcome": "Over" if actual_over else "Under",
        "feature_cutoff_exclusive": date,
        "max_feature_history_through": max(row[team + "_history_through"] for row in features for team in ("away", "home")),
        "v15": {"mean": v15_mean, "p_over": v15_p, **scores(v15_p, actual_over)},
        "market_sum": {"mean": market_sum_mean, "p_over": control_p, **scores(control_p, actual_over)},
        "artifacts": {
            "archive": filename,
            "archive_sha256": expected_hash,
            "board_sha256": digest(board_raw),
            "pregame_features_sha256": digest(features_raw),
            "v15_all_sha256": digest(v15_raw),
            "gs_spec_sha256": digest(spec_raw),
            "gs_audit_sha256": digest(audit_raw),
            "all_scored_sha256": digest(scored_raw),
        },
    }


def spread_provenance(root: Path) -> dict:
    path, expected = SPREAD_TRACKER
    raw = (root / path).read_bytes()
    if digest(raw) != expected:
        raise ValueError(f"hash mismatch: {path}")
    with ZipFile(io.BytesIO(raw)) as z:
        manifest_raw = z.read("snapshot_manifest.json")
        ledger_raw = z.read("prospective_ledger.csv")
    manifest = json.loads(manifest_raw)
    ledger = read_csv(ledger_raw)
    if len(ledger) != 1 or ledger[0]["source_artifact_sha256"] != manifest["immutable_source_zip_sha256"]:
        raise ValueError("spread provenance mismatch")
    row = ledger[0]
    return {
        "tracker_path": path,
        "tracker_sha256": expected,
        "snapshot_manifest_sha256": digest(manifest_raw),
        "prospective_ledger_sha256": digest(ledger_raw),
        "immutable_source_sha256": manifest["immutable_source_zip_sha256"],
        "slate_date": row["slate_date"],
        "model_version": row["model_version"],
        "games_expected": int(row["games_expected"]),
        "registered_side": row["spread_side"],
        "p_win_frozen": float(row["p_win_frozen"]),
        "p_loss_frozen": float(row["p_loss_frozen"]),
        "settlement_status": row["settlement_status"],
        "source_snapshot_origin": row["source_snapshot_origin"],
        "decision": "provenance recovered; settlement and exact pregame price timing remain unverified",
    }


def analyze(root: Path) -> dict:
    outcomes, sources = official_outcomes(root)
    rows = [audit_date(root, date, outcomes) for date in ARCHIVES]
    primary = rows[:3]
    return {
        "analysis_id": "nhl-gs-fallback-20261220-0300",
        "classification": "retrospective descriptive diagnostic; not prospective validation",
        "objective": "Test whether saved V15 independent-Poisson Grand Salami totals outperform a market-sum Poisson control when the paired pregame cohort is empty.",
        "hypothesis": "V15 has lower date-level Brier and log loss than the market-sum control with a paired date-bootstrap upper limit below zero.",
        "baseline": "Poisson Grand Salami distribution with mean equal to the sum of saved constituent game-total lines.",
        "release_ids": {"component": V15_RELEASE, "grand_salami": GS_RELEASE},
        "source_records": sources,
        "dates": rows,
        "primary_fallback": {
            "coverage": {"dates": 3, "games": sum(row["games"] for row in primary), "date_range": [primary[0]["date"], primary[-1]["date"]]},
            "metrics": {metric: paired_summary(primary, metric) for metric in ("brier", "log_loss")},
        },
        "expanded_sensitivity": {
            "coverage": {"dates": 4, "games": sum(row["games"] for row in rows), "date_range": [rows[0]["date"], rows[-1]["date"]]},
            "metrics": {metric: paired_summary(rows, metric) for metric in ("brier", "log_loss")},
        },
        "spread_checkpoint": spread_provenance(root),
        "decision_criteria": "Directional support requires lower V15 loss on a reliable share of dates and a paired date-bootstrap upper bound below zero.",
        "decision": "No stable V15 advantage is established: both primary and sensitivity intervals include zero and the primary leave-one-date-out sign reverses.",
        "unsupported": ["model promotion", "pricing or EV claims", "Kelly or tier changes", "prospective validation", "actual cash P&L", "operational modeldata synchronization"],
        "limitations": [
            "Only three primary slate dates and 21 games; the expanded sensitivity has four dates and 30 games.",
            "No date passes the registered paired direct-versus-constituent timing protocol.",
            "Saved constituent lines are used as means for a Poisson control; this is a diagnostic approximation, not a market-implied distribution.",
            "Historical prices and original per-quote timestamps are incomplete, so return and pricing-dependent metrics are unavailable.",
        ],
        "next_action": "Capture the next complete eligible same-book slate; independently verify the original October 25 spread checkpoint before settlement; continue P0/P1 evidence recovery.",
    }
