"""Audit final-score coverage for rows in the pre-2023 NHL market-gap export.

This is a read-only research audit. It does not fill prices, change quote
eligibility, or mutate a frozen dataset. The schedule source is the archived
``modern_nhl_schedule.json`` member from the supplied NHL evidence bundle.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import zipfile
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any


SCHEDULE_MEMBER = "data/raw/modern_nhl_schedule.json"
GAP_COLUMNS = {"season_end", "date", "game_id", "away_abbr", "home_abbr"}
SCHEDULE_COLUMNS = {
    "game_id",
    "game_date",
    "game_type",
    "game_state",
    "home_team_abbr",
    "away_team_abbr",
    "home_score",
    "away_score",
    "game_json_url",
}


def _sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def audit(gap_csv: Path, evidence_zip: Path) -> dict[str, Any]:
    """Return score-coverage diagnostics keyed only by official game ID."""
    gap_csv = Path(gap_csv)
    evidence_zip = Path(evidence_zip)
    gap_bytes = gap_csv.read_bytes()
    with gap_csv.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        gap_rows = list(reader)
        gap_columns = set(reader.fieldnames or ())
    if not GAP_COLUMNS.issubset(gap_columns):
        raise ValueError(f"gap CSV is missing required columns: {sorted(GAP_COLUMNS - gap_columns)}")

    archive_bytes = evidence_zip.read_bytes()
    with zipfile.ZipFile(evidence_zip) as archive:
        schedule_bytes = archive.read(SCHEDULE_MEMBER)
    schedule_rows = json.loads(schedule_bytes)
    if not isinstance(schedule_rows, list):
        raise ValueError("archived schedule member must contain a JSON list")
    if schedule_rows and not SCHEDULE_COLUMNS.issubset(schedule_rows[0]):
        raise ValueError(
            "archived schedule rows are missing required columns: "
            f"{sorted(SCHEDULE_COLUMNS - set(schedule_rows[0]))}"
        )

    ids: dict[str, list[dict[str, Any]]] = {}
    for row in schedule_rows:
        ids.setdefault(str(row["game_id"]), []).append(row)

    seasons: Counter[str] = Counter()
    date_offsets: Counter[int | str] = Counter()
    checks: Counter[str] = Counter()
    for gap in gap_rows:
        season = str(gap["season_end"])
        seasons[season] += 1
        matches = ids.get(str(gap["game_id"]), [])
        if not matches:
            checks["missing_game_id"] += 1
            continue
        if len(matches) != 1:
            checks["duplicate_schedule_game_id"] += 1
            continue
        game = matches[0]
        if (
            str(gap["away_abbr"]) != str(game["away_team_abbr"])
            or str(gap["home_abbr"]) != str(game["home_team_abbr"])
        ):
            checks["team_mismatch"] += 1
            continue
        checks["game_id_and_teams_match"] += 1
        if str(game["game_state"]).upper() != "OFF":
            checks["not_final"] += 1
            continue
        try:
            away_score = int(game["away_score"])
            home_score = int(game["home_score"])
        except (TypeError, ValueError):
            checks["missing_or_noninteger_score"] += 1
            continue
        if away_score < 0 or home_score < 0:
            checks["missing_or_noninteger_score"] += 1
            continue
        checks["final_score_available"] += 1
        try:
            offset = (
                date.fromisoformat(str(game["game_date"]))
                - date.fromisoformat(str(gap["date"]))
            ).days
        except ValueError:
            offset = "invalid_date"
        date_offsets[offset] += 1

    complete = (
        checks["final_score_available"] == len(gap_rows)
        and checks["game_id_and_teams_match"] == len(gap_rows)
    )
    return {
        "audit": "NHL-PRE2023-MARKET-GAP-RESULT-COVERAGE-V1",
        "scope": "score coverage for market-gap rows; does not validate or fill market quotes",
        "status": "FINAL_SCORE_AVAILABLE_FOR_ALL_ROWS" if complete else "INCOMPLETE",
        "gap_rows": len(gap_rows),
        "gap_rows_by_season_end": dict(sorted(seasons.items())),
        "checks": dict(sorted(checks.items())),
        "schedule_date_minus_gap_date_days": {
            str(key): value for key, value in sorted(date_offsets.items(), key=lambda item: str(item[0]))
        },
        "sources": {
            "gap_csv_name": gap_csv.name,
            "gap_csv_sha256": _sha256_bytes(gap_bytes),
            "evidence_archive_name": evidence_zip.name,
            "evidence_archive_sha256": _sha256_bytes(archive_bytes),
            "schedule_member": SCHEDULE_MEMBER,
            "schedule_member_sha256": _sha256_bytes(schedule_bytes),
            "per_game_source_url_field": "game_json_url",
        },
        "interpretation": (
            "All market-gap rows have a final score in the archived schedule by exact game ID "
            "and matching home/away abbreviations. This confirms result coverage only; it does "
            "not make any historical price provenance-complete or quote-eligible."
            if complete
            else "One or more market-gap rows lack an exact, final, team-consistent result match."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gap_csv", type=Path)
    parser.add_argument("evidence_zip", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.gap_csv, args.evidence_zip), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

