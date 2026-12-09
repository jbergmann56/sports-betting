"""Every NBA run stores what is needed to reproduce its predictions: the history and quotes it scored (hashed), a copy
of the capture, each game's model inputs (frozen ``makefeature`` at the slate date) for R4 and R3, and the code state.
``reproduce`` re-scores a run folder from those inputs and must find it identical."""
import json
import tempfile
import unittest
from pathlib import Path

from gambling.models.nba import fullmarket as fm
from gambling.models.nba import r4_legacy as r4
from gambling.pipeline.nba import reproduce_nba_run, run_nba_daily
from tests.test_nba_adapter import MODEL_ENV, registry_authority


@unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
class Reproduction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.m = run_nba_daily("2026-11-12", r4.CAPTURE_20261112, Path(cls.tmp.name), None,
                              authority=registry_authority(), full_market=False)
        cls.run_dir = Path(cls.m["run_dir"])

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_run_stores_model_inputs(self):
        for model in ("R4", "R3"):
            ev = self.m["model_inputs"][model]
            self.assertEqual(ev["status"], "MATCHES_SCORER", ev)
            self.assertEqual((ev["games"], ev["features"]), (4, 28))
            self.assertTrue((self.run_dir / ev["file"]).is_file())
        self.assertTrue((self.run_dir / "inputs" / "capture_quotes.csv").is_file())
        self.assertTrue((self.run_dir / self.m["inputs"]["history"]["file"]).is_file())
        self.assertIn("code_uncommitted_changes", self.m)

    def test_reproduce(self):
        rep = reproduce_nba_run(self.run_dir)
        self.assertEqual(rep["result"], "REPRODUCED", rep)
        for k in ("R4_forecasts", "R3_forecasts", "R4_features", "R3_features"):
            self.assertEqual(rep[k], "IDENTICAL", k)

    def test_reproduce_detects_a_changed_input(self):
        with tempfile.TemporaryDirectory() as d:
            import shutil
            copy = Path(d) / "run"
            shutil.copytree(self.run_dir, copy)
            h = copy / self.m["inputs"]["history"]["file"]
            h.write_text(h.read_text(encoding="utf-8") + "\n", encoding="utf-8")
            self.assertEqual(reproduce_nba_run(copy)["inputs"]["status"], "INPUT_HASH_MISMATCH")

    def test_feature_snapshot_equals_the_scorer(self):
        fc = fm.run_frozen("R4", r4.FIXTURE / "inputs" / "2026-11-12_nba_quotes.json",
                           r4.FIXTURE / "inputs" / "nba_history_through_2026-11-11.csv")
        snap = {(r["Away"], r["Home"]): r for r in fm.feature_snapshot(
            "R4", r4.FIXTURE / "inputs" / "nba_history_through_2026-11-11.csv",
            sorted({(r["Date"], r["Away"], r["Home"]) for r in fc}))}
        for r in fc:
            self.assertEqual(float(r["Model_Home_Margin"]), snap[(r["Away"], r["Home"])]["Model_Home_Margin"])


if __name__ == "__main__":
    unittest.main()
