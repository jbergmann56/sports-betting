from __future__ import annotations

import csv
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


MODULE = (
    Path(__file__).parents[1]
    / "docs"
    / "research"
    / "reproduction"
    / "nhl-2026-12-04"
    / "pre2023_result_coverage_audit.py"
)
sys.path.insert(0, str(MODULE.parent))
import pre2023_result_coverage_audit as audit_module  # noqa: E402


class Pre2023ResultCoverageAuditTests(unittest.TestCase):
    def _inputs(self, root: Path, games: list[dict[str, object]]) -> tuple[Path, Path]:
        gap_path = root / "gap.csv"
        with gap_path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(
                stream,
                fieldnames=["season_end", "date", "game_id", "away_abbr", "home_abbr"],
            )
            writer.writeheader()
            for game in games:
                row = {key: game[key] for key in writer.fieldnames or []}
                row["game_id"] = game.get("gap_game_id", game["game_id"])
                writer.writerow(row)
        schedule_path = root / "evidence.zip"
        with zipfile.ZipFile(schedule_path, "w") as archive:
            archive.writestr(audit_module.SCHEDULE_MEMBER, json.dumps(games))
        return gap_path, schedule_path

    @staticmethod
    def _game(**overrides: object) -> dict[str, object]:
        game: dict[str, object] = {
            "season_end": "2021",
            "date": "2021-01-13",
            "game_id": "2020020001",
            "game_date": "2021-01-13",
            "game_type": "R",
            "game_state": "OFF",
            "away_abbr": "PIT",
            "away_team_abbr": "PIT",
            "home_abbr": "PHI",
            "home_team_abbr": "PHI",
            "away_score": 3,
            "home_score": 6,
            "game_json_url": "https://example.invalid/2020020001.json",
        }
        game.update(overrides)
        return game

    def test_exact_id_teams_and_final_scores_are_required(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            gap, archive = self._inputs(Path(temp), [self._game()])
            result = audit_module.audit(gap, archive)
        self.assertEqual(result["status"], "FINAL_SCORE_AVAILABLE_FOR_ALL_ROWS")
        self.assertEqual(result["checks"]["game_id_and_teams_match"], 1)
        self.assertEqual(result["checks"]["final_score_available"], 1)

    def test_team_mismatch_is_not_counted_as_a_score_match(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            gap, archive = self._inputs(Path(temp), [self._game(home_team_abbr="NYR")])
            result = audit_module.audit(gap, archive)
        self.assertEqual(result["status"], "INCOMPLETE")
        self.assertEqual(result["checks"]["team_mismatch"], 1)

    def test_nonfinal_or_missing_score_is_not_eligible(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            gap, archive = self._inputs(
                Path(temp),
                [
                    self._game(game_id="2020020001", game_state="LIVE"),
                    self._game(game_id="2020020002", away_score=None),
                ],
            )
            result = audit_module.audit(gap, archive)
        self.assertEqual(result["status"], "INCOMPLETE")
        self.assertEqual(result["checks"]["not_final"], 1)
        self.assertEqual(result["checks"]["missing_or_noninteger_score"], 1)

    def test_missing_game_id_is_not_matched_by_teams_or_date(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            gap, archive = self._inputs(
                Path(temp), [self._game(game_id="other", gap_game_id="2020020001")]
            )
            result = audit_module.audit(gap, archive)
        self.assertEqual(result["status"], "INCOMPLETE")
        self.assertEqual(result["checks"]["missing_game_id"], 1)


if __name__ == "__main__":
    unittest.main()

