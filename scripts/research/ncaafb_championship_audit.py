#!/usr/bin/env python3
"""Read-only, privacy-safe coverage audit for NCAAFB B1 championship research."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

VERSION = "NCAAFB-B1-COVERAGE-V1"
CONFERENCES = ("Conference USA", "Pac-12", "Big ?12", "MAC", "Mountain ?West", "American Athletic", "AAC", "Sun ?Belt", "SEC", "Big ?Ten", "ACC")


def classify(row: dict[str, str]) -> str:
    if row.get("home_division", "").lower() != "fbs" or row.get("away_division", "").lower() != "fbs":
        return "OUTSIDE_FBS_V_FBS"
    notes = row.get("notes", "")
    if re.search(r"college football playoff|\bCFP\b", notes, re.I):
        return "CFP"
    if re.search(r"championship", notes, re.I):
        if any(re.search(name, notes, re.I) for name in CONFERENCES):
            return "CONFERENCE_CHAMPIONSHIP"
        return "UNRESOLVED_CHAMPIONSHIP"
    if row.get("season_type", "").lower() == "postseason":
        if re.search(r"bowl|classic", notes, re.I):
            return "BOWL_NON_CFP"
        return "UNRESOLVED_POSTSEASON"
    if row.get("season_type", "").lower() == "regular":
        return "REGULAR_NON_CHAMPIONSHIP"
    return "UNKNOWN_EVENT_TYPE"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_csv(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise ValueError(f"No CSV header: {path}")
        return list(reader), reader.fieldnames


def unique_index(rows: list[dict[str, str]], label: str) -> dict[str, dict[str, str]]:
    result = {}
    for row in rows:
        key = row.get("game_id", "").strip()
        if not key or key in result:
            raise ValueError(f"{label} has missing or duplicate game_id")
        result[key] = row
    return result


def audit(schedule_path: Path, lines_path: Path, legacy_path: Path | None = None, staging_path: Path | None = None) -> tuple[dict, list[dict]]:
    schedule, schedule_fields = load_csv(schedule_path)
    lines, line_fields = load_csv(lines_path)
    required = {"game_id", "season", "week", "season_type", "start_date", "neutral_site", "home_team", "away_team", "home_division", "away_division", "notes"}
    if missing := required - set(schedule_fields):
        raise ValueError(f"schedule missing columns: {sorted(missing)}")
    games = unique_index(schedule, "schedule")
    quotes = unique_index(lines, "line source")
    quote_required = {"bookmaker", "away_spread_odds", "home_spread_odds", "quote_received_utc", "quote_asof_utc"}
    candidates = []
    for game_id, row in games.items():
        category = classify(row)
        if category != "CONFERENCE_CHAMPIONSHIP":
            continue
        q = quotes.get(game_id, {})
        same_season = not q or q.get("season", "") == row.get("season", "")
        spread = q.get("game_spread", "").strip()
        total = q.get("over_under", "").strip()
        reasons = []
        if not q:
            reasons.append("NO_EXACT_GAME_ID_LINE_ROW")
        elif not same_season:
            reasons.append("SEASON_MISMATCH")
        if not quote_required.issubset(line_fields):
            reasons.append("BOOK_PRICE_AND_QUOTE_TIMES_ABSENT")
        # A value in a pregame-named schedule column is not proof that it was
        # captured before the target quote or was the model's full feature set.
        reasons.append("FEATURE_TIMING_NOT_ESTABLISHED")
        # Numeric lines are inventory only, never verified book quotes.
        candidates.append({"game_id": game_id, "date": row.get("start_date", ""), "week": row.get("week", ""),
                           "category": category, "away_team": row.get("away_team", ""), "home_team": row.get("home_team", ""),
                           "neutral_site": row.get("neutral_site", ""), "numeric_spread_present": bool(spread),
                           "numeric_total_present": bool(total), "line_source": q.get("odds_source", ""),
                           "quote_verified": False, "blocked_reasons": ";".join(reasons) or "QUOTE_PROVENANCE_UNVERIFIED"})
    counts = {}
    for row in schedule:
        k = classify(row)
        counts[k] = counts.get(k, 0) + 1
    def profile(path: Path | None) -> dict | None:
        if path is None:
            return None
        rows, fields = load_csv(path)
        years = {}
        for r in rows:
            y = r.get("year", r.get("season", ""))
            years[y] = years.get(y, 0) + 1
        id_fields = [f for f in fields if "game_id" in f.lower()]
        return {"filename": path.name, "sha256": sha256(path), "rows": len(rows), "rows_by_year": years,
                "game_id_fields": id_fields, "nonempty_game_id_values": sum(bool(r.get(f, "").strip()) for r in rows for f in id_fields),
                "sensitive_fields_present": any(f.lower() in {"bet $", "net $", "my bet", "ou net $", "ou $"} for f in fields)}
    summary = {"audit_version": VERSION, "schedule": {"filename": schedule_path.name, "sha256": sha256(schedule_path), "rows": len(schedule)},
               "line_source": {"filename": lines_path.name, "sha256": sha256(lines_path), "rows": len(lines), "columns": line_fields},
               "population_counts": counts, "conference_championship_candidates": len(candidates),
               "neutral_candidates": sum(c["neutral_site"].lower() == "true" for c in candidates),
               "nonneutral_candidates": sum(c["neutral_site"].lower() == "false" for c in candidates),
               "unknown_neutral_candidates": sum(c["neutral_site"].lower() not in {"true", "false"} for c in candidates),
               "numeric_spread_candidates": sum(c["numeric_spread_present"] for c in candidates),
               "numeric_total_candidates": sum(c["numeric_total_present"] for c in candidates),
               "verified_historical_quotes": 0, "verified_asof_feature_bundles": 0, "model_comparison_eligible_games": 0,
               "actual_cash_pnl": None, "actual_cash_pnl_status": "UNAVAILABLE_NO_RECONCILED_WAGER_AND_SETTLEMENT_EVIDENCE",
               "legacy_archive": profile(legacy_path), "reconstruction_staging": profile(staging_path),
               "model_authority_changed": False, "raw_source_files_copied": False,
               "limitations": ["Event classification uses explicit championship/bowl/CFP notes and FBS divisions; week alone is not a classifier.",
                               "Numeric spread/total columns do not establish bookmaker, side prices, or point-in-time quote provenance.",
                               "Schedule pregame Elo is not a complete, verified as-of feature bundle.",
                               "Candidate inventory is not a certified season-wide census or an eligible model comparison cohort."]}
    return summary, candidates


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--schedule", type=Path, required=True)
    p.add_argument("--lines", type=Path, required=True)
    p.add_argument("--legacy", type=Path)
    p.add_argument("--staging", type=Path)
    p.add_argument("--output-dir", type=Path, required=True)
    a = p.parse_args()
    a.output_dir.mkdir(parents=True, exist_ok=True)
    summary_path = a.output_dir / "coverage.json"
    candidates_path = a.output_dir / "championship_candidates.csv"
    if summary_path.exists() or candidates_path.exists():
        raise SystemExit("Refusing to overwrite existing audit outputs")
    summary, candidates = audit(a.schedule, a.lines, a.legacy, a.staging)
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    with candidates_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(candidates[0]) if candidates else [])
        if candidates:
            w.writeheader(); w.writerows(candidates)
    print(json.dumps({k: summary[k] for k in ("conference_championship_candidates", "neutral_candidates", "numeric_spread_candidates", "verified_historical_quotes", "model_comparison_eligible_games")}, sort_keys=True))


if __name__ == "__main__":
    main()
