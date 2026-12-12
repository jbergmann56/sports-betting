import importlib.util
import math
from pathlib import Path
import tempfile
import unittest
import zipfile

P = Path(__file__).resolve().parents[1] / "scripts/research/ncaafb_calibration_diagnostics.py"
SPEC = importlib.util.spec_from_file_location("diagnostics", P)
m = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(m)


class CalibrationDiagnosticsTests(unittest.TestCase):
    def test_profile_interval_matches_analytic_normal_likelihood(self):
        lo, hi = m.likelihood_interval(lambda t: (t - 3) ** 2 / 8, 3)
        self.assertAlmostEqual(lo, 3 - 2 * 1.959963984540054, places=8)
        self.assertAlmostEqual(hi, 3 + 2 * 1.959963984540054, places=8)

    def test_constant_half_forecast_has_exact_intercept_and_no_slope(self):
        r = m.diagnostics([.5] * 10, [1] * 7 + [0] * 3)
        self.assertAlmostEqual(r["cil_alpha"], math.log(7 / 3), places=10)
        self.assertIn("NOT_IDENTIFIABLE", r["free_slope_status"])
        lo, hi = r["cil_nominal95_lr_interval"]
        self.assertLess(lo, r["cil_alpha"])
        self.assertGreater(hi, r["cil_alpha"])

    def test_known_grouped_logistic_solution_and_profile(self):
        p, y = [], []
        for x, wins in [(-1, 5), (0, 10), (1, 15)]:
            p += [1 / (1 + math.exp(-x))] * 20
            y += [1] * wins + [0] * (20 - wins)
        r = m.diagnostics(p, y)
        self.assertAlmostEqual(r["free_alpha"], 0, places=9)
        self.assertAlmostEqual(r["free_beta"], math.log(3), places=9)
        lo, hi = r["free_beta_nominal95_profile_interval"]
        self.assertLess(lo, math.log(3))
        self.assertGreater(hi, math.log(3))

    def test_outcome_complement_reverses_diagnostic_coefficients(self):
        p = [.2, .3, .4, .6, .7, .8]
        y = [0, 1, 0, 1, 0, 1]
        a = m.diagnostics(p, y)
        b = m.diagnostics([1 - v for v in p], [1 - v for v in y])
        self.assertAlmostEqual(a["cil_alpha"], -b["cil_alpha"], places=10)
        self.assertAlmostEqual(a["free_beta"], b["free_beta"], places=10)

    def test_separation_is_explicit_without_clipped_slope(self):
        r = m.diagnostics([.2, .3, .7, .8], [0, 0, 1, 1])
        self.assertEqual(r["free_slope_status"], "NO_FINITE_MLE_SEPARATION")
        self.assertNotIn("free_beta", r)

    def test_invalid_input_and_one_class_rejected(self):
        for p, y in [([0, .5], [0, 1]), ([.2, .8], [0, 2]),
                     ([.2, .8], [1, 1]), ([float("nan"), .8], [0, 1])]:
            with self.assertRaises(ValueError):
                m.diagnostics(p, y)

    def test_changed_source_rejected_before_parsing(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "bad.zip"
            with zipfile.ZipFile(path, "w") as z:
                z.writestr(m.MEMBER, "corrupt source")
            with self.assertRaisesRegex(ValueError, "SOURCE_HASH_MISMATCH"):
                m.load_rows(path)


if __name__ == "__main__":
    unittest.main()
