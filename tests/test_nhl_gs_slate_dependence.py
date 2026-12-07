import importlib.util
import tempfile
import unittest
from pathlib import Path


SOURCE = (
    Path(__file__).resolve().parents[1]
    / "docs/research/reproduction/nhl-2026-12-04/gs_slate_dependence.py"
)
SPEC = importlib.util.spec_from_file_location("gs_slate_dependence", SOURCE)
dependence = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(dependence)


def game(game_id, date, residual, game_type="R", season="2025"):
    return {
        "game_id": game_id,
        "date": date,
        "season_end": season,
        "game_type": game_type,
        "total_goals": str(5 + residual),
        "day0_structural_total_forecast": "5",
        "result_source": "NHL API via SportsDataverse",
        "validation_role": "holdout_2025" if season == "2025" else "development",
    }


class GrandSalamiSlateDependenceTests(unittest.TestCase):
    def setUp(self):
        self.rows = []
        residual_groups = [[2, 2], [-2, -2], [1, 1], [-1, -1]]
        for date_no, residuals in enumerate(residual_groups, 1):
            for game_no, residual in enumerate(residuals, 1):
                self.rows.append(
                    game(
                        f"g-{date_no}-{game_no}",
                        f"2025-10-{date_no:02d}",
                        residual,
                    )
                )

    def test_same_date_pairs_measure_perfect_positive_dependence(self):
        summary = dependence.analyze_rows(self.rows, bootstrap_replicates=0)
        season = summary["by_season"][0]
        self.assertEqual(season["regular_season_games"], 8)
        self.assertEqual(season["same_date_game_pairs"], 4)
        self.assertAlmostEqual(season["same_slate_residual_correlation"], 1.0)

    def test_playoffs_are_excluded_and_single_game_dates_add_no_pairs(self):
        rows = list(self.rows)
        rows.append(game("playoff", "2025-10-05", 99, game_type="P"))
        rows.append(game("single", "2025-10-06", 0))
        summary = dependence.analyze_rows(rows, bootstrap_replicates=0)
        self.assertEqual(summary["scope"]["playoff_rows_excluded"], 1)
        self.assertEqual(summary["scope"]["regular_season_rows"], 9)
        self.assertEqual(summary["by_season"][0]["same_date_game_pairs"], 4)

    def test_date_block_bootstrap_is_reproducible(self):
        first = dependence.analyze_rows(self.rows, bootstrap_replicates=40, seed=17)
        second = dependence.analyze_rows(self.rows, bootstrap_replicates=40, seed=17)
        self.assertEqual(
            first["by_season"][0]["date_block_bootstrap_ci95"],
            second["by_season"][0]["date_block_bootstrap_ci95"],
        )

    def test_changed_authority_archive_is_rejected_before_parsing(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            archive = Path(temporary_directory) / "authority.zip"
            archive.write_bytes(b"not the pinned V13 evidence")
            with self.assertRaisesRegex(ValueError, "ZIP SHA-256 mismatch"):
                dependence.load_verified_rows(archive)


if __name__ == "__main__":
    unittest.main()
