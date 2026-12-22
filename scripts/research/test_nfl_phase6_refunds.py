"""Offline checks for the historical refund audit."""
import json
import os
from pathlib import Path
import unittest

import numpy as np

from scripts.research.nfl_phase6 import LAST
from scripts.research.nfl_phase6_refunds import review, refund_mass, MARKETS


class RefundChecks(unittest.TestCase):
    def test_cells(self):
        for i, row in enumerate(np.eye(27)):
            self.assertEqual(refund_mass(row), [int(i // step % 3 == 1) for step in (9, 3, 1)])

    def test_bad_distribution(self):
        for cells in ([1], [0]*27, [np.nan]*27, [-1, 2]+[0]*25):
            with self.assertRaises(ValueError):
                refund_mass(cells)

    def test_pinned_replay(self):
        data = Path(os.environ.get("GAMBLING_DATA_DIR", "data"))
        if not (data / "daily/NFL/2026-W15" / LAST / "inputs/games_snapshot.csv").exists():
            self.skipTest("private historical schedule required")
        root = Path(__file__).resolve().parents[2] / "docs/research/nfl"
        baseline = json.loads((root / "2026-12-18-phase6.json").read_bytes())
        actual = review(data)
        for key, old in (("2020-25", baseline), ("2026_known", baseline["season_2026"])):
            for market in MARKETS:
                expected = old["refunds"][market]
                out = actual[key][market]
                if not expected["n"]:
                    self.assertEqual(out, expected)
                    continue
                for name in ("n", "events", "brier", "reference_brier", "predicted", "logloss"):
                    self.assertAlmostEqual(out["paired"][name], expected[name], places=12)
                for name in ("brier", "logloss"):
                    self.assertAlmostEqual(out["change"]["delta_"+name]["mean"],
                                           out["mixed"][name]-expected[name], places=12)
                self.assertEqual(out["change"]["events"], expected["events"])
                self.assertEqual(out["change"]["n"], expected["n"])
        self.assertEqual(actual, json.loads((root / "2026-12-20-phase6-refunds.json").read_bytes()))
