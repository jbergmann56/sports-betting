import unittest
from opening_brier import compare


class Brier(unittest.TestCase):
    def setUp(self):
        self.model = "Day0_short"
        self.games = [dict(gid=i, day=d, monday=w, fallback=f, Day0_short=p, Market=.5, y=1)
                      for i, (d, w, f, p) in enumerate([
                          ("a", "x", True, .9), ("a", "x", False, .6),
                          ("b", "x", False, .2), ("c", "y", False, .5)])]

    def test_groups_and_paired_change(self):
        rows = compare(self.games, self.model)
        self.assertEqual([r["games"] for r in rows], [4, 3, 1, 1, 2])
        self.assertAlmostEqual(rows[2]["difference"], -.24)
        self.assertAlmostEqual(rows[3]["difference"], -.09)
        self.assertAlmostEqual(rows[1]["change_from_full"], (.16+.64+.25)/3-(.01+.16+.64+.25)/4)

    def test_whole_week(self):
        rows = compare(self.games, self.model, "x")
        self.assertEqual([r["games"] for r in rows], [1, 1, 0, 0, 1])
        self.assertIsNone(rows[2]["difference"])
        self.assertEqual(rows[3]["status"], "NO_GAMES")
        self.assertEqual(rows[1]["change_from_full"], 0)

    def test_duplicate_or_unmatched(self):
        for g in (self.games*2, [], self.games[:1], [dict(self.games[1], Market=float("nan"))]):
            with self.assertRaises(ValueError):
                compare(g, self.model)

    def test_unaffected_week(self):
        with self.assertRaises(ValueError):
            compare(self.games, self.model, "y")
