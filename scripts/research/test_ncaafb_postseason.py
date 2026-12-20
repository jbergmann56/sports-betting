import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from . import ncaafb_postseason as m
from .ncaafb_postseason_review import resolve, review


class FirstAppearance(unittest.TestCase):
    def test_played_weeks(self):
        tables = {w: {"a": (w, 0), "h": (0, 0)} for w in range(4, 16)}
        weeks = {"a": [4, 6, 8, 10, 12], "h": [9, 10, 11, 12]}
        f = m.features((weeks, tables), "a", "h", True)
        self.assertAlmostEqual(f["active"], 2)
        self.assertAlmostEqual(f["slope"], 1)
        self.assertAlmostEqual(f["srs"], 15)
        g = m.features((weeks, tables), "h", "a", True)
        self.assertAlmostEqual(f["active"], -g["active"])
        with self.assertRaises(ValueError):
            m.trend([1, 2, 3])

    def test_frozen_eligibility(self):
        self.assertEqual(m.reference(1.2429, 1, 3), "BELOW_Z")
        self.assertEqual(m.reference(1.243, 1, 3), "Away")
        self.assertEqual(m.reference(-1.5, -1, -7), "Home")
        self.assertEqual(m.reference(-1.5, -1, 7), "NOT_UNDERDOG")

    def test_repeats(self):
        early = dict(away="a", home="h", start="2026-12-15T20:00Z")
        late = dict(away="b", home="a", start="2026-12-31T20:00Z")
        games = dict(a=early, b=late)
        self.assertTrue(m.first_game(early, games))
        self.assertFalse(m.first_game(late, games))

    def test_target_leak(self):
        with self.assertRaisesRegex(ValueError, "Unmasked"):
            m.panel([dict(game_id="1", week=16, actual_phase="postseason", completed="True")], None)

    def test_prices_and_scores(self):
        book = m.market(295, -380, 10)
        self.assertAlmostEqual(book["book_win"], .2423018677435639)
        self.assertEqual(book["book_margin"], -10)
        self.assertAlmostEqual(m.losses(dict(book, margin=-9), "book")[1], book["book_win"]**2)

    def test_repeated_and_conflicting_scores(self):
        seen = [(1, "FINAL", (3, 43), "a"), (2, "FINAL", (3, 43), "b")]
        self.assertEqual(resolve(seen), ("FINAL", (3, 43), "b"))
        self.assertEqual(resolve(seen + [(3, "FINAL", (-3, 43), "c")])[0], "FINAL_CONFLICT")
        self.assertIsNone(resolve(seen + [(3, "IDENTITY_OR_START_CHANGED", None, "c")])[1])

    @unittest.skipUnless(os.getenv("NCAAFB_DATA"), "requires private evidence")
    def test_pinned(self):
        root = Path(os.environ["NCAAFB_DATA"]) / "daily/NCAAFB"
        with tempfile.TemporaryDirectory() as tmp, patch.object(m, "now", return_value="2026-12-20T18:00:00Z"):
            out = Path(tmp) / "study"
            m.run_study(root, out)
            rows = m.read(out / "historical.csv")
            self.assertEqual(len(rows), 119)
            for r in rows:
                self.assertAlmostEqual(float(r["pred_win"]), float(r["r1_win"]), places=10)
            self.assertEqual(len(m.read(out / "excluded.csv")), 4)
            live = m.read(out / "forward.csv")
            self.assertEqual(len(live), 31)
            self.assertTrue(all(r["production"] == "NO" and r["pp_reference"] == "BELOW_Z" for r in live))
            with self.assertRaises(FileExistsError):
                m.run_study(root, out)
            pin = m.sha(out / "receipt.json")
            review_root = Path(tmp) / "scoreboards"
            report = review(review_root, out, pin, Path(tmp) / "valid")
            self.assertEqual(report["states"], {"AWAITING_NEW_SNAPSHOT": 31})
            self.assertIsNone(report["metrics"])
            (out / "forward.csv").write_bytes(b"altered test copy")
            with self.assertRaisesRegex(ValueError, "Study changed"):
                review(review_root, out, pin, Path(tmp) / "other")
