"""Controls for the known later December 30 edition."""
import unittest
from datetime import datetime as dt
from dec30_later import classify, clocks, american, DAY, D0, score

START = "2026-12-31T00:00:00Z"
FIRST = dict(line="6.5", delivery_received="2026-12-30T06:43:26Z", date=DAY,
             authorization="RESEARCH_ONLY", start_utc=START)
REGISTERED = "2026-12-30T22:33:06Z"
OBSERVED = "2026-12-30T22:46:10Z"
BOOK = "2026-12-31T00:10:00Z"
EVENT = dict(startTime=int(dt.fromisoformat(BOOK).timestamp()*1000), status="U", live=False)
PROOF = dict(book_start_utc=BOOK, schedule_start_utc=START)
GAME = dict(startTimeUTC=START, gameState="FUT")


class TestLater(unittest.TestCase):
    def test_same_contract(self):
        self.assertEqual(classify(FIRST, 6.5, REGISTERED, OBSERVED), "LATER_SAME_LINE")

    def test_changed_contract(self):
        self.assertEqual(classify(FIRST, 6, REGISTERED, OBSERVED), "LATER_DIFFERENT_LINE")
        self.assertEqual(FIRST["line"], "6.5")

    def test_clock_order(self):
        for registration, receipt in [(OBSERVED, REGISTERED), (FIRST["delivery_received"], OBSERVED),
                                      (REGISTERED, START), (REGISTERED, "2026-12-31T00:01:00Z")]:
            with self.assertRaises(AssertionError):
                classify(FIRST, 6, registration, receipt)

    def test_book_offset(self):
        clocks(EVENT, PROOF, GAME)
        with self.assertRaises(AssertionError):
            clocks(EVENT, dict(PROOF, schedule_start_utc=BOOK), GAME)

    def test_live(self):
        with self.assertRaises(AssertionError):
            clocks(dict(EVENT, live=True), PROOF, GAME)
        with self.assertRaises(AssertionError):
            clocks(EVENT, PROOF, dict(GAME, gameState="LIVE"))

    def test_prices(self):
        self.assertEqual([american(x) for x in ("EVEN","+102","-115")], [100, 102, -115])
        with self.assertRaises(ValueError):
            american("")

    def test_date_and_side_integrity(self):
        b = dict(game_id="g", start_utc=START)
        sides = ["Over", "Under"]
        q = {k: dict(line=6.5, odds_american=100) for k in sides}
        rows = [dict(game_id="g", game="match", market="OU", selection=k, model_version=D0,
                     date=DAY, line=6.5, american_odds=100, authorized_stake_usd=0,
                     model_p_win=.4, model_p_loss=.6, model_p_push=0) for k in sides]
        rows[1].update(model_p_win=.6, model_p_loss=.4)
        models = dict(day0_all=rows, all_scored=[dict(r, forecast_version=D0, start_utc=START,
                                                       p_win=r["model_p_win"], p_push=0) for r in rows])
        self.assertEqual(score(models, "match", b, q, D0), (.4, 0, .6))
        for change in (dict(date="2026-12-29"), dict(model_p_loss=.7), dict(line=6),
                       dict(authorized_stake_usd=1), dict(american_odds=-115)):
            with self.assertRaises(AssertionError):
                score(dict(models, day0_all=[dict(rows[0], **change), rows[1]]), "match", b, q, D0)
