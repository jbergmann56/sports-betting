from collections import Counter,defaultdict
from datetime import date,timedelta
from unittest import TestCase

import week_inputs as a


class WeekInputs(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sides = a.w.saved("week_inputs_sides.csv",
            "7f2d87badea07d0ec18e24bcbd96fd4075c043bfbd41234f88c0e9169576f0fb")
        cls.folds = a.w.saved("week_inputs_folds.csv",
            "f3cb4a47316cc5056713d115658de965a1e3cf76744da1c6fd59da227aab6e68")

    def test_history(self):
        ids = {r["game_id"] for r in a.w.saved("week_source_phase.csv",a.PHASE)}
        self.assertEqual(Counter(r["game_id"] for r in self.sides),{i:2 for i in ids})
        for r in self.sides:
            self.assertLess(r["through"],r["date"])
            self.assertLessEqual(date.fromisoformat(r["slope_reference"]),
                                 date.fromisoformat(r["date"])-timedelta(days=7))
            recent = set(r["recent_ids"].split("|"))
            self.assertEqual(len(recent),10)
            self.assertNotIn(r["game_id"],recent)
            self.assertLess(float(r["max_error"]),1e-8)
            self.assertEqual(r["original_source"]=="prior",int(r["week"])<=7)

    def test_seattle(self):
        missing, = [r for r in self.sides if not r["prior_srs"]]
        self.assertEqual((missing["game_id"],missing["team"],missing["prior_games"]),("2021020333","SEA","0"))
        self.assertFalse(missing["prior_gf"] or missing["prior_ga"] or missing["prior_component"])
        self.assertEqual(missing["original_source"],"recent")
        self.assertAlmostEqual(float(missing["current_srs"]),-.51704363)

    def test_prior_connectivity(self):
        pairs = defaultdict(set)
        for r in self.sides:
            if r["season_end"]=="2022":
                pairs[r["game_id"]].add(r["prior_component"])
        self.assertEqual(len(pairs),10)
        self.assertEqual(sum(len(g)==2 and "" not in g for g in pairs.values()),7)
        self.assertEqual(len(set.union(*pairs.values())-{""}),4)
        games = [dict(away_abbr=a,home_abbr=b) for a,b in ("AB","CD","BE")]
        self.assertEqual(a.components(games)["E"],"A|B|E")

    def test_training_roles(self):
        self.assertEqual(len({(r["year"],r["track"]) for r in self.folds}),30)
        for r in self.folds:
            y = int(r["year"])-2021
            self.assertEqual(int(r["base_fit"]),1200+int(r["prior_fold_calibration"]))
            self.assertEqual(int(r["sensitive_fit"]),[0,339,349,370,370][y])
            self.assertEqual(int(r["sensitive_targets"]),[339,10,21,0,0][y])
            if y>=3:
                self.assertEqual(int(r["sensitive_segment_fit"]),29 if r["track"]=="OU_price" else 370)
                self.assertEqual(int(r["sensitive_segment_targets"]),0)
            if y==3 and r["track"].endswith("_price"):
                self.assertEqual(r["segment_targets"],"0")

    def test_price_exclusions(self):
        x = dict(total_line="6",total_goals="6",over_roi_eligible="1",under_roi_eligible="1")
        self.assertFalse(a.eligible(x,"OU"))
        x["total_line"]="6.5"
        self.assertTrue(a.eligible(x,"OU"))
        x["over_roi_eligible"]="0"
        self.assertFalse(a.eligible(x,"OU"))
        self.assertFalse(a.eligible(dict(pl_eligible="1",pl_away="1",home_goal_margin="1"),"PL"))
