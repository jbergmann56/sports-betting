import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from gambling.betsheets.nfl.recovered_phase_y_export import export_recovered_research


class RecoveredPhaseYExportTests(unittest.TestCase):
    def test_portable_export_preserves_rows_and_uses_safe_sheet_names(self):
        models = [
            {"game_key": "2026_12_CAR_TB", "market": "Spread", "side": "Away", "ev": "0.04", "status": "RESEARCH_ONLY"},
            {"game_key": "2026_12_CAR_TB", "market": "Spread", "side": "Home", "ev": "-0.02", "status": "RESEARCH_ONLY"},
        ]
        quotes = [{"game_key": "2026_12_CAR_TB", "market": "Spread", "side": "Away", "odds_american": "-112"}]
        manifest = {"matchups": 1, "unique_contracts": 1, "model_rows": 2, "positive_research_rows": 1}
        with tempfile.TemporaryDirectory() as directory:
            output = export_recovered_research(Path(directory) / "research.xlsx", models, quotes, manifest)
            with ZipFile(output) as archive:
                self.assertIsNone(archive.testzip())
            from openpyxl import load_workbook
            workbook = load_workbook(output, data_only=True)
            self.assertEqual(workbook.sheetnames, ["Readme", "All model rows", "Positive EV", "Market observations", "Manifest"])
            self.assertEqual(workbook["All model rows"].max_row, 3)
            self.assertEqual(workbook["Positive EV"].max_row, 2)

    def test_cli_replays_csv_and_manifest_inputs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            models = root / "models.csv"
            quotes = root / "quotes.csv"
            manifest = root / "manifest.json"
            output = root / "cli.xlsx"
            models.write_text("game_key,ev\n2026_12_CAR_TB,0.01\n", encoding="utf-8")
            quotes.write_text("game_key,odds_american\n2026_12_CAR_TB,-110\n", encoding="utf-8")
            manifest.write_text(json.dumps({"matchups": 1, "model_rows": 1}), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-m", "gambling.betsheets.nfl.recovered_phase_y_export",
                 "--models", str(models), "--quotes", str(quotes),
                 "--manifest", str(manifest), "--output", str(output)],
                check=False, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(output.exists())


if __name__ == "__main__":
    unittest.main()
