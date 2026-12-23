"""Inline NFL bet status from primary ticket links (2026-12-22)."""
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

import scripts.nfl_inline as inline

COLUMNS = ("link_run_id", "bovada_reference", "is_primary", "attribution_class", "sport", "event_id", "market",
           "side", "placed_utc", "ticket_status", "result", "line_placed", "price_placed")


class BetStatus(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "accounts.sqlite"
        with closing(sqlite3.connect(self.db)) as db:
            db.execute(f"CREATE TABLE ticket_sheet_links({','.join(COLUMNS)})")
            rows = [
                (4, "A", 1, "SHEET_SIGNAL_EXACT", "NFL", "29514792", "Moneyline", "Away", "2026-12-19T02:05:19Z",
                 "SETTLED", "WIN", None, 475.0),
                (4, "B", 1, "NOT_ON_SHEET", "NFL", "29514008", "Spread", "Home", "2026-12-13T17:00:58Z",
                 "SETTLED", "WIN", 16.5, -105.0),
                (4, "C", 1, "SHEET_SIGNAL_PRICE_DIFF", "NFL", "29512969", "Moneyline", "Away", "2026-12-13T17:02:15Z",
                 "OPEN", None, None, 355.0),
                (4, "D", 0, "SHEET_SCORED_NOT_SIGNAL", "NFL", "29512969", "Moneyline", "Away", "x", "OPEN", None, None,
                 355.0),
                (4, "E", 1, "MULTI_LEG", "NFL", "29514792", "Moneyline", "Away", "x", "OPEN", None, None, 475.0),
                (3, "F", 1, "NOT_ON_SHEET", "NFL", "29514008", "Total", "Over", "x", "OPEN", None, 41.0, -110.0),
                (4, "G", 1, "NOT_ON_SHEET", "NBA", "29514008", "Spread", "Home", "x", "OPEN", None, 16.5, -105.0),
            ]
            db.executemany(f"INSERT INTO ticket_sheet_links VALUES ({','.join('?' * len(COLUMNS))})", rows)
            db.commit()
        self.status = inline.bet_statuses(self.db, 4, "2026-12-22T16:11:45+00:00")

    def tearDown(self):
        self.tmp.cleanup()

    def row(self, **kw):
        base = dict(event_id="29514792", market="Moneyline", side="Away", line="", american_odds="475",
                    quote_as_of_utc="2026-12-19T01:10:00+00:00")
        return base | kw

    def test_settled_ticket_on_the_contract(self):
        self.assertEqual(self.status(self.row()), "SETTLED_WIN")

    def test_ticket_not_on_any_sheet_still_counts(self):
        self.assertEqual(self.status(self.row(event_id="29514008", market="Spread", side="Home", line="16.5",
                                              american_odds="-105")), "SETTLED_WIN")

    def test_price_difference_is_shown(self):
        self.assertEqual(self.status(self.row(event_id="29512969", american_odds="370")), "OPEN (bet at +355)")

    def test_line_difference_is_shown_for_spreads(self):
        self.assertEqual(self.status(self.row(event_id="29514008", market="Spread", side="Home", line="17",
                                              american_odds="-105")), "SETTLED_WIN (bet at +16.5 -105)")

    def test_not_bet_when_export_covers_the_quote(self):
        self.assertEqual(self.status(self.row(side="Home")), "NOT_BET")

    def test_not_bet_as_of_export_when_quote_is_later(self):
        self.assertEqual(self.status(self.row(side="Home", quote_as_of_utc="2026-12-23T13:30:00+00:00")),
                         "NOT_BET as of the 12/22 export")

    def test_other_link_runs_sports_secondary_and_parlays_are_ignored(self):
        self.assertEqual(self.status(self.row(event_id="29514008", market="Total", side="Over", line="41",
                                              american_odds="-110")), "NOT_BET")

    def test_no_export_is_unknown(self):
        self.assertEqual(inline.bet_statuses(self.db, None, None)(self.row()), "UNKNOWN: no account export imported")


if __name__ == "__main__":
    unittest.main()


class CalendarYTD(unittest.TestCase):
    """Phase 8 'ytd' exists only when coverage reaches January 1 Central of the cutoff's year."""

    def test_rolling_adds_ytd_only_with_january_coverage(self):
        from datetime import datetime, timezone
        from unittest import mock
        import scripts.research.nfl_phase8 as p8
        row = dict(ticket_status="SETTLED", settled_utc="2027-01-04T03:00:00+00:00")
        with mock.patch.object(p8, "summarize", side_effect=lambda rows: len(rows)):
            late = p8.rolling([row], datetime(2026, 9, 20, 5, tzinfo=timezone.utc),
                              datetime(2027, 1, 10, tzinfo=timezone.utc))
            self.assertEqual(late["ytd"], 1)
            self.assertEqual(list(late)[-1], "to_date")
            short = p8.rolling([row], datetime(2027, 1, 2, tzinfo=timezone.utc),
                               datetime(2027, 1, 10, tzinfo=timezone.utc))
            self.assertNotIn("ytd", short)
            prior = p8.rolling([], datetime(2026, 9, 20, 5, tzinfo=timezone.utc),
                               datetime(2026, 12, 22, tzinfo=timezone.utc))
            self.assertNotIn("ytd", prior)
