"""Original NCAAFB W8+ ML rule: parity with the archived Week 12 arithmetic and gate behaviour."""
import csv, json, tempfile, unittest, importlib.util
from math import exp, log
from pathlib import Path

from gambling.betsheets.ncaafb import ml_rule
from gambling.betsheets.ncaafb.r13_ml_recovery import replay


def legacy(dog, fav, srs):
    """score_both.py arithmetic written out independently (expit/logit via math)."""
    imp = lambda o: -o / (100 - o) if o < 0 else 100 / (100 + o)
    anchor = imp(dog) / (imp(dog) + imp(fav))
    lg = log(anchor / (1 - anchor)) + .1 if srs < 10 else None
    p = 1 / (1 + exp(-lg)) if lg is not None else anchor
    ev = p * (1 + dog / 100) - 1
    return p, ev, max(0, ev / (dog / 100)) if srs < 10 else 0.0


class Parity(unittest.TestCase):
    def test_grid_matches_legacy_and_recovery_replay(self):
        n = 0
        for dog in (250, 275, 290, 310, 325, 350, 390, 400):
            for fav in (-300, -400, -500, -700, -1000):
                for total in (45, 50.5, 55):
                    for srs in (-11.14, -.1, .19, 9.04, 9.999, 10, 10.06, 18):
                        r = ml_rule.score_game(dog, fav, total, srs) if False else ml_rule.score_game(fav, dog, total, srs)
                        p, ev, k = legacy(dog, fav, srs)
                        h = replay(dog, fav, total, srs, stage="historical_regular_season")
                        self.assertEqual(r["status"], "SCORED")
                        for got, want in ((r["p"], p), (r["ev"], ev), (r["full_kelly"], k),
                                          (r["p"], h["probability"]), (r["ev"], h["ev"]),
                                          (r["full_kelly"], h["full_kelly"])):
                            self.assertAlmostEqual(got, want, places=12)
                        self.assertEqual(r["tier"], "A existing" if srs < 10 else "B descriptive")
                        n += 1
        self.assertEqual(n, 8 * 5 * 3 * 8)

    def test_side_detection(self):
        a = ml_rule.score_game(300, -400, 50, 5)
        h = ml_rule.score_game(-400, 300, 50, 5)
        self.assertEqual((a["underdog_side"], h["underdog_side"]), ("away", "home"))
        self.assertEqual(a["p"], h["p"])


class Gates(unittest.TestCase):
    def test_boundaries(self):
        for dog, total, ok in ((250, 45, 1), (400, 55, 1), (249, 50, 0), (401, 50, 0),
                               (300, 44.5, 0), (300, 55.5, 0)):
            r = ml_rule.score_game(dog, -400, total, 0)
            self.assertEqual(r["status"], "SCORED" if ok else "NOT_MODEL_SELECTED")
            if not ok:
                self.assertIsNone(r["p"])

    def test_missing_srs_is_unscored_not_pass_or_zero(self):
        r = ml_rule.score_game(320, -450, 50, None)
        self.assertEqual((r["status"], r["tier"]), ("UNSCORED_SRS_GATE", "Unscored: SRS gate"))
        self.assertIsNone(r["p"]); self.assertIsNone(r["ev"]); self.assertIsNone(r["full_kelly"])
        self.assertIn("conditional_if_srs_below_10_p", r)  # labelled conditional only

    def test_missing_price_and_invalid(self):
        self.assertEqual(ml_rule.score_game(None, -400, 50, 1)["status"], "UNSCORED_MISSING_PRICE")
        for bad in ((300, 250, 50), (99, -300, 50), (float("nan"), -300, 50)):
            with self.assertRaises(ValueError):
                ml_rule.score_game(*bad, 1)

    def test_near_pickem_pair_is_valid_and_not_selected(self):
        self.assertEqual(ml_rule.score_game(-117, -103, 50, 5)["status"], "NOT_MODEL_SELECTED")

    def test_adjusted_kelly_unavailable_not_zero(self):
        r = ml_rule.score_game(300, -400, 50, 5)
        self.assertIsNone(r["adjusted_kelly"]); self.assertEqual(r["adjusted_kelly_status"], "UNAVAILABLE")
        self.assertEqual(r["production"], "NO")


class Board(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        rows = [dict(tip="2026-12-23 13:00 CT", away="Dog A", home="Fav A (#9)", away_ml=300, home_ml=-400, total=50.0, period="Full Game", reference_id="1"),
                dict(tip="2026-12-23 14:00 CT", away="Dog B", home="Fav B", away_ml=300, home_ml=-400, total=50.0, period="Full Game", reference_id="2"),
                dict(tip="2026-12-23 15:00 CT", away="X", home="Y", away_ml=150, home_ml=-180, total=50.0, period="Full Game", reference_id="3"),
                dict(tip="2026-12-23 16:00 CT", away="Dog A", home="Fav A", away_ml=300, home_ml=-400, total=50.0, period="2H", reference_id="4"),
                dict(tip="2026-12-23 17:00 CT", away="Dog C", home="Fav C", away_ml=300, home_ml=-400, total=44.5, period="Full Game", reference_id="5")]
        self.board = self.d / "board_input.json"
        self.board.write_text(json.dumps(rows))
        self.ratings = {"favA": 4.2, "favC": 20.0}

    def test_internal_gate_scores_and_never_substitutes(self):
        rows = {r["reference_id"]: r for r in ml_rule.score_board(self.board, self.ratings)}
        self.assertEqual(len(rows), 4)  # 2H row skipped
        self.assertEqual((rows["1"]["status"], rows["1"]["tier"]), ("SCORED", "A existing"))
        self.assertEqual(rows["1"]["gate_version"], "INTERNAL_SRS_GATE_20261222")
        self.assertEqual(rows["1"]["favorite"], "Fav A (#9)")  # rank tag stripped only for matching
        self.assertEqual(rows["2"]["status"], "UNSCORED_SRS_GATE")   # not in the engine
        self.assertIsNone(rows["2"]["p"])
        self.assertEqual(rows["3"]["status"], "NOT_MODEL_SELECTED")
        self.assertEqual(rows["5"]["status"], "NOT_MODEL_SELECTED")  # total outside 45..55

    def test_cutoff_uses_engine_scale(self):
        r = ml_rule.score_board(self.board, {"favA": 10.0})[0]
        self.assertEqual((r["tier"], r["full_kelly"]), ("B descriptive", 0.0))

    def test_published_is_diagnostic_only(self):
        pub = {"favA": {"srs": 12.0, "source_url": "u", "observed_utc": "2026-12-20T00:00:00Z"}}
        r = ml_rule.score_board(self.board, self.ratings, pub)[0]
        self.assertEqual((r["tier"], r["favorite_srs_published_diagnostic"]), ("A existing", 12.0))
        r2 = ml_rule.score_board(self.board, {}, pub)[1]
        self.assertEqual(r2["status"], "UNSCORED_SRS_GATE")

    def test_receipt_validation(self):
        for body in ("team,srs,source_url,observed_utc,as_of_description\nA,1,,2026-12-10T00:00:00Z,x\n",
                     "team,srs,source_url,observed_utc,as_of_description\nA,1,u,2026-12-10T00:00:00,x\n",
                     "team,srs,source_url,observed_utc,as_of_description\nA,1,u,2026-12-10T00:00:00Z,x\na,2,u,2026-12-10T00:00:00Z,x\n",
                     "team,srs\nA,1\n"):
            p = self.d / "bad.csv"; p.write_text(body)
            with self.assertRaises(ValueError):
                ml_rule.load_srs_receipt(p)

    @unittest.skipUnless(__import__('importlib').util.find_spec('numpy'), 'numpy not installed (research stack)')
    def test_cli_end_to_end_write_once(self):
        sched = self.d / "s.csv"
        sched.write_text("game_id,season,week,start_date,completed,neutral_site,away_points,home_points,a,h,season_type,away_division,home_division\n"
                         + "\n".join(f"{w},2026,{w},x,True,False,30,20,fava,favb,regular,fbs,fbs" for w in range(1, 8)) + "\n")
        out = self.d / "o.json"
        self.assertEqual(ml_rule.main(["--board", str(self.board), "--schedule", str(sched), "--output", str(out)]), 0)
        data = json.loads(out.read_text())
        self.assertEqual((data["production"], data["rating_through_week"], data["completed_games_used"]), ("NO", 7, 7))
        with self.assertRaises(FileExistsError):
            ml_rule.main(["--board", str(self.board), "--schedule", str(sched), "--output", str(out)])

if __name__ == "__main__":
    unittest.main()
