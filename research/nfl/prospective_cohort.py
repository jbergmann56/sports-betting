"""Research-only admission of pregame Champion/Challenger forecast pairs.

Consumes a reviewed JSON export; never fetches odds, scores a game, queries a
database, computes returns, or grants operational authority.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re

DEFAULT_RELEASES = {
    "CHAMPION": "NFL_REV2_CAL_20261024",
    "CHALLENGER": "NFL_W8_FULL_SLOPE_20261026",
}
_SHA = re.compile(r"^[0-9a-fA-F]{64}$")
_TIMES = ("kickoff_utc", "quote_received_utc", "scored_at_utc",
          "feature_cutoff_utc", "source_available_utc")
_IDS = ("forecast_id", "game_id", "capture_id", "quote_id", "release_id")
_HASHES = ("quote_payload_sha256", "feature_snapshot_sha256", "model_code_sha256")


def _time(value):
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed.astimezone(timezone.utc) if parsed.tzinfo else None


def _number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value) if math.isfinite(value) else None


def _identity(row):
    return hashlib.sha256(json.dumps(
        row, sort_keys=True, separators=(",", ":"), default=str
    ).encode("utf-8")).hexdigest()


def admit(rows, *, asof_utc, releases=None):
    """Return deterministic audit and admitted canonical quote pairs.

    Provenance flags are upstream attestations; this function does not
    authenticate remote receipts or verify the bytes named by a SHA256.
    """
    asof = _time(asof_utc)
    if asof is None:
        raise ValueError("asof_utc must be an offset-aware ISO timestamp")
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError("input must be a JSON array of objects")
    releases = dict(DEFAULT_RELEASES if releases is None else releases)
    if set(releases) != {"CHAMPION", "CHALLENGER"} or any(
        not isinstance(v, str) or not v for v in releases.values()
    ):
        raise ValueError("two named, nonempty releases are required")

    # Sorting removes input order as a source of first-record privilege.
    ordered = sorted(rows, key=lambda r: (str(r.get("forecast_id")), _identity(r)))
    fingerprints = defaultdict(set)
    for row in ordered:
        forecast_id = row.get("forecast_id")
        if isinstance(forecast_id, str) and forecast_id:
            fingerprints[forecast_id].add(_identity(row))
    conflicting = {key for key, hashes in fingerprints.items() if len(hashes) > 1}
    seen = set()
    audit = []
    eligible = []

    for row in ordered:
        reasons = []
        for key in _IDS:
            if not isinstance(row.get(key), str) or not row[key]:
                reasons.append("INVALID_" + key.upper())
        role = row.get("role")
        if not isinstance(role, str) or role not in releases:
            reasons.append("INVALID_ROLE")
        elif row.get("release_id") != releases[role]:
            reasons.append("RELEASE_MISMATCH")
        market = row.get("market")
        if market not in ("Spread", "Total", "Moneyline"):
            reasons.append("INVALID_MARKET")
        elif row.get("side") != ("Over" if market == "Total" else "Home"):
            reasons.append("NONCANONICAL_SIDE")
        if row.get("bookmaker") != "Bovada":
            reasons.append("BOOKMAKER_MISMATCH")
        if row.get("evidence_kind") != "GENUINE_PREGAME":
            reasons.append("NOT_GENUINE_PREGAME")
        if row.get("source_metadata_verified") is not True:
            reasons.append("SOURCE_METADATA_UNVERIFIED")
        if row.get("features_pregame_verified") is not True:
            reasons.append("FEATURES_PREGAME_UNVERIFIED")
        for key in _HASHES:
            if not isinstance(row.get(key), str) or not _SHA.fullmatch(row[key]):
                reasons.append("INVALID_" + key.upper())
        line = _number(row.get("line"))
        if market != "Moneyline" and line is None:
            reasons.append("INVALID_LINE")
        if market == "Moneyline" and row.get("line") is not None:
            reasons.append("MONEYLINE_HAS_LINE")
        odds = _number(row.get("odds"))
        if odds is None or abs(odds) < 100:
            reasons.append("INVALID_ODDS")
        probabilities = [_number(row.get(key)) for key in ("p_win", "p_push", "p_loss")]
        if (any(value is None or value < 0 or value > 1 for value in probabilities)
                or abs(sum(v or 0 for v in probabilities) - 1) > 1e-8):
            reasons.append("INVALID_PROBABILITIES")
        if row.get("probability_basis") != "UNCONDITIONAL_WIN_PUSH_LOSS":
            reasons.append("PROBABILITY_BASIS_UNVERIFIED")
        times = {key: _time(row.get(key)) for key in _TIMES}
        for key, value in times.items():
            if value is None:
                reasons.append("INVALID_" + key.upper())
        if all(times.values()):
            if times["quote_received_utc"] >= times["kickoff_utc"] or times["scored_at_utc"] >= times["kickoff_utc"]:
                reasons.append("NOT_PREGAME")
            if times["quote_received_utc"] > times["scored_at_utc"]:
                reasons.append("QUOTE_AFTER_SCORE")
            if times["feature_cutoff_utc"] > times["scored_at_utc"]:
                reasons.append("FEATURE_AFTER_SCORE")
            if times["source_available_utc"] > times["scored_at_utc"]:
                reasons.append("SOURCE_AFTER_SCORE")
            if any(value > asof for key, value in times.items() if key != "kickoff_utc"):
                reasons.append("EVIDENCE_AFTER_AUDIT_ASOF")
        forecast_id = row.get("forecast_id")
        if isinstance(forecast_id, str) and forecast_id in conflicting:
            reasons.append("CONFLICTING_FORECAST_ID")
        elif isinstance(forecast_id, str) and forecast_id in seen:
            reasons.append("DUPLICATE_FORECAST_COPY")
        if isinstance(forecast_id, str):
            seen.add(forecast_id)
        entry = {"forecast_id": forecast_id if isinstance(forecast_id, str) else None,
                 "game_id": row.get("game_id") if isinstance(row.get("game_id"), str) else None,
                 "role": role if isinstance(role, str) else None,
                 "reasons": sorted(set(reasons))}
        audit.append(entry)
        if not reasons:
            eligible.append((row, entry, times))

    groups = defaultdict(list)
    for row, entry, times in eligible:
        key = (row["game_id"], row["market"], row["side"], row["line"],
               row["odds"], row["bookmaker"], row["capture_id"], row["quote_id"])
        groups[key].append((row, entry, times))
    candidates = []
    for key, group in groups.items():
        roles = Counter(row["role"] for row, _, _ in group)
        if roles != {"CHAMPION": 1, "CHALLENGER": 1}:
            for _, entry, _ in group:
                entry["reasons"].append("UNPAIRED_OR_DUPLICATE_ROLE")
            continue
        by_role = {row["role"]: (row, entry, times) for row, entry, times in group}
        champion, challenger = by_role["CHAMPION"], by_role["CHALLENGER"]
        a, b = champion[0], challenger[0]
        if (champion[2]["kickoff_utc"] != challenger[2]["kickoff_utc"]
                or champion[2]["quote_received_utc"] != challenger[2]["quote_received_utc"]
                or a["quote_payload_sha256"].lower() != b["quote_payload_sha256"].lower()):
            for _, entry, _ in group:
                entry["reasons"].append("PAIR_PROVENANCE_MISMATCH")
            continue
        candidates.append((key, champion, challenger))

    # One earliest complete quote per physical game/market/canonical side.
    candidates.sort(key=lambda pair: (
        pair[1][2]["quote_received_utc"], pair[1][2]["scored_at_utc"],
        pair[0], pair[1][0]["forecast_id"], pair[2][0]["forecast_id"]
    ))
    selected = set()
    pairs = []
    for key, champion, challenger in candidates:
        cell = key[:3]
        if cell in selected:
            champion[1]["reasons"].append("NOT_PRIMARY_REFRESH")
            challenger[1]["reasons"].append("NOT_PRIMARY_REFRESH")
            continue
        selected.add(cell)
        pairs.append({
            "game_id": key[0], "market": key[1], "side": key[2], "line": key[3],
            "odds": key[4], "bookmaker": key[5], "capture_id": key[6], "quote_id": key[7],
            "quote_received_utc": champion[0]["quote_received_utc"],
            "forecast_ids": {
                "CHAMPION": champion[0]["forecast_id"],
                "CHALLENGER": challenger[0]["forecast_id"],
            },
            "releases": dict(releases),
        })
    audit.sort(key=lambda item: (str(item["forecast_id"]), str(item["game_id"]), str(item["role"]), item["reasons"]))
    counts = Counter(reason for item in audit for reason in item["reasons"])
    return {
        "schema_version": 1, "asof_utc": asof.isoformat(), "releases": dict(releases),
        "production_authority": False, "wagering_authorized": False,
        "independent_source_authentication_performed": False,
        "paired_quotes": len(pairs), "distinct_games": len({p["game_id"] for p in pairs}),
        "reason_counts": dict(sorted(counts.items())),
        "pairs": pairs, "audit": audit,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--asof", required=True)
    args = parser.parse_args()
    result = admit(json.loads(args.input.read_text(encoding="utf-8")), asof_utc=args.asof)
    with args.output.open("x", encoding="utf-8") as target:
        json.dump(result, target, indent=2, sort_keys=True, allow_nan=False)
        target.write("\n")


if __name__ == "__main__":
    main()
