import unittest
from datetime import datetime,timedelta,timezone
from math import log

import earlier_league as league
import mean_attribution as a
from count_forward import HERE,local,records


class League(unittest.TestCase):
    def test_conservative_end(self):
        cap = datetime(2022,3,1,2,41,22,tzinfo=timezone.utc)
        rows = [{"game_id":"a"},{"game_id":"b"}]
        self.assertEqual(league.pending(rows,cap,{"a":cap,"b":cap+timedelta(seconds=1)}),{"b"})

    def test_prior_window(self):
        cap = datetime(2022,5,17,21,tzinfo=timezone.utc)
        rows = [dict(date="2022-04-30",game_type="R",start_time_utc="2022-05-01T01:00:00Z"),
                dict(date="2022-05-02",game_type="P",start_time_utc="2022-05-02T23:00:00Z"),
                dict(date="2022-05-17",game_type="P",start_time_utc="2022-05-18T00:00:00Z")]
        self.assertEqual(league.near(rows,cap),rows[1:])
        self.assertEqual(league.near(rows[:1],cap),rows[:1])

    def test_frozen_playoff_inputs(self):
        r = records(local(HERE/"earlier_league_games.csv",
            "98fc8f8853260adc036e9e7b7433a34ace0d50b4ab31a866acb8db787ace5341"))
        self.assertEqual(sum(g["feature_clock"]=="1" for g in r),15)
        self.assertEqual(sum(g["complete"]==g["feature_clock"]=="1" for g in r),9)
        self.assertEqual(sum(g["all_previous_clear"]=="1" for g in r),13)
        for g in r:
            self.assertEqual(g["replay"],"BLOCKED")
            if g["date"]=="2022-05-18":
                self.assertEqual(len(g["league_pending"].split()),2)
                self.assertEqual(g["strength_pending"],"")
                self.assertEqual(float(g["model_gap_change"]),0)
            if g["date"]=="2022-03-01":
                self.assertEqual(len(g["strength_pending"].split()),3)
                self.assertEqual(g["feature_clock"],"0")


class Attribution(unittest.TestCase):
    def test_proper_score(self):
        self.assertAlmostEqual(a.binary(False,.7),-log(.3))
        self.assertAlmostEqual(a.binary(True,.7),-log(.7))
        with self.assertRaises(ValueError):
            a.binary(True,1.)

    def test_shared_capture_and_incomplete_week(self):
        sample = [dict(week=k,selected=v,**dict.fromkeys(a.METRICS,j)) for j,(k,v) in
                  enumerate([("a",1),("a",0),("b",1),("b",0),("c",1)])]
        result = a.matching(sample,[dict(week=w,response="same") for w in "abc"])
        self.assertEqual(len({r["block"] for r in result}),1)
        self.assertIsNone(result[-1]["mse"])
        self.assertEqual(result[0]["count"],-1)

    def test_reconciliation(self):
        bridge = records(local(HERE/"mean_attribution_bridge.csv",
            "ac7bca36449937dff07e838d5cff9afbe9df97eedcdc32a510be885edc908353"))
        self.assertEqual(len(bridge),5)
        for r in bridge:
            self.assertAlmostEqual(sum(float(r[k]) for k in
                ("schedule_fixed","selection","push_exclusion","line_effect")),float(r["posted"]))
        self.assertEqual((bridge[0]["n"],bridge[0]["selected"],bridge[0]["decisive"]),("2798","163","156"))

    def test_push_not_a_decision(self):
        games = records(local(HERE/"mean_attribution_games.csv",
            "20439f33e97073f3e086978f983088cdbd85cc54b36f3aa6d7bf427db45e00d6"))
        self.assertEqual(len({g["game_id"] for g in games}),2798)
        self.assertEqual(sum(g["result"]=="push" for g in games),7)
        for g in games:
            self.assertAlmostEqual(float(g["mse"]),float(g["cross"])+float(g["penalty"]))
            self.assertEqual(bool(g["conditional"]),g["result"] in ("over","under"))
            self.assertEqual(bool(g["three"]),g["selected"]=="1")

    def test_week_and_day_identity(self):
        tests = records(local(HERE/"mean_attribution_tests.csv",
            "92b85dfc3bf2f0298a12c966876cca299bb52be55517db00d81bd127c20c068b"))
        days = records(local(HERE/"mean_attribution_dates.csv",
            "d7032f23eb6d10b082e78d747c725bfeef9826f9ff27dceccc958647dd0b697c"))
        self.assertEqual(len(tests),4)
        self.assertEqual(len(days),30)
        for r in tests:
            k = r["pair"]
            self.assertEqual((r["n"],r["other"],r["blocks"]),("163","513","19"))
            self.assertGreaterEqual(float(r["holm"]),float(r["p_raw"]))
            self.assertAlmostEqual(sum(int(d["selected"])*(float(d[k+"_within"])+float(d[k+"_date"]))
                                       for d in days)/163,float(r["mean"]))
