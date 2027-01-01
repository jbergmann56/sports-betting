import unittest
from opening_effect import contrast


class OpeningEffect(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(day="a", before=3, after=2, original=.4, recomputed=.1),
                     dict(day="b", before=1, after=1, original=.2, recomputed=.2)]

    def test_fixed_weights(self):
        r = contrast(self.rows, "game")
        self.assertAlmostEqual(r["original"], .35)
        self.assertAlmostEqual(r["fixed"], .125)
        self.assertAlmostEqual(r["final"], .4/3)
        self.assertAlmostEqual(r["total_change"], r["error_change"]+r["weight_change"])

    def test_equal_dates(self):
        r = contrast(self.rows, "date")
        self.assertEqual(r["weight_change"], 0)
        self.assertAlmostEqual(r["error_change"], -.15)

    def test_omit_whole_day(self):
        r = contrast(self.rows, "game", "a")
        self.assertEqual((r["total_change"], r["dates"], r["games"], r["retained"]), (0, 1, 1, 1))

    def test_reject(self):
        for rows, weight, omit in (([], "date", ""), (self.rows, "game", "b"),
                                   (self.rows*2, "date", ""), (self.rows, "unknown", ""),
                                   ([dict(self.rows[0], after=0)], "game", "")):
            with self.subTest(rows=rows, weight=weight, omit=omit), self.assertRaises(ValueError):
                contrast(rows, weight, omit)
