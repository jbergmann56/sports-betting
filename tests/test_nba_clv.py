"""Offline regression fixtures for observed Bovada closes."""
import unittest
from datetime import datetime, timezone

from gambling.pipeline.nba_clv import compare

TIP = "2026-12-19T23:00:00+00:00"
AFTER = datetime(2026, 12, 19, 23, 1, tzinfo=timezone.utc)


def quote(minute, **changes):
    stamp = f"2026-12-19T22:{minute}:00+00:00"
    return dict(dict(event_id="1", market="Spread", side="Away", away="A", home="B",
                     selection="A", start_utc=TIP, line=4, odds_american=-110, price_id="p",
                     market_id="m", outcome_id="o", quote_id=str(minute), physical_game=1,
                     pregame_quote=1, period="Game", quote_status="OFFERED_PREGAME",
                     quote_captured_utc=stamp, received_utc=stamp, verified=True), **changes)


class Close(unittest.TestCase):
    def test_last_by_observation_not_file_order(self):
        result = compare(quote(10), [quote(59, odds_american=-120), quote(56)], AFTER)
        self.assertEqual(result["status"], "MATCHED")
        self.assertAlmostEqual(result["implied_change_pp"], 2.164502, places=5)
        self.assertEqual(result["close_quote_id"], "59")

    def test_exact_boundary_delayed_and_stale(self):
        for row in [quote(57, received_utc=TIP), quote(57, quote_captured_utc=TIP),
                    quote(57, pregame_quote=0), quote(49), quote(58, price_id=""),
                    quote(57, verified=False), quote(57, side="Home"), quote(57, event_id="2"),
                    quote(57, away="Other"), quote(57, start_utc="2026-12-19T23:30:00+00:00")]:
            with self.subTest(row=row):
                self.assertNotIn("implied_change_pp", compare(quote(10), [row], AFTER))

    def test_changed_line_never_falls_back(self):
        result = compare(quote(10), [quote(54), quote(59, line=3.5)], AFTER)
        self.assertEqual(result["status"], "LINE_MOVED")
        self.assertEqual(result["points_better"], .5)
        self.assertNotIn("implied_change_pp", result)

    def test_total_direction(self):
        for side, diff in [("Over", 1), ("Under", -1)]:
            args = dict(market="Total", side=side, selection=side)
            self.assertEqual(compare(quote(10, line=220, **args), [quote(58, line=221, **args)],
                                     AFTER)["points_better"], diff)

    def test_unverified_or_suspended_latest_and_conflicts(self):
        for last in [quote(59, verified=False), quote(59, quote_status="SUSPENDED"),
                     quote(57, odds_american=105)]:
            self.assertNotIn("implied_change_pp", compare(quote(10), [quote(57), last], AFTER))

    def test_no_self_close_and_no_early_grade(self):
        self.assertNotIn("implied_change_pp", compare(quote(58), [quote(58)], AFTER))
        self.assertEqual(compare(quote(10), [quote(57)], datetime.fromisoformat(TIP).replace(hour=22))["status"],
                         "PENDING")

class Tracking(unittest.TestCase):
    def test_timer(self):
        from gambling.pipeline.nba_clv import due
        row = dict(source_kind="PUBLIC_FEED_CAPTURE", bookmaker="Bovada", quote_status="OFFERED_PREGAME",
                   started_utc="2026-12-19T13:00:00+00:00", start_time_utc=TIP)
        before = AFTER.replace(hour=22, minute=57)
        self.assertEqual(due([row], before), (True, False))
        self.assertEqual(due([row], AFTER), (False, True))
        self.assertEqual(due([row], AFTER.replace(minute=5)), (False, False))
        self.assertEqual(due([dict(row, source_kind="USER_PASTED")], before), (False, False))

    def test_moneyline_and_quote_identity(self):
        from gambling.pipeline.nba_clv import grade
        base = dict(market="Moneyline", line=None, batch_id="b", attempt_id="a", url="url", body_sha256="sha")
        first = quote(10, **base)
        last = quote(58, **base, odds_american=110)
        row = dict(source_kind="PUBLIC_FEED_CAPTURE", bookmaker="Bovada", quote_status="OFFERED_PREGAME",
                   started_utc="2026-12-19T22:15:00+00:00", start_time_utc=TIP, selection="A",
                   quote_id="BOVADA:p", quote_as_of_utc=first["quote_captured_utc"], american_odds=-110,
                   line=None, away="A", home="B")
        self.assertLess(grade(row, [first, last], AFTER)["implied_change_pp"], 0)
        self.assertNotIn("implied_change_pp", grade(dict(row, quote_id="missing"), [first, last], AFTER))
        self.assertNotIn("implied_change_pp", grade(dict(row, source_kind="USER_PASTED"), [first, last], AFTER))

    def test_no_manual_capture_or_scoring(self):
        from unittest.mock import patch
        from gambling.pipeline import nba_clv as clv
        from gambling.config import Paths
        from pathlib import Path
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            paths = Paths(Path(tmp))
            paths.database.touch()
            with patch.object(clv, "originals", return_value=[]), patch.object(clv, "fetch_board") as fetch:
                self.assertEqual(clv.tick(paths), 0)
                fetch.assert_not_called()
                self.assertFalse(paths.captures.exists())
