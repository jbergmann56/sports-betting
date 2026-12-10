"""Original NCAAFB W8+ ML rule: parity with the archived Week 12 arithmetic and gate behaviour."""
import csv, json, tempfile, unittest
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
        for bad in ((300, 250, 50), (-300, -250, 50), (float("nan"), -300, 50)):
            with self.assertRaises(ValueError):
                ml_rule.score_game(*bad, 1)

    def test_adjusted_kelly_unavailable_not_zero(self):
        r = ml_rule.score_game(300, -400, 50, 5)
        self.assertIsNone(r["adjusted_kelly"]); self.assertEqual(r["adjusted_kelly_status"], "UNAVAILABLE")
        self.assertEqual(r["production"], "NO")


class Board(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        cols = "sport,date,tip,period,away,home,away_line,away_spread_odds,home_spread_odds,away_ml,home_ml,total,over_odds,under_odds,source,displayed_live_score".split(",")
        def row(away, home, aml, hml, tot, period="Full game"):
            return dict.fromkeys(cols, "") | dict(sport="NCAAFB", date="2026-12-12", tip="2026-12-12 14:00 CT",
                                                  period=period, away=away, home=home, away_ml=aml, home_ml=hml, total=tot)
        rows = [row("Dog A", "Fav A", "300", "-400", "50"), row("Dog B", "Fav B", "300", "-400", "50"),
                row("X", "Y", "150", "-180", "50"), row("Dog A", "Fav A", "300", "-400", "50", "2H")]
        self.board = self.d / "board.csv"
        with self.board.open("w", newline="") as f:
            w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(rows)
        self.receipt = self.d / "srs.csv"
        self.receipt.write_text("team,srs,source_url,observed_utc,as_of_description\n"
                                "Fav A,4.2,https://example.test/a,2026-12-10T18:00:00Z,test\n")

    def test_board_scoring(self):
        rows = ml_rule.score_board(self.board, self.receipt)
        self.assertEqual(len(rows), 3)  # 2H row skipped
        by = {r["away"]: r for r in rows}
        self.assertEqual(by["Dog A"]["status"], "SCORED")
        self.assertEqual(by["Dog A"]["srs_source_url"], "https://example.test/a")
        self.assertEqual(by["Dog B"]["status"], "UNSCORED_SRS_GATE")   # no receipt row: nothing substituted
        self.assertEqual(by["X"]["status"], "NOT_MODEL_SELECTED")

    def test_internal_srs_diagnostic_flags_disagreement(self):
        internal = self.d / "internal.csv"
        internal.write_text("team,srs\nFav A,13.1\nFav B,2.0\n")
        rows = {r["away"]: r for r in ml_rule.score_board(self.board, self.receipt, internal)}
        a, b = rows["Dog A"], rows["Dog B"]
        self.assertEqual((a["tier"], a["internal_tier"], a["gate_disagreement"]), ("A existing", "B descriptive", True))
        self.assertEqual(a["status"], "SCORED")           # published stays the scored row
        self.assertEqual(b["status"], "UNSCORED_SRS_GATE")  # internal never fills a missing published SRS
        self.assertFalse(b["gate_disagreement"])
        self.assertTrue(b["published_srs_missing_internal_available"])
        rows0 = ml_rule.score_board(self.board, self.receipt)
        self.assertNotIn("gate_disagreement", rows0[0])

    def test_receipt_validation(self):
        for body in ("team,srs,source_url,observed_utc,as_of_description\nA,1,,2026-12-10T00:00:00Z,x\n",
                     "team,srs,source_url,observed_utc,as_of_description\nA,1,u,2026-12-10T00:00:00,x\n",
                     "team,srs,source_url,observed_utc,as_of_description\nA,1,u,2026-12-10T00:00:00Z,x\na,2,u,2026-12-10T00:00:00Z,x\n",
                     "team,srs\nA,1\n"):
            p = self.d / "bad.csv"; p.write_text(body)
            with self.assertRaises(ValueError):
                ml_rule.load_srs_receipt(p)

    def test_cli_writes_once(self):
        out = self.d / "o.json"
        self.assertEqual(ml_rule.main(["--board", str(self.board), "--srs-receipt", str(self.receipt), "--output", str(out)]), 0)
        data = json.loads(out.read_text())
        self.assertEqual((data["production"], len(data["rows"])), ("NO", 3))
        with self.assertRaises(FileExistsError):
            ml_rule.main(["--board", str(self.board), "--srs-receipt", str(self.receipt), "--output", str(out)])

    def test_group_registered(self):
        from gambling.betsheets.ncaafb.commands import TOOLS
        self.assertIn("ml", TOOLS)

if __name__ == "__main__":
    unittest.main()
