"""Offline checks of the context overlay without touching the frozen models."""
from collections import Counter
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from . import ncaafb_postseason_context as c


class Context(unittest.TestCase):
    def test_aliases(self):
        self.assertEqual(c.team("Arizona (#16)"), "Arizona")
        self.assertEqual(c.team("Miami Ohio"), "Miami (OH)")
        self.assertNotEqual(c.team("Miami Ohio"), c.team("Miami Florida"))

    def test_role_and_availability(self):
        self.assertEqual(c.classify("OC", "Injured"), "injury")
        self.assertEqual(c.classify("OC", "Hired by Marshall (OC)"), "assistant")
        self.assertEqual(c.classify("QB", "Transfer portal"), "portal")
        self.assertEqual(c.classify("WR", "Opt-out (NFL Draft)"), "opt_out")
        with self.assertRaises(ValueError):
            c.classify("WR", "Fired")

    def test_timing_and_identity(self):
        row = dict(matchup="A @ B", active_win=".4", book_win=".35", espn_id="9",
                   start_utc="2026-12-21T00:00:00Z")
        src = dict(tracker=dict(observed=row["start_utc"], url="test"))
        sealed = "2026-12-20T00:00:00Z"
        with self.assertRaisesRegex(ValueError, "Opponent"):
            c.context([row], {"A": ({"A", "C"}, Counter())}, src, sealed)
        with self.assertRaisesRegex(ValueError, "window"):
            c.context([row], {"A": ({"A", "B"}, Counter())}, src, sealed)

    def test_calibration(self):
        rows = [dict({key + "_win": p for key in ["active", "strength", "r1", "book"]}, margin=m)
                for m, p in ((3, .75), (-7, .25))]
        metrics = c.calibration(rows)["active"]
        self.assertEqual(metrics["brier"], .0625)
        self.assertEqual(metrics["calibration_bias"], 0)

    @unittest.skipUnless(os.environ.get("NCAAFB_DATA"), "private sources")
    def test_full(self):
        root = Path(os.environ["NCAAFB_DATA"]) / "daily/NCAAFB"
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "result"
            result = c.run(root, out)
            self.assertEqual(result["verified_common_games"], 31)
            self.assertEqual(result["team_flags"]["head_coach"], 5)
            self.assertEqual(result["above_ten_pp"], 12)
            self.assertEqual(result["retrospective_only"]["book"]["n"], 8)
            for name, digest in result["files"].items():
                self.assertEqual(c.digest(out / name), digest)
            with self.assertRaises(FileExistsError):
                c.run(root, out)
