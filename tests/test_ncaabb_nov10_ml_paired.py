"""Guard the named research population and its read-only probability calculation."""
import importlib.util
from pathlib import Path
import unittest


PATH = Path(__file__).resolve().parents[1] / "scripts/research/ncaabb/nov10_ml_paired.py"
SPEC = importlib.util.spec_from_file_location("nov10_ml_paired", PATH)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class PairedDiagnostic(unittest.TestCase):
    def test_frozen_named_cohort(self):
        result = MODULE.audit()
        self.assertEqual((result["games"], result["away_wins"]), (51, 10))
        self.assertEqual(result["evidence_class"], "ONE_DATE_RETROSPECTIVE")
        self.assertAlmostEqual(result[MODULE.V4]["brier"], 0.11050518450932617)
        self.assertAlmostEqual(result[MODULE.V5]["brier"], 0.1118090664079265)
        self.assertAlmostEqual(result["MARKET_NO_VIG"]["brier"], 0.11261947080103366)


if __name__ == "__main__":
    unittest.main()
