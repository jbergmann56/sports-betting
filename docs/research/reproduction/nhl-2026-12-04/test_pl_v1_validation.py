import math
import unittest
import numpy as np
import pl_v1_validation as app


class FrozenComparisonTests(unittest.TestCase):
    def test_no_defaults(self):
        for value in [0,1,-1,float("inf"),float("nan")]:
            with self.assertRaises(ValueError):
                app.probability(value)

    def test_score_sign(self):
        s,d=app.scores([{"x":.8,"observed":1},{"x":.4,"observed":0}],"x")
        self.assertAlmostEqual(s["bias"],.1)
        self.assertAlmostEqual(s["brier"],.1)
        self.assertAlmostEqual(s["log_loss"],-math.log(.8*.6)/2)
        self.assertEqual(len(d),2)

    def test_game_weighted(self):
        diffs=[-.1,-.2,.2,.2,.3,.45]
        group=["a","a","b","b","b","c"]
        actual=app.paired(diffs,group)
        old=app.sc.clustered(np.asarray(diffs),group)
        for k in ("low","high","omit_min","omit_max","raw_p"):
            self.assertAlmostEqual(actual[k],old["p_raw" if k=="raw_p" else k])
        self.assertAlmostEqual(actual["delta"],.85/6)
        self.assertTrue(actual["fragile"])

    def test_no_estimate(self):
        self.assertEqual(app.paired([1,2],["w","w"])["raw_p"],"")
        self.assertEqual(app.paired([.2,.2],["w","y"])["status"],"ZERO_VARIANCE")

    def test_holm_unordered(self):
        rows=[dict(raw_p=p,status="ESTIMABLE" if p!="" else "ZERO_VARIANCE")
              for p in (.02,"",.005,.019)]
        app.adjust(rows)
        self.assertEqual([r["reject"] for r in rows],[0,0,1,0])
        for r,p in zip(rows,[.057,1,.02,.057]):
            self.assertAlmostEqual(r["holm_p"],p)
        self.assertEqual(rows[1]["raw_p"],"")

    def test_response_spans_weeks(self):
        a=dict(game_id="a",response="X",capture="t",lead_seconds=1,year=2025,week="w")
        rows=[a,dict(a,game_id="b",week="x")]
        with self.assertRaises(AssertionError):
            app.evaluate(rows)

    def test_duplicate_ids(self):
        with self.assertRaises(AssertionError):
            app.evaluate([{"game_id":"a"},{"game_id":"a"}])

    def test_margin_and_conflict(self):
        row=dict(game_id="2024020001",game_type="R",date="2024-10-04",away_abbr="NJD",home_abbr="BUF",
                 away_goals="1",home_goals="3",target="1",line="-1.5",start_time_utc="t")
        self.assertEqual(app.target(row,row),1)
        with self.assertRaises(AssertionError):
            app.target(row,dict(row,home_goals="4"))
        with self.assertRaises(AssertionError):
            app.target(dict(row,line="1.5"),row)
        row.update(home_goals="2",target="0")
        self.assertEqual(app.target(row,row),0)

    def test_fair_and_cutoff(self):
        q=dict(edition="selected",market="PL",game_id="a",structural_candidate="1",contract_match="1",
               team_clock="1",pending_league="",missing_team="",capture_utc="t",selected_utc="t",
               event_id="e",selected_event="e",market_id="m",response_sha256="h",forecast_issuance="UNVERIFIED",
               side="H",other="A",handicap="-1.5",other_handicap="1.5",price_id="p",other_price_id="r",
               outcome_id="o",other_outcome_id="j",american="+150",other_american="-200",book_start_ms="123")
        c=dict(edition="selected",game_id="a",input_screen="1",capture="t",event="e",market="m",
               response_sha256="h",replay="BLOCKED",home_handicap="-1.5",home_price_id="p",away_price_id="r",
               home_outcome="o",away_outcome="j",lead_seconds=1,book_start_ms=123)
        clock=dict(game_id="a",status="ELIGIBLE",capture="t")
        self.assertAlmostEqual(app.quote(q,c,clock),.375)
        for bad in [dict(edition="extra"),dict(lead_seconds=0),dict(home_price_id=""),dict(input_screen="0")]:
            with self.assertRaises(AssertionError):
                app.quote(q,dict(c,**bad),clock)
