import unittest

from gs_tie_seasons import aggregate, label, score_day, w
from gs_v13_tie import detail
from test_gs_v13_tie import fixture


class Seasons(unittest.TestCase):
    def setUp(self):
        self.rows = [detail(fixture(i, y, group)) for i,(y,group) in
                     enumerate(((0,"a"),(1,"a"),(-1,"b"),(2,"c")))]

    def test_labels(self):
        fit = dict(target="2023", cutoff="2022-05-01")
        r = label(self.rows, fit)[0]
        self.assertEqual(r["model"], w.VERSION)
        self.assertEqual(r["grouped_tie_log"], self.rows[0]["v13_tie_log"])
        self.assertNotIn("v13_tie_log", r)

    def test_omissions(self):
        (s,), cuts, days = aggregate(self.rows)
        self.assertEqual((s["dates"], s["decisive"], s["ties"]), (4, 3, 1))
        self.assertEqual([x["dates"] for x in cuts], [2, 3, 3])
        self.assertAlmostEqual(s["winner_term_gap"], .75*s["conditional_log_gap"])
        self.assertEqual(s["three_log_gap_min"], min(x["three_log_gap"] for x in cuts))
        self.assertEqual(s["observed_tie_max"], 1/3)

    def test_reject_wrong_edition_or_clock(self):
        ref = dict(date="2024-01-01", week="2024-01-01", games=1, margin=1,
                   training_end="2023-04-14", mode="stored", source_role="development")
        games = [dict(date=ref["date"], role="development", margin=1)]
        for changes in (dict(mode="rational"), dict(training_end=ref["date"]), dict(margin=-1),
                        dict(source_role="holdout_2025"), dict(week="2023-12-25"), dict(games=2)):
            with self.assertRaises(AssertionError):
                score_day(games, None, dict(ref, **changes))

    def test_duplicate_days(self):
        with self.assertRaises(AssertionError):
            aggregate(self.rows*2)

    def test_single_season_rejected(self):
        with self.assertRaises(ValueError):
            w.two_year([dict(season_end="2024")], 2025)
