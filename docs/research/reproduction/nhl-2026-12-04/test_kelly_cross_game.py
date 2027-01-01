import unittest

from kelly_cross_game import evaluate


def game(i, e, day="a", digest="h", link="x"):
    return dict(game_id=str(i), date=day, response_sha256=digest, component=link, phase="R",
                role="development", season="s", fit_through="t", anchor=e, market_fair=e/2)


class CrossGameTests(unittest.TestCase):
    def test_same_response_different_date(self):
        rows = [game(1, .5), game(2, -.5), game(3, .9, "b")]
        out, days = evaluate(rows)
        self.assertEqual((out["pairs"], out["unpaired"], out["dates"]), (1, 1, 1))
        self.assertEqual(out["anchor_centered_linked"], -.25)
        self.assertEqual(days[1]["anchor_raw"], "")

    def test_same_date_different_response(self):
        rows = [game(1, .5), game(2, .5), game(3, -.9, digest="another")]
        out, days = evaluate(rows)
        self.assertEqual(out["anchor_mean_error"], .5)
        self.assertEqual(days[0]["unpaired"], "3")
        self.assertEqual(out["market_fair_raw_date"], .0625)

    def test_count_once_and_center_per_game(self):
        rows = [game(i, .5) for i in range(3)]+[game(i, -.5, digest="k") for i in (4, 5)]
        result, _ = evaluate(rows)
        self.assertEqual(result["pairs"], 4)
        self.assertEqual(result["anchor_mean_error"], .1)

    def test_recenter_after_omission(self):
        rows = [game(1, .5), game(2, .5), game(3, -.5, "b"), game(4, .5, "b"),
                game(5, -.5, "c", "k", "y"), game(6, -.5, "c", "k", "y")]
        out, _ = evaluate(rows)
        self.assertAlmostEqual(out["anchor_raw_date"], .25/3)
        self.assertEqual(out["anchor_raw_linked"], .125)
        cut, _ = evaluate(rows, "x")
        self.assertEqual(cut["anchor_mean_error"], -.5)
        self.assertEqual(cut["anchor_centered_linked"], 0)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            evaluate([game(1, .5)]*2)

    def test_no_pairs(self):
        with self.assertRaises(ValueError):
            evaluate([game(1, .5)])
