import math
from pathlib import Path
import tempfile
import unittest

from scripts.research.nhl_gs_fallback_20261220 import (
    paired_summary,
    poisson_over,
    read_json,
    scores,
)


class GrandSalamiFallbackTests(unittest.TestCase):
    def test_poisson_half_goal(self):
        expected = 1 - math.exp(-1) * (1 + 1)
        self.assertAlmostEqual(poisson_over(1, 1.5), expected)

    def test_non_half_goal_rejected(self):
        with self.assertRaises(ValueError):
            poisson_over(5.5, 5.0)

    def test_score(self):
        result = scores(0.63, True)
        self.assertAlmostEqual(result["brier"], 2 * 0.37 ** 2)
        self.assertAlmostEqual(result["log_loss"], -math.log(0.63))

    def test_hash_mismatch_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "input.json"
            path.write_text("{}")
            with self.assertRaises(ValueError):
                read_json(path, "0" * 64)

    def test_equal_date_weighting_and_leave_one_out(self):
        rows = [
            {"date": "a", "v15": {"brier": 0.1}, "market_sum": {"brier": 0.3}},
            {"date": "b", "v15": {"brier": 0.5}, "market_sum": {"brier": 0.1}},
            {"date": "c", "v15": {"brier": 0.2}, "market_sum": {"brier": 0.2}},
        ]
        result = paired_summary(rows, "brier")
        self.assertAlmostEqual(result["v15_minus_market_sum"], (-.2 + .4 + 0) / 3)
        self.assertAlmostEqual(result["leave_one_date_out"]["b"], -.1)
        self.assertEqual(result["dates"], 3)


if __name__ == "__main__":
    unittest.main()
