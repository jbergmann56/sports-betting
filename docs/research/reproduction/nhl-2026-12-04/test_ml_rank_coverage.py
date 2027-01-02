import unittest

from ml_rank_coverage import compute, daily, summarize


def game(i, day, week, y, p, verified=False):
    return dict(game=i, date=day, week=week, season="test", won=y, p=p, verified=verified)


def fixture():
    return [game(1,"A","1",1,.8,True), game(2,"A","1",0,.5,True),
            game(3,"A","1",0,.8), game(4,"B","1",1,.3,True),
            game(5,"B","1",0,.6), game(6,"C","2",0,.4), game(7,"C","2",1,.7)]


class RankCoverage(unittest.TestCase):
    def test_partial_dates(self):
        (full, covered, other, verified), _, _ = compute(fixture())
        self.assertEqual([x["n"] for x in (full, covered, other, verified)], [7, 5, 2, 3])
        self.assertEqual(covered["pairs"], 3)
        self.assertEqual(verified["pairs"], 1)
        self.assertEqual(verified["excluded_dates"], 1)
        self.assertEqual(verified["games_excluded"], 1)

    def test_weights_and_ties(self):
        row = summarize(daily(fixture()[:5]))
        self.assertEqual(row["ties"], 1)
        self.assertEqual(row["pair_score"], .5)
        self.assertEqual(row["date_score"], .375)

    def test_whole_week(self):
        summary, cuts, _ = compute(fixture())
        self.assertEqual(len(cuts), 8)
        self.assertEqual(cuts[0]["n"], 2)
        self.assertEqual(cuts[0]["pair_score"], 1)
        self.assertEqual(summary[-1]["empty_effective"], 1)
        self.assertEqual(summary[-1]["date_score_min"], "")
        self.assertEqual(cuts[-2]["status"], "NO_OPPOSITE_OUTCOMES")

    def test_no_pairs(self):
        for games in ([], fixture()[:1], fixture()[1:3]):
            row = summarize(daily(games))
            self.assertEqual((row["pair_score"], row["date_score"]), ("", ""))
            self.assertEqual(row["games_used"], 0)

    def test_invariance(self):
        games = fixture()
        self.assertEqual(compute(games), compute(games[::-1]))
        self.assertEqual(compute(games)[0][0], compute([dict(g, verified=False) for g in games])[0][0])

    def test_invalid_input(self):
        games = fixture()
        for bad in (games*2, [dict(games[0], p=1)], [dict(games[0], won=2)]):
            with self.assertRaises(AssertionError):
                daily(bad)
        with self.assertRaises(ValueError):
            daily([games[0], dict(games[1], week="2")])
