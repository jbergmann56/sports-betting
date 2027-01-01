import unittest

from ml_shared_responses import compare, components


def games(*links):
    return [dict(date=d, game_id=str(i), response_sha256=h, season="s")
            for i, (d, h) in enumerate(links)]


def day(gap):
    return {k+"_"+m: gap if k != "later" else 0
            for k in ("first", "later", "gap") for m in ("loss", "brier")}


class SharedResponseTests(unittest.TestCase):
    def test_transitive_and_mixed(self):
        rows = games("ax", "bx", "by", "cy", "dz")
        groups = components(rows)
        self.assertEqual(groups, components(rows[::-1]))
        self.assertEqual(groups[0]["members"], "a|b|c")
        self.assertEqual(groups[0]["responses"], 2)
        self.assertEqual(groups[0]["games"], 4)

    def test_equal_weights_and_sign(self):
        groups = components(games("ax", "bx", "cy", "cz"))
        values = dict(a=day(.2), b=day(.2), c=day(-.3))
        full = compare(groups, values)
        self.assertAlmostEqual(full["component_gap_loss"], -.05)
        self.assertEqual(full["reversal_brier"], 1)
        cut = compare(groups, values, "a")
        self.assertEqual((cut["games"], cut["dates"]), (2, 1))
        self.assertEqual(cut["date_gap_loss"], -.3)

    def test_duplicate_physical_game(self):
        rows = games("ax")
        with self.assertRaises(ValueError):
            components(rows*2)

    def test_missing_response(self):
        with self.assertRaises(ValueError):
            components(games(("a", "")))

    def test_no_empty_comparison(self):
        with self.assertRaises(ValueError):
            compare(components(games("ax", "bx")), {}, "a")

    def test_no_cross_season_pool(self):
        rows = games("ax", "bx")
        rows[1]["season"] = "next"
        with self.assertRaises(ValueError):
            components(rows)
