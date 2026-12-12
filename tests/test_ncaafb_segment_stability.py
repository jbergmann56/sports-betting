import importlib.util
import math
from pathlib import Path
import tempfile
import unittest
import zipfile

P = Path(__file__).resolve().parents[1] / "scripts/research/ncaafb_segment_stability.py"
SPEC = importlib.util.spec_from_file_location("stability", P)
m = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(m)


class SegmentStabilityTests(unittest.TestCase):
    def test_exact_binomial_boundary_cases(self):
        self.assertAlmostEqual(m.binomial_interval(2, 2)[0], math.sqrt(.025))
        self.assertEqual(m.binomial_interval(2, 2)[1], 1)
        self.assertEqual(m.binomial_interval(0, 2)[0], 0)
        self.assertAlmostEqual(m.binomial_interval(0, 2)[1], 1 - math.sqrt(.025))

    def test_empty_and_invalid_counts(self):
        self.assertIsNone(m.binomial_interval(0, 0))
        for wins, n in [(-1, 2), (3, 2), (1.5, 2), (0, -1)]:
            with self.assertRaises(ValueError):
                m.binomial_interval(wins, n)

    def test_absent_segment_is_not_zero_probability_or_valid_comparison(self):
        r = m.summarize([{"group": "0", "Grade": "W"}])
        self.assertIsNone(r["segments"]["Strong"]["rate"])
        self.assertIsNone(r["segments"]["Strong"]["nominal95_clopper_pearson"])
        self.assertEqual(r["comparison"]["status"], "MISSING_GROUP")
        self.assertIsNone(r["comparison"]["two_sided_fisher_p_unadjusted"])

    def test_balanced_identical_segments_have_no_gap(self):
        rows = [{"group": g, "Grade": outcome} for g in ["0", "1"] for outcome in ["W", "L"]]
        r = m.summarize(rows)
        self.assertEqual(r["n"], 4)
        self.assertEqual(r["comparison"]["strong_minus_moderate"], 0)
        self.assertAlmostEqual(r["comparison"]["two_sided_fisher_p_unadjusted"], 1)

    def test_four_game_exact_fisher_reference_and_gap_direction(self):
        rows = ([{"group": "1", "Grade": "W"}] * 2
                + [{"group": "0", "Grade": "L"}] * 2)
        r = m.summarize(rows)
        self.assertEqual(r["comparison"]["strong_minus_moderate"], 1)
        self.assertAlmostEqual(r["comparison"]["two_sided_fisher_p_unadjusted"], 1 / 3)

    def test_changed_source_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "bad.zip"
            with zipfile.ZipFile(path, "w") as z:
                z.writestr(m.PRIMARY, "changed")
                z.writestr(m.OUTER, "changed")
            with self.assertRaisesRegex(ValueError, "SOURCE_HASH_MISMATCH"):
                m.load(path)


if __name__ == "__main__":
    unittest.main()
