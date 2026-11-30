"""Guard the declared NCAAFB historical replay coverage; prevent overclaiming dates."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "golden" / "fixtures"

class NCAAFBCoverageTests(unittest.TestCase):
    def test_only_declared_ncaafb_golden_capture_is_week10(self):
        fixtures = []
        for path in FIXTURES.iterdir():
            if not path.is_dir():
                continue
            manifest = json.loads((path / "MANIFEST.json").read_text(encoding="utf-8"))
            if manifest.get("sport") == "NCAAFB":
                fixtures.append((path.name, manifest))
        self.assertEqual([name for name, _ in fixtures], ["NCAAFB_20261102"])
        manifest = fixtures[0][1]
        self.assertIn("Week 10", manifest["slate"])
        self.assertEqual(manifest["expected_rows"]["ALL_62_GAMES_BOTH_MODEL_TIERS.csv"], 186)
        self.assertEqual(manifest["expected_rows"]["features_weeks8_10.csv"], 174)
        self.assertIn("NONE", manifest["model_changes"])

    def test_no_week11_to14_golden_slate_claimed(self):
        for week in range(11, 15):
            self.assertFalse((FIXTURES / f"NCAAFB_WEEK{week}").exists())

if __name__ == "__main__":
    unittest.main()
