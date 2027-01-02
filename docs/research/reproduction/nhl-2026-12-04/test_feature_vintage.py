"""Pregame chronology, identity, history truncation and stale input controls."""
import csv
from pathlib import Path
import unittest

import feature_vintage as v


class VintageTests(unittest.TestCase):
    def setUp(self):
        self.priors = dict(A=0.0,B=0.0,C=0.0,D=0.0)
        self.first = ("2026-10-19","A","B")
        self.second = ("2026-10-26","A","C")
        self.today = ("2026-10-27","A","D")
        self.games = {self.first:dict(away_goals=2,home_goals=1),
                      self.second:dict(away_goals=4,home_goals=2)}
        self.targets = [self.today,self.second,self.first]
        self.states = v.generate(self.games,self.targets,self.priors)

    def test_no_prior_game(self):
        a = self.states[self.first,"A"]
        self.assertEqual(a["games_before"],0)
        self.assertIsNone(a["days_since_game"])
        self.assertIsNone(a["gf_last5"])
        self.assertIsNone(a["back_to_back"])
        self.assertIsNone(a["srs_slope_7d"])

    def test_reject_duplicate(self):
        row = dict(date="2026-10-26",away="A",home="C")
        with self.assertRaises(ValueError):
            v.by_game([row,row])

    def test_no_duplicate_team(self):
        with self.assertRaises(ValueError):
            v.generate({},[self.first,("2026-10-19","B","C")],self.priors)

    def test_missing_matchup(self):
        with self.assertRaises(ValueError):
            v.generate(self.games,[self.second],self.priors)

    def test_same_day_guard(self):
        with self.assertRaises(ValueError):
            v.state([("2026-10-27",4,2)],"2026-10-27")

    def test_stale(self):
        prior = v.generate({self.first:self.games[self.first]},[self.first,self.today],self.priors)
        self.assertEqual(prior[self.today,"A"]["days_since_game"],8)
        self.assertEqual(prior[self.today,"A"]["back_to_back"],0)
        self.assertEqual(self.states[self.today,"A"]["back_to_back"],1)

    def test_rolling_before_full_window(self):
        self.assertEqual(self.states[self.today,"A"]["gf_last10"],3)
        self.assertEqual(self.states[self.today,"A"]["ga_last5"],1.5)
        self.assertEqual(self.states[self.today,"A"]["games_before"],2)

    def test_roll_off(self):
        log = [("2026-10-%02d"%i,i,1) for i in range(1,13)]
        s = v.state(log,"2026-10-13")
        self.assertEqual((s["gf_last5"],s["gf_last10"]),(10,7.5))

    def test_slope_and_center(self):
        a = self.states[self.second,"A"]
        self.assertAlmostEqual(a["pregame_srs"],1/7)
        self.assertAlmostEqual(a["srs_slope_7d"],1/7)
        self.assertAlmostEqual(self.states[self.second,"C"]["pregame_srs"],0)

    def test_change_later_score(self):
        other = dict(self.games)
        other[self.second]=dict(away_goals=0,home_goals=9)
        altered = v.generate(other,self.targets,self.priors)
        self.assertEqual(self.states[self.second,"A"],altered[self.second,"A"])
        self.assertNotEqual(self.states[self.today,"A"],altered[self.today,"A"])

    def test_order_independent(self):
        self.assertEqual(v.generate(self.games,self.targets[::-1],self.priors),self.states)

    def test_incomplete_schedule(self):
        with self.assertRaises(ValueError):
            v.schedule_check({},self.games,{})

    def test_archived_pair(self):
        pair = dict(date=v.D27,away="A",home="B",total="6",over_price="-110",under_price="-110")
        common = dict(date=v.D27,game="A @ B",game_id="1",line=6,market="OU",american_odds=-110,no_vig_p=0.5)
        over,under = dict(common,selection="Over"),dict(common,selection="Under")
        self.assertEqual(v.original_factor(pair,over,under),0.5)
        for k,x in (("game_id","2"),("line",5.5),("market","PL"),("no_vig_p",0.51),
                    ("american_odds",-111),("date",v.D28),("selection","Over")):
            with self.subTest(k=k), self.assertRaises(ValueError):
                v.original_factor(pair,over,dict(under,**{k:x}))


    def report(self,name):
        with (Path(__file__).parent/("feature_vintage_"+name+".csv")).open() as f:
            return list(csv.DictReader(f))

    def test_recovered_hashes(self):
        identity, = self.report("identity")
        self.assertEqual(identity["expected"],identity["frozen_format"])
        self.assertNotEqual(identity["ledger_format"],identity["expected"])
        self.assertEqual(identity["rounding_changes"],"2")
        self.assertLess(float(identity["maximum_shift"]),1e-15)
        self.assertEqual([int(r["games"]) for r in self.report("history")],[184,187,198,202])

    def test_stale_history_is_explicit(self):
        comparisons = self.report("comparison")
        self.assertEqual(len(comparisons),26)
        row, = [r for r in comparisons if r["timing"]=="STALE_INPUT"]
        self.assertEqual((row["game"],row["game_id"],row["changed_count"]),("LAK@CHI","2026020190","10"))
        self.assertEqual((row["original_away_rest"],row["complete_away_rest"]),("3","1"))
        self.assertEqual((row["original_away_count"],row["complete_away_count"]),("9","10"))
        self.assertEqual(sum(int(r["changed_count"]) for r in comparisons),10)
        self.assertIn("b2b_count",row["different_inputs"])

    def test_fixture_coverage(self):
        games = self.report("games")
        self.assertEqual(len(games),len({r["game_id"] for r in games}))
        self.assertEqual(len({r["date"] for r in games}),52)
        self.assertEqual(v.Counter(r["final_check"] for r in games),
                         {"REG":271,"OT":50,"SO":25,"EXCLUDED_FORECAST_DATE":12})
        self.assertTrue(all(r["date"]==v.LAST for r in games if r["final_check"]=="EXCLUDED_FORECAST_DATE"))
        self.assertEqual(sum(r["date"]<v.D29 for r in games),202)

    def test_prefixes_and_missing_states(self):
        rows = self.report("checks")
        self.assertEqual(len(rows),12)
        for row in rows:
            self.assertEqual(int(row["prefix_equal"]),716)
            self.assertEqual(int(row["populated"])+int(row["missing"]),716)
            self.assertLess(float(row["max_abs_difference"]),1e-12)
        missing = {r["field"]:int(r["missing"]) for r in rows}
        self.assertEqual(missing["srs_slope_7d"],86)
        self.assertEqual(missing["days_since_game"],32)


if __name__=="__main__":
    unittest.main()
