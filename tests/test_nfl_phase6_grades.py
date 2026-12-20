"""Controlled result receipts. These fixtures are never prospective evidence."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

from gambling.results import espn

DAY = "2026-12-19"
START = DAY+"T22:00:00+00:00"
EVENT = dict(day=DAY, espn_event="x", start=START, home="h", away="a")


def capture(score=20, stamp="2026-12-20T02:00:00Z", home="h", final=True):
    teams = [dict(homeAway=k, team=dict(id=v), score=str(n))
             for k,v,n in [("home",home,score), ("away","a",20)]]
    status = dict(type=dict(completed=final, state="post" if final else "pre",
                            name="STATUS_FINAL" if final else "STATUS_SCHEDULED"))
    row = dict(id="x", date=START, competitions=[dict(competitors=teams,status=status)])
    return espn.Capture("NFL",espn.scoreboard_url("NFL",DAY),DAY,stamp,
                        json.dumps(dict(events=[row])).encode())


@unittest.skipUnless(importlib.util.find_spec("pandas") and importlib.util.find_spec("numpy"), "needs pandas")
class Grades(unittest.TestCase):
    def setUp(self):
        from scripts.research import nfl_phase6_grades
        self.m = nfl_phase6_grades

    def test_final_only(self):
        self.assertEqual(self.m.resolve(EVENT, [capture(final=False)])[0],"PENDING")
        self.assertEqual(self.m.resolve(EVENT, [capture(stamp=START)])[0],"BLOCKED_FINAL")
        self.assertEqual(self.m.resolve(EVENT, [capture(home="other")])[0],"BLOCKED_IDENTITY")
        self.assertEqual(self.m.resolve(EVENT, [capture(23)])[1],(23,20))

    def test_locked_calibration_keeps_denominators_and_original_lines(self):
        base = dict(role="CHAMPION", market="Spread", tier="A", side="Home",
                    line="-3", p=.6, market_p=.5, nfelo=None)
        cohort = [dict(base, game=f"2026_15_{i}") for i in range(5)]
        audit = {row["game"]: dict(status=status, home_away=score) for row, (status, score) in zip(
            cohort, [("PROVISIONAL", (24,20)), ("PROVISIONAL", (23,20)),
                     ("PENDING", None), ("BLOCKED_CORRECTION", None), ("PROVISIONAL", (22,20))])}
        # A completed experiment game with no original selection cannot enter this cohort.
        audit["2026_15_extra"] = dict(status="PROVISIONAL", home_away=(28,10))
        cohort.append(dict(base, game="2026_14_other"))
        result = self.m.calibration(cohort, audit)
        self.assertEqual(list(result), ["CHAMPION/Spread/A"])
        group = result["CHAMPION/Spread/A"]
        self.assertEqual([group[k] for k in ("selected","pending","blocked","refunds")], [5,1,1,1])
        self.assertIsNone(group["nfelo"])
        test = group["market"]
        self.assertEqual(test["n"], 2)
        self.assertAlmostEqual(test["brier"], .26)
        self.assertAlmostEqual(test["reference_brier"], .25)
        self.assertAlmostEqual(test["logloss"], .71355817782)
        self.assertEqual(test["delta_logloss"]["blocks"], 1)
        self.assertNotIn("interval", test["delta_brier"])

    def test_no_calibration_on_withheld_finals(self):
        row = dict(game="2026_15_A_B", role="CHALLENGER", market="Moneyline",
                   tier="dog", side="Away", line="", p=.3, market_p=.25, nfelo=.2)
        result = self.m.calibration([row], {row["game"]: dict(status="BLOCKED_CORRECTION", home_away=(7,20))})
        group = result["CHALLENGER/Moneyline/dog"]
        self.assertIsNone(group["market"])
        self.assertIsNone(group["nfelo"])
        self.assertEqual(group["blocked"], 1)
        audit = {row["game"]: dict(status="PROVISIONAL", home_away=(7,20))}
        group = self.m.calibration([row], audit)["CHALLENGER/Moneyline/dog"]
        self.assertEqual(group["decisive"], 1)
        self.assertAlmostEqual(group["nfelo"]["reference_brier"], .64)
        self.assertAlmostEqual(group["market"]["reference_brier"], .5625)
        audit[row["game"]]["home_away"] = (20,20)
        group = self.m.calibration([row], audit)["CHALLENGER/Moneyline/dog"]
        self.assertEqual(group["refunds"], 1)
        self.assertIsNone(group["market"])
        self.assertIsNone(group["nfelo"])

    def test_correction_and_repetition(self):
        later = "2026-12-20T04:00:00Z"
        state, score, ids = self.m.resolve(EVENT,[capture(21, later),capture()])
        self.assertEqual((state,score,len(ids)), ("BLOCKED_CORRECTION",None,2))
        state, score, ids = self.m.resolve(EVENT,[capture(20, later),capture()])
        self.assertEqual((state,score,len(ids)), ("PROVISIONAL",(20,20),2))
        self.assertEqual(self.m.resolve(EVENT,[capture(),capture(stamp=later,final=False)])[0],"BLOCKED_STATUS")

    def test_receipt_hash(self):
        c = capture()
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/(c.capture_id+".raw")
            p.write_bytes(c.body)
            meta = {k:v for k,v in vars(c).items() if k!="body"}
            p.with_suffix(".json").write_text(json.dumps(dict(meta,sha256=c.body_sha256)))
            self.assertEqual(self.m.read_capture(p),c)
            p.write_bytes(c.body+b" ")
            with self.assertRaisesRegex(ValueError,"integrity"):
                self.m.read_capture(p)

    def test_refunds_and_infinite_loss(self):
        quotes = dict(Moneyline=dict(side="Home",line=""),Spread=dict(side="Home",line="-3.5"),
                      Total=dict(side="Over",line="40"))
        board = dict(quotes=quotes, paired=[float(i==26) for i in range(27)],
                     mixed=[.5 if i in (10,26) else 0 for i in range(27)])
        g = self.m.joint_grade(board,self.m.outcome(20,20))
        self.assertEqual(g["paired"]["cell"],10)
        self.assertEqual(g["mixed"]["refund_brier"],{"Moneyline":.25,"Total":.25})
        win = self.m.joint_grade(board,self.m.outcome(27,17))
        r = self.m.summarize([g,win])
        self.assertEqual(r["paired"]["mean_log_loss"],"INFINITE")
        self.assertEqual(r["common"]["n"],1)
        self.assertAlmostEqual(r["common"]["mixed_minus_paired"],.69314718)
        self.assertIsNone(r["mixed"]["refunds"]["Spread"]["brier"])
        self.assertIsNone(self.m.summarize([])["mixed"]["mean_log_loss"])
        quotes["Spread"]["line"] = "-3"
        self.assertEqual(self.m.joint_grade(board,self.m.outcome(23,20))["mixed"]["cell"],23)
