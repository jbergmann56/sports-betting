import math
import unittest
from datetime import date

from day0_training_window import compare, contribution, match, same_formula


class WindowTests(unittest.TestCase):
    def test_only_calendar_changes_allowed(self):
        end = "save('ROLLING_TRAINED_SEGMENTS.csv',fits);save('CHRONOLOGICAL_DAY0_PREDICTIONS.csv',preds)"
        original = "\nK=200\ny not in (2023,2024,2025)\ntestyear in (2024,2025)\n" + end
        expanded = "\nK=200\ny not in (2021,2022,2023,2024,2025)\ntestyear in (2023,2024,2025)\n" + end
        same_formula(original, expanded)
        with self.assertRaises(AssertionError):
            same_formula(original, expanded.replace("200", "100"))
        with self.assertRaises(AssertionError):
            same_formula(original, expanded.replace(end, "new_formula\n" + end))

    def test_identity_checks_both_directions(self):
        r = dict(game_id="1", market="ML", side="home", year="2024", date="2024-02-07",
                 week="14", early="False", away="BOS", home="MTL", segment="fav_moderate",
                 odds="-120", p_market=".52", outcome="1", push="0", book_source="Workbook")
        self.assertEqual(len(match([r], [r])), 1)
        for change in (dict(side="away"), dict(week="15"), dict(odds="-125"), dict(push="1"),
                       dict(p_market=".519"), dict(away="NYR"), dict(book_source="SBR")):
            with self.assertRaises(AssertionError):
                match([dict(r, **change)], [r])
        with self.assertRaises(AssertionError):
            match([r, r], [r, r])

    def test_earlier_residuals_and_shrinkage(self):
        r = dict(game_id="2", market="OU", side="over", date="2022-02-07", year="2022",
                 outcome="1", p_market=".4", push="0")
        push = dict(r, game_id="3", outcome="0", push="1")
        short = [dict(r, game_id="4", date="2023-02-07", year="2023", outcome="0"),
                 dict(r, game_id="5", date="2024-02-07", year="2024")]
        effects, target = contribution(short, [r, push, *short], 2024)
        self.assertEqual(target, short[-1:])
        self.assertAlmostEqual(effects["short_offset"], -.4/201)
        self.assertAlmostEqual(effects["expanded_offset"], .2/202)
        self.assertAlmostEqual(effects["expanded_push"], 1/3)
        self.assertAlmostEqual(effects["added_offset"], .6/202)
        self.assertAlmostEqual(effects["retained_offset"], -.4/202)
        self.assertEqual(effects["added_n"], 1)

    def test_negative_means_longer_window_improved(self):
        r = dict(day=date(2024, 1, 2), week=date(2024, 1, 1), model=.8, short=.6, baseline=.55,
                 y=1, push=0, gap=.03, short_gap=.02, push_p=0., short_push=0.)
        contrast, metrics, diag = compare([r], "ML", 2024, "all")
        self.assertAlmostEqual(contrast["difference"], math.log(.6/.8))
        self.assertAlmostEqual(metrics[0]["difference"], math.log(.55/.6))
        self.assertAlmostEqual(metrics[1]["difference"], math.log(.55/.8))
        self.assertEqual([d["mean_abs_gap"] for d in diag], [.02, .03])
        self.assertIsNone(contrast["p_raw"])

    def test_removed_sample_remains_empty(self):
        contrast, metrics, _ = compare([], "PL", 2024, "same_source_and_row")
        self.assertEqual(contrast["games"], 0)
        self.assertIsNone(contrast["difference"])
        self.assertTrue(all(r["decisive"] == 0 for r in metrics))
